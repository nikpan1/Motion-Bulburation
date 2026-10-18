"""Source-second timing descriptions independent of warped movement distance."""

from __future__ import annotations

import math
import statistics

from phaselens.alignment import AlignmentTrace, mean_mapping
from phaselens.comparison_features import FeatureSequence


def _holds(sequence: FeatureSequence, *, speed_limit: float, min_duration_s: float) -> list[dict]:
    slow = []
    for frame in sequence.frames:
        speeds = [math.hypot(*velocity) for velocity in frame.velocities if velocity is not None]
        slow.append(bool(speeds) and statistics.median(speeds) <= speed_limit)
    result = []
    start = None
    for i in range(len(slow) + 1):
        if i < len(slow) and slow[i] and start is None:
            start = i
        if (i == len(slow) or not slow[i]) and start is not None:
            end = i - 1
            duration = sequence.times_s[end] - sequence.times_s[start]
            if duration >= min_duration_s:
                result.append({"start_s": sequence.times_s[start],
                               "end_s": sequence.times_s[end], "duration_s": duration,
                               "start_source_index": sequence.indices[start],
                               "end_source_index": sequence.indices[end]})
            start = None
    return result


def _runs(indices: tuple[int, ...]) -> list[tuple[int, int]]:
    if not indices:
        return []
    result = []
    start = last = indices[0]
    for index in indices[1:]:
        if index != last + 1:
            result.append((start, last))
            start = index
        last = index
    result.append((start, last))
    return result


def timing_profile(reference: FeatureSequence, execution: FeatureSequence,
                   trace: AlignmentTrace, *, hold_speed_limit: float = 0.025,
                   min_hold_s: float = 0.15,
                   duration_ratio_notice: float = 0.10) -> dict:
    """Report observed timing; task relevance always remains unknown."""
    ref_duration = reference.times_s[-1] - reference.times_s[0]
    exec_duration = execution.times_s[-1] - execution.times_s[0]
    mapped = dict(mean_mapping(trace))
    phase_bins = []
    for lo, hi in zip((0, .25, .5, .75), (.25, .5, .75, 1)):
        left = min(range(len(reference.times_s)), key=lambda i: abs(
            (reference.times_s[i] - reference.times_s[0]) / ref_duration - lo))
        right = min(range(len(reference.times_s)), key=lambda i: abs(
            (reference.times_s[i] - reference.times_s[0]) / ref_duration - hi))
        r_delta = reference.times_s[right] - reference.times_s[left]
        e_delta = mapped[right] - mapped[left] if left in mapped and right in mapped else None
        phase_bins.append({"reference_phase": [lo, hi], "reference_duration_s": r_delta,
                           "execution_duration_s": e_delta,
                           "execution_to_reference_ratio": e_delta / r_delta if e_delta is not None and r_delta > 0 else None,
                           "endpoint_reference_indices": [reference.indices[left], reference.indices[right]],
                           "resolution_limit_s": max(
                               max(b - a for a, b in zip(reference.times_s, reference.times_s[1:])),
                               max(b - a for a, b in zip(execution.times_s, execution.times_s[1:])))})
    ref_holds = _holds(reference, speed_limit=hold_speed_limit, min_duration_s=min_hold_s)
    exec_holds = _holds(execution, speed_limit=hold_speed_limit, min_duration_s=min_hold_s)
    events = []
    ratio = exec_duration / ref_duration
    if abs(ratio - 1) >= duration_ratio_notice:
        events.append({"kind": "global_duration_difference", "execution_to_reference_ratio": ratio,
                       "difference_s": exec_duration - ref_duration,
                       "task_relevance": "unknown"})
    ref_longest_hold = max((item["duration_s"] for item in ref_holds), default=0.0)
    exec_longest_hold = max((item["duration_s"] for item in exec_holds), default=0.0)
    if abs(exec_longest_hold - ref_longest_hold) >= min_hold_s:
        events.append({"kind": "longest_hold_duration_difference",
                       "reference_duration_s": ref_longest_hold,
                       "execution_duration_s": exec_longest_hold,
                       "difference_s": exec_longest_hold - ref_longest_hold,
                       "task_relevance": "unknown"})
    for side, indices in (("reference", trace.unmatched_reference_indices),
                          ("execution", trace.unmatched_execution_indices)):
        seq = reference if side == "reference" else execution
        for start, end in _runs(indices):
            events.append({"kind": "unmatched_interval", "side": side,
                           "start_s": seq.times_s[start], "end_s": seq.times_s[end],
                           "start_source_index": seq.indices[start],
                           "end_source_index": seq.indices[end],
                           "sample_count": end - start + 1, "task_relevance": "unknown"})
    return {
        "units": "original_source_seconds", "reference_duration_s": ref_duration,
        "execution_duration_s": exec_duration, "execution_to_reference_duration_ratio": ratio,
        "duration_basis": "first_to_last_observed_sample_in_selected_interval",
        "reference_declared_crop_duration_s": reference.source_interval_s[1] - reference.source_interval_s[0],
        "execution_declared_crop_duration_s": execution.source_interval_s[1] - execution.source_interval_s[0],
        "phase_quartiles": phase_bins,
        "reference_holds": ref_holds, "execution_holds": exec_holds,
        "hold_policy": {"median_observed_joint_speed_limit_units_per_s": hold_speed_limit,
                        "minimum_duration_s": min_hold_s,
                        "units": reference.units + "_per_second", "calibration": "engineering_only"},
        "events": events,
        "warning": "Discrete path steps are not physical speed; durations and holds use source timestamps. Relevance needs a task prescription.",
    }
