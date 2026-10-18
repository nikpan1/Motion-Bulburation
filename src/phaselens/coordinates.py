"""Invertible image-to-root-relative 2D transform with one stable clip scale."""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass

from phaselens.contracts import PoseSequence
from phaselens.skeleton import JOINT_NAMES


@dataclass(frozen=True)
class RootRelative2D:
    positions: tuple[tuple[tuple[float, float] | None, ...], ...]
    roots: tuple[tuple[float, float] | None, ...]
    scale: float
    units: str = "median_projected_torso_units"
    axes: str = "x_right_y_down"


def _mid(a: tuple[float, float] | None, b: tuple[float, float] | None) -> tuple[float, float] | None:
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) if a is not None and b is not None else None


def root_relative(sequence: PoseSequence) -> RootRelative2D:
    """Do not remove per-frame body rotation or normalize movement excursion."""
    if sequence.representation_type != "normalized_2d":
        raise ValueError("root_relative requires image-normalized 2D input")
    indices = {name: JOINT_NAMES.index(name) for name in
               ("left_hip", "right_hip", "left_shoulder", "right_shoulder")}
    if sequence.joint_names != JOINT_NAMES:
        raise ValueError("root_relative requires exact COCO-17 joint order")
    roots = []
    torso_lengths = []
    for frame in sequence.positions:
        hip = _mid(frame[indices["left_hip"]], frame[indices["right_hip"]])
        shoulder = _mid(frame[indices["left_shoulder"]], frame[indices["right_shoulder"]])
        roots.append(hip)
        if hip is not None and shoulder is not None:
            length = math.dist(hip, shoulder)
            if length > 1e-6:
                torso_lengths.append(length)
    if not torso_lengths:
        raise ValueError("stable projected torso scale unavailable; retain image coordinates")
    scale = statistics.median(torso_lengths)
    output = []
    for frame, root in zip(sequence.positions, roots):
        output.append(tuple(None if point is None or root is None
                            else ((point[0] - root[0]) / scale, (point[1] - root[1]) / scale)
                            for point in frame))
    return RootRelative2D(tuple(output), tuple(roots), scale)


def project_back(point: tuple[float, float], root: tuple[float, float], scale: float) -> tuple[float, float]:
    if scale <= 0:
        raise ValueError("scale must be positive")
    return point[0] * scale + root[0], point[1] * scale + root[1]
