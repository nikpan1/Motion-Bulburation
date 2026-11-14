"""Frozen P1 observations, existing K1 evidence and independent K2 development fits."""
from collections import Counter
from pathlib import Path
import time

import numpy as np

from .batch import _execute_case, digest, failure, read, write
from .comparison import load_protocol, person_model_identity, verify_reconstruction
from .experiment_manifest import semantic_hash
from .features import FeatureRecord
from .movement import MovementRecord
from .opensim_ik import create_person_model, load_person_model
from .opensim_model import MODEL_FILES
from .report import load_variant
from .results import Evidence, checked_fit, fit_statistics, KNEES
from .video_reader import get_case, load_manifest

REVISION = "fixed-p1-k1-k2-1"


def frozen_pose(source: dict) -> dict:
    """Return a verified existing pose only; E2 never reruns inference."""
    stage = source["stage"]
    path = Path(stage["world_record"])
    if digest(path) != source["file_sha256"]:
        raise ValueError("Frozen P1 observation file changed")
    record = MovementRecord.load(path)
    if semantic_hash(record.to_dict()) != source["semantic_sha256"] or record.source["id"] != stage["case_id"]:
        raise ValueError("Frozen P1 observation identity changed")
    return {**stage, "cache_hit": True}


def shared_geometry(first: FeatureRecord, second: FeatureRecord) -> dict:
    if not np.array_equal(first.frame_indices, second.frame_indices) or not np.array_equal(first.timestamps_s, second.timestamps_s):
        raise ValueError("K1/K2 features must share original frames and times")
    result = {}
    for name in KNEES:
        a, b = first.feature_index(name), second.feature_index(name)
        mask = first.valid[:, a] & second.valid[:, b]
        delta = second.values[mask, b] - first.values[mask, a]
        result[name] = {"paired_frames": int(mask.sum()), "mean_absolute_difference_deg": float(np.abs(delta).mean()) if len(delta) else None,
                        "maximum_absolute_difference_deg": float(np.abs(delta).max()) if len(delta) else None}
    return result


def candidate_difference(first: dict, second: dict) -> dict:
    a, b = ({c["side"]: c for c in v["candidates"]} for v in (first, second))
    return {"K1_only_sides": sorted(a.keys()-b.keys()), "K2_only_sides": sorted(b.keys()-a.keys()),
        "matched": [{"side": side, "K1_id": a[side]["candidate_id"], "K2_id": b[side]["candidate_id"],
            "K1_delta_deg": a[side]["reference_minus_observed_deg"], "K2_delta_deg": b[side]["reference_minus_observed_deg"],
            "rank_changed": a[side]["rank"] != b[side]["rank"], "direction_changed": a[side]["direction"] != b[side]["direction"],
            "K1_frames": a[side]["phase"]["query_frames"], "K2_frames": b[side]["phase"]["query_frames"]} for side in sorted(a.keys()&b.keys())]}


def inspect_outcome(outcome: dict, directory: Path, case: dict, manifest: dict, identity: dict, sources: dict) -> tuple[dict, dict, dict]:
    evidence, fits, features = Evidence(), {}, {}
    result = {"status": outcome["status"], "variants": outcome.get("variants", {}), "failure": outcome.get("failure"),
              "directory": str(directory), "observations": {}, "fit_diagnostics": {}, "candidates": None, "validation": None}
    for role, case_id in (("query", case["case_id"]), ("reference", case["reference_case_id"])):
        source = sources[case_id]
        frozen_pose(source)
        result["observations"][role] = {"case_id": case_id, "sha256": source["semantic_sha256"], "file_sha256": source["file_sha256"]}
        stage = outcome.get("stages", {}).get("fit_"+role, {})
        if "cache_key" not in stage:
            continue
        diagnostics = checked_fit(stage, evidence)
        observation = MovementRecord.load(Path(source["stage"]["world_record"]))
        reconstruction = MovementRecord.load(Path(stage["movement_record"]))
        verify_reconstruction(observation, reconstruction, identity)
        if diagnostics["person_model_sha256"] != identity["person_model_sha256"]:
            raise ValueError("Fit diagnostics use a different person model")
        fits[role] = diagnostics
        features[role] = FeatureRecord.load(Path(stage["features"]))
        result["fit_diagnostics"][role] = {"path": stage["diagnostics"], **fit_statistics([diagnostics])}
    descriptor_path = directory / "report-input.json"
    descriptor = evidence.load(descriptor_path) if descriptor_path.exists() else {"variants": {}}
    for variant in ("B1", "B2"):
        if outcome.get("variants", {}).get(variant, {}).get("status") != "complete":
            continue
        checked = load_variant(descriptor["variants"][variant], directory, variant, case,
                               get_case(manifest, case["reference_case_id"]), manifest)
        for path in checked["files"].values():
            evidence.load(path)
        result["candidates"] = checked["data"]["candidates"]
        if variant == "B2":
            validation = checked["data"]["validation"]
            if validation["person_model"] != identity:
                raise ValueError("B2 uses a different frozen person model")
            result["validation"] = {"status": validation["status"], "accepted": len(validation["candidates"]),
                "results": [{"side": v["side"], "status": v["status"], "reason": v["reason"],
                    "frame_reasons": dict(Counter(f["reason"] for f in v["frames"]))} for v in validation["validation_results"]],
                "unsupported_checks": validation["unsupported_checks"]}
    result["evidence_sha256"] = evidence.files
    return result, fits, features


def freeze(path: Path, value: dict) -> dict:
    value = {**value, "semantic_sha256": semantic_hash(value)}
    if path.exists() and read(path) != value:
        raise ValueError("Frozen E2 configuration/evidence changed; use a new output directory")
    write(path, value)
    return value


def run_model_comparison(baseline: Path, k2_person: Path, output: Path) -> dict:
    baseline, k2_person, output = baseline.resolve(), k2_person.resolve(), output.resolve()
    if output == baseline or output.is_relative_to(baseline) or any("papers" in [p.lower() for p in path.parts] for path in (baseline,k2_person,output)):
        raise ValueError("E2 output must be separate from baseline and papers")
    config = read(baseline / "batch-config.json")
    if config["partition"] != "development" or config["semantic_sha256"] != semantic_hash({k:v for k,v in config.items() if k != "semantic_sha256"}):
        raise ValueError("E2 requires the verified development baseline")
    paths = {k:Path(v) for k,v in config["paths"].items()}
    if output.is_relative_to(paths["dataset_root"]) or output == k2_person:
        raise ValueError("E2 output must not overwrite inputs")
    manifest, protocol = load_manifest(paths["manifest_path"]), load_protocol(paths["protocol_path"])
    if manifest["semantic_sha256"] != config["manifest_sha256"] or protocol["semantic_sha256"] != config["protocol_sha256"]:
        raise ValueError("Baseline manifest/protocol changed")
    cases = [c for c in manifest["cases"] if c["partition"] == "development" and c["scored"]]
    outcomes, sources = {}, {}
    for case in cases:
        outcome = read(baseline / "cases" / case["case_id"] / "outcome.json")
        outcomes[case["case_id"]] = outcome
        for role in ("query", "reference"):
            stage = outcome["stages"]["pose_"+role]
            record = MovementRecord.load(Path(stage["world_record"]))
            if get_case(manifest, stage["case_id"])["partition"] != "development":
                raise ValueError("Held-out observation in E2")
            source = {"stage": stage, "file_sha256": digest(Path(stage["world_record"])), "semantic_sha256": semantic_hash(record.to_dict())}
            if stage["case_id"] in sources and sources[stage["case_id"]]["semantic_sha256"] != source["semantic_sha256"]:
                raise ValueError("Repeated P1 source changed")
            sources[stage["case_id"]] = source
    k1, _ = load_person_model(paths["person_directory"])
    if person_model_identity(paths["person_directory"]) != config["person_model"]:
        raise ValueError("K1 frozen identity changed")
    calibration = sources[k1["descriptor"]["calibration_case_id"]]
    k2 = create_person_model(MovementRecord.load(Path(calibration["stage"]["world_record"])),
         Path(k1["descriptor"]["base_asset"]["path"]).with_name(MODEL_FILES["K2"]), k2_person,
         k1["descriptor"]["person_id"], window=len(k1["descriptor"]["calibration_frames"]), model_id="K2")
    for field in ("calibration_observation_sha256", "calibration_frames", "calibration_policy", "free_coordinates", "solver_options", "coordinate_policy"):
        if k1["descriptor"][field] != k2["descriptor"][field]:
            raise ValueError("K1/K2 input-only policy mismatch: " + field)
    identities = {"K1": config["person_model"], "K2": person_model_identity(k2_person)}
    baseline_checked, baseline_files = {}, {}
    for case in cases:
        entry = inspect_outcome(outcomes[case["case_id"]], baseline / "cases" / case["case_id"], case, manifest, identities["K1"], sources)
        baseline_checked[case["case_id"]] = entry
        baseline_files.update(entry[0]["evidence_sha256"])
        path = baseline / "cases" / case["case_id"] / "outcome.json"
        baseline_files[str(path)] = digest(path)
    frozen = freeze(output / "e2-config.json", {"revision": REVISION, "partition": "development", "held_out_read": False,
        "manifest_sha256": manifest["semantic_sha256"], "protocol": protocol, "case_ids": [c["case_id"] for c in cases],
        "person_models": identities, "sources": sources, "baseline_evidence": baseline_files,
        "calibration": {key:{"scale": p["descriptor"]["uniform_scale"], "frames": p["descriptor"]["calibration_frames"],
                        "observation_sha256": p["descriptor"]["calibration_observation_sha256"]} for key,p in (("K1",k1),("K2",k2))},
        "timeout": config["timeout"], "policy": "Reuse exact P1 query/reference observations; identical scaling policy, weights, locks, solver, A0 linear101, C0 tolerance10/window5/ranking; native model geometry/ranges differ; no parameter tuning or ground-truth metrics"})
    context = {**paths, "person_directory": k2_person, "output": output, "partition": "development",
               "case_timeout_seconds": config["timeout"]["case_timeout_seconds"], "frozen_pose_sources": sources}
    summary = {"revision": REVISION, "configuration_sha256": frozen["semantic_sha256"], "cases": [], "finished": False}
    all_fits = {key:{role:{} for role in ("query","reference")} for key in ("K1","K2")}
    started = time.perf_counter()
    for case in cases:
        directory = output / "K2" / "cases" / case["case_id"]
        result = {"case_id":case["case_id"], "models": {"K1":baseline_checked[case["case_id"]][0]}}
        for role,fit in baseline_checked[case["case_id"]][1].items():
            all_fits["K1"][role][fit["case_id"]] = fit
        try:
            outcome_path = directory / "outcome.json"
            if outcome_path.exists():
                outcome = read(outcome_path)
                if outcome["configuration_sha256"] != frozen["semantic_sha256"]:
                    raise ValueError("Cached E2 outcome configuration changed")
            else:
                outcome = {"case_id":case["case_id"], "configuration_sha256":frozen["semantic_sha256"]}
                try:
                    outcome.update(_execute_case(context, case, directory))
                except Exception as exc:
                    outcome.update(status="failed", failure=failure(exc), variants={})
                write(outcome_path,outcome)
            second = inspect_outcome(outcome,directory,case,manifest,identities["K2"],sources)
            result["models"]["K2"] = second[0]
            for key,entry in (("K1",baseline_checked[case["case_id"]]),("K2",second)):
                for role,fit in entry[1].items():
                    all_fits[key][role][fit["case_id"]] = fit
            result["shared_geometry"] = {role:shared_geometry(baseline_checked[case["case_id"]][2][role],second[2][role])
                 for role in ("query","reference") if role in baseline_checked[case["case_id"]][2] and role in second[2]}
            if all(result["models"][key]["candidates"] is not None for key in ("K1","K2")):
                result["candidate_changes"] = candidate_difference(*(result["models"][key]["candidates"] for key in ("K1","K2")))
            if all(result["models"][key]["validation"] is not None for key in ("K1","K2")):
                validations = {key:{v["side"]:v for v in result["models"][key]["validation"]["results"]} for key in ("K1","K2")}
                result["validation_changes"] = [{"side":side, "K1":validations["K1"].get(side), "K2":validations["K2"].get(side)}
                    for side in sorted(validations["K1"].keys() | validations["K2"].keys())
                    if validations["K1"].get(side) != validations["K2"].get(side)]
        except Exception as exc:
            result["models"]["K2"] = {"status":"failed", "failure":failure(exc), "variants":{}}
        summary["cases"].append(result)
        summary["elapsed_seconds"] = time.perf_counter()-started
        write(output / "summary.json",summary)
        print(f"E2 {len(summary['cases'])}/{len(cases)} {case['case_id']}: {result['models']['K2']['status']}",flush=True)
    for source in sources.values():
        frozen_pose(source)
    if any(digest(Path(path)) != checksum for path,checksum in baseline_files.items()):
        raise ValueError("Baseline evidence changed during E2")
    summary["fit_statistics"] = {key:{role:fit_statistics(list(records.values())) for role,records in roles.items()} for key,roles in all_fits.items()}
    geometric = [v for case in summary["cases"] for v in case.get("shared_geometry", {}).get("query", {}).values() if v["paired_frames"]]
    count = sum(v["paired_frames"] for v in geometric)
    matched = [v for case in summary["cases"] for v in case.get("candidate_changes", {}).get("matched", [])]
    summary["shared_geometry_statistics"] = {"paired_query_knee_values": count,
        "mean_absolute_difference_deg": sum(v["paired_frames"]*v["mean_absolute_difference_deg"] for v in geometric)/count if count else None,
        "maximum_absolute_difference_deg": max((v["maximum_absolute_difference_deg"] for v in geometric), default=None)}
    summary["matched_candidate_statistics"] = {"count": len(matched), "changed_rank": sum(v["rank_changed"] for v in matched),
        "changed_direction": sum(v["direction_changed"] for v in matched), "changed_phase": sum(v["K1_frames"] != v["K2_frames"] for v in matched)}
    totals = {}
    for key in ("K1","K2"):
        entries=[c["models"][key] for c in summary["cases"]]
        validations=[e["validation"] for e in entries if e.get("validation") is not None]
        totals[key]={"outcomes":dict(Counter(e["status"] for e in entries)),
            "candidates":sum(len(e["candidates"]["candidates"]) for e in entries if e.get("candidates") is not None),
            "accepted":sum(v["accepted"] for v in validations),
            "candidate_validation_statuses":dict(Counter(r["status"] for v in validations for r in v["results"])),
            "frame_validation_reasons":dict(sum((Counter(r["frame_reasons"]) for v in validations for r in v["results"]),Counter()))}
    summary.update(finished=True, totals=totals, observation_hashes_unchanged=True, baseline_evidence_unchanged=True,
                   interpretation="Model differences and fitting residuals are descriptive; no ground-truth accuracy, clinical safety, ground contact or combined-correction claim")
    write(output / "summary.json",summary)
    return summary
