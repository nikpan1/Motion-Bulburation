import numpy as np
import pytest

from motion_bulbulation.movement import MovementRecord
from motion_bulbulation.s3_alignment import observation_features


def synthetic_motion(values, *, gap=None, duration=1.0):
    values = np.deg2rad(values)
    positions = np.zeros((len(values), 6, 3))
    for first in (0, 3):
        positions[:, first, 1] = 1
        positions[:, first + 2, 0] = np.sin(values)
        positions[:, first + 2, 1] = -np.cos(values)
    valid = np.ones(positions.shape[:2], dtype=bool)
    if gap is not None:
        valid[gap] = False
    return MovementRecord(
        positions, tuple(f"{side}_{joint}" for side in ("left", "right")
                         for joint in ("hip", "knee", "ankle")),
        np.linspace(0.1, 0.1 + duration, len(values)), np.arange(len(values)) + 3, valid,
        {"kind": "synthetic", "id": "test-squat", "provenance": {"person_id": 1}},
        {"name": "synthetic", "axes": "xyz", "origin": "synthetic origin"}, "m",
    )


def test_alignment_observations_keep_amplitude_and_gaps():
    movement = synthetic_motion([15, 45, 95], gap=1)
    left = observation_features(movement, {"model": "K1"})
    right = observation_features(movement, {"model": "K2"})
    assert left["payload"] == right["payload"]
    assert left["identities"] == right["identities"]
    assert left["timing"]["input"]["frame_indices"] == [3, 4, 5]
    features = left["payload"]["features"]
    assert features["values"][0] == pytest.approx([15, 15])
    assert features["values"][1] == [None, None]
    assert features["values"][2] == pytest.approx([95, 95])
    movement.source["kind"] = "model_reconstruction"
    with pytest.raises(ValueError, match="original pose observations"):
        observation_features(movement, {})
