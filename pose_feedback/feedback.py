"""Baseline A and constrained, explainable correction B."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

from .alignment import dtw
from .kinematics import angle_value, frame_confidence, rotate_subtree


def _shared_angles(reference: dict[str, Any], user: dict[str, Any]) -> dict[str, dict[str, Any]]:
    refs = {angle["name"]: angle for angle in reference["angles"]}
    users = {angle["name"]: angle for angle in user["angles"]}
    if refs.keys() != users.keys():
        raise ValueError("Reference and user must define the same angle names")
    return refs


def _evidence(reference: dict[str, Any], user: dict[str, Any], path: list[tuple[int, int]], threshold: float) -> dict[str, list[dict[str, float | int]]]:
    angles = _shared_angles(reference, user)
    by_name: dict[str, list[dict[str, float | int]]] = defaultdict(list)
    for ref_index, user_index in path:
        ref_frame, user_frame = reference["frames"][ref_index], user["frames"][user_index]
        for name, angle in angles.items():
            confidence = min(frame_confidence(ref_frame, angle), frame_confidence(user_frame, angle))
            if confidence < threshold:
                continue
            ref_value, user_value = angle_value(ref_frame, angle), angle_value(user_frame, angle)
            if ref_value is None or user_value is None:
                continue
            by_name[name].append({
                "reference_frame": ref_index,
                "user_frame": user_index,
                "reference_deg": ref_value,
                "user_deg": user_value,
                "delta_deg": ref_value - user_value,
                "confidence": confidence,
            })
    return dict(by_name)


def compare(reference: dict[str, Any], user: dict[str, Any], confidence_threshold: float = 0.35) -> dict[str, Any]:
    angle_specs = _shared_angles(reference, user)
    ref_specs = {item["name"]: item for item in reference["angles"]}
    user_specs = {item["name"]: item for item in user["angles"]}
    for name in angle_specs:
        if any(ref_specs[name].get(key) != user_specs[name].get(key) for key in ("proximal", "joint", "distal")):
            raise ValueError(f"Reference and user use different keypoint mappings for angle {name!r}")
    ref_dimensions = {len(point["xyz"]) for frame in reference["frames"] for point in frame["keypoints"].values()}
    user_dimensions = {len(point["xyz"]) for frame in user["frames"] for point in frame["keypoints"].values()}
    if ref_dimensions and user_dimensions and ref_dimensions != user_dimensions:
        raise ValueError("Reference and user coordinates must use the same dimensionality")
    if reference["parents"] != user["parents"]:
        raise ValueError("Reference and user must use the same articulated joint hierarchy")
    path = dtw(reference, user, confidence_threshold)
    if not path:
        return {"status": "abstain", "reason": "No phase alignment with reliable shared keypoints."}
    evidence = _evidence(reference, user, path, confidence_threshold)
    eligible = {name: rows for name, rows in evidence.items() if rows}
    if not eligible:
        return {"status": "abstain", "reason": "No joint angle passed the confidence threshold."}

    ranked = sorted(
        ((name, sum(abs(float(row["delta_deg"])) * float(row["confidence"]) for row in rows) / len(rows)) for name, rows in eligible.items()),
        key=lambda item: item[1], reverse=True,
    )
    top_name, top_score = ranked[0]
    top_rows = eligible[top_name]
    representative = max(top_rows, key=lambda row: abs(float(row["delta_deg"])) * float(row["confidence"]))
    delta = float(representative["delta_deg"])
    direction = "increase" if delta > 0 else "decrease"
    baseline = {
        "method": "A",
        "status": "feedback",
        "angle": top_name,
        "direction": direction,
        "suggested_change_deg": min(12.0, abs(delta)),
        "frame": int(representative["user_frame"]),
        "confidence": float(representative["confidence"]),
        "evidence": {key: value for key, value in representative.items()},
        "text": f"Around user frame {representative['user_frame']}, {direction} {top_name} by about {min(12.0, abs(delta)):.1f} degrees; the aligned reference differs by {abs(delta):.1f} degrees.",
    }

    angle = angle_specs[top_name]
    ref_frame = reference["frames"][int(representative["reference_frame"])]
    user_frame = user["frames"][int(representative["user_frame"])]
    target = angle_value(ref_frame, angle)
    current = angle_value(user_frame, angle)
    candidates = []
    if target is not None and current is not None:
        max_step = min(12.0, abs(target - current), float(angle.get("max_step_deg", 12.0)))
        for fraction in (0.25, 0.5, 0.75, 1.0):
            step = math.copysign(max_step * fraction, target - current)
            candidate_frame = rotate_subtree(user_frame, user["parents"], angle["rotate_root"], angle["joint"], step)
            resulting = angle_value(candidate_frame, angle)
            if resulting is None:
                continue
            low, high = float(angle.get("min_deg", 0)), float(angle.get("max_deg", 180))
            if not low <= resulting <= high:
                continue
            residual = abs(target - resulting)
            edit_cost = abs(step)
            neighbor_values = []
            user_index = int(representative["user_frame"])
            for neighbor_index in (user_index - 1, user_index + 1):
                if 0 <= neighbor_index < len(user["frames"]):
                    neighbor = angle_value(user["frames"][neighbor_index], angle)
                    if neighbor is not None:
                        neighbor_values.append(neighbor)
            smoothness_cost = 0.0
            if neighbor_values:
                before_jumps = [abs(float(current) - value) for value in neighbor_values]
                after_jumps = [abs(resulting - value) for value in neighbor_values]
                smoothness_cost = max(0.0, sum(after_jumps) / len(after_jumps) - sum(before_jumps) / len(before_jumps))
            score = residual + 0.15 * edit_cost + 0.1 * smoothness_cost
            candidates.append((score, fraction, step, resulting, candidate_frame, residual, edit_cost, smoothness_cost))
    if not candidates:
        return {"status": "ok", "alignment": {"matched_frame_pairs": len(path)}, "baseline_a": baseline, "method_b": {"status": "abstain", "reason": "No correction candidate satisfied the configured joint limits."}, "joint_evidence": evidence}

    score, fraction, step, resulting, candidate_frame, residual, edit_cost, smoothness_cost = min(candidates, key=lambda row: row[0])
    b = {
        "method": "B",
        "status": "feedback",
        "angle": top_name,
        "direction": "increase" if step > 0 else "decrease",
        "suggested_change_deg": abs(step),
        "frame": int(representative["user_frame"]),
        "confidence": float(representative["confidence"]),
        "objective": {"before_abs_error_deg": abs(float(current) - float(target)), "after_abs_error_deg": residual, "edit_size_deg": edit_cost, "local_smoothness_penalty_deg": smoothness_cost, "rank_score": score},
        "candidate_fraction": fraction,
        "text": f"Around user frame {representative['user_frame']}, {('increase' if step > 0 else 'decrease')} {top_name} by {abs(step):.1f} degrees. This reduces the aligned angle difference from {abs(float(current) - float(target)):.1f} to {residual:.1f} degrees under the configured joint limits.",
        "corrected_frame": candidate_frame,
    }
    return {
        "status": "ok",
        "alignment": {"method": "DTW", "matched_frame_pairs": len(path), "path": [[i, j] for i, j in path]},
        "baseline_a": baseline,
        "method_b": b,
        "joint_evidence": evidence,
    }
