from copy import deepcopy
from pathlib import Path
import subprocess
import sys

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
    person = Path("data/poc/person-models/p4-k1-native")
    if not (person / "scaled.osim").is_file():
        pytest.skip("Local P4 person model unavailable")
    # OpenSim's Windows DLL initialization can fail after prior pytest temp-file activity.
    subprocess.run([sys.executable, __file__, str(person.resolve())], check=True)


def _check_native_proposal(person):
    from motion_bulbulation.model_proposals import evaluate_change
    from motion_bulbulation.opensim_ik import load_person_model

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


SEARCH = {
    "revision": "bounded-native-search-1", "amplitudes_deg": [-12, -8, -4, 4, 8, 12],
    "max_native_evaluations": 10000, "ramp_frames": 3, "max_change_rate_deg_s": 180,
    "coordinate_tolerance": 0.00001,
}


class _Angle:
    def getMotionType(self):
        return 1

    def getDefaultLocked(self):
        return False

    def getRangeMin(self):
        return -1

    def getRangeMax(self):
        return 1


class _SyntheticModel:
    coordinates = {"a": _Angle(), "b": _Angle()}
    dependent = set()
    couplings = []

    def __init__(self, coupling):
        self.coupling = coupling

    def evaluate(self, requested):
        a, b = np.rad2deg([requested["a"], requested["b"]])
        landmark = a + self.coupling * b
        return {"realized_coordinates": dict(requested), "positions": [[float(landmark), 0, 0]],
                "constraints": {"passes": True}}


def _synthetic_semantic(coordinates, positions):
    return {"angle": positions[0][0], "other": float(np.rad2deg(coordinates["b"]))}


def _synthetic_trial(coupling, search=SEARCH):
    from motion_bulbulation.model_proposals import prepare_baseline, search_episode

    model = _SyntheticModel(coupling)
    native = {"a": 0, "b": 0}
    baseline = prepare_baseline(model, native, semantic=_synthetic_semantic)
    criterion = episode_criterion({
        "parameter": "angle", "frame_indices": [4, 5, 6, 7, 8, 9, 10],
        "timestamps_s": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7], "query_values": [0] * 7,
        "reference_values": [16] * 7,
        "monitored": {"other": {"query_values": [0] * 7, "reference_values": [0] * 7}},
    }, POLICY)
    samples = [{"frame_index": frame, "timestamp_s": time, "baseline": baseline,
                "context": frame in (3, 11)}
               for frame, time in zip([3, *criterion["frame_indices"], 11],
                                      [0, *criterion["timestamps_s"], 0.8])]
    return search_episode(model, criterion, samples, (("a",), ("a", "b")), POLICY, search,
                          semantic=_synthetic_semantic)


def _selected(result):
    return next(a for a in result["alternatives"] if a["alternative_id"] == result["selected_alternative_id"])


def test_search_uses_forward_model_relationships_and_explicit_budget():
    first, second = _synthetic_trial(3), _synthetic_trial(0)
    assert first["status"] == second["status"] == "selected"
    assert _selected(first)["amplitudes_deg"] != _selected(second)["amplitudes_deg"]
    assert _selected(first)["objective"]["terms"]["reference"] < 1
    assert _selected(second)["amplitudes_deg"].keys() == {"a"}
    assert first == _synthetic_trial(3)
    assert len(first["alternatives"]) == 43
    cut = _synthetic_trial(3, {**SEARCH, "max_native_evaluations": 12})
    assert cut["status"] == "withheld"
    assert cut["convergence"] == "budget_exhausted"
    assert cut["selected_alternative_id"] is None
    assert cut["baseline_replays"] + cut["evaluations"] <= 12


def test_continuity_rejects_spikes_changed_boundaries_and_gaps():
    from motion_bulbulation.model_proposals import check_continuity

    samples = [{"frame_index": i, "timestamp_s": i / 30, "context": i in (0, 4)}
               for i in range(5)]
    assert check_continuity(samples, {"a": [0, 0.02, 0.04, 0.02, 0]}, 180)["passes"]
    assert check_continuity(samples, {"a": [0, 0, 0.01, 0, 0]}, 180)["reason"] == "single_frame_change_spike"
    assert check_continuity(samples, {"a": [0.01, 0, 0, 0, 0]}, 180)["reason"] == "boundary_context_changed"
    assert check_continuity(samples, {"a": [0, 0.2, 0.3, 0.2, 0]}, 180)["reason"] == "change_rate_exceeds_limit"
    assert check_continuity(samples[1:], {}, 180)["reason"] == "original_boundary_context_missing"
    samples[-1]["frame_index"] = 5
    assert check_continuity(samples, {}, 180)["reason"] == "original_boundary_or_episode_gap"


def test_prioritization_separates_duplicate_and_overlapping_changes():
    from motion_bulbulation.model_proposals import prioritize_proposals

    best = _synthetic_trial(3)
    duplicate = {**deepcopy(best), "episode_id": "duplicate", "improvement": best["improvement"] - 0.01}
    overlap = {**_synthetic_trial(0), "episode_id": "overlap", "improvement": best["improvement"] - 0.02}
    later = {**deepcopy(best), "episode_id": "later", "improvement": best["improvement"] - 0.03}
    later["criterion"]["frame_indices"] = [i + 100 for i in later["criterion"]["frame_indices"]]
    ranked = prioritize_proposals([overlap, later, duplicate, best])
    assert [item["rank"] for item in ranked] == [1, 2, None, None]
    assert ranked[2]["reason"] == "duplicate_change"
    assert ranked[3]["reason"] == "overlapping_interval"
    assert ranked[2]["alternative_to_episode_id"] == best["episode_id"]
    assert ranked[3]["selected_alternative_id"] is None
    assert [item["combination_status"] for item in ranked[:2]] == ["evaluated_independently"] * 2
    assert overlap["status"] == "selected"


def _proposal_envelope(episode):
    from motion_bulbulation.s3_records import identity, make_record

    protocol = {"criterion": POLICY, "search": SEARCH}
    return make_record(
        "proposals", protocol,
        identities={"query": identity("squat", 4, "synthetic", "a" * 64)},
        timing={"query": {key: episode["criterion"][key] for key in ("frame_indices", "timestamps_s")}},
        sources={"criteria": "b" * 64, "interpretation": "c" * 64}, units={"angles": "deg"},
        payload={"episodes": [episode]},
    ), protocol


def test_explanation_evidence_excludes_rejected_and_missing_actions():
    from motion_bulbulation.explanation import build_explanations
    from motion_bulbulation.model_proposals import prioritize_proposals

    episode = prioritize_proposals([_synthetic_trial(3)])[0]
    selected = _selected(episode)
    names = {"a": "knee_angle_l", "b": "knee_angle_r"}
    selected["amplitudes_deg"] = {names[key]: value for key, value in selected["amplitudes_deg"].items()}
    for frame in selected["frames"]:
        frame["delta_rad"] = {names[key]: value for key, value in frame["delta_rad"].items()}
    proposals, protocol = _proposal_envelope(episode)
    explanation = build_explanations(proposals, protocol)["payload"]["episodes"][0]
    assert [claim["kind"] for claim in explanation["claims"]] == [
        "observation", "interpretation", "proposed_change", "predicted_effect", "selection",
    ]
    for claim in explanation["claims"]:
        assert claim["evidence"]
        for pointer in claim["evidence"]:
            if pointer["source"] == "proposals":
                target = proposals
                for token in pointer["pointer"].split("/")[1:]:
                    target = target[int(token)] if isinstance(target, list) else target[token]
                assert target is not None
    _selected(episode)["status"] = "rejected"
    explanation = build_explanations(proposals, protocol)["payload"]["episodes"][0]
    assert explanation["reason"] == "incomplete_selected_evidence"
    assert [claim["kind"] for claim in explanation["claims"]] == ["observation", "interpretation"]


def test_bilingual_feedback_preserves_direction_interval_and_disposition():
    from motion_bulbulation.explanation import render_explanation

    episode = {
        "status": "selected", "reason": "lowest_objective_with_sufficient_improvement", "claims": [
            {"kind": "observation", "values": {"elapsed_s": [1.25, 2.5]}},
            {"kind": "interpretation", "values": {
                "parameter": "right_knee_flexion", "query_mean_deg": 35, "reference_mean_deg": 24}},
            {"kind": "proposed_change", "values": {"peak_native_changes_deg": {"knee_angle_r": -8}}},
            {"kind": "predicted_effect", "values": {"parameter": "right_knee_flexion", "after_mean_deg": 27}},
            {"kind": "selection", "values": {"improvement": 0.561}},
        ],
    }
    english = render_explanation(episode, "en")
    polish = render_explanation(episode, "pl")
    assert "From 1.25 to 2.50 s into the repetition." in english
    assert "Od 1,25 do 2,50 s od początku powtórzenia." in polish
    assert "Try reducing right-knee bend" in english and "Spróbuj stopniowo zmniejszać zgięcie prawego kolana" in polish
    assert "8.0°" in english and "8,0°" in polish
    assert "27.0°" in english and "27,0°" in polish
    episode["claims"][3]["values"]["after_mean_deg"] = 26
    assert "26.0°" in render_explanation(episode, "en") and "26,0°" in render_explanation(episode, "pl")
    episode.update(status="withheld", reason="native_evaluation_budget_exhausted")
    assert "evaluation limit" in render_explanation(episode, "en")
    assert "limit ocen" in render_explanation(episode, "pl")
    assert "Spróbuj" not in render_explanation(episode, "pl")


if __name__ == "__main__":
    _check_native_proposal(Path(sys.argv[1]))
