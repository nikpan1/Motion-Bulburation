"""Missing-observation diagnostics and explicitly separate preview imputation."""

from __future__ import annotations

from dataclasses import dataclass

from phaselens.contracts import PoseSequence


@dataclass(frozen=True)
class ImputationPreview:
    positions: tuple[tuple[tuple[float, float] | None, ...], ...]
    imputed: tuple[tuple[bool, ...], ...]
    max_gap_s: float


def summarize_quality(sequence: PoseSequence, raw_states: tuple[tuple[str, ...], ...],
                      *, max_short_gap_s: float = 0.25) -> dict:
    """Count observed/missing states and gaps; scores are not error probabilities."""
    if len(raw_states) != len(sequence.timestamps_s):
        raise ValueError("one raw state row is required per timestamp")
    valid = {"observed", "low_score", "out_of_frame", "no_person"}
    counts = {name: 0 for name in valid}
    long_gaps = []
    for frame_index, row in enumerate(raw_states):
        if len(row) != len(sequence.joint_names) or any(state not in valid for state in row):
            raise ValueError(f"invalid raw state row {frame_index}")
        for state in row:
            counts[state] += 1
    for joint_index, joint in enumerate(sequence.joint_names):
        start = None
        for frame_index in range(len(sequence.timestamps_s) + 1):
            missing = frame_index < len(sequence.timestamps_s) and sequence.positions[frame_index][joint_index] is None
            if missing and start is None:
                start = frame_index
            if not missing and start is not None:
                left = sequence.timestamps_s[start]
                right = sequence.timestamps_s[frame_index - 1]
                if start > 0 and frame_index < len(sequence.timestamps_s):
                    duration = sequence.timestamps_s[frame_index] - sequence.timestamps_s[start - 1]
                else:
                    duration = right - left
                if duration > max_short_gap_s:
                    long_gaps.append({"joint": joint, "start_s": left, "end_s": right,
                                      "frames": frame_index - start,
                                      "bounding_observed_gap_s": duration})
                start = None
    total = len(sequence.timestamps_s) * len(sequence.joint_names)
    return {"joint_states": counts, "joint_slots": total,
            "observed_fraction": counts["observed"] / total if total else None,
            "long_missing_runs": long_gaps,
            "confidence_interpretation": "uncalibrated detector score; not geometric accuracy probability"}


def interpolate_preview(sequence: PoseSequence, *, max_gap_s: float = 0.25) -> ImputationPreview:
    """Fill only bounded internal gaps in a separate view, never in raw contract."""
    if max_gap_s < 0:
        raise ValueError("max_gap_s must be nonnegative")
    positions = [[point for point in frame] for frame in sequence.positions]
    imputed = [[False] * len(sequence.joint_names) for _ in sequence.timestamps_s]
    for joint in range(len(sequence.joint_names)):
        observed = [i for i, frame in enumerate(sequence.positions) if frame[joint] is not None]
        for left, right in zip(observed, observed[1:]):
            if right == left + 1 or sequence.timestamps_s[right] - sequence.timestamps_s[left] > max_gap_s:
                continue
            a, b = sequence.positions[left][joint], sequence.positions[right][joint]
            assert a is not None and b is not None
            for i in range(left + 1, right):
                alpha = (sequence.timestamps_s[i] - sequence.timestamps_s[left]) / (
                    sequence.timestamps_s[right] - sequence.timestamps_s[left])
                positions[i][joint] = ((1 - alpha) * a[0] + alpha * b[0],
                                       (1 - alpha) * a[1] + alpha * b[1])
                imputed[i][joint] = True
    return ImputationPreview(tuple(tuple(frame) for frame in positions),
                             tuple(tuple(row) for row in imputed), max_gap_s)
