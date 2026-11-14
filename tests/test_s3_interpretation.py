from copy import deepcopy
from math import degrees
from pathlib import Path

import numpy as np
import pytest

import motion_bulbulation.interpretation as interpretation
from motion_bulbulation.interpretation import interpret, load_cached_fit
from motion_bulbulation.opensim_ik import create_person_model, export_fit
from motion_bulbulation.opensim_model import MODEL_FILES, OpenSimModel, ensure_model
from motion_bulbulation.parameter_registry import PARAMETERS, proposal_groups, semantic_values

QUALITY = {
    "replay_tolerance": {"m": 1e-5, "model_normalized": 1e-5},
    "routes": {"P1/K1": {"maximum_marker_rms": 0.10, "perturbation": 0.003,
                        "initialization_deg": 10.0, "maximum_parameter_delta_deg": 5.0}},
}


@pytest.fixture(params=["K1", "K2"])
def model(request):
    model_id = request.param
    path = Path("data/poc/models") / MODEL_FILES[model_id]
    if not path.is_file():
        pytest.skip(f"Pinned {model_id} model is not installed")
    asset = ensure_model(path, model_id)
    return model_id, OpenSimModel(path, expected_sha256=asset["sha256"], asset=asset)


def test_native_knee_flexion_is_distinct_from_joint_center_geometry(model):
    model_id, adapter = model
    realized = adapter.evaluate({"knee_angle_l": 1.0, "knee_angle_r": 0.5})
    semantic = semantic_values(model_id, realized["realized_coordinates"], realized["positions"], adapter.frames)
    assert semantic["left_knee_flexion"] == pytest.approx(degrees(1))
    assert semantic["right_knee_flexion"] == pytest.approx(degrees(0.5))
    assert 50 < semantic["left_knee_shape_angle"] < 60
    assert abs(semantic["left_knee_flexion"] - semantic["left_knee_shape_angle"]) > 0.1
    assert "left_ankle_dorsiflexion" not in semantic
    assert "trunk_inclination" not in semantic
    assert PARAMETERS["left_ankle_dorsiflexion"].status == "locked"
    assert PARAMETERS["trunk_inclination"].status == "unsupported"
    assert proposal_groups(model_id, {"left_knee_flexion", "right_knee_shape_angle"}) == (
        ("knee_angle_l",), ("knee_angle_r",), ("knee_angle_l", "knee_angle_r"),
    )


@pytest.fixture(scope="module")
def fitted(tmp_path_factory):
    path = Path("data/poc/models") / MODEL_FILES["K1"]
    if not path.is_file():
        pytest.skip("Pinned K1 model is not installed")
    directory = tmp_path_factory.mktemp("s3-fit")
    adapter = OpenSimModel(path)
    record = adapter.forward_record([{"knee_angle_l": 0.4, "knee_angle_r": 0.3}] * 17,
                                    source_id="fixture")
    record.frame_indices += 93
    record.timestamps_s += 5
    record.valid[-2] = False
    record.source = {"kind": "video_estimate", "id": "fixture",
                     "provenance": {"case": {"person_id": 4, "case_id": "fixture"}}}
    record.coordinate_frame["name"] = "mediapipe_world"
    movement_path = directory / "motion.json"
    record.save(movement_path)
    person_dir = directory / "person"
    create_person_model(record, path, person_dir, 4)
    cache = export_fit(movement_path, person_dir, directory / "fits")
    cached_dir = Path(cache["movement_record"]).parent
    reconstruction, diagnostics = load_cached_fit(cached_dir, record, person_dir)
    return record, reconstruction, diagnostics, person_dir, cached_dir


def test_interpretation_replays_original_frames_and_withholds_unobserved_parameters(fitted):
    observation, reconstruction, diagnostics, person_dir, _ = fitted
    value = interpret(observation, reconstruction, diagnostics, person_dir, {"quality": QUALITY})
    assert value["timing"]["input"]["frame_indices"] == list(range(93, 110))
    assert value["timing"]["input"]["timestamps_s"] == observation.timestamps_s.tolist()
    assert value["units"]["landmarks"] == "m"
    payload = value["payload"]
    assert payload["positions"][-2] is None
    assert payload["native_coordinates"][-2] is None
    assert payload["fit_diagnostics"]["replay_error"][0] < 1e-8
    assert payload["parameters"]["left_knee_flexion"]["valid"][0]
    assert payload["parameters"]["left_knee_flexion"]["values"][-2] is None
    assert not any(payload["parameters"]["left_hip_flexion"]["valid"])
    assert not any(payload["parameters"]["left_ankle_dorsiflexion"]["valid"])
    assert not any(payload["parameters"]["trunk_inclination"]["valid"])
    assert set(payload["stability"]["trial_statuses"]) == {
        "positive_observation_offset", "negative_observation_offset", "alternate_initialization",
    }
    assert payload["stability"]["initial_coordinates_rad"]["knee_angle_l"] == pytest.approx(np.radians(10))


def test_interpretation_checks_fit_provenance_and_landmark_replay(fitted):
    observation, reconstruction, diagnostics, person_dir, cached_dir = fitted
    changed = deepcopy(observation)
    changed.positions[0, 0] += 0.01
    with pytest.raises(ValueError, match="identity or checksum"):
        load_cached_fit(cached_dir, changed, person_dir)
    changed = deepcopy(reconstruction)
    changed.positions[0, 0] += 0.01
    with pytest.raises(ValueError, match="replay landmark error"):
        interpret(observation, changed, diagnostics, person_dir, {})


def test_low_fit_residual_cannot_rescue_an_unstable_parameter(fitted, monkeypatch):
    observation, reconstruction, diagnostics, person_dir, _ = fitted
    solve_native = interpretation.solve_native

    def unstable_trial(*args, **kwargs):
        result = solve_native(*args, **kwargs)
        if kwargs["initial_coordinates"]:
            first = result["coordinates"][0]
            assert first is not None
            first["knee_angle_l"] += np.radians(20)
        return result

    monkeypatch.setattr(interpretation, "solve_native", unstable_trial)
    payload = interpret(observation, reconstruction, diagnostics, person_dir, {"quality": QUALITY})["payload"]
    assert payload["fit_diagnostics"]["residual_rms"][0] < QUALITY["routes"]["P1/K1"]["maximum_marker_rms"]
    assert payload["parameters"]["left_knee_flexion"]["values"][0] is None
    assert payload["parameters"]["left_knee_flexion"]["reasons"][0] == "parameter_unstable_under_declared_trials"
    assert payload["parameters"]["right_knee_flexion"]["valid"][0]


def test_missing_stability_policy_keeps_replay_without_supported_parameters(fitted):
    observation, reconstruction, diagnostics, person_dir, _ = fitted
    payload = interpret(observation, reconstruction, diagnostics, person_dir, {})["payload"]
    assert payload["positions"][0] is not None
    assert payload["parameters"]["left_knee_flexion"]["reasons"][0] == "parameter_stability_policy_missing"
