"""Exercise-independent COCO-17 landmark order and 2D skeleton mapping."""

from __future__ import annotations

import math
from typing import Sequence


SKELETON_ID = "coco17-yolo11n-pose-v1"
JOINT_NAMES = (
    "nose", "left_eye", "right_eye", "left_ear", "right_ear",
    "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
    "left_wrist", "right_wrist", "left_hip", "right_hip",
    "left_knee", "right_knee", "left_ankle", "right_ankle",
)
PARENTS = {
    "nose": None, "left_eye": "nose", "right_eye": "nose",
    "left_ear": "left_eye", "right_ear": "right_eye",
    "left_shoulder": "left_hip", "right_shoulder": "right_hip",
    "left_elbow": "left_shoulder", "right_elbow": "right_shoulder",
    "left_wrist": "left_elbow", "right_wrist": "right_elbow",
    "left_hip": None, "right_hip": None,
    "left_knee": "left_hip", "right_knee": "right_hip",
    "left_ankle": "left_knee", "right_ankle": "right_knee",
}
EDGES = tuple((parent, name) for name, parent in PARENTS.items() if parent is not None) + (
    ("left_shoulder", "right_shoulder"), ("left_hip", "right_hip"),
)
REGIONS = {
    "head": ("nose", "left_eye", "right_eye", "left_ear", "right_ear"),
    "trunk": ("left_shoulder", "right_shoulder", "left_hip", "right_hip"),
    "left_upper_limb": ("left_shoulder", "left_elbow", "left_wrist"),
    "right_upper_limb": ("right_shoulder", "right_elbow", "right_wrist"),
    "left_lower_limb": ("left_hip", "left_knee", "left_ankle"),
    "right_lower_limb": ("right_hip", "right_knee", "right_ankle"),
}
SWAP_INDEX = tuple(
    JOINT_NAMES.index(name.replace("left_", "right_")) if name.startswith("left_")
    else JOINT_NAMES.index(name.replace("right_", "left_")) if name.startswith("right_")
    else JOINT_NAMES.index(name)
    for name in JOINT_NAMES
)


class SkeletonError(ValueError):
    pass


def map_keypoints(
    xy_pixels: Sequence[Sequence[float]], scores: Sequence[float],
    *, width: int, height: int, min_score: float,
) -> tuple[tuple[tuple[float, float] | None, ...], tuple[float | None, ...], tuple[str, ...]]:
    """Map detector order to normalized image x/y; do not invent lost joints."""
    if len(xy_pixels) != len(JOINT_NAMES) or len(scores) != len(JOINT_NAMES):
        raise SkeletonError(f"expected {len(JOINT_NAMES)} COCO landmarks in exact order")
    if width <= 0 or height <= 0 or not 0 <= min_score <= 1:
        raise SkeletonError("invalid image dimensions or score threshold")
    positions: list[tuple[float, float] | None] = []
    visibility: list[float | None] = []
    states: list[str] = []
    for index, (xy, score) in enumerate(zip(xy_pixels, scores)):
        if not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 1:
            raise SkeletonError(f"invalid score at joint {JOINT_NAMES[index]}")
        if len(xy) != 2 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in xy):
            raise SkeletonError(f"invalid coordinates at joint {JOINT_NAMES[index]}")
        x, y = float(xy[0]), float(xy[1])
        if score < min_score:
            positions.append(None)
            visibility.append(None)
            states.append("low_score")
        elif x < 0 or x >= width or y < 0 or y >= height:
            positions.append(None)
            visibility.append(None)
            states.append("out_of_frame")
        else:
            positions.append((x / width, y / height))
            visibility.append(float(score))
            states.append("observed")
    return tuple(positions), tuple(visibility), tuple(states)


def mirror_named_pose(positions: Sequence[tuple[float, float] | None]) -> tuple[tuple[float, float] | None, ...]:
    """Explicit image reflection *and* anatomical left/right relabeling."""
    if len(positions) != len(JOINT_NAMES):
        raise SkeletonError("reflection requires all COCO joint slots")
    return tuple(None if positions[source] is None else (1.0 - positions[source][0], positions[source][1])
                 for source in SWAP_INDEX)
