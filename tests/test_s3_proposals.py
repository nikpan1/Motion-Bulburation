import numpy as np
import pytest

from motion_bulbulation.criterion import episode_criterion, objective


POLICY = {
    "revision": "reference-objective-1", "difference_tolerance_deg": 10,
    "minimum_episode_frames": 3, "minimum_episode_duration_s": 0.06,
    "target_scale_deg": 10, "change_scale_deg": 12, "roughness_scale_deg_s": 120,
    "collateral_scale_deg": 10, "weights": {
        "reference": 1, "change": 0.10, "roughness": 0.05, "collateral": 0.5,
    }, "improvement_margin": 0.02,
}


def test_reference_criterion_is_unit_invariant():
    episode = {
        "parameter": "left_knee_flexion", "frame_indices": [4, 5, 6],
        "timestamps_s": [0.1, 0.14, 0.18], "query_values": [32, 33, 34],
        "reference_values": [45, 46, 47], "support": [True, True, True],
    }
    converted = {**episode, "unit": "rad", "query_values": np.deg2rad(episode["query_values"]).tolist(),
                 "reference_values": np.deg2rad(episode["reference_values"]).tolist()}
    for change in (None, 4, 8):
        scores = []
        for item in (episode, converted):
            target = episode_criterion(item, POLICY)
            deltas = {"knee": [np.deg2rad(change)] * 3} if change else {}
            scores.append(objective(target, [q + (change or 0) for q in target["query_deg"]],
                                    deltas, target["timestamps_s"], {}, POLICY)["total"])
        assert scores[0] == pytest.approx(scores[1])
    identical = episode_criterion({**episode, "reference_values": episode["query_values"]}, POLICY)
    assert objective(identical, identical["query_deg"], {}, identical["timestamps_s"], {}, POLICY)["total"] == 0
    assert objective(identical, [q + 1 for q in identical["query_deg"]],
                     {"knee": [np.deg2rad(1)] * 3}, identical["timestamps_s"], {}, POLICY)["total"] > 0
    with pytest.raises(ValueError, match="angular"):
        episode_criterion({**episode, "unit": "m"}, POLICY)
    with pytest.raises(ValueError, match="supported"):
        episode_criterion({**episode, "support": [True, False, True]}, POLICY)
