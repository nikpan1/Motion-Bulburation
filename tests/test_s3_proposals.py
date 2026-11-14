from pathlib import Path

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


def test_native_forward_replay_coupling_and_constraints():
    from motion_bulbulation.model_proposals import evaluate_change
    from motion_bulbulation.opensim_ik import load_person_model

    person = Path("data/poc/person-models/p4-k1-native")
    if not (person / "scaled.osim").is_file():
        pytest.skip("Local P4 person model unavailable")
    _, adapter = load_person_model(person)
    neutral = adapter.evaluate({"knee_angle_l": 0.6})
    native = neutral["realized_coordinates"]

    def semantic(coordinates, _positions):
        return {"left_knee_flexion": float(np.rad2deg(coordinates["knee_angle_l"]))}

    same = evaluate_change(adapter, native, {}, semantic=semantic)
    assert same["status"] == "evaluated"
    np.testing.assert_allclose(same["landmarks_after"], neutral["positions"], atol=1e-8)
    changed = evaluate_change(adapter, native, {"knee_angle_l": 0.2}, semantic=semantic)
    assert changed["status"] == "evaluated"
    assert changed["semantic_after"]["left_knee_flexion"] == pytest.approx(np.rad2deg(0.8))
    assert any(abs(delta) > 1e-5 for delta in changed["dependent_changes"].values())
    assert not np.allclose(changed["landmarks_before"], changed["landmarks_after"])
    assert evaluate_change(adapter, native, {"ankle_angle_l": 0.1}, semantic=semantic)["reason"] == "locked_coordinate"
    assert evaluate_change(adapter, native, {"knee_angle_l": 10}, semantic=semantic)["reason"] == "coordinate_range_violation"


def test_unrequested_coordinate_assembly_is_rejected():
    from motion_bulbulation.model_proposals import evaluate_change

    class Angle:
        def getMotionType(self): return 1
        def getDefaultLocked(self): return False
        def getRangeMin(self): return -1
        def getRangeMax(self): return 1

    class Adapter:
        coordinates = {"a": Angle(), "b": Angle()}
        dependent = set()

        def evaluate(self, requested):
            return {"realized_coordinates": {**requested, "b": 0.01}, "positions": [],
                    "constraints": {"passes": True}}

    baseline = {"requested": {"a": 0, "b": 0}, "native": {"a": 0, "b": 0}, "landmarks": [],
                "semantic": {}, "constraints": {"passes": True}, "normalization": []}
    result = evaluate_change(Adapter(), baseline["native"], {"a": 0.2},
                             baseline=baseline, semantic=lambda *_: {})
    assert result["reason"] == "unrequested_independent_coordinate_change"
    assert result["coordinates"] == ["b"]
