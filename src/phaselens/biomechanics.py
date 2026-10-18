"""Generic observation diagnostics and bounded optional temporal correction."""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass

from phaselens.contracts import PoseSequence
from phaselens.skeleton import EDGES, JOINT_NAMES


@dataclass(frozen=True)
class CorrectionPreview:
    positions: tuple[tuple[tuple[float, float] | None, ...], ...]
    displacement: tuple[tuple[float | None, ...], ...]
    enabled: bool


def consistency_report(sequence: PoseSequence) -> dict:
    """Diagnostics in normalized image units, not physical segment lengths."""
    if sequence.representation_type != "normalized_2d" or sequence.joint_names != JOINT_NAMES:
        raise ValueError("consistency checks require COCO-17 normalized 2D")
    indices = {name: index for index, name in enumerate(JOINT_NAMES)}
    segment_stats = {}
    for parent, child in EDGES:
        lengths = [math.dist(frame[indices[parent]], frame[indices[child]])
                   for frame in sequence.positions
                   if frame[indices[parent]] is not None and frame[indices[child]] is not None]
        segment_stats[f"{parent}:{child}"] = {
            "samples": len(lengths),
            "median_image_fraction": statistics.median(lengths) if lengths else None,
            "coefficient_of_variation": statistics.pstdev(lengths) / statistics.mean(lengths)
            if len(lengths) > 1 and statistics.mean(lengths) > 0 else None,
        }
    step_speeds = []
    for left, right in zip(range(len(sequence.timestamps_s) - 1), range(1, len(sequence.timestamps_s))):
        dt = sequence.timestamps_s[right] - sequence.timestamps_s[left]
        for a, b in zip(sequence.positions[left], sequence.positions[right]):
            if a is not None and b is not None:
                step_speeds.append(math.dist(a, b) / dt)
    return {
        "representation": "2d_projected_image_fraction",
        "segment_statistics": segment_stats,
        "step_speed_median_image_fraction_per_s": statistics.median(step_speeds) if step_speeds else None,
        "step_speed_p95_image_fraction_per_s": sorted(step_speeds)[int(.95 * (len(step_speeds) - 1))]
        if step_speeds else None,
        "warning": "Projected segment lengths can change with depth/viewpoint; this is not a rigidity or clinical score.",
    }


def correction_preview(sequence: PoseSequence, *, enabled: bool = False,
                       max_displacement: float = 0.01) -> CorrectionPreview:
    """Confidence-weighted 3-frame smoothing; preserves raw and caps change."""
    if max_displacement < 0:
        raise ValueError("max_displacement must be nonnegative")
    positions = [[point for point in frame] for frame in sequence.positions]
    displacement = [[None if point is None else 0.0 for point in frame] for frame in sequence.positions]
    if enabled:
        for t in range(1, len(sequence.timestamps_s) - 1):
            for j in range(len(sequence.joint_names)):
                prev, current, nxt = (sequence.positions[t + offset][j] for offset in (-1, 0, 1))
                if prev is None or current is None or nxt is None:
                    continue
                score = sequence.visibility[t][j]
                if score is None:
                    continue
                # High confidence is preserved more strongly; it is still not
                # interpreted as a calibrated position-error probability.
                blend = max(0.0, min(0.25, 0.25 * (1.0 - score)))
                neighbor = ((prev[0] + nxt[0]) / 2, (prev[1] + nxt[1]) / 2)
                desired = ((1 - blend) * current[0] + blend * neighbor[0],
                           (1 - blend) * current[1] + blend * neighbor[1])
                dx, dy = desired[0] - current[0], desired[1] - current[1]
                length = math.hypot(dx, dy)
                factor = min(1.0, max_displacement / length) if length else 1.0
                corrected = (current[0] + factor * dx, current[1] + factor * dy)
                positions[t][j] = corrected
                displacement[t][j] = math.dist(current, corrected)
    return CorrectionPreview(tuple(tuple(frame) for frame in positions),
                             tuple(tuple(row) for row in displacement), enabled)
