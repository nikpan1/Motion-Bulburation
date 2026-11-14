"""Traceable reference-deviation candidates at the original-frame deepest phase."""

from copy import deepcopy
import json
from pathlib import Path

import numpy as np

from .comparison import load_protocol, validate_protocol
from .experiment_manifest import semantic_hash
from .features import FeatureRecord

RULE_ID = "knee-deepest-reference-deviation-1"
SIDES = ("left", "right")
NUMERICAL_EPSILON_DEG = 1e-9


def _alignment_mapping(query: FeatureRecord, reference: FeatureRecord, alignment: dict, samples: int) -> list[list[int]]:
    if alignment.get("status", "ok") != "ok" or alignment.get("method") not in ("linear", "dtw"):
        raise ValueError("Correction candidates require a successful declared alignment")
    for name, record in (("query", query), ("reference", reference)):
        entry = alignment.get(name, {})
        if entry.get("source_feature_sha256") != semantic_hash(record.to_dict()):
            raise ValueError(f"Alignment {name} feature hash does not match the supplied original record")
        progress = np.asarray(entry.get("progress"), dtype=float)
        if progress.shape != (samples,) or not np.allclose(progress, np.linspace(0, 1, samples), atol=1e-12, rtol=0):
            raise ValueError("Alignment progress grid differs from the frozen protocol")
    pairs = np.asarray(alignment.get("pairs"))
    if pairs.ndim != 2 or pairs.shape[1] != 2 or len(pairs) < 2 or pairs.dtype.kind not in "iu" or np.any(pairs < 0) or np.any(pairs >= samples):
        raise ValueError("Invalid alignment pair indices")
    if pairs[0].tolist() != [0, 0] or pairs[-1].tolist() != [samples - 1, samples - 1]:
        raise ValueError("Alignment must preserve both endpoints")
    if any(tuple(step) not in ((1, 1), (1, 0), (0, 1)) for step in np.diff(pairs, axis=0)):
        raise ValueError("Alignment path must be monotonic with unit steps")
    if alignment["method"] == "linear" and pairs.tolist() != [[i, i] for i in range(samples)]:
        raise ValueError("Linear alignment must pair equal progress indices")
    if alignment["method"] == "dtw":
        radius = alignment.get("radius")
        if type(radius) is not int or radius < 0 or np.any(np.abs(pairs[:, 0] - pairs[:, 1]) > radius):
            raise ValueError("DTW path exceeds its declared band")
    matches = [[] for _ in range(samples)]
    for qi, ri in pairs:
        matches[qi].append(int(ri))
    if any(not group for group in matches):
        raise ValueError("Alignment leaves a query progress sample unmatched")
    return matches


def _reference_sample(record: FeatureRecord, column: int, timestamp: float) -> tuple[dict | None, str | None]:
    times = record.timestamps_s
    if timestamp < times[0] - 1e-10 or timestamp > times[-1] + 1e-10:
        return None, "reference_time_outside_record"
    timestamp = float(np.clip(timestamp, times[0], times[-1]))
    upper = min(int(np.searchsorted(times, timestamp)), len(times) - 1)
    lower = max(0, upper - 1)
    if np.isclose(times[upper], timestamp, atol=1e-10, rtol=0):
        lower = upper
    elif np.isclose(times[lower], timestamp, atol=1e-10, rtol=0):
        upper = lower
    if not (record.valid[lower, column] and record.valid[upper, column]):
        return None, "reference_phase_invalid_observation"
    if lower != upper and record.frame_indices[upper] - record.frame_indices[lower] != 1:
        return None, "reference_phase_frame_gap"
    weight = 0.0 if lower == upper else float((timestamp - times[lower]) / (times[upper] - times[lower]))
    left_value, right_value = float(record.values[lower, column]), float(record.values[upper, column])
    return {"timestamp_s": timestamp, "left_source_row": lower, "right_source_row": upper,
            "left_frame": int(record.frame_indices[lower]), "right_frame": int(record.frame_indices[upper]),
            "left_timestamp_s": float(times[lower]), "right_timestamp_s": float(times[upper]),
            "right_weight": weight, "left_value_deg": left_value, "right_value_deg": right_value,
            "value_deg": (1 - weight) * left_value + weight * right_value}, None


def generate_candidates(query: FeatureRecord, reference: FeatureRecord, alignment: dict,
                        protocol: dict, *, tolerance_deg: float | None = None) -> dict:
    query.validate(); reference.validate(); validate_protocol(protocol)
    if query.units != "deg" or reference.units != "deg":
        raise ValueError("Correction rule requires angular features in degrees")
    if len(query.frame_indices) < 2 or len(reference.frame_indices) < 2:
        raise ValueError("Correction correspondence requires at least two frames per input")
    settings = protocol["feedback"]
    tolerance = settings["candidate_tolerance_deg"] if tolerance_deg is None else tolerance_deg
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)) or not np.isfinite(tolerance) or tolerance <= 0 or tolerance not in settings["sensitivity_tolerances_deg"]:
        raise ValueError("Tolerance must be one of the frozen positive sensitivity values")
    if settings["phase_window_original_frames"] != 5:
        raise ValueError("This rule requires exactly five original frames")
    samples = protocol["alignment"]["samples"]
    controls = alignment.get("controlled_comparison")
    if controls is not None and controls.get("protocol_sha256") != protocol["semantic_sha256"]:
        raise ValueError("Alignment was produced under a different frozen comparison protocol")
    if alignment.get("method") == "dtw" and alignment.get("radius") not in protocol["alignment"]["diagnostic_dtw_radii"]:
        raise ValueError("DTW radius is outside the frozen diagnostic choices")
    matches = _alignment_mapping(query, reference, alignment, samples)
    minimum = protocol["alignment"]["minimum_coverage"]
    coverage, columns, eligible = {}, {}, []
    reasons = []
    for side in SIDES:
        name = side + "_knee_flexion"
        qj = query.feature_index(name) if name in query.feature_names else None
        rj = reference.feature_index(name) if name in reference.feature_names else None
        coverage[side] = {"query": float(query.valid[:, qj].mean()) if qj is not None else 0.,
                          "reference": float(reference.valid[:, rj].mean()) if rj is not None else 0.}
        if min(coverage[side].values()) >= minimum:
            eligible.append(side); columns[side] = (qj, rj)
        else:
            reasons.append({"side": side, "code": "insufficient_side_coverage", "coverage": coverage[side], "minimum": minimum})
    result = {"schema_version": 1, "rule_id": RULE_ID, "status": "withheld", "candidates": [],
              "no_candidate_reasons": reasons, "phase": None, "coverage": coverage,
              "tolerance_deg": tolerance, "numerical_epsilon_deg": NUMERICAL_EPSILON_DEG,
              "protocol_sha256": protocol["semantic_sha256"], "query_feature_sha256": semantic_hash(query.to_dict()),
              "reference_feature_sha256": semantic_hash(reference.to_dict()), "alignment_sha256": semantic_hash(alignment),
              "alignment_method": alignment["method"], "source": {"query": deepcopy(query.source), "reference": deepcopy(reference.source)},
              "interpretation": "Measured deviation from the selected reference; exercise correctness and correction appropriateness are unvalidated."}
    if not eligible:
        return result
    selected_columns = [columns[side][0] for side in eligible]
    valid_centers = query.valid[:, selected_columns].all(axis=1)
    if not valid_centers.any():
        reasons.append({"side": "all", "code": "no_jointly_valid_phase_center"})
        return result
    mean_knee = np.full(len(query.frame_indices), -np.inf)
    mean_knee[valid_centers] = query.values[valid_centers][:, selected_columns].mean(axis=1)
    center = int(np.argmax(mean_knee))
    phase = {"name": "deepest_squat", "center_source_row": center,
             "center_frame": int(query.frame_indices[center]), "center_timestamp_s": float(query.timestamps_s[center]),
             "selection_sides": eligible, "single_side_fallback": len(eligible) == 1,
             "center_mean_knee_flexion_deg": float(mean_knee[center]),
             "selection_rule": "Earliest original frame attaining maximum mean eligible knee flexion, then a centered five-original-frame window; do not relocate an unreliable peak."}
    result["phase"] = phase
    if center < 2 or center + 2 >= len(query.frame_indices):
        reasons.append({"side": "all", "code": "deepest_phase_lacks_centered_window"})
        return result
    rows = np.arange(center - 2, center + 3)
    phase.update(query_frames=query.frame_indices[rows].tolist(), query_timestamps_s=query.timestamps_s[rows].tolist())
    if np.any(np.diff(query.frame_indices[rows]) != 1):
        reasons.append({"side": "all", "code": "query_phase_frame_gap"})
        return result
    if not query.valid[rows][:, selected_columns].all():
        reasons.append({"side": "all", "code": "query_phase_invalid_observation"})
        return result
    mapping = []
    for row in rows:
        progress = float((query.timestamps_s[row] - query.timestamps_s[0]) / (query.timestamps_s[-1] - query.timestamps_s[0]))
        coordinate = float(np.clip(progress * (samples - 1), 0, samples - 1))
        left = int(np.floor(coordinate)); right = min(left + 1, samples - 1)
        weight = coordinate - left
        median_left, median_right = float(np.median(matches[left])), float(np.median(matches[right]))
        mapped = (1 - weight) * median_left + weight * median_right
        reference_time = float(reference.timestamps_s[0] + mapped / (samples - 1) * (reference.timestamps_s[-1] - reference.timestamps_s[0]))
        mapping.append({"query_source_row": int(row), "query_frame": int(query.frame_indices[row]),
            "query_timestamp_s": float(query.timestamps_s[row]), "query_grid_position": coordinate,
            "query_grid_left": left, "query_grid_right": right, "query_grid_right_weight": weight,
            "reference_grid_matches_left": matches[left], "reference_grid_matches_right": matches[right],
            "reference_grid_median_left": median_left, "reference_grid_median_right": median_right,
            "mapped_reference_grid_position": mapped, "mapped_reference_timestamp_s": reference_time})
    phase["reference_mapping_rule"] = "Median reference-grid match per query-grid index; linear interpolation of this monotonic map at original query timestamps; then direct original-reference-feature interpolation."
    for side in eligible:
        qj, rj = columns[side]
        evidence = []
        failure = None
        for item in mapping:
            reference_sample, failure = _reference_sample(reference, rj, item["mapped_reference_timestamp_s"])
            if failure:
                break
            evidence.append({**item, "query_value_deg": float(query.values[item["query_source_row"], qj]), "reference": reference_sample})
        if not failure:
            first, last = evidence[0]["reference"]["left_source_row"], evidence[-1]["reference"]["right_source_row"]
            if not reference.valid[first:last + 1, rj].all():
                failure = "reference_phase_invalid_interval"
            elif np.any(np.diff(reference.frame_indices[first:last + 1]) != 1):
                failure = "reference_phase_frame_gap"
        if failure:
            reasons.append({"side": side, "code": failure})
            continue
        observed = float(np.mean([item["query_value_deg"] for item in evidence]))
        target = float(np.mean([item["reference"]["value_deg"] for item in evidence]))
        delta = target - observed
        measurements = {"observed_deg": observed, "reference_deg": target, "reference_minus_observed_deg": delta,
                        "center_observed_deg": float(query.values[center, qj]), "center_reference_deg": evidence[2]["reference"]["value_deg"]}
        if abs(delta) <= tolerance + NUMERICAL_EPSILON_DEG:
            reasons.append({"side": side, "code": "within_tolerance", **measurements, "tolerance_deg": tolerance})
            continue
        candidate = {"rule_id": RULE_ID, "side": side, "phase": deepcopy(phase), **measurements,
            "direction": "increase_flexion" if delta > 0 else "decrease_flexion", "magnitude_deg": abs(delta),
            "tolerance_deg": tolerance, "units": "deg", "evidence": {"samples": evidence,
                "aggregation": "Arithmetic mean of five original query values and five directly sampled corresponding reference values",
                "query_feature_sha256": result["query_feature_sha256"], "reference_feature_sha256": result["reference_feature_sha256"],
                "alignment_sha256": result["alignment_sha256"]}}
        candidate["candidate_id"] = semantic_hash(candidate)[:24]
        result["candidates"].append(candidate)
    result["candidates"].sort(key=lambda c: (-c["magnitude_deg"], SIDES.index(c["side"])))
    for rank, candidate in enumerate(result["candidates"], start=1):
        candidate["rank"] = rank
    result["status"] = "candidates" if result["candidates"] else "no_candidate" if all(item["code"] == "within_tolerance" for item in reasons) else "withheld"
    return result


def export_candidates(query_path: Path, reference_path: Path, alignment_path: Path,
                      protocol_path: Path, output: Path, *, tolerance_deg: float | None = None) -> dict:
    if output.resolve() in {path.resolve() for path in (query_path, reference_path, alignment_path, protocol_path)}:
        raise ValueError("Candidate output must not overwrite an input artifact")
    result = generate_candidates(FeatureRecord.load(query_path), FeatureRecord.load(reference_path),
        json.loads(alignment_path.read_text(encoding="utf-8")), load_protocol(protocol_path), tolerance_deg=tolerance_deg)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {"artifact": str(output), "status": result["status"], "candidate_count": len(result["candidates"]),
            "tolerance_deg": result["tolerance_deg"], "no_candidate_reasons": result["no_candidate_reasons"]}
