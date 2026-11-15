"""Stabilize observed joints in original time, with explicit repair masks."""

from dataclasses import replace

import numpy as np

from .experiment_manifest import semantic_hash

REVISION = "confidence-local-polynomial-1"
BONES = tuple(
    (f"{side}_{first}", f"{side}_{second}")
    for side in ("left", "right")
    for first, second in (("shoulder", "hip"), ("shoulder", "elbow"), ("elbow", "wrist"),
                          ("hip", "knee"), ("knee", "ankle"), ("ankle", "heel"))
) + (("left_hip", "right_hip"), ("left_shoulder", "right_shoulder"))


def consecutive_runs(indices, valid):
    rows = np.flatnonzero(valid)
    boundaries = np.flatnonzero(np.diff(indices[rows]) != 1) + 1
    return [part for part in np.split(rows, boundaries) if part.size]


def geometric_outliers(record, group, values, valid, policy):
    """Reject a temporal spike when incident segment lengths also disagree."""
    rejected = np.zeros_like(valid)
    if len(group) < 5:
        return rejected
    disagreement = np.zeros_like(valid)
    for first, second in BONES:
        if first not in record.joint_names or second not in record.joint_names:
            continue
        a, b = map(record.joint_index, (first, second))
        support = valid[:, a] & valid[:, b]
        if support.sum() < 5:
            continue
        lengths = np.linalg.norm(values[:, a] - values[:, b], axis=1)
        median = np.median(lengths[support])
        mad = np.median(np.abs(lengths[support] - median))
        if median <= 1e-8:
            continue
        abnormal = support & (np.abs(lengths - median) > max(5 * mad, policy["segment_change"] * median))
        disagreement[:, a] |= abnormal
        disagreement[:, b] |= abnormal
    times = record.timestamps_s[group]
    fractions = (times[1:-1] - times[:-2]) / (times[2:] - times[:-2])
    predicted = values[:-2] + fractions[:, None, None] * (values[2:] - values[:-2])
    error = np.linalg.norm(values[1:-1] - predicted, axis=2)
    for column in range(valid.shape[1]):
        supported = valid[:-2, column] & valid[1:-1, column] & valid[2:, column]
        if supported.sum() < 3:
            continue
        noise = error[supported, column]
        baseline = np.median(noise)
        limit = max(1e-8, 3 * baseline, baseline + 6 * np.median(np.abs(noise - baseline)))
        movement = np.linalg.norm(values[2:, column] - values[:-2, column], axis=1)
        rejected[1:-1, column] = (supported & disagreement[1:-1, column]
                                  & (error[:, column] > np.maximum(limit, movement)))
    return rejected


def smooth_segment(times, coordinates, weights, radius):
    if len(times) < 4:
        return coordinates.copy()
    result = coordinates.copy()
    for i, time in enumerate(times):
        distance = (times - time) / radius
        near = np.abs(distance) < 1
        if near.sum() < 4:
            continue
        x = distance[near]
        basis = np.column_stack((np.ones(len(x)), x, x * x))
        amplitude = np.sqrt((1 - np.abs(x) ** 3) ** 3 * weights[near])
        fit = np.linalg.lstsq(basis * amplitude[:, None], coordinates[near] * amplitude[:, None], rcond=None)[0]
        result[i] = fit[0]
    return result


def stabilize_pose(record, policy, *, upstream_sha256=None):
    """Retain the source frame and timestamps and mark every rejected or filled observation."""
    source_hash = semantic_hash(record.to_dict())
    times, indices = record.timestamps_s, record.frame_indices
    positions, valid = record.positions.copy(), record.valid.copy()
    weights = np.ones_like(valid, dtype=float) if record.confidence is None else np.clip(
        np.nan_to_num(record.confidence, nan=0), .05, 1)
    selected = np.array(record.extras.get("selection_status", ["selected"] * len(indices))) == "selected"
    valid &= selected[:, None]
    rejected, filled = np.zeros_like(valid), np.zeros_like(valid)
    dimensions = positions.shape[-1]
    radius = policy[f"radius_{dimensions}d_s"]
    for group in consecutive_runs(indices, selected):
        rejected[group] = geometric_outliers(record, group, positions[group], valid[group], policy)
        valid[group] &= ~rejected[group]
        for column in range(len(record.joint_names)):
            observed = group[valid[group, column]]
            for left, right in zip(observed, observed[1:]):
                missing = right - left - 1
                if 0 < missing <= policy["maximum_gap_frames"] and times[right] - times[left] <= policy["maximum_gap_s"]:
                    interval = slice(left + 1, right)
                    fraction = (times[interval] - times[left]) / (times[right] - times[left])
                    positions[interval, column] = (positions[left, column] +
                        fraction[:, None] * (positions[right, column] - positions[left, column]))
                    weights[interval, column] = min(weights[left, column], weights[right, column]) / 2
                    valid[interval, column] = True
                    filled[interval, column] = True
            for rows in consecutive_runs(indices, valid[:, column] & np.isin(np.arange(len(indices)), group)):
                positions[rows, column] = smooth_segment(times[rows], positions[rows, column], weights[rows, column], radius)
    positions[~valid] = np.nan
    provenance = {"revision": REVISION, "input_sha256": source_hash, "policy": policy,
                  **({"upstream_sha256": upstream_sha256} if upstream_sha256 else {})}
    confidence = np.where(valid, weights, np.nan) if record.confidence is None else np.where(
        valid, np.where(filled, weights, record.confidence), np.nan)
    return replace(record, positions=positions, valid=valid, confidence=confidence,
                   confidence_meaning=record.confidence_meaning or "Unit smoothing weight for supported inputs",
                   metadata={**record.metadata, "stabilization": provenance},
                   extras={**record.extras, "stabilization_rejected": rejected.tolist(),
                           "stabilization_interpolated": filled.tolist()})
