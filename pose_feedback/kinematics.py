"""Small vector and articulated-chain operations; no numerical dependencies."""

from __future__ import annotations

import math
from typing import Any

Vector = tuple[float, ...]


def _sub(a: Vector, b: Vector) -> Vector:
    return tuple(x - y for x, y in zip(a, b))


def _dot(a: Vector, b: Vector) -> float:
    return sum(x * y for x, y in zip(a, b))


def _norm(a: Vector) -> float:
    return math.sqrt(_dot(a, a))


def _cross(a: Vector, b: Vector) -> Vector:
    if len(a) == 2:
        return (0.0, 0.0, a[0] * b[1] - a[1] * b[0])
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def angle_degrees(a: Vector, vertex: Vector, b: Vector) -> float | None:
    left, right = _sub(a, vertex), _sub(b, vertex)
    nl, nr = _norm(left), _norm(right)
    if nl < 1e-9 or nr < 1e-9:
        return None
    cosine = max(-1.0, min(1.0, _dot(left, right) / (nl * nr)))
    return math.degrees(math.acos(cosine))


def subtree(root: str, parents: dict[str, str | None]) -> set[str]:
    descendants = {root}
    changed = True
    while changed:
        changed = False
        for joint, parent in parents.items():
            if parent in descendants and joint not in descendants:
                descendants.add(joint)
                changed = True
    return descendants


def rotate_subtree(
    frame: dict[str, Any], parents: dict[str, str | None], root: str, pivot: str, degrees: float
) -> dict[str, Any]:
    """Rotate a distal branch around a joint, keeping every segment length fixed."""
    points = frame["keypoints"]
    if root not in points or pivot not in points:
        return frame
    origin = tuple(float(value) for value in points[pivot]["xyz"])
    root_point = tuple(float(value) for value in points[root]["xyz"])
    vector = _sub(root_point, origin)
    radians = math.radians(degrees)
    changed_frame = {**frame, "keypoints": {name: dict(item) for name, item in points.items()}}

    if len(vector) == 2:
        c, s = math.cos(radians), math.sin(radians)
        rotated_root = (c * vector[0] - s * vector[1], s * vector[0] + c * vector[1])
        axis = (0.0, 0.0, 1.0)
    else:
        proximal_name = parents.get(pivot)
        if proximal_name not in points:
            return frame
        proximal = tuple(float(value) for value in points[proximal_name]["xyz"])
        axis_raw = _cross(_sub(proximal, origin), vector)
        axis_length = _norm(axis_raw)
        if axis_length < 1e-9:
            return frame
        axis = tuple(value / axis_length for value in axis_raw)
        c, s = math.cos(radians), math.sin(radians)
        cross = _cross(axis, vector)
        rotated_root = tuple(c * vector[i] + s * cross[i] + (1 - c) * _dot(axis, vector) * axis[i] for i in range(3))

    # A 2D branch uses a planar rotation. In 3D, use Rodrigues' rotation around
    # the axis defined by the proximal and distal bones.
    for name in subtree(root, parents):
        if name not in points:
            continue
        current = tuple(float(value) for value in points[name]["xyz"])
        offset = _sub(current, origin)
        if len(offset) == 2:
            rotated = (c * offset[0] - s * offset[1], s * offset[0] + c * offset[1])
        else:
            cross = _cross(axis, offset)
            rotated = tuple(c * offset[i] + s * cross[i] + (1 - c) * _dot(axis, offset) * axis[i] for i in range(3))
        changed_frame["keypoints"][name]["xyz"] = [origin[i] + rotated[i] for i in range(len(origin))]
    return changed_frame


def angle_value(frame: dict[str, Any], angle: dict[str, Any]) -> float | None:
    points = frame["keypoints"]
    try:
        a, vertex, b = (points[name] for name in (angle["proximal"], angle["joint"], angle["distal"]))
    except KeyError:
        return None
    confidence = min(item.get("confidence", 1.0) for item in (a, vertex, b))
    if confidence <= 0:
        return None
    return angle_degrees(tuple(a["xyz"]), tuple(vertex["xyz"]), tuple(b["xyz"]))


def frame_confidence(frame: dict[str, Any], angle: dict[str, Any]) -> float:
    points = frame["keypoints"]
    try:
        return min(points[name].get("confidence", 1.0) for name in (angle["proximal"], angle["joint"], angle["distal"]))
    except KeyError:
        return 0.0
