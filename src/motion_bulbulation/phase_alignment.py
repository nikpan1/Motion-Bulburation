"""Match squat phases using local shape and bounded changes of playback speed."""

import numpy as np

from .alignment import paired_differences, resample_features
from .dtw import DEFAULT_COST_FEATURES, DtwFailure

METHOD = "phase-dtw"
REVISION = "squat-phase-dtw-2"


def phase_signals(movement, image):
    """Save optional image-relative pelvic depth and support for both knee signals."""
    names = tuple(f"{side}_{joint}" for side in ("left", "right") for joint in ("hip", "knee", "ankle"))
    support = {}
    for side, feature in zip(("left", "right"), DEFAULT_COST_FEATURES):
        joints = [movement.joint_index(name) for name in names if name.startswith(side)
                  and name in movement.joint_names]
        if len(joints) == 3 and movement.confidence is not None:
            reliability = np.nan_to_num(movement.confidence[:, joints], nan=0).min(axis=1)
            support[feature] = np.clip(reliability, 0, 1).tolist()
    if image is None:
        return {"support": support}
    if (image.source["id"] != movement.source["id"]
            or not np.array_equal(image.frame_indices, movement.frame_indices)
            or not np.array_equal(image.timestamps_s, movement.timestamps_s)):
        raise ValueError("Phase image and world observations need the same original timing")
    required = [name for name in names if not name.endswith("_knee")]
    if not set(required).issubset(image.joint_names):
        return {"support": support}
    lh, la, rh, ra = map(image.joint_index, required)
    joints = [lh, la, rh, ra]
    valid = image.valid[:, joints].all(axis=1)
    y = image.positions[:, :, 1]
    # Relative to the ankles to suppress common camera translation. Full scale and
    # gravity are unknown, so this signal is used only to estimate phase.
    depth = (y[:, lh] + y[:, rh] - y[:, la] - y[:, ra]) / 2
    confidence = (np.nan_to_num(image.confidence[:, joints], nan=0).min(axis=1)
                  if image.confidence is not None else np.ones(len(y)))
    return {"support": {**support, "pelvis": np.where(valid, np.clip(confidence, 0, 1), 0).tolist()},
            "pelvis": [float(value) if usable else None for value, usable in zip(depth, valid)],
            "minimum_pelvis_excursion": 8.0 if image.units == "px" else .015}


def _normalized_track(values, confidence, minimum_excursion, grid):
    valid = np.isfinite(values) & (confidence > 0)
    if valid.sum() < max(4, len(values) * .65):
        return None
    low, high = np.quantile(values[valid], [.1, .9])
    if high - low < minimum_excursion:
        return None
    mapping = grid["mapping"]
    left, right = (np.asarray(mapping[f"{side}_source_rows"]) for side in ("left", "right"))
    weight = np.asarray(mapping["right_weights"])
    usable = valid[left] & valid[right]
    weights = np.where(usable, np.minimum(confidence[left], confidence[right]), 0)
    resampled = np.where(usable, values[left] * (1 - weight) + values[right] * weight, 0)
    normalized = np.where(usable, np.clip((resampled - low) / (high - low), -.35, 1.35), 0)
    return normalized, weights, valid


def profile(features, signals, samples, policy):
    grid = resample_features(features, samples)
    if np.any(np.diff(features.frame_indices) != 1):
        raise DtwFailure("missing_observations", "A native frame gap interrupts the phase track", {})
    channels = {}
    for name in (*DEFAULT_COST_FEATURES, "pelvis"):
        if name == "pelvis" and "pelvis" not in signals:
            continue
        raw = np.asarray(signals[name], dtype=float) if name == "pelvis" else features.values[:, features.feature_index(name)]
        confidence = np.asarray(signals.get("support", {}).get(name, np.ones(len(raw))), dtype=float)
        minimum = signals["minimum_pelvis_excursion"] if name == "pelvis" else policy["minimum_knee_excursion_deg"]
        track = _normalized_track(raw, confidence, minimum, grid)
        if track is not None:
            channels[name] = track
    if not any(name in channels for name in DEFAULT_COST_FEATURES):
        raise DtwFailure("insufficient_phase_motion", "No supported knee shows sufficient squat motion", {})
    return grid, channels


def find_bottom(depth, policy):
    """Use a contiguous near-bottom interval and check for a complete squat."""
    n = len(depth)
    peak = int(np.argmax(depth))
    if (peak < .12 * n or peak > .88 * n
            or depth[peak] - max(float(np.median(depth[:max(2, n//12)])),
                                 float(np.median(depth[-max(2, n//12):]))) < .5):
        raise DtwFailure("incomplete_squat_phase", "The supported track does not contain lowering and rising", {})
    near = np.flatnonzero(depth >= depth[peak] - policy["bottom_depth_fraction"])
    runs = np.split(near, np.flatnonzero(np.diff(near) > 1) + 1)
    main = next(run for run in runs if peak in run)
    if any(len(run) >= 3 and min(abs(run[0] - peak), abs(run[-1] - peak)) > .1*n for run in runs if run is not main):
        raise DtwFailure("ambiguous_bottom", "Several separate intervals are compatible with the bottom", {})
    return [int(main[0]), peak, int(main[-1])]


def _motion_profile(channels, names, policy):
    depth = np.stack([channels[name][0] for name in names], axis=1)
    confidence = np.stack([channels[name][1] for name in names], axis=1)
    weights = confidence * np.array([policy["pelvis_weight"] if name == "pelvis" else 1 for name in names])
    native = np.column_stack([channels[name][2] for name in names if name != "pelvis"]).any(axis=1)
    supported = confidence[:, [name != "pelvis" for name in names]].max(axis=1) > 0
    if not (supported.all() and native.all()):
        raise DtwFailure("missing_observations", "No jointly available knee signal over the full repetition",
                         {"unsupported_grid_samples": int((~supported).sum()),
                          "unsupported_native_samples": int((~native).sum())})
    return depth, weights, np.sum(depth * weights, axis=1) / weights.sum(axis=1)


def _trend(depth, weights, radius):
    grid = np.arange(len(depth))
    start, end = np.maximum(grid - radius, 0), np.minimum(grid + radius, len(depth) - 1)
    return np.clip((depth[end] - depth[start]) / .18, -1, 1), (weights[start] > 0) & (weights[end] > 0)


def _local_cost(query, reference, q_bottom, r_bottom, policy, knee_count):
    q, qw, _ = query
    r, rw, _ = reference
    weights = np.minimum(qw[:, None, :], rw[None, :, :])
    supported = weights.sum(axis=2)
    shape = np.abs(q[:, None, :] - r[None, :, :])
    q_trend, q_valid = _trend(q, qw, policy["shape_window_samples"])
    r_trend, r_valid = _trend(r, rw, policy["shape_window_samples"])
    trend = np.abs(q_trend[:, None, :] - r_trend[None, :, :])
    joint = shape + policy["trend_weight"] * trend * (q_valid[:, None, :] & r_valid[None, :, :])
    costs = np.divide((joint * weights).sum(axis=2), supported,
                      out=np.full(supported.shape, np.inf), where=weights[:, :, :knee_count].max(axis=2) > 0)
    grid = np.arange(len(q))
    def bottom_distance(bounds):
        start, peak, end = bounds
        outside = np.maximum(np.maximum(start - grid, grid - end), 0) / (len(grid) - 1)
        # A soft, local preference for matching deepest moments inside the interval.
        vicinity = np.tanh((grid - peak) / max(end - start, len(grid) * .07))
        return outside, vicinity
    (q_distance, q_near), (r_distance, r_near) = map(bottom_distance, (q_bottom, r_bottom))
    costs += policy["bottom_weight"] * (np.abs(q_distance[:, None] - r_distance[None, :])
                                         + .6 * np.abs(q_near[:, None] - r_near[None, :]))
    return costs


def _slope_path(costs, radius):
    """Use steps 1:1, 1:2, 2:1 with checked intermediate unit cells."""
    n = len(costs)
    grid = np.arange(n)
    costs[np.abs(grid[:, None] - grid[None, :]) > radius] = np.inf
    best = np.full_like(costs, np.inf)
    best[0, 0] = costs[0, 0]
    predecessor = {}
    for i in range(1, n):
        for j in range(max(1, i-radius), min(n, i+radius+1)):
            if not np.isfinite(costs[i, j]):
                continue
            options = [(best[i-1, j-1], (i-1, j-1), None)]
            if j >= 2:
                options.append((best[i-1, j-2] + costs[i, j-1], (i-1, j-2), (i, j-1)))
            if i >= 2:
                options.append((best[i-2, j-1] + costs[i-1, j], (i-2, j-1), (i-1, j)))
            score, previous, intermediate = min(options, key=lambda row: row[0])
            if np.isfinite(score):
                best[i, j] = score + costs[i, j]
                predecessor[i, j] = previous, intermediate
    if not np.isfinite(best[-1, -1]):
        raise DtwFailure("no_phase_path", "No path meets observation support and slope constraints", {"radius": radius})
    point, pairs = (n-1, n-1), [[n-1, n-1]]
    while point != (0, 0):
        point, intermediate = predecessor[point]
        if intermediate is not None:
            pairs.append(list(intermediate))
        pairs.append(list(point))
    return pairs[::-1], float(best[-1, -1] / len(pairs))


def align_phases(query, reference, q_signals, r_signals, samples, radius, policy):
    q_grid, q_tracks = profile(query, q_signals, samples, policy)
    r_grid, r_tracks = profile(reference, r_signals, samples, policy)
    names = [name for name in q_tracks if name in r_tracks]
    if not any(name != "pelvis" for name in names):
        raise DtwFailure("insufficient_phase_motion", "The two clips share no supported squat knee signal", {})
    q, r = (_motion_profile(tracks, names, policy) for tracks in (q_tracks, r_tracks))
    bottoms = [find_bottom(item[2], policy) for item in (q, r)]
    pairs, score = _slope_path(_local_cost(q, r, *bottoms, policy, sum(name != "pelvis" for name in names)), radius)
    if score > policy["maximum_mean_cost"]:
        raise DtwFailure("dissimilar_phase_tracks", "Local motion shapes disagree across the path",
                         {"mean_path_cost": score})
    bottom_error = []
    for axis, (start, peak, end) in enumerate(bottoms):
        other_start, _, other_end = bottoms[1-axis]
        target = np.median([pair[1-axis] for pair in pairs if pair[axis] == peak])
        bottom_error.append(float(max(other_start - target, target - other_end, 0) / (samples - 1)))
    if max(bottom_error) > policy["maximum_bottom_error_fraction"]:
        raise DtwFailure("inconsistent_bottom_match", "The saved path misses the corresponding bottom interval",
                         {"bottom_indices": bottoms, "bottom_error_fraction": bottom_error})
    return {
        "schema_version": 1, "method": METHOD, "alignment_revision": REVISION, "samples": samples,
        "query": q_grid, "reference": r_grid, "pairs": pairs,
        "differences": paired_differences(q_grid, r_grid, pairs),
        "phase": {role: {"depth": item[2].tolist(), "bottom": bottom}
                  for role, item, bottom in zip(("query", "reference"), (q, r), bottoms)},
        "phase_diagnostics": {"signals": names, "mean_path_cost": score,
                              "bottom_error_fraction": bottom_error},
    }
