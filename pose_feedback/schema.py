"""Input and output helpers for the portable JSON pose format."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_pose(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    validate_pose(data, str(path))
    return data


def validate_pose(data: dict[str, Any], label: str = "pose") -> None:
    if data.get("schema_version") != 1:
        raise ValueError(f"{label}: expected schema_version 1")
    if not isinstance(data.get("joints"), list) or not data["joints"]:
        raise ValueError(f"{label}: joints must be a non-empty list")
    if not isinstance(data.get("angles"), list) or not data["angles"]:
        raise ValueError(f"{label}: angles must be a non-empty list")
    if not isinstance(data.get("frames"), list) or not data["frames"]:
        raise ValueError(f"{label}: frames must be a non-empty list")

    names = [joint.get("name") for joint in data["joints"]]
    if len(set(names)) != len(names) or any(not isinstance(name, str) for name in names):
        raise ValueError(f"{label}: joint names must be unique strings")
    known = set(names)
    parent_map = data.get("parents")
    if not isinstance(parent_map, dict) or set(parent_map) != known:
        raise ValueError(f"{label}: parents must map every joint name exactly once")
    for joint in data["joints"]:
        parent = joint.get("parent")
        if parent_map.get(joint["name"]) != parent:
            raise ValueError(f"{label}: parent field for {joint['name']!r} conflicts with parents map")
        if parent is not None and parent not in known:
            raise ValueError(f"{label}: unknown parent {parent!r}")
    for name in known:
        seen: set[str] = set()
        current: str | None = name
        while current is not None:
            if current in seen:
                raise ValueError(f"{label}: parent hierarchy contains a cycle at {current!r}")
            seen.add(current)
            current = parent_map.get(current)

    angle_names: set[str] = set()
    for angle in data["angles"]:
        name = angle.get("name")
        refs = (angle.get("proximal"), angle.get("joint"), angle.get("distal"))
        if not isinstance(name, str) or name in angle_names:
            raise ValueError(f"{label}: angle names must be unique strings")
        if any(ref not in known for ref in refs):
            raise ValueError(f"{label}: angle {name!r} refers to an unknown joint")
        if angle.get("rotate_root") not in known:
            raise ValueError(f"{label}: angle {name!r} needs a valid rotate_root")
        if not (0 <= float(angle.get("min_deg", 0)) < float(angle.get("max_deg", 180)) <= 180):
            raise ValueError(f"{label}: invalid angle bounds for {name!r}")
        angle_names.add(name)

    for angle in data["angles"]:
        if parent_map.get(angle["rotate_root"]) != angle["joint"]:
            raise ValueError(f"{label}: rotate_root for {angle['name']!r} must be a child of its joint")
        current = angle["distal"]
        while current is not None and current != angle["rotate_root"]:
            current = parent_map.get(current)
        if current != angle["rotate_root"]:
            raise ValueError(f"{label}: distal keypoint for {angle['name']!r} must descend from rotate_root")

    dimensions: set[int] = set()
    for frame_index, frame in enumerate(data["frames"]):
        joints = frame.get("keypoints")
        if not isinstance(joints, dict):
            raise ValueError(f"{label}: frame {frame_index} needs a keypoints object")
        for name, point in joints.items():
            if name not in known:
                raise ValueError(f"{label}: unknown keypoint {name!r} in frame {frame_index}")
            coords = point.get("xyz") if isinstance(point, dict) else None
            if not isinstance(coords, list) or len(coords) not in (2, 3):
                raise ValueError(f"{label}: {name!r} needs 2D or 3D xyz coordinates")
            if not all(isinstance(value, (int, float)) for value in coords):
                raise ValueError(f"{label}: {name!r} coordinates must be numeric")
            dimensions.add(len(coords))
            confidence = point.get("confidence", 1.0)
            if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
                raise ValueError(f"{label}: confidence for {name!r} must be in [0, 1]")
    if len(dimensions) > 1:
        raise ValueError(f"{label}: coordinates must use one consistent dimensionality")
