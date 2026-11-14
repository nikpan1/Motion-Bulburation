"""B2 filters unchanged B1 candidates using the same frozen native body model."""

from copy import deepcopy
import json
from pathlib import Path

import numpy as np

from .comparison import person_model_identity, validate_protocol, verify_reconstruction
from .corrections import RULE_ID, SIDES
from .experiment_manifest import semantic_hash
from .features import FeatureRecord, extract_features
from .movement import MovementRecord
from .opensim_ik import load_person_model
from .opensim_model import OpenSimModel

REVISION = "native-knee-validation-1"
POLICY = {"feature_tolerance_deg": 1e-3, "position_replay_tolerance_m": 1e-5,
          "native_boundary_tolerance": 1e-5, "locked_tolerance": 1e-7,
          "coupling_tolerance_rad": 1e-7, "search_samples": 129, "bisection_iterations": 40}
UNSUPPORTED = ["Ground contact", "Balance", "Dynamics, forces and muscle effort", "Individual anatomical limits",
               "Clinical safety or exercise correctness", "Combined application of multiple candidates"]


def _features(adapter: OpenSimModel, positions: list) -> FeatureRecord:
    return extract_features(MovementRecord(positions=[positions], joint_names=tuple(adapter.frames),
        timestamps_s=[0.], frame_indices=[0], valid=np.ones((1, len(adapter.frames)), bool), units="m",
        source={"kind": "synthetic", "id": "validation-forward",
                "provenance": {"model_sha256": adapter.asset["sha256"], "revision": REVISION}},
        coordinate_frame={"name": "opensim_ground", "axes": "Model axes; physical video gravity unverified", "origin": "Model ground"},
        metadata={"up_axis": {"verified": False}}))


def replay_coordinates(adapter: OpenSimModel, native: dict) -> tuple[dict, list]:
    """Normalize numerical baseline noise only; never clip a correction target."""
    if not isinstance(native, dict) or set(native) != set(adapter.coordinates):
        raise ValueError("Stored native coordinates do not match the frozen model")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value) for value in native.values()):
        raise ValueError("Native coordinates must be finite numeric values")
    normalized, notes = {}, []
    for name, coordinate in adapter.coordinates.items():
        if name in adapter.dependent:
            continue
        value = native[name]
        if coordinate.getDefaultLocked():
            default = coordinate.getDefaultValue()
            if abs(value - default) > POLICY["locked_tolerance"]:
                raise ValueError("Stored native state violates a locked coordinate")
            if value != default:
                notes.append({"coordinate": name, "before": value, "after": default, "reason": "locked numerical baseline normalization"})
            value = default
        low, high = coordinate.getRangeMin(), coordinate.getRangeMax()
        if value < low or value > high:
            clipped = float(np.clip(value, low, high))
            if abs(value - clipped) > POLICY["native_boundary_tolerance"]:
                raise ValueError("Stored native state exceeds its declared coordinate range")
            notes.append({"coordinate": name, "before": value, "after": clipped, "reason": "range-boundary numerical baseline normalization"})
            value = clipped
        normalized[name] = float(value)
    for coupling in adapter.couplings:
        residual = native[coupling["dependent"]] - coupling["slope"] * native[coupling["independent"]] - coupling["intercept"]
        if coupling["enforced"] and abs(residual) > POLICY["coupling_tolerance_rad"]:
            raise ValueError("Stored native state violates its coupling")
    return normalized, notes


def realize_knee_delta(adapter: OpenSimModel, native: dict, side: str, before_deg: float,
                       delta_deg: float) -> dict:
    if side not in SIDES or not np.isfinite([before_deg, delta_deg]).all():
        raise ValueError("Validation requires a named side and finite geometric measurements")
    requested, normalization = replay_coordinates(adapter, native)
    baseline = adapter.evaluate(requested)
    feature = side + "_knee_flexion"
    baseline_features = _features(adapter, baseline["positions"])
    index = baseline_features.feature_index(feature)
    replayed = float(baseline_features.values[0, index])
    if abs(replayed - before_deg) > POLICY["feature_tolerance_deg"]:
        raise ValueError("Stored geometric feature differs from replayed native state")
    target = float(before_deg + delta_deg)
    name = "knee_angle_" + ("l" if side == "left" else "r")
    coordinate = adapter.coordinates[name]
    result = {"status": "rejected", "side": side, "coordinate": name, "before_deg": before_deg,
        "target_deg": target, "requested_delta_deg": delta_deg, "baseline_normalizations": normalization,
        "native_before": deepcopy(native), "baseline_constraints": baseline["constraints"],
        "native_range_rad": [coordinate.getRangeMin(), coordinate.getRangeMax()]}
    if not baseline["constraints"]["passes"]:
        return {**result, "reason": "baseline_constraint_failure"}
    if coordinate.getDefaultLocked():
        return {**result, "status": "unsupported", "reason": "target_coordinate_locked"}
    if not 0 <= target <= 180:
        return {**result, "reason": "target_outside_unsigned_geometric_angle_range"}

    def evaluate(value):
        config = {**requested, name: float(value)}
        evaluated = adapter.evaluate(config)
        features = _features(adapter, evaluated["positions"])
        return float(features.values[0, index]), evaluated, features

    grid = np.linspace(coordinate.getRangeMin(), coordinate.getRangeMax(), POLICY["search_samples"])
    values = np.array([evaluate(value)[0] for value in grid])
    result["sampled_feature_range_deg"] = [float(values.min()), float(values.max())]
    difference = values - target
    roots = [float(grid[i]) for i in np.flatnonzero(np.abs(difference) <= 1e-6)]
    for i in range(len(grid) - 1):
        if difference[i] * difference[i + 1] >= 0:
            continue
        low, high, low_error = float(grid[i]), float(grid[i + 1]), float(difference[i])
        for _ in range(POLICY["bisection_iterations"]):
            middle = (low + high) / 2
            error = evaluate(middle)[0] - target
            if abs(error) <= 1e-6:
                break
            if low_error * error <= 0:
                high = middle
            else:
                low, low_error = middle, error
        roots.append(middle)
    roots = sorted(roots)
    unique = []
    for value in roots:
        if not unique or abs(value - unique[-1]) > 1e-6:
            unique.append(value)
    result["root_count"] = len(unique)
    if not unique:
        return {**result, "reason": "target_not_attainable_in_bounded_search", "search_note": "No target bracket on the declared native-range grid; no clipping or extrapolation"}
    if len(unique) != 1:
        return {**result, "status": "unsupported", "reason": "ambiguous_native_realization"}
    actual, evaluated, features = evaluate(unique[0])
    result.update(proposed_native_coordinates={**requested, name: unique[0]},
        realized_native_coordinates=evaluated["realized_coordinates"], after_deg=actual,
        realized_delta_deg=actual - before_deg, native_change_rad=evaluated["realized_coordinates"][name] - native[name],
        constraints=evaluated["constraints"],
        shared_feature_effects={feature_name: {"before_deg": float(baseline_features.values[0, j]),
            "after_deg": float(features.values[0, j]), "change_deg": float(features.values[0, j] - baseline_features.values[0, j])}
            for j, feature_name in enumerate(features.feature_names) if features.valid[0, j] and baseline_features.valid[0, j]},
        landmark_effects={joint: {"before_m": baseline["positions"][j], "after_m": evaluated["positions"][j],
            "displacement_m": float(np.linalg.norm(np.array(evaluated["positions"][j]) - baseline["positions"][j]))}
            for j, joint in enumerate(adapter.frames)},
        dependent_coordinate_changes={dependent: evaluated["realized_coordinates"][dependent] - native[dependent] for dependent in sorted(adapter.dependent)})
    if abs(actual - target) > POLICY["feature_tolerance_deg"]:
        return {**result, "reason": "target_realization_tolerance_exceeded"}
    if not evaluated["constraints"]["passes"]:
        return {**result, "reason": "realized_constraint_failure"}
    changes = {key: evaluated["realized_coordinates"][key] - value for key, value in requested.items() if key != name}
    result["other_independent_coordinate_changes"] = changes
    if any(abs(value) > POLICY["native_boundary_tolerance"] for value in changes.values()):
        return {**result, "reason": "unrequested_independent_coordinate_change"}
    if abs(evaluated["realized_coordinates"][name] - unique[0]) > POLICY["native_boundary_tolerance"]:
        return {**result, "reason": "native_proposal_changed_by_assembly"}
    return {**result, "status": "accepted", "reason": "declared_model_checks_passed"}


def _verify_candidate(candidate: dict, bundle: dict, query: FeatureRecord, reference: FeatureRecord) -> None:
    payload = {k: v for k, v in candidate.items() if k not in ("candidate_id", "rank")}
    if candidate.get("candidate_id") != semantic_hash(payload)[:24] or candidate.get("rule_id") != RULE_ID:
        raise ValueError("Candidate identity or rule is invalid")
    side = candidate.get("side")
    if side not in SIDES or candidate.get("units") != "deg":
        raise ValueError("Unsupported candidate side or units")
    for key in ("query_feature_sha256", "reference_feature_sha256", "alignment_sha256"):
        if candidate["evidence"].get(key) != bundle[key]:
            raise ValueError("Candidate evidence hashes differ from their source collection")
    phase, samples = candidate["phase"], candidate["evidence"]["samples"]
    if phase != bundle["phase"] or len(samples) != 5 or len(phase["query_frames"]) != 5 or np.any(np.diff(phase["query_frames"]) != 1):
        raise ValueError("Validation requires the unchanged five-original-frame phase")
    column, ref_column = query.feature_index(side + "_knee_flexion"), reference.feature_index(side + "_knee_flexion")
    for evidence, frame, time in zip(samples, phase["query_frames"], phase["query_timestamps_s"]):
        row = evidence["query_source_row"]
        if type(row) is not int or not 0 <= row < len(query.frame_indices) or query.frame_indices[row] != frame or evidence["query_frame"] != frame or not np.isclose(query.timestamps_s[row], time, atol=1e-10, rtol=0):
            raise ValueError("Candidate phase frame/timing does not match the reconstruction")
        if not np.isclose(evidence["query_timestamp_s"], query.timestamps_s[row], atol=1e-10, rtol=0):
            raise ValueError("Candidate evidence timestamp differs from original frame")
        if not query.valid[row, column] or abs(query.values[row, column] - evidence["query_value_deg"]) > 1e-8:
            raise ValueError("Candidate query measurement differs from source features")
        ref = evidence["reference"]; left, right, weight = ref["left_source_row"], ref["right_source_row"], ref["right_weight"]
        if type(left) is not int or type(right) is not int or not 0 <= left <= right < len(reference.frame_indices) or right - left > 1 or not 0 <= weight <= 1 or not reference.valid[[left, right], ref_column].all():
            raise ValueError("Invalid candidate reference interpolation")
        if ref["left_frame"] != int(reference.frame_indices[left]) or ref["right_frame"] != int(reference.frame_indices[right]):
            raise ValueError("Candidate reference frame indices differ from original features")
        timestamp = (1 - weight) * reference.timestamps_s[left] + weight * reference.timestamps_s[right]
        if not np.isclose(ref["timestamp_s"], timestamp, atol=1e-10, rtol=0) or not np.isclose(evidence["mapped_reference_timestamp_s"], timestamp, atol=1e-10, rtol=0):
            raise ValueError("Candidate reference timing differs from its interpolation")
        value = (1 - weight) * reference.values[left, ref_column] + weight * reference.values[right, ref_column]
        if abs(value - ref["value_deg"]) > 1e-8:
            raise ValueError("Candidate reference measurement differs from source features")
    if phase["center_source_row"] != samples[2]["query_source_row"] or phase["center_frame"] != phase["query_frames"][2]:
        raise ValueError("Candidate phase center differs from its five-frame window")
    observed = float(np.mean([s["query_value_deg"] for s in samples]))
    target = float(np.mean([s["reference"]["value_deg"] for s in samples]))
    if any(abs(candidate[name] - value) > 1e-8 for name, value in (("observed_deg", observed), ("reference_deg", target), ("reference_minus_observed_deg", target - observed), ("magnitude_deg", abs(target - observed)))):
        raise ValueError("Candidate aggregate does not match its five-frame evidence")
    if candidate["direction"] != ("increase_flexion" if target > observed else "decrease_flexion"):
        raise ValueError("Candidate direction disagrees with its measured delta")


def validate_candidates(bundle: dict, observation: MovementRecord, reconstruction: MovementRecord,
                        reference: FeatureRecord, alignment: dict, protocol: dict,
                        person_directory: Path, *, analysis_scope: str = "primary") -> dict:
    validate_protocol(protocol)
    identity = person_model_identity(person_directory)
    if analysis_scope == "normalized_p2_diagnostic":
        from .normalized_ik import verify_normalized, load_normalized_person, model_positions
        verify_normalized(observation, reconstruction, identity)
        _, adapter = load_normalized_person(person_directory)
        replay_positions = model_positions(reconstruction) if bundle.get("candidates") else None
    elif analysis_scope == "primary":
        verify_reconstruction(observation, reconstruction, identity)
        _, adapter = load_person_model(person_directory)
        replay_positions = reconstruction.positions
    else:
        raise ValueError("Unknown candidate validation analysis scope")
    query = extract_features(reconstruction); reference.validate()
    if bundle.get("rule_id") != RULE_ID or bundle.get("schema_version") != 1:
        raise ValueError("Unsupported candidate collection")
    expected = {"query_feature_sha256": semantic_hash(query.to_dict()), "reference_feature_sha256": semantic_hash(reference.to_dict()),
                "alignment_sha256": semantic_hash(alignment), "protocol_sha256": protocol["semantic_sha256"]}
    if any(bundle.get(key) != value for key, value in expected.items()):
        raise ValueError("Candidate feature, alignment or protocol hash mismatch")
    if bundle.get("source") != {"query": query.source, "reference": reference.source} or reference.source["kind"] not in ("model_reconstruction", "biomechanical_reconstruction"):
        raise ValueError("B2 requires exactly the original B1 feature sources")
    if tuple(reconstruction.joint_names) != tuple(adapter.frames):
        raise ValueError("Reconstruction joint layout differs from the frozen observation mapping")
    candidates = bundle["candidates"]
    if (candidates and bundle.get("status") != "candidates") or (not candidates and bundle.get("status") not in ("no_candidate", "withheld")):
        raise ValueError("Candidate collection status conflicts with its contents")
    if len({c["side"] for c in candidates}) != len(candidates):
        raise ValueError("The rule supports at most one candidate per side")
    if candidates != sorted(candidates, key=lambda c: (-c["magnitude_deg"], SIDES.index(c["side"]))) or [c["rank"] for c in candidates] != list(range(1, len(candidates) + 1)):
        raise ValueError("Candidate ranking differs from the unchanged B1 order")
    if len({c["candidate_id"] for c in candidates}) != len(candidates):
        raise ValueError("Duplicate candidate identities")
    native = reconstruction.extras.get("native_coordinates")
    if not isinstance(native, list) or len(native) != len(reconstruction.frame_indices):
        raise ValueError("Reconstruction lacks its frame-corresponding native configurations")
    validations, accepted = [], []
    for candidate in candidates:
        _verify_candidate(candidate, bundle, query, reference)
        if candidate["tolerance_deg"] != bundle["tolerance_deg"] or candidate["tolerance_deg"] not in protocol["feedback"]["sensitivity_tolerances_deg"] or candidate["magnitude_deg"] <= candidate["tolerance_deg"] + 1e-9:
            raise ValueError("Candidate tolerance or discrepancy is inconsistent with the frozen rule")
        frames = []
        for evidence in candidate["evidence"]["samples"]:
            row = evidence["query_source_row"]
            if not reconstruction.valid[row].all() or native[row] is None:
                raise ValueError("Candidate frame has no valid native reconstruction")
            replay, _ = replay_coordinates(adapter, native[row])
            baseline = adapter.evaluate(replay)
            if not np.allclose(np.array(baseline["positions"]), replay_positions[row], atol=POLICY["position_replay_tolerance_m"], rtol=0):
                raise ValueError("Native replay geometry differs from the recorded B1 reconstruction")
            validation = realize_knee_delta(adapter, native[row], candidate["side"], evidence["query_value_deg"], candidate["reference_minus_observed_deg"])
            frames.append({"original_frame": int(reconstruction.frame_indices[row]), "timestamp_s": float(reconstruction.timestamps_s[row]), **validation})
        passes = all(frame["status"] == "accepted" for frame in frames)
        mean_after = float(np.mean([frame["after_deg"] for frame in frames])) if passes else None
        mean_delta = mean_after - candidate["observed_deg"] if passes else None
        if passes and abs(mean_delta - candidate["reference_minus_observed_deg"]) > POLICY["feature_tolerance_deg"]:
            passes = False
        validation = {"candidate_id": candidate["candidate_id"], "rank": candidate["rank"], "side": candidate["side"],
            "status": "accepted" if passes else "rejected", "reason": "declared_model_checks_passed" if passes else "at_least_one_frame_or_mean_failed",
            "frames": frames, "aggregation": "Apply the same proposed geometric delta to each of five original configurations, then verify the mean change",
            "observed_mean_deg": candidate["observed_deg"], "reference_mean_deg": candidate["reference_deg"],
            "requested_mean_delta_deg": candidate["reference_minus_observed_deg"], "realized_mean_deg": mean_after,
            "realized_mean_delta_deg": mean_delta, "unsupported_checks": UNSUPPORTED}
        validations.append(validation)
        if passes:
            accepted.append(deepcopy(candidate))
    result = {"schema_version": 1, "variant": "B2", "revision": REVISION, "status": "validated" if candidates else bundle["status"], "source_status": bundle["status"],
        "source_candidates_sha256": semantic_hash(bundle), "source_candidate_ids": [c["candidate_id"] for c in candidates],
        "candidates": accepted, "validation_results": validations, "person_model": identity,
        "query_reconstruction_sha256": semantic_hash(reconstruction.to_dict()), "source_hashes": expected,
        "ranking": "Unchanged B1 order and original ranks; rejected candidates are filtered, never regenerated",
        "no_candidate_reasons": deepcopy(bundle["no_candidate_reasons"]), "policy": POLICY,
        "unsupported_checks": UNSUPPORTED,
        "interpretation": "Acceptance means only the declared model constraints and geometric target checks passed, not safety, correctness or appropriateness."}
    if analysis_scope != "primary":
        from .normalized_ik import normalized_labels
        result = normalized_labels(result)
        result.update(analysis_scope=analysis_scope, length_unit="calibration_thigh_unit_not_meter")
    return result


def export_validation(candidates_path: Path, observation_path: Path, reconstruction_path: Path,
                      reference_features_path: Path, alignment_path: Path, protocol_path: Path,
                      person_directory: Path, output: Path) -> dict:
    from .comparison import load_protocol
    if output.resolve() in {p.resolve() for p in (candidates_path, observation_path, reconstruction_path,
                reference_features_path, alignment_path, protocol_path, person_directory / "person.json", person_directory / "scaled.osim")}:
        raise ValueError("Validation output must not overwrite an input")
    result = validate_candidates(json.loads(candidates_path.read_text(encoding="utf-8")),
        MovementRecord.load(observation_path), MovementRecord.load(reconstruction_path),
        FeatureRecord.load(reference_features_path), json.loads(alignment_path.read_text(encoding="utf-8")),
        load_protocol(protocol_path), person_directory)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {"artifact": str(output), "input_candidates": len(result["source_candidate_ids"]),
            "accepted_candidates": len(result["candidates"]),
            "results": [{"candidate_id": v["candidate_id"], "status": v["status"], "realized_mean_delta_deg": v["realized_mean_delta_deg"]} for v in result["validation_results"]]}
