"""Translate P1 abstract signals without claiming that they are RGB poses."""

from __future__ import annotations

from phaselens.comparison_features import FeatureFrame, FeatureSequence


def fixture_features(payload: dict, role: str) -> FeatureSequence:
    if payload.get("representation") != "abstract_normalized_2d_channels" or role not in {"reference", "execution"}:
        raise ValueError("unsupported synthetic fixture or role")
    names = tuple(payload["channels"])
    records = payload[role]["frames"]
    times = tuple(float(row["timestamp_s"]) for row in records)
    if len(times) < 2 or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("fixture needs strictly increasing timestamps")
    points = tuple(tuple(None if row["values"][name] is None
                         else tuple(map(float, row["values"][name])) for name in names)
                   for row in records)
    frames = []
    for index, row in enumerate(points):
        velocities = []
        for joint in range(len(names)):
            left = max(0, index - 1)
            right = min(len(points) - 1, index + 1)
            a, b = points[left][joint], points[right][joint]
            dt = times[right] - times[left]
            velocities.append(((b[0] - a[0]) / dt, (b[1] - a[1]) / dt)
                              if row[joint] is not None and a is not None and b is not None and dt > 0 else None)
        frames.append(FeatureFrame(row, (), tuple(velocities),
                                   tuple(None if p is None else 1.0 for p in row)))
    return FeatureSequence(
        f"fixture-{payload['fixture_id']}-{role}", names, "arbitrary_normalized_units",
        "synthetic_fixture", (times[0], times[-1]), tuple(range(len(times))), times,
        tuple(frames), (), {name: (index,) for index, name in enumerate(names)},
    )
