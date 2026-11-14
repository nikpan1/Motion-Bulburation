"""Evidence-checked descriptive results; no threshold selection or GT accuracy claim."""
from collections import Counter
import json
from pathlib import Path

import numpy as np

from .alignment import resample_features
from .batch import digest, read, write
from .experiment_manifest import semantic_hash
from .features import FeatureRecord, extract_features
from .movement import MovementRecord
from .report import load_variant
from .video_reader import get_case, load_manifest

KNEES = ("left_knee_flexion", "right_knee_flexion")


class Evidence:
    def __init__(self):
        self.files = {}

    def load(self, path: Path) -> dict:
        path = path.resolve()
        if "papers" in (part.lower() for part in path.parts):
            raise ValueError("Results evidence must exclude papers")
        self.files[str(path)] = digest(path)
        return read(path)


def runtime(summary: dict) -> dict:
    calls = {}
    for name in ("pose_query", "pose_reference", "fit_query", "fit_reference", "validation"):
        entries = [case["stages"][name] for case in summary["outcomes"] if name in case.get("stages", {})]
        calls[name] = {"calls": len(entries), "cache_hits": sum(item.get("cache_hit") is True for item in entries)}
    return {"elapsed_seconds": summary["elapsed_seconds"], "calls": calls,
            "stage_elapsed_seconds": dict(sum((Counter(case.get("timings_s", {})) for case in summary["outcomes"]), Counter()))}


def unique_fits(outcomes: list[dict], role: str) -> list[dict]:
    unique = {}
    for outcome in outcomes:
        stage = outcome.get("stages", {}).get(f"fit_{role}")
        if not stage or "cache_key" not in stage:
            continue
        case_id = stage["case_id"]
        if case_id in unique and unique[case_id]["cache_key"] != stage["cache_key"]:
            raise ValueError("A repeated case points to different reconstruction caches")
        unique[case_id] = stage
    return list(unique.values())


def checked_fit(stage: dict, evidence: Evidence) -> dict:
    path = Path(stage["diagnostics"])
    cache = evidence.load(path.parent / "cache.json")
    if set(cache["checksums"]) != {"diagnostics.json", "reconstruction.json", "features.json"}:
        raise ValueError("Fit cache does not cover all required evidence")
    if cache["summary"]["cache_key"] != stage["cache_key"] or cache["summary"]["case_id"] != stage["case_id"]:
        raise ValueError("Fit summary differs from cached case identity")
    for name, checksum in cache["checksums"].items():
        evidence.load(path.parent / name)
        if evidence.files[str((path.parent / name).resolve())] != checksum:
            raise ValueError("Fit evidence checksum mismatch")
    diagnostics = evidence.load(path)
    if diagnostics["case_id"] != stage["case_id"] or diagnostics["accepted_frames"] != stage["accepted_frames"]:
        raise ValueError("Fit diagnostics disagree with batch summary")
    return diagnostics


def fit_statistics(records: list[dict]) -> dict:
    statuses, constraints, residuals = Counter(), [], []
    for record in records:
        statuses.update(record["statuses"])
        constraints.extend(c for c in record["constraint_reports"] if c is not None)
        residuals.extend(value for row in record["residuals_m"] for value in row if value is not None)
    residuals = np.asarray(residuals)
    return {"recordings": len(records), "frames": sum(r["frames"] for r in records),
            "accepted_frames": sum(r["accepted_frames"] for r in records), "frame_statuses": dict(statuses),
            "finite_marker_distances": len(residuals),
            "marker_rms_native_m": float(np.sqrt(np.mean(residuals ** 2))) if residuals.size else None,
            "maximum_marker_distance_native_m": float(residuals.max()) if residuals.size else None,
            "constraint_frames_checked": len(constraints), "constraint_frames_failed": sum(c["passes"] is not True for c in constraints),
            "range_violations": sum(len(c["range_violations"]) for c in constraints),
            "lock_violations": sum(len(c["lock_violations"]) for c in constraints),
            "maximum_coupling_residual_rad": max((abs(v) for c in constraints for v in c["coupling_residuals_rad"].values()), default=None),
            "geometry_unchanged_recordings": sum(r["body_local_geometry_sha256_before"] == r["body_local_geometry_sha256_after"] for r in records),
            "note": "Residuals are distances to fitted visual observations in declared native meters, not validated physical or ground-truth errors. Uncomputed frames do not count as passing constraints."}


def candidate_changes(first: dict, second: dict) -> dict:
    a, b = ({candidate["side"]: candidate for candidate in bundle["candidates"]} for bundle in (first, second))
    matched = []
    for side in sorted(a.keys() & b.keys()):
        before, after = a[side], b[side]
        difference = abs(after["reference_minus_observed_deg"]) - abs(before["reference_minus_observed_deg"])
        matched.append({"side": side, "b0_id": before["candidate_id"], "b1_id": after["candidate_id"],
                        "b0_delta_deg": before["reference_minus_observed_deg"], "b1_delta_deg": after["reference_minus_observed_deg"],
                        "magnitude_change_deg": difference, "direction_changed": before["direction"] != after["direction"],
                        "rank_changed": before["rank"] != after["rank"],
                        "b0_query_frames": before["phase"]["query_frames"], "b1_query_frames": after["phase"]["query_frames"],
                        "same_original_phase": before["phase"]["query_frames"] == after["phase"]["query_frames"]})
    return {"matched": matched, "b0_only_sides": sorted(a.keys() - b.keys()), "b1_only_sides": sorted(b.keys() - a.keys()),
            "note": "Matching uses case and side, not candidate ID. Different phases remain explicit; smaller deviation is not evidence of better feedback."}


def provisional_angles(b0: FeatureRecord, b1: FeatureRecord, native: FeatureRecord) -> dict:
    if native.source["kind"] != "reference" or native.metadata["source_metadata"]["case_id"] != b0.source["id"]:
        raise ValueError("Native diagnostic must describe the same query case")
    if any(not np.array_equal(record.frame_indices, b0.frame_indices) or not np.array_equal(record.timestamps_s, b0.timestamps_s) for record in (b1, native)):
        raise ValueError("Provisional native comparison requires the same explicit original-frame slice")
    grids = {name: resample_features(record, 101) for name, record in (("B0", b0), ("B1", b1), ("native", native))}
    records = {"B0": b0, "B1": b1, "native": native}
    stats = {}
    for feature in KNEES:
        columns = {name: record.feature_index(feature) for name, record in records.items()}
        mask = np.logical_and.reduce([np.asarray(grid["valid"])[:, columns[name]] for name, grid in grids.items()])
        values = {name: np.asarray(grid["values"], dtype=float)[:, columns[name]] for name, grid in grids.items()}
        stats[feature] = {"paired_progress_samples": int(mask.sum())}
        for variant in ("B0", "B1"):
            difference = values[variant][mask] - values["native"][mask]
            stats[feature][variant] = {"absolute_sum_deg": float(np.abs(difference).sum()), "squared_sum_deg2": float((difference ** 2).sum())}
    return {"status": "provisional_diagnostic_only", "features": stats, "samples": 101,
            "assumption": "Same zero-based inclusive original slice, then independent normalized-progress interpolation without gap bridging; actual source synchronization and anatomical joint mapping unverified.",
            "validated_ground_truth_accuracy": None, "used_for_tuning": False}


def summarize_batch(batch_directory: Path, output: Path) -> dict:
    evidence = Evidence()
    summary = evidence.load(batch_directory / "summary.json")
    first = evidence.load(batch_directory / "history" / "summary-001.json")
    configuration = evidence.load(batch_directory / "batch-config.json")
    if configuration.get("semantic_sha256") != semantic_hash({k: v for k, v in configuration.items() if k != "semantic_sha256"}):
        raise ValueError("Batch configuration hash is invalid")
    if not summary["finished"] or not first["finished"] or summary["configuration"] != configuration or first["configuration"] != configuration:
        raise ValueError("Results require two complete batches with the same frozen configuration")
    manifest_path = Path(configuration["paths"]["manifest_path"])
    manifest = load_manifest(manifest_path); evidence.load(manifest_path)
    if configuration["partition"] != "development" or manifest["semantic_sha256"] != configuration["manifest_sha256"]:
        raise ValueError("Results require the unchanged development manifest")
    expected = {c["case_id"] for c in manifest["cases"] if c["partition"] == "development"}
    if len(summary["outcomes"]) != len(expected) or {c["case_id"] for c in summary["outcomes"]} != expected:
        raise ValueError("Batch outcomes are missing, duplicated or outside the development partition")
    queries = [outcome for outcome in summary["outcomes"] if get_case(manifest, outcome["case_id"], allow_excluded=True)["scored"]]
    for outcome in queries:
        old = next(item for item in first["outcomes"] if item["case_id"] == outcome["case_id"])
        if old["variants"] != outcome["variants"]:
            raise ValueError("First and warm batch variant outcomes differ")
    fits = {role: [checked_fit(stage, evidence) for stage in unique_fits(queries, role)] for role in ("query", "reference")}
    for records in fits.values():
        for record in records:
            if any(record[key] != configuration["person_model"][key] for key in ("person_model_sha256", "scaled_model_sha256")):
                raise ValueError("Fit model identity differs from the frozen batch")
    coverage = {variant: {name: {"valid_frames": 0, "total_frames": 0, "unavailable_frames": 0} for name in (*KNEES, "trunk_inclination")} for variant in ("B0", "B1")}
    cases, feedback_counts, text_records, native_totals = [], {v: Counter() for v in ("B0", "B1", "B2")}, 0, {v: [0, 0., 0.] for v in ("B0", "B1")}
    validation_counts, validation_frames, displacement = Counter(), 0, 0.
    proposal_checks, maximum_effect = [], None
    for outcome in queries:
        case_id = outcome["case_id"]
        case, reference = get_case(manifest, case_id), get_case(manifest, outcome["reference_case_id"])
        directory = batch_directory / "cases" / case_id
        completed = {variant for variant, state in outcome["variants"].items() if state["status"] == "complete"}
        if not completed:
            for variant in coverage.values():
                for counts in variant.values():
                    counts["total_frames"] += case["frame_count"]
                    counts["unavailable_frames"] += case["frame_count"]
            cases.append({"case_id": case_id, "status": outcome["status"], "failure": outcome.get("failure"),
                          "variant_outcomes": outcome["variants"], "candidate_changes": {"status": "unavailable", "reason": "No completed video variant"},
                          "provisional_native_angles": {"status": "unavailable", "reason": "No completed video variant"}, "feedback_statuses": {}})
            continue
        descriptor = evidence.load(directory / "report-input.json")
        if descriptor["case_id"] != case_id:
            raise ValueError("Report descriptor identifies another case")
        if set(descriptor["variants"]) != completed:
            raise ValueError("Reported variants differ from completed batch variants")
        payloads = {}
        for variant, paths in descriptor["variants"].items():
            payload = load_variant(paths, directory, variant, case, reference, manifest)
            for path in payload["files"].values(): evidence.load(path)
            if payload["data"]["protocol"]["semantic_sha256"] != configuration["protocol_sha256"]:
                raise ValueError("Case protocol differs from frozen batch protocol")
            payloads[variant] = payload
            counts = Counter(record["status"] for record in payload["feedback"]["records"])
            if dict(counts) != outcome["variants"][variant]["feedback_statuses"]:
                raise ValueError("Batch feedback counts disagree with checked evidence")
            feedback_counts[variant].update(counts)
            text_records += len(payload["feedback"]["records"])
        features = {}
        for variant in ("B0", "B1"):
            path = directory / variant / "comparison" / f"{variant}-query-features.json"
            stage = outcome.get("stages", {}).get("pose_query" if variant == "B0" else "fit_query", {})
            source_value = stage.get("world_record" if variant == "B0" else "movement_record")
            if not path.exists() or source_value is None:
                if variant in completed:
                    raise ValueError("Completed variant is missing coverage or source evidence")
                for counts in coverage[variant].values():
                    counts["total_frames"] += case["frame_count"]
                    counts["unavailable_frames"] += case["frame_count"]
                continue
            features[variant] = FeatureRecord.from_dict(evidence.load(path))
            if features[variant].source["id"] != case_id:
                raise ValueError("Coverage feature belongs to another case")
            source_path = Path(source_value)
            if variant == "B0":
                pose_cache = evidence.load(source_path.parent / "cache.json")
                if pose_cache["checksums"][source_path.name] != digest(source_path):
                    raise ValueError("Pose evidence checksum mismatch")
            movement = MovementRecord.from_dict(evidence.load(source_path))
            if extract_features(movement).to_dict() != features[variant].to_dict():
                raise ValueError("Coverage features differ from recorded movement evidence")
            for name in coverage[variant]:
                coverage[variant][name]["valid_frames"] += int(features[variant].valid[:, features[variant].feature_index(name)].sum())
                coverage[variant][name]["total_frames"] += len(features[variant].frame_indices)
        native_status = next((item for item in summary.get("reference_input_diagnostics", []) if item["case_id"] == case_id), {})
        if set(features) == {"B0", "B1"} and native_status.get("status") == "diagnostic_only":
            native_path = batch_directory / "reference-diagnostic" / case_id / "query-features.json"
            native = FeatureRecord.from_dict(evidence.load(native_path))
            movement_path = native_path.with_name("query-movement.json")
            native_movement = MovementRecord.from_dict(evidence.load(movement_path))
            if extract_features(native_movement).to_dict() != native.to_dict():
                raise ValueError("Native angles differ from their recorded movement evidence")
            diagnostic = provisional_angles(features["B0"], features["B1"], native)
        else:
            diagnostic = {"status": "unavailable", "reason": "Both video feature records and a completed native diagnostic are required", "native_outcome": native_status}
        for feature in diagnostic.get("features", {}).values():
            for variant in native_totals:
                native_totals[variant][0] += feature["paired_progress_samples"]
                native_totals[variant][1] += feature[variant]["absolute_sum_deg"]
                native_totals[variant][2] += feature[variant]["squared_sum_deg2"]
        changes = candidate_changes(payloads["B0"]["data"]["candidates"], payloads["B1"]["data"]["candidates"]) if {"B0", "B1"}.issubset(payloads) else {"status": "unavailable", "reason": "B0/B1 candidate comparison requires both completed variants", "variant_outcomes": outcome["variants"]}
        if "B2" in payloads:
            if "B1" not in payloads or payloads["B2"]["data"]["candidates"] != payloads["B1"]["data"]["candidates"]:
                raise ValueError("B2 does not validate unchanged B1 candidates")
            for item in payloads["B2"]["data"]["validation"]["validation_results"]:
                validation_counts[item["status"]] += 1
                for frame in item["frames"]:
                    validation_frames += 1
                    if frame.get("constraints") is not None:
                        proposal_checks.append(frame["constraints"])
                    for joint, effect in frame.get("landmark_effects", {}).items():
                        if effect["displacement_m"] > displacement:
                            displacement = effect["displacement_m"]
                            maximum_effect = {"case_id": case_id, "candidate_id": item["candidate_id"], "original_frame": frame["original_frame"],
                                              "joint": joint, "displacement_native_m": displacement,
                                              "validation_artifact": str(payloads["B2"]["files"]["validation"])}
        cases.append({"case_id": case_id, "status": outcome["status"], "report_descriptor": str((directory / "report-input.json").resolve()),
                      "fit_diagnostics": outcome.get("stages", {}).get("fit_query", {}).get("diagnostics"), "candidate_changes": changes,
                      "provisional_native_angles": diagnostic, "feedback_statuses": {v: dict(Counter(r["status"] for r in payload["feedback"]["records"])) for v, payload in payloads.items()}})
    matched = [row for case in cases for row in case["candidate_changes"].get("matched", [])]
    aggregate_changes = {"matched_case_sides": len(matched), "smaller_magnitude": sum(r["magnitude_change_deg"] < -1e-9 for r in matched),
                         "larger_magnitude": sum(r["magnitude_change_deg"] > 1e-9 for r in matched), "same_magnitude": sum(abs(r["magnitude_change_deg"]) <= 1e-9 for r in matched),
                         "changed_direction": sum(r["direction_changed"] for r in matched), "changed_rank": sum(r["rank_changed"] for r in matched),
                         "changed_phase": sum(not r["same_original_phase"] for r in matched),
                         "b0_only_sides": sum(len(c["candidate_changes"].get("b0_only_sides", [])) for c in cases),
                         "b1_only_sides": sum(len(c["candidate_changes"].get("b1_only_sides", [])) for c in cases),
                         "unavailable_case_comparisons": sum(c["candidate_changes"].get("status") == "unavailable" for c in cases)}
    result = {"schema_version": 1, "configuration_sha256": configuration["semantic_sha256"], "partition": "development",
              "case_outcomes": dict(Counter(o["status"] for o in summary["outcomes"])), "scored_queries": len(queries),
              "distinct_physical_performances": len({get_case(manifest, q["case_id"]).get("performance_id", q["case_id"].rsplit("-c", 1)[0]) for q in queries}),
              "participant_ids": sorted({get_case(manifest, q["case_id"])["person_id"] for q in queries if "person_id" in get_case(manifest, q["case_id"])}),
              "runtime": {"first_mixed_cache_batch": runtime(first), "warm_batch": runtime(summary)}, "feature_coverage_queries": coverage,
              "reconstruction": {role: fit_statistics(values) for role, values in fits.items()}, "candidate_changes": aggregate_changes,
              "feedback_statuses": {variant: dict(counts) for variant, counts in feedback_counts.items()},
              "validation": {"candidate_statuses": dict(validation_counts), "individual_frame_proposals": validation_frames,
                             "constraint_frames_checked": len(proposal_checks), "constraint_frames_failed": sum(c["passes"] is not True for c in proposal_checks),
                             "maximum_landmark_displacement_native_m": displacement, "maximum_landmark_effect": maximum_effect},
              "text_evidence": {"verified_feedback_records": text_records, "verified_language_texts": 2 * text_records, "mismatches": 0,
                                "method": "Exact regeneration of alignment, candidate collection and PL/EN deterministic feedback; this verifies consistency, not usefulness or expert correctness."},
              "provisional_native_angle_comparison": {variant: {"paired_feature_samples": n, "mae_deg": absolute/n if n else None, "rmse_deg": float(np.sqrt(squared/n)) if n else None} for variant, (n, absolute, squared) in native_totals.items()},
              "unavailable_native_case_diagnostics": sum(c["provisional_native_angles"]["status"] == "unavailable" for c in cases),
              "validated_ground_truth_metrics": None, "ground_truth_unavailability": "Unverified source synchronization, units and anatomical joint mapping; provisional common-mask angle discrepancy must not be treated as validated accuracy or tuning evidence.",
              "cases": cases, "input_artifacts_sha256": evidence.files}
    target = output / "results.json"
    if str(target.resolve()) in evidence.files:
        raise ValueError("Results output must not replace evidence")
    write(target, result)
    return result
