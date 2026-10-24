"""Dynamic time warping for angle-state sequences."""

from __future__ import annotations

import math
from typing import Any

from .kinematics import angle_value


def features(pose: dict[str, Any], confidence_threshold: float) -> list[dict[str, float | None]]:
    result = []
    for frame in pose["frames"]:
        row: dict[str, float | None] = {}
        for angle in pose["angles"]:
            conf = min(frame["keypoints"].get(name, {}).get("confidence", 0.0) for name in (angle["proximal"], angle["joint"], angle["distal"]))
            value = angle_value(frame, angle) if conf >= confidence_threshold else None
            row[angle["name"]] = value
        result.append(row)
    return result


def _distance(a: dict[str, float | None], b: dict[str, float | None]) -> float:
    shared = [(a[name], b[name]) for name in a.keys() & b.keys() if a[name] is not None and b[name] is not None]
    if not shared:
        return math.inf
    return sum(abs(float(x) - float(y)) for x, y in shared) / len(shared)


def dtw(reference: dict[str, Any], user: dict[str, Any], threshold: float) -> list[tuple[int, int]]:
    ref, usr = features(reference, threshold), features(user, threshold)
    n, m = len(ref), len(usr)
    costs = [[math.inf] * (m + 1) for _ in range(n + 1)]
    back: list[list[tuple[int, int] | None]] = [[None] * (m + 1) for _ in range(n + 1)]
    costs[0][0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            choices = ((costs[i - 1][j - 1], i - 1, j - 1), (costs[i - 1][j], i - 1, j), (costs[i][j - 1], i, j - 1))
            prev_cost, pi, pj = min(choices, key=lambda item: item[0])
            local = _distance(ref[i - 1], usr[j - 1])
            costs[i][j] = prev_cost + local
            back[i][j] = (pi, pj)
    if not math.isfinite(costs[n][m]):
        return []
    path: list[tuple[int, int]] = []
    i, j = n, m
    while i and j:
        path.append((i - 1, j - 1))
        previous = back[i][j]
        if previous is None:
            break
        i, j = previous
    return list(reversed(path))
