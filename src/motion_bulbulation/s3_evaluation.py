"""Controlled factorial evaluation of saved S3 runs."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean
from time import perf_counter

import numpy as np

from .criterion import episode_criterion
from .data_audit import digest
from .experiment_manifest import semantic_hash
from .interpretation import load_interpretation_model
from .model_proposals import _change_profile, _evaluate_profile, _prepare_episode, evaluate_change
from .parameter_registry import coordinate_name
from .s3_pipeline import baseline_cases, BASELINE, run_s3
from .s3_protocol import CONFIG_ROOT, RUN_ROOT, load_s3_protocol, output_directory, read_json, write_json
from .s3_records import load_record, validate_record, verify_role

METHODS = ("linear", "dtw")
GENERATORS = ("legacy_deepest_five", "model_guided")
SHAPE = {side: f"{side}_knee_shape_angle" for side in ("left", "right")}
EPSILON = 1e-9
LEGACY_INVERSION = {"samples": 17, "iterations": 40, "tolerance_deg": 1e-3}


def legacy_windows(paired: dict, query: dict, reference: dict, protocol: dict) -> dict:
    """Apply the S2 deepest-five trigger to S3's existing paired shape angles."""
    validate_record(paired, kind="paired", protocol_sha256=semantic_hash(protocol))
    for role, source in (("query", query), ("reference", reference)):
        verify_role(paired, role, source, "input")
        if paired["sources"][f"{role}_interpretation"] != semantic_hash(source):
            raise ValueError(f"Legacy {role} interpretation differs from the shared pairing")
    policy = protocol["evaluation"]["legacy"]
    if policy["deepest_frames"] != 5 or policy["difference_tolerance_deg"] <= 0:
        raise ValueError("Legacy comparison requires a frozen five-frame window and positive tolerance")
    minimum = protocol["alignment"]["minimum_coverage"]
    eligible = []
    results = {}
    for side, name in SHAPE.items():
        support = [mean(record["payload"]["parameters"][name]["valid"]) for record in (query, reference)]
        if min(support) >= minimum:
            eligible.append(side)
        else:
            results[side] = {"status": "withheld", "reason": "insufficient_side_coverage", "support": support}
    if not eligible:
        return results
    timing = paired["timing"]["query"]
    parameters = paired["payload"]["parameters"]
    rows = range(len(timing["frame_indices"]))
    simultaneous = [i for i in rows if all(query["payload"]["parameters"][SHAPE[side]]["valid"][i]
                                          for side in eligible)]
    if not simultaneous:
        results.update({side: {"status": "withheld", "reason": "no_jointly_valid_phase_center"} for side in eligible})
        return results
    center = max(simultaneous, key=lambda i: mean(query["payload"]["parameters"][SHAPE[side]]["values"][i]
                                                for side in eligible))
    selection = slice(max(center - 2, 0), center + 3)
    frames = timing["frame_indices"][selection]
    times = timing["timestamps_s"][selection]
    for side in eligible:
        name = SHAPE[side]
        matched = parameters[name]["rows"][selection]
        if len(frames) != 5 or any(right != left + 1 for left, right in zip(frames, frames[1:])):
            results[side] = {"status": "withheld", "reason": "original_deepest_window_missing"}
        elif not all(item["valid"] for item in matched):
            results[side] = {"status": "withheld", "reason": "paired_deepest_window_unsupported"}
        else:
            query_values = [item["query"] for item in matched]
            reference_values = [item["reference"] for item in matched]
            delta = mean(reference_values) - mean(query_values)
            action = abs(delta) > policy["difference_tolerance_deg"] + EPSILON
            monitored = {
                key: {"unit": "deg", "query_values": [row["query"] if row["valid"] else None for row in values["rows"][selection]],
                      "reference_values": [row["reference"] if row["valid"] else None for row in values["rows"][selection]]}
                for key, values in parameters.items() if key != name and values["unit"] == "deg"
            }
            results[side] = {"status": "candidate" if action else "no_change",
                             "reason": "legacy_difference_exceeded" if action else "within_tolerance",
                             "delta_deg": delta, "center_source_row": center,
                             "episode": {"episode_id": f"legacy:{side}:{frames[0]}:{frames[-1]}",
                                         "parameter": name, "unit": "deg", "phase": "bottom",
                                         "frame_indices": frames, "timestamps_s": times,
                                         "query_values": query_values, "reference_values": reference_values,
                                         "monitored": monitored}}
    return results


def _realize_legacy_center(adapter, model_id, criterion, samples, action, search):
    """Invert geometric knee movement over the permitted native interval."""
    coordinate = coordinate_name(model_id, criterion["parameter"])
    baseline = samples[len(samples) // 2]["baseline"]
    hinge = adapter.coordinates[coordinate]
    initial = baseline["requested"][coordinate]
    target = baseline["semantic"][criterion["parameter"]] + action["delta_deg"]
    bound = max(abs(value) for value in search["amplitudes_deg"])
    low = max(-bound, float(np.degrees(hinge.getRangeMin() - initial)))
    high = min(bound, float(np.degrees(hinge.getRangeMax() - initial)))
    evaluations = []
    available = search["max_native_evaluations"] - len(samples) - len(criterion["frame_indices"])

    def check(delta):
        if len(evaluations) >= available:
            return None
        result = evaluate_change(adapter, baseline["native"], {coordinate: float(np.radians(delta))},
                                 baseline=baseline, tolerance=search["coordinate_tolerance"])
        effect = result.get("semantic_after", {}).get(criterion["parameter"])
        error = effect - target if result["status"] == "evaluated" and effect is not None else None
        evaluations.append({"native_delta_deg": delta, "effect_deg": effect, "error_deg": error,
                            "status": result["status"], "reason": result["reason"]})
        return error

    def outcome(status, reason, delta=None):
        return {"status": status, "reason": reason, "coordinate": coordinate, "target_deg": target,
                "native_delta_deg": delta, "center_evaluations": evaluations}

    # Sample the declared interval before refinement. Multiple roots remain explicit.
    tolerance = LEGACY_INVERSION["tolerance_deg"]
    steps = np.linspace(low, high, LEGACY_INVERSION["samples"]).tolist()
    errors = [check(delta) for delta in steps]
    if len(evaluations) < len(steps):
        return outcome("withheld", "native_evaluation_budget_exhausted")
    exact = [delta for delta, error in zip(steps, errors) if error is not None and abs(error) <= tolerance]
    brackets = [(a, b, ea) for a, b, ea, eb in zip(steps, steps[1:], errors, errors[1:])
                if ea is not None and eb is not None and abs(ea) > tolerance and abs(eb) > tolerance and ea * eb < 0]
    if len(exact) + len(brackets) > 1:
        return outcome("withheld", "ambiguous_legacy_native_realization")
    if exact:
        return outcome("evaluated", "target_realized", exact[0])
    if not brackets:
        return outcome("withheld", "legacy_geometric_target_unattainable_within_native_bound")
    a, b, ea = brackets[0]
    for _ in range(LEGACY_INVERSION["iterations"]):
        middle = (a + b) / 2
        error = check(middle)
        if error is None:
            reason = "native_evaluation_budget_exhausted" if len(evaluations) >= available else "legacy_native_realization_failed"
            return outcome("withheld", reason)
        if abs(error) <= tolerance:
            return outcome("evaluated", "target_realized", middle)
        if error * ea < 0:
            b = middle
        else:
            a, ea = middle, error
    return outcome("rejected", "legacy_native_realization_tolerance_exceeded")


def _evaluate_legacy_action(adapter, query, action, protocol):
    criterion = episode_criterion(action["episode"], protocol["criterion"])
    search = protocol["search"]
    samples, handle = _prepare_episode(adapter, query, criterion, search)
    if samples is None:
        return {**action, "status": "withheld", "reason": handle}
    if len(samples) + len(criterion["frame_indices"]) > search["max_native_evaluations"]:
        return {**action, "status": "withheld", "reason": "native_evaluation_budget_exhausted"}
    model_id = query["identities"]["input"]["model"]
    legacy = _realize_legacy_center(adapter, model_id, criterion, samples, action, search)
    evaluation_count = len(legacy["center_evaluations"])
    evidence = {"center_realization": legacy, "evaluations": evaluation_count, "baseline_replays": len(samples)}
    if legacy["status"] != "evaluated":
        return {**action, **evidence, "status": legacy["status"], "reason": legacy["reason"]}
    delta = legacy["native_delta_deg"]
    profile = _change_profile({legacy["coordinate"]: delta}, len(samples), search["ramp_frames"])
    baseline = _evaluate_profile(adapter, samples, {}, criterion, protocol["criterion"], search, None)
    evaluated = _evaluate_profile(adapter, samples, profile, criterion, protocol["criterion"], search, None)
    before, after = baseline["objective"], evaluated["objective"]
    improvement = before["total"] - after["total"] if before and after else None
    passed = evaluated["status"] == "evaluated" and improvement is not None
    met_margin = passed and improvement > protocol["criterion"]["improvement_margin"]
    return {**action, **evidence, "status": "selected" if met_margin else "no_change" if passed else "rejected",
            "reason": "native_and_continuity_checks_passed" if met_margin else
                      "improvement_below_margin" if passed else evaluated["reason"],
            "requested_native_change_deg": delta,
            "evaluation": evaluated, "objective_before": before, "objective_after": after,
            "improvement": improvement, "evaluations": evaluation_count + len(criterion["frame_indices"])}


def _generator_summary(actions, elapsed, *, empty_reason):
    statuses = Counter(item["status"] for item in actions)
    no_change = bool(actions) and statuses["no_change"] == len(actions)
    return {"status": "selected" if statuses["selected"] else "no_change" if no_change else "withheld",
            "elapsed_s": elapsed, "action_statuses": dict(statuses),
            "reasons": dict(Counter(item["reason"] for item in actions)) if actions else {empty_reason: 1},
            "budget_exhaustions": sum(item.get("convergence") == "budget_exhausted"
                                      or item.get("reason") == "native_evaluation_budget_exhausted" for item in actions),
            "evaluations": sum(item.get("evaluations", 0) for item in actions),
            "baseline_replays": sum(item.get("baseline_replays", 0) for item in actions),
            "selected_effects": [_effect(item) for item in actions if item["status"] == "selected"]}


def _effect(item):
    if "objective_before" in item:
        before, after = item["objective_before"], item["objective_after"]
        criterion = item["episode"]
    else:
        original = item["alternatives"][0]
        selected = next(a for a in item["alternatives"] if a["alternative_id"] == item["selected_alternative_id"])
        before, after = original["objective"], selected["objective"]
        criterion = item["criterion"]
    return {"parameter": criterion["parameter"], "frame_indices": [criterion["frame_indices"][0], criterion["frame_indices"][-1]],
            "objective_before": before, "objective_after": after, "improvement": item["improvement"],
            "reference_rmse_before_scaled": before["terms"]["reference"] ** 0.5,
            "reference_rmse_after_scaled": after["terms"]["reference"] ** 0.5,
            "collateral_term": after["terms"]["collateral"]}


def _load_stage(case, name, protocol):
    path = Path(case["artifacts"][name])
    if digest(path) != case["checksums"][str(path)]:
        raise ValueError(f"S3 evaluation artifact checksum differs: {name}")
    return load_record(path, protocol_sha256=semantic_hash(protocol))


def _interpretation_evidence(explanation, records):
    for stage, record in records.items():
        if explanation["sources"][stage] != semantic_hash(record):
            raise ValueError(f"Explanation source hash differs: {stage}")
    explained = explanation["payload"]["episodes"]
    proposals = records["proposals"]["payload"]["episodes"]
    if len(explained) != len(proposals):
        raise ValueError("Explanation and proposal counts differ")
    claim_count = pointer_count = selected_count = suppressed_count = 0
    for item, proposal in zip(explained, proposals):
        if item["episode_id"] != proposal["episode_id"]:
            raise ValueError("Explanation episode and proposal IDs differ")
        if item["status"] == "selected":
            if proposal["status"] != "selected":
                raise ValueError("Explanation describes an unselected proposal as selected")
            selected_count += 1
        elif proposal["status"] == "selected":
            suppressed_count += 1
        for claim in item["claims"]:
            claim_count += 1
            for pointer in claim["evidence"]:
                node = records[pointer["source"]]
                for part in pointer["pointer"].split("/")[1:]:
                    node = node[int(part)] if isinstance(node, list) else node[part]
                if node is None:
                    raise ValueError("Explanation pointer resolves to unavailable evidence")
                pointer_count += 1
    return {"claims": claim_count, "resolved_pointers": pointer_count, "selected_explanations": selected_count,
            "suppressed_selected_proposals": suppressed_count}


def _evaluate_case(case, output, protocol):
    result = {key: case[key] for key in ("case_id", "reference_case_id", "performance_id",
                                         "route", "model", "method", "status", "reasons")}
    result["pipeline_elapsed_s"] = case["elapsed_s"]
    result["shared_inputs"] = {}
    result["generators"] = {name: {"status": "unavailable", "reasons": case["reasons"]} for name in GENERATORS}
    if "alignment" in case["artifacts"]:
        alignment = _load_stage(case, "alignment", protocol)
        result["alignment_quality"] = {"status": alignment["status"], "reasons": alignment["reasons"],
                                       "diagnostics": alignment["payload"].get("diagnostics")}
        result["shared_inputs"]["alignment"] = semantic_hash(alignment)
    if case["status"] != "ok":
        return result
    query = _load_stage(case, "interpretation-query", protocol)
    reference = _load_stage(case, "interpretation-reference", protocol)
    paired = _load_stage(case, "paired", protocol)
    deviations = _load_stage(case, "deviations", protocol)
    criteria = _load_stage(case, "criteria", protocol)
    proposals = _load_stage(case, "proposals", protocol)
    if (paired["sources"]["alignment"] != result["shared_inputs"]["alignment"]
            or deviations["sources"]["alignment"] != semantic_hash(alignment)
            or deviations["sources"]["paired"] != semantic_hash(paired)
            or criteria["sources"]["deviations"] != semantic_hash(deviations)
            or proposals["sources"]["criteria"] != semantic_hash(criteria)
            or proposals["sources"]["interpretation"] != semantic_hash(query)):
        raise ValueError("Factorial comparison requires the same saved path and interpretation for both generators")
    explanation = _load_stage(case, "explanation", protocol)
    result["explanation_evidence"] = _interpretation_evidence(
        explanation, {"proposals": proposals, "criteria": criteria, "interpretation": query},
    )
    result["shared_inputs"].update(query_interpretation=semantic_hash(query), reference_interpretation=semantic_hash(reference),
                                   paired=semantic_hash(paired))
    for name, record in (("query", query), ("reference", reference)):
        payload = record["payload"]
        result[f"{name}_support"] = {parameter: {"unit": values["unit"],
                                                 "supported_frames": sum(values["valid"]),
                                                 "reasons": dict(Counter(reason for reason in values["reasons"] if reason))}
                                      for parameter, values in payload["parameters"].items()}
        result[f"{name}_landmark_unit"] = record["units"]["landmarks"]
    started = perf_counter()
    actions = legacy_windows(paired, query, reference, protocol)
    if any(item["status"] == "candidate" for item in actions.values()):
        _, adapter = load_interpretation_model(Path(case["inputs"]["query"]["person_model"]), case["route"])
        for side, item in actions.items():
            if item["status"] == "candidate":
                actions[side] = _evaluate_legacy_action(adapter, query, item, protocol)
    elapsed = perf_counter() - started
    evidence = output / "legacy" / case["method"] / f"{case['case_id']}.json"
    write_json(evidence, {"sources": result["shared_inputs"], "actions": actions})
    result["legacy_evidence"] = {"path": str(evidence), "sha256": digest(evidence)}
    model = proposals["payload"]["episodes"]
    result["generators"] = {
        "legacy_deepest_five": _generator_summary(list(actions.values()), elapsed, empty_reason="no_legacy_support"),
        "model_guided": _generator_summary(model, case.get("model_generation_elapsed_s"), empty_reason="no_eligible_episodes"),
    }
    return result


def _aggregate(results, methods):
    aggregates = {}
    for method in methods:
        cases = [case for case in results if case["method"] == method]
        for generator in GENERATORS:
            values = [case["generators"][generator] for case in cases]
            performances = defaultdict(list)
            for case, value in zip(cases, values):
                performances[case["performance_id"] or case["case_id"]].append(value)
            effects = []
            for performance in performances.values():
                by_case = [case["selected_effects"] for case in performance if case.get("selected_effects")]
                if by_case:
                    effects.append(mean(mean(item["improvement"] for item in items) for items in by_case))
            aggregates[f"{method}/{generator}"] = {
                "case_statuses": dict(Counter(value["status"] for value in values)),
                "performance_count": len(performances),
                "performances_with_selected_action": len(effects),
                "mean_performance_objective_improvement_when_selected": mean(effects) if effects else None,
                "budget_exhaustions": sum(value.get("budget_exhaustions", 0) for value in values),
                "evaluations": sum(value.get("evaluations", 0) for value in values),
                "baseline_replays": sum(value.get("baseline_replays", 0) for value in values),
                "action_statuses": dict(sum((Counter(value.get("action_statuses", {})) for value in values), Counter())),
                "reasons": dict(sum((Counter(value.get("reasons", {})) for value in values
                                      if isinstance(value.get("reasons"), dict)), Counter())),
                "elapsed_s": sum(value["elapsed_s"] for value in values if value.get("elapsed_s") is not None),
            }
    return aggregates


def _shard(request):
    directory, protocol, identifiers = request
    return run_s3(directory, protocol, selected=identifiers, methods=METHODS)


def _run_comparison(output, protocol, selected, workers):
    if workers < 1:
        raise ValueError("Comparison requires at least one worker")
    identifiers = [case["case_id"] for case in baseline_cases(BASELINE, selected)]
    if workers == 1 or len(identifiers) < 2:
        return run_s3(output, protocol, selected=identifiers, methods=METHODS)
    workers = min(workers, len(identifiers))
    # Each worker owns a run directory. Shared input artifacts remain read-only.
    groups = [identifiers[index::workers] for index in range(workers)]
    requests = [(output / "shards" / f"{index+1:02d}", protocol, group) for index, group in enumerate(groups)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        reports = list(pool.map(_shard, requests))
    positions = {case_id: index for index, case_id in enumerate(identifiers)}
    rows = sorted((entry for report in reports for entry in report["cases"]),
                  key=lambda entry: (positions[entry["case_id"]], METHODS.index(entry["method"])))
    verified = {(entry["case_id"], entry["method"]) for entry in rows}
    if len(verified) != len(rows) or verified != {(case_id, method) for case_id in identifiers for method in METHODS}:
        raise ValueError("Parallel comparison did not return each requested case and method exactly once")
    merged = {**reports[0], "cases": rows}
    write_json(output / "protocol.json", protocol)
    write_json(output / "summary.json", merged)
    return merged


def evaluate(output, protocol, *, selected=None, run=None, workers=1):
    output = output_directory(output)
    if protocol["status"] != "frozen" or protocol["evaluation"]["revision"] != "p4-factorial-1":
        raise ValueError("Controlled comparison requires the frozen P4 evaluation protocol")
    settings = protocol["evaluation"]
    if settings["alignments"] != list(METHODS) or settings["generators"] != list(GENERATORS):
        raise ValueError("Unsupported frozen factorial design")
    if run is None:
        run = _run_comparison(output, protocol, selected, workers)
    if run["protocol_sha256"] != semantic_hash(protocol):
        raise ValueError("Saved evaluation input uses a different protocol")
    if any((case["route"], case["model"]) != ("P1", "K1") for case in run["cases"]):
        raise ValueError("The primary factorial comparison requires P1/K1")
    counts = Counter((case["case_id"], case["method"]) for case in run["cases"])
    if not counts or any(counts[(case_id, method)] != 1 for case_id, _ in counts for method in METHODS):
        raise ValueError("Controlled comparison requires both alignment methods once per case")
    cases = []
    for case in run["cases"]:
        try:
            cases.append(_evaluate_case(case, output, protocol))
        except (IndexError, KeyError, OSError, RuntimeError, ValueError) as exc:
            cases.append({**{key: case[key] for key in ("case_id", "reference_case_id", "performance_id",
                                                       "route", "model", "method")},
                          "status": "failed", "reasons": [str(exc)], "generators": {
                              name: {"status": "unavailable", "reasons": [str(exc)]} for name in GENERATORS}})
    controlled = defaultdict(set)
    for case in cases:
        if case["status"] == "ok":
            inputs = case["shared_inputs"]
            controlled[case["case_id"]].add((inputs["query_interpretation"], inputs["reference_interpretation"]))
    if any(len(hashes) > 1 for hashes in controlled.values()):
        raise ValueError("Alignment conditions must share the same original-time interpretations")
    result = {"schema_version": 1, "protocol_sha256": semantic_hash(protocol),
              "scope": "development descriptive comparison", "cases": cases,
              "legacy_inversion": LEGACY_INVERSION,
              "aggregate": _aggregate(cases, METHODS),
              "inference_limit": "Objective and coverage describe modeled reference proximity. Expert feedback quality was not assessed."}
    benchmark_path = RUN_ROOT / "alignment-benchmark.json"
    if benchmark_path.is_file():
        benchmark = read_json(benchmark_path)
        radius = protocol["alignment"]["selected_radius"]
        if benchmark["selected_radius"] == radius and benchmark["baseline_protocol_sha256"] == protocol["baseline_protocol_sha256"]:
            result["known_warp_benchmark"] = {
                "path": str(benchmark_path), "sha256": digest(benchmark_path), "selected_radius": radius,
                "synthetic": {name: {method: detail.get(method if method == "linear" else str(radius), {})
                                     for method in METHODS} for name, detail in benchmark["synthetic"].items()},
            }
    write_json(output / "comparison.json", result)
    return result


def _compatibility_row(case, protocol):
    result = {key: case[key] for key in ("case_id", "reference_case_id", "route", "model",
                                         "method", "status", "reasons", "elapsed_s")}
    result["artifact_paths"] = case["artifacts"]
    result["physical_p2_fit"] = {"status": "unavailable", "reason": "missing_independent_scale_calibration"} \
        if case["route"] == "P2" else None
    if "alignment" in case["artifacts"]:
        value = _load_stage(case, "alignment", protocol)
        result["alignment"] = {"sha256": semantic_hash(value), "quality": value["payload"].get("diagnostics")}
    result["roles"] = {}
    for role in ("query", "reference"):
        stage = f"interpretation-{role}"
        if stage not in case["artifacts"]:
            continue
        record = _load_stage(case, stage, protocol)
        payload = record["payload"]
        unit = record["units"]["landmarks"]
        if case["route"] == "P2" and (
            unit != "model_normalized" or payload["fit_diagnostics"]["residual_unit"] != "model_normalized"
            or "m" in payload["coordinate_units"].values()
        ):
            raise ValueError("P2 route cannot report a normalized model fit in meters")
        result["roles"][role] = {
            "case_id": record["identities"]["input"]["case_id"], "sha256": semantic_hash(record),
            "person_model": payload["person_model"],
            "landmark_unit": unit, "residual_unit": payload["fit_diagnostics"]["residual_unit"],
            "available_frames": sum(row is not None for row in payload["native_coordinates"]),
            "support": {
                name: {"unit": item["unit"], "native_coordinate": item["native_coordinate"],
                       "supported_frames": sum(item["valid"]),
                       "reasons": dict(Counter(reason for reason in item["reasons"] if reason))}
                for name, item in payload["parameters"].items()
            },
        }
    if "proposals" in case["artifacts"]:
        proposals = _load_stage(case, "proposals", protocol)
        result["model_guided"] = _generator_summary(proposals["payload"]["episodes"],
                                                    case.get("model_generation_elapsed_s"),
                                                    empty_reason="no_eligible_episodes")
    return result


def _run_compatibility_route(request):
    output, protocol, selected, route, model = request
    run = run_s3(output, protocol, selected=selected, route=route, model=model, methods=METHODS)
    return run["cases"]


def compatibility(output, protocol, *, selected, workers=1):
    output = output_directory(output)
    if protocol["status"] != "frozen" or protocol["evaluation"]["p2_scope"] != "normalized_diagnostic":
        raise ValueError("Compatibility evaluation requires the frozen nonmetric P2 policy")
    if workers < 1:
        raise ValueError("Compatibility evaluation requires at least one worker")
    routes = [tuple(pair.split("/")) for pair in protocol["evaluation"]["compatibility"]]
    if set(routes) != {("P1", "K2"), ("P2", "K1"), ("P2", "K2")}:
        raise ValueError("Unsupported compatibility route matrix")
    requests = [(output / f"{route}-{model}", protocol, selected, route, model) for route, model in routes]
    if workers == 1:
        reports = map(_run_compatibility_route, requests)
    else:
        with ProcessPoolExecutor(max_workers=min(workers, len(routes))) as pool:
            reports = list(pool.map(_run_compatibility_route, requests))
    rows = [_compatibility_row(case, protocol) for report in reports for case in report]
    result = {"schema_version": 1, "protocol_sha256": semantic_hash(protocol),
              "scope": "Compatibility across mapped semantic names on selected P4 development recordings",
              "routes": {f"{route}/{model}": [row for row in rows if (row["route"], row["model"]) == (route, model)]
                         for route, model in routes},
              "unit_limitation": "P2 model outputs retain fixed calibration-thigh units. S2 primary physical P2 remains unavailable."}
    write_json(output / "compatibility.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["compare", "compatibility"])
    parser.add_argument("--protocol", type=Path, default=CONFIG_ROOT / "evaluation.json")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--case", dest="cases", action="append")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--reuse-run", action="store_true", help="Evaluate a complete saved run in the output directory")
    args = parser.parse_args()
    protocol = load_s3_protocol(args.protocol, evaluation=True)
    if args.command == "compatibility":
        if not args.cases or args.reuse_run:
            parser.error("compatibility requires explicit --case and uses its own checkpoints")
        output = args.output or RUN_ROOT / "compatibility"
        result = compatibility(output, protocol, selected=args.cases, workers=args.workers)
        print({route: [(row["case_id"], row["method"], row["status"], row["reasons"]) for row in rows]
               for route, rows in result["routes"].items()})
    else:
        output = args.output or RUN_ROOT / "evaluation"
        if args.reuse_run and args.cases:
            parser.error("--reuse-run preserves the saved run's case selection")
        previous = read_json(output / "summary.json") if args.reuse_run else None
        result = evaluate(output, protocol, selected=args.cases, run=previous, workers=args.workers)
        print(result["aggregate"])


if __name__ == "__main__":
    main()
