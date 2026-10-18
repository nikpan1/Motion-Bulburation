"""Exercise-independent masked geometry and timestamp-aware motion features."""

from __future__ import annotations

import bisect
import math
from dataclasses import dataclass

from phaselens.contracts import PoseSequence
from phaselens.skeleton import EDGES, JOINT_NAMES, REGIONS


Point = tuple[float, float]


@dataclass(frozen=True)
class FeatureFrame:
    positions: tuple[Point | None, ...]
    directions: tuple[Point | None, ...]
    velocities: tuple[Point | None, ...]
    visibility: tuple[float | None, ...]


@dataclass(frozen=True)
class FeatureSequence:
    sequence_id: str
    joint_names: tuple[str, ...]
    units: str
    origin_kind: str
    source_interval_s: tuple[float, float]
    indices: tuple[int, ...]
    times_s: tuple[float, ...]
    frames: tuple[FeatureFrame, ...]
    edges: tuple[tuple[int, int], ...]
    regions: dict[str, tuple[int, ...]]

    def at(self, time_s: float, *, max_interpolation_gap_s: float) -> tuple[FeatureFrame, tuple[int, ...]]:
        """Return a masked linear interpolation plus the actual source-sample indices."""
        if time_s < self.times_s[0] - 1e-9 or time_s > self.times_s[-1] + 1e-9:
            raise ValueError("interpolation time outside observed samples")
        right = bisect.bisect_left(self.times_s, time_s)
        if right == len(self.times_s):
            right -= 1
        if math.isclose(self.times_s[right], time_s, abs_tol=1e-8):
            return self.frames[right], (self.indices[right],)
        if right == 0:
            return self.frames[0], (self.indices[0],)
        left = right - 1
        dt = self.times_s[right] - self.times_s[left]
        if dt > max_interpolation_gap_s:
            return FeatureFrame(tuple(None for _ in self.joint_names),
                                tuple(None for _ in self.edges),
                                tuple(None for _ in self.joint_names),
                                tuple(None for _ in self.joint_names)), ()
        alpha = (time_s - self.times_s[left]) / dt
        a, b = self.frames[left], self.frames[right]

        def blend(x: Point | None, y: Point | None) -> Point | None:
            if x is None or y is None:
                return None
            return ((1 - alpha) * x[0] + alpha * y[0],
                    (1 - alpha) * x[1] + alpha * y[1])

        positions = tuple(blend(x, y) for x, y in zip(a.positions, b.positions))
        velocities = tuple(blend(x, y) for x, y in zip(a.velocities, b.velocities))
        directions = _directions(positions, self.edges)
        visibility = tuple(min(x, y) if x is not None and y is not None else None
                           for x, y in zip(a.visibility, b.visibility))
        return FeatureFrame(positions, directions, velocities, visibility), (self.indices[left], self.indices[right])


def _directions(positions: tuple[Point | None, ...],
                edges: tuple[tuple[int, int], ...]) -> tuple[Point | None, ...]:
    result = []
    for parent, child in edges:
        a, b = positions[parent], positions[child]
        if a is None or b is None:
            result.append(None)
        else:
            dx, dy = b[0] - a[0], b[1] - a[1]
            norm = math.hypot(dx, dy)
            result.append((dx / norm, dy / norm) if norm > 1e-9 else None)
    return tuple(result)


def extract_features(pose: PoseSequence, *, interval_s: tuple[float, float] | None = None) -> FeatureSequence:
    """No exercise-name branches or fitted standardization; nulls stay null."""
    if pose.representation_type != "normalized_2d":
        raise ValueError("Plan 3 baseline currently requires normalized_2d pose")
    start, end = interval_s if interval_s is not None else pose.source_interval_s
    if not pose.source_interval_s[0] <= start < end <= pose.source_interval_s[1]:
        raise ValueError("feature interval is outside the source pose")
    indices = tuple(i for i, t in enumerate(pose.timestamps_s) if start - 1e-9 <= t <= end + 1e-9)
    if len(indices) < 2:
        raise ValueError("at least two observed sample times are required")
    times = tuple(pose.timestamps_s[i] for i in indices)
    if pose.joint_names == JOINT_NAMES:
        named = {name: i for i, name in enumerate(JOINT_NAMES)}
        edges = tuple((named[a], named[b]) for a, b in EDGES)
        regions = {region: tuple(named[name] for name in members) for region, members in REGIONS.items()}
    else:
        # P1's abstract synthetic channels have no anatomical edge claims.
        edges = ()
        regions = {name: (index,) for index, name in enumerate(pose.joint_names)}
    frames = []
    for k, source_index in enumerate(indices):
        positions = pose.positions[source_index]
        velocities = []
        for joint in range(len(pose.joint_names)):
            # Central differences have the same physical units across sample rates.
            left = k - 1 if k else k
            right = k + 1 if k + 1 < len(indices) else k
            a = pose.positions[indices[left]][joint]
            b = pose.positions[indices[right]][joint]
            dt = times[right] - times[left]
            velocities.append(((b[0] - a[0]) / dt, (b[1] - a[1]) / dt)
                              if positions[joint] is not None and a is not None and b is not None and dt > 0 else None)
        frames.append(FeatureFrame(positions, _directions(positions, edges),
                                   tuple(velocities), pose.visibility[source_index]))
    return FeatureSequence(pose.sequence_id, pose.joint_names, pose.units, "real_pose",
                           pose.source_interval_s, indices, times, tuple(frames), edges, regions)
