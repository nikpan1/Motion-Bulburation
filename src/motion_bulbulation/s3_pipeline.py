"""Local S3 runner backed by read-only S2 observation and calibration artifacts."""

import argparse
from pathlib import Path
import re
from time import perf_counter

from .data_audit import digest
from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .phase_alignment import METHOD
from .s3_alignment import METHODS, align_observations, cached_observation_features
from .s3_benchmark import checked_observation
from .s3_protocol import (
    CONFIG_ROOT, FULL_BODY_FIT, REPOSITORY, RUN_ROOT, checkpoint_key, load_s3_protocol, output_directory, read_json,
    verify_baseline, write_json,
)
from .s3_records import load_record, save_record

BASELINE = RUN_ROOT.parent / "s2-26"
STAGE_REVISION = "s3-alignment-checkpoint-1"
INTERPRETATION_REVISION = "s3-interpretation-checkpoint-1"
FULL_BODY_CHECKPOINT_REVISION = "full-body-interpretation-1"
ANALYSIS_REVISION = "s3-analysis-checkpoint-4"


def baseline_cases(baseline: Path, selected: list[str] | None) -> list[dict]:
    verify_baseline(baseline)
    cases = {case["case_id"]: case for case in read_json(baseline / "summary.json")["cases"]
             if case["partition"] == "development"}
    if selected is None:
        return list(cases.values())
    return [cases.get(case, {"case_id": case, "failure": "case_unavailable_in_development_baseline"})
            for case in dict.fromkeys(selected)]


def verified_inputs(baseline, case, route):
    inputs = {}
    anchor = case["cells"][f"{route}-B0"]
    frozen_hashes = {Path(name).resolve(): expected for name, expected in anchor["checksums"].items()}
    for role, name in (("query", "case_id"), ("reference", "reference_case_id")):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", case[name]):
            raise ValueError(f"Invalid {role} case ID")
        _, outcome = checked_observation(baseline, case[name], route)
        if (outcome["case_id"] != case[name] or outcome["route"] != route
                or outcome["protocol_sha256"] != case["protocol_sha256"]):
            raise ValueError(f"{role} pose artifact differs from the baseline selection")
        stage = outcome["stage"]
        world = Path(stage["world_record"]).resolve()
        if (frozen_hashes.get(world) != outcome["file_sha256"]
                or anchor["observation_hashes"][role] != outcome["observation_sha256"]):
            raise ValueError(f"{role} pose is outside the frozen S2 observation identities")
        image = Path(stage["image_record"]).resolve() if stage.get("image_record") else None
        if image is not None:
            if image.parent != world.parent or image.name != "image.json":
                raise ValueError(f"{role} pose image location differs from its pose cache")
            cache = read_json(world.parent / "cache.json")
            if digest(image) != cache["checksums"][image.name]:
                raise ValueError(f"{role} pose image checksum differs")
        inputs[role] = {"world": str(world), "image": str(image) if image else None,
                        "person_model": None}
    return inputs


def write_artifact(report, directory, name, record):
    path = directory / f"{name}.json"
    save_record(path, record)
    report["artifacts"][name] = str(path)
    report["checksums"][str(path)] = digest(path)


def run_alignment(case, baseline, output, protocol, route, model, method, *, p2_python=None):
    case_id = case["case_id"]
    report = {"case_id": case_id, "reference_case_id": case.get("reference_case_id"),
              "performance_id": case.get("performance_id"), "route": route, "model": model,
              "method": method, "status": "failed", "reasons": [], "artifacts": {},
              "checksums": {}, "inputs": {}}
    if "failure" in case:
        report["reasons"] = [case["failure"]]
        return report, None
    try:
        inputs = verified_inputs(baseline, case, route)
        if "stabilization" in protocol:
            from .stabilized_inputs import stable_observations
            inputs = {role: stable_observations(output, source, route, protocol["stabilization"], p2_python=p2_python)
                      for role, source in inputs.items()}
        report["inputs"] = inputs
        source_hashes = {}
        observations = {}
        for role, source in report["inputs"].items():
            for path in (source.get(name) for name in ("world", "image", "raw_world", "raw_image")):
                if path:
                    report["checksums"][path] = digest(Path(path))
            _, record = cached_observation_features(Path(source["world"]), protocol, output,
                                                     image_path=Path(source["image"]) if source["image"] else None)
            observations[role] = record
            source_hashes[role] = semantic_hash(record)
        revision = STAGE_REVISION + "-time-map" if "phase_matching" in protocol else STAGE_REVISION
        key = checkpoint_key(protocol, revision, {**source_hashes, "method": method})
        # Both model routes reuse the same observation alignment.
        cached = output / "alignment-cache" / key / "checkpoint.json"
        if cached.is_file():
            checkpoint = read_json(cached)
            alignment = checkpoint["record"]
            if (semantic_hash(alignment) != checkpoint["sha256"]
                    or alignment["sources"] != {f"{role}_features": sha for role, sha in source_hashes.items()}):
                raise ValueError("Alignment checkpoint checksum or sources differ")
        else:
            alignment = align_observations(observations["query"], observations["reference"], protocol,
                                           method=method)
            write_json(cached, {"record": alignment, "sha256": semantic_hash(alignment)})
        directory = output / "cases" / case_id / f"{route}-{model}" / method / key
        for role, record in observations.items():
            write_artifact(report, directory, f"observations-{role}", record)
        write_artifact(report, directory, "alignment", alignment)
        load_record(Path(report["artifacts"]["alignment"]), kind="alignment",
                    protocol_sha256=semantic_hash(protocol))
        report["status"], report["reasons"] = alignment["status"], alignment["reasons"]
        return report, alignment
    except (OSError, ValueError, KeyError) as exc:
        report["reasons"] = [str(exc)]
        return report, None


def fit_interpretation(output, baseline, report, role, protocol):
    from .interpretation import interpret, load_cached_fit
    from .comparison import person_model_identity

    route, model = report["route"], report["model"]
    original = MovementRecord.load(Path(report["inputs"][role]["world"]))
    if protocol["parameters"].get("full_body_fit") == FULL_BODY_FIT:
        return fit_full_body_interpretation(output, baseline, report, role, protocol, original)
    case = report["case_id"]
    outcome = read_json(baseline / "cases" / case / "outcome.json")
    fit = outcome["fits"][f"{route}-{model}-{role}"]
    person = Path(fit["person_directory"]).resolve()
    fit_dir = Path(fit["movement_record"]).resolve().parent
    local_data = REPOSITORY / "data" / "poc"
    if (not person.is_relative_to(local_data / "person-models")
            or not fit_dir.is_relative_to(local_data / ("fits-normalized" if route == "P2" else "fits"))):
        raise ValueError(f"{role} fit or calibration is outside its verified S2 cache")
    person_identity = person_model_identity(person)
    if person_identity != report["_expected_models"][role]:
        raise ValueError(f"{role} fit uses a different person model than the baseline")
    report["inputs"][role]["person_model"] = str(person)
    files = [person / "person.json", person / "scaled.osim",
             fit_dir / "reconstruction.json", fit_dir / "diagnostics.json", fit_dir / "cache.json"]
    checksums = {str(path): digest(path) for path in files}
    frozen = report["_expected_fit_hashes"]
    if frozen and any(frozen.get(str(path)) != checksums[str(path)] for path in files[:-1]):
        raise ValueError(f"{role} native fit differs from the frozen S2 checksums")
    reconstruction, diagnostics = load_cached_fit(fit_dir, original, person)
    report["inputs"][role]["fit_provenance"] = (
        "frozen_s2_cell_checksums" if frozen else "verified_fit_cache_and_frozen_calibration"
    )
    report["checksums"].update(checksums)
    sources = {"original": semantic_hash(original.to_dict()), "fit": checksums, "route": route, "model": model}
    key = checkpoint_key(protocol, INTERPRETATION_REVISION, sources)
    cached = output / "interpretation-cache" / key / "checkpoint.json"
    if cached.is_file():
        value = read_json(cached)
        interpretation = value["record"]
        if semantic_hash(interpretation) != value["sha256"]:
            raise ValueError("Interpretation checkpoint checksum differs")
    else:
        interpretation = interpret(original, reconstruction, diagnostics, person, protocol)
        write_json(cached, {"record": interpretation, "sha256": semantic_hash(interpretation)})
    return interpretation


def fit_full_body_interpretation(output, baseline, report, role, protocol, original):
    from .comparison import person_model_identity
    from .full_body_ik import fit_full_body, interpret_full_body

    route, model = report["route"], report["model"]
    expected = report["_expected_models"][role]
    calibration = read_json(baseline / "calibration.json")
    person = Path(calibration[str(expected["person_id"])][route]["models"][model]["directory"]).resolve()
    if (not person.is_relative_to(REPOSITORY / "data" / "poc" / "person-models")
            or person_model_identity(person) != expected):
        raise ValueError(f"{role} full-body fit does not use the recorded person calibration")
    files = {str(person / name): digest(person / name) for name in ("person.json", "scaled.osim")}
    frozen = report["_expected_fit_hashes"]
    if frozen and any(frozen.get(path) != checksum for path, checksum in files.items()):
        raise ValueError(f"{role} full-body calibration differs from the frozen S2 checksums")
    report["inputs"][role]["person_model"] = str(person)
    report["inputs"][role]["fit_provenance"] = FULL_BODY_FIT
    report["checksums"].update(files)
    key = checkpoint_key(protocol, FULL_BODY_CHECKPOINT_REVISION,
                         {"solver": FULL_BODY_FIT, "observations": semantic_hash(original.to_dict()),
                          "calibration": files})
    cached = output / "interpretation-cache" / key / "checkpoint.json"
    if cached.is_file():
        value = read_json(cached)
        interpretation = value["record"]
        if semantic_hash(interpretation) != value["sha256"]:
            raise ValueError("Full-body interpretation checkpoint checksum differs")
        return interpretation
    reconstruction, diagnostics = fit_full_body(original, person, protocol)
    interpretation = interpret_full_body(original, reconstruction, diagnostics, person, protocol)
    write_json(cached, {"record": interpretation, "sha256": semantic_hash(interpretation)})
    return interpretation


def run_downstream(output, baseline, report, alignment, protocol):
    from .correspondence import pair_parameters
    from .deviations import identify_deviations
    from .interpretation import load_interpretation_model
    from .model_proposals import generate_proposals

    directory = Path(report["artifacts"]["alignment"]).parent
    interpreted = {}
    for role in ("query", "reference"):
        interpreted[role] = fit_interpretation(output, baseline, report, role, protocol)
        write_artifact(report, directory, f"interpretation-{role}", interpreted[role])
    query, reference = interpreted["query"], interpreted["reference"]
    paired = pair_parameters(alignment, query, reference, protocol)
    write_artifact(report, directory, "paired", paired)
    deviations = identify_deviations(paired, protocol)
    write_artifact(report, directory, "deviations", deviations)
    person = Path(report["inputs"]["query"]["person_model"])
    if protocol["parameters"].get("full_body_fit") == FULL_BODY_FIT:
        from .full_body_ik import load_full_body_model
        _, adapter = load_full_body_model(person, report["route"])
    else:
        _, adapter = load_interpretation_model(person, report["route"])
    started = perf_counter()
    proposals = generate_proposals(adapter, query, deviations, protocol)
    report["model_generation_elapsed_s"] = perf_counter() - started
    write_artifact(report, directory, "criteria", proposals["payload"]["criteria"])
    write_artifact(report, directory, "proposals", proposals)
    from .explanation import build_explanations
    write_artifact(report, directory, "explanation", build_explanations(proposals, protocol))
    report["proposal_status"] = proposals["status"]
    report["proposal_reasons"] = proposals["reasons"]
    if any(record["status"] != "ok" for record in interpreted.values()):
        report["status"] = "unavailable"
        report["reasons"] = [f"{role}:{reason}" for role, record in interpreted.items()
                             for reason in record["reasons"]]


def analyze_case(output, baseline, case, report, alignment, protocol):
    directory = Path(report["artifacts"]["alignment"]).parent
    path = directory / "analysis-checkpoint.json"
    cell = f"{report['route']}-{report['model']}-B1"
    if report["route"] == "P2":
        cell += "-normalized"
    expected = case["cells"][cell].get("person_models")
    fit_hashes = case["cells"][cell].get("checksums", {})
    if not expected:
        # A failed S2 comparison can still have usable original-time fits.
        calibration = read_json(baseline / "calibration.json")
        expected = {role: calibration[str(case[field])][report["route"]]["models"][report["model"]]["identity"]
                    for role, field in (("query", "person_id"), ("reference", "reference_person_id"))}
    source = checkpoint_key(protocol, ANALYSIS_REVISION,
                            {"alignment": semantic_hash(alignment), "person_models": expected})
    if path.is_file():
        checkpoint = read_json(path)
        saved = checkpoint["report"]
        matched_fit_checksums = all(fit_hashes.get(p, sha) == sha for p, sha in saved["checksums"].items())
        if (checkpoint["key"] == source and checkpoint["sha256"] == semantic_hash(saved)
                and matched_fit_checksums
                and all(saved["inputs"][role][key] == value for role, inputs in report["inputs"].items()
                        for key, value in inputs.items() if key != "person_model")
                and all(Path(p).is_file() and digest(Path(p)) == h for p, h in saved["checksums"].items())):
            return saved
    report["_expected_models"] = expected
    report["_expected_fit_hashes"] = fit_hashes
    try:
        run_downstream(output, baseline, report, alignment, protocol)
    finally:
        report.pop("_expected_models")
        report.pop("_expected_fit_hashes")
    write_json(path, {"key": source, "report": report, "sha256": semantic_hash(report)})
    return report


def run_s3(output, protocol, *, selected=None, route="P1", model="K1", methods=("dtw",),
           baseline=BASELINE, alignment_only=False, p2_python=None):
    output = output_directory(output)
    if route not in ("P1", "P2") or model not in ("K1", "K2"):
        raise ValueError("Unknown S3 pose route or body model")
    if f"{route}/{model}" not in protocol["parameters"]["supported_routes"]:
        raise ValueError("S3 pose and model route is unavailable under the selected protocol")
    if not alignment_only and any(protocol[section] is None for section in ("quality", "criterion", "search")):
        raise ValueError("Complete S3 analysis requires explicit quality, criterion and search policies")
    if not methods or set(methods) - set(METHODS):
        raise ValueError("S3 requires explicit dtw, phase-dtw or linear methods")
    if METHOD in methods and "phase_matching" not in protocol:
        raise ValueError("Phase DTW requires a phase matching policy")
    summary = {"schema_version": 1, "kind": "s3-run", "protocol_sha256": semantic_hash(protocol),
               "baseline_protocol_sha256": protocol["baseline_protocol_sha256"],
               "analytical_stages": ["alignment"] if alignment_only else
               ["alignment", "interpretation", "paired", "deviations", "criteria", "proposals", "explanation"],
               "cases": []}
    output_protocol = output / "protocol.json"
    if output_protocol.exists() and read_json(output_protocol) != protocol:
        raise ValueError("Run directory already belongs to a different protocol")
    write_json(output_protocol, protocol)
    cases = baseline_cases(baseline, selected)
    for case in cases:
        for method in dict.fromkeys(methods):
            started = perf_counter()
            report, alignment = run_alignment(case, baseline, output, protocol, route, model, method,
                                              p2_python=p2_python)
            if not alignment_only and report["status"] == "ok":
                try:
                    report = analyze_case(output, baseline, case, report, alignment, protocol)
                except (OSError, ValueError, KeyError, RuntimeError) as exc:
                    report["status"], report["reasons"] = "failed", [str(exc)]
            report["elapsed_s"] = perf_counter() - started
            summary["cases"].append(report)
            write_json(output / "summary.json", summary)
    write_json(output / "summary.json", summary)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(prog="motion-bulbulation run-s3", description=__doc__)
    parser.add_argument("--output", type=Path, default=RUN_ROOT / "full-body-local")
    parser.add_argument("--protocol", type=Path, default=CONFIG_ROOT / "full-body.json")
    parser.add_argument("--case", action="append", dest="cases")
    parser.add_argument("--route", choices=["P1", "P2"], default="P1")
    parser.add_argument("--model", choices=["K1", "K2"], default="K1")
    parser.add_argument("--method", action="append", choices=METHODS)
    parser.add_argument("--p2-python", type=Path, help="Isolated MotionBERT runtime for stabilized P2 input")
    parser.add_argument("--alignment-only", action="store_true")
    parser.add_argument("--evaluation", action="store_true", help="Require the frozen evaluation protocol")
    args = parser.parse_args(argv)
    try:
        protocol = load_s3_protocol(args.protocol, evaluation=args.evaluation)
        summary = run_s3(args.output, protocol, selected=args.cases, route=args.route, model=args.model,
                         methods=args.method or (METHOD if "phase_matching" in protocol else "dtw",),
                         alignment_only=args.alignment_only, p2_python=args.p2_python)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    for case in summary["cases"]:
        print(case["case_id"], case["method"], case["status"], case["reasons"])
    return int(any(case["status"] == "failed" for case in summary["cases"]))


if __name__ == "__main__":
    raise SystemExit(main())
