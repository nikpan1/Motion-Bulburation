from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.full_body_ik import (
    LANDMARK_SOURCES, REVISION, fit_full_body, interpret_full_body, load_full_body_model,
)
from motion_bulbulation.opensim_ik import create_person_model, load_person_model
from motion_bulbulation.opensim_model import MODEL_FILES, OpenSimModel


@pytest.fixture(scope="module")
def fixture(tmp_path_factory):
    path = Path("data/poc/models") / MODEL_FILES["K1"]
    if not path.is_file():
        pytest.skip("Pinned K1 OpenSim asset is unavailable")
    protocol = {"parameters": {"full_body_fit": REVISION}}
    directory = tmp_path_factory.mktemp("full-body-person")
    base = OpenSimModel(path)
    n = 20
    original = base.forward_record([{}] * n, source_id="person-1")
    original.source = {"kind": "video_estimate", "id": "person-1",
                       "provenance": {"case": {"case_id": "person-1", "person_id": 1}}}
    original.coordinate_frame["name"] = "mediapipe_world"
    create_person_model(original, path, directory, 1)
    stored_model = (directory / "scaled.osim").read_bytes()
    initial, adapter = load_full_body_model(directory, "P1")
    trajectory = [{"arm_flex_l": angle, "arm_flex_r": angle / 2,
                   "elbow_flex_l": angle + 0.2, "elbow_flex_r": angle + 0.1,
                   "ankle_angle_l": angle / 4, "lumbar_extension": -angle / 4}
                  for angle in np.linspace(0.1, 0.8, n)]
    pose = adapter.forward_record(trajectory, source_id="person-1")
    joints = []
    positions = []
    for name, track in zip(pose.joint_names, pose.positions.transpose(1, 0, 2)):
        for visual in LANDMARK_SOURCES.get(name, (name,)):
            joints.append(visual)
            positions.append(track)
    pose.positions = np.stack(positions, axis=1)
    pose.joint_names = tuple(joints)
    pose.valid = np.ones(pose.positions.shape[:2], dtype=bool)
    pose.confidence = None
    pose.source = original.source
    pose.coordinate_frame["name"] = "mediapipe_world"
    pose.frame_indices += 201
    pose.timestamps_s += 5
    # Keep a partial wrist and preserve the original model's timing at this frame.
    pose.valid[-2, pose.joint_index("left_wrist")] = False
    fit, diagnostics = fit_full_body(pose, directory, protocol)
    return pose, fit, diagnostics, directory, protocol, stored_model, initial


def test_whole_body_fit_replays_dynamic_arms_and_partial_support(fixture):
    pose, fit, diagnostics, directory, protocol, stored_model, original_person = fixture
    record = interpret_full_body(pose, fit, diagnostics, directory, protocol)
    assert record["status"] == "ok"
    payload = record["payload"]
    assert record["timing"]["input"]["frame_indices"] == pose.frame_indices.tolist()
    assert record["timing"]["input"]["timestamps_s"] == pose.timestamps_s.tolist()
    assert payload["fit_diagnostics"]["replay_error"][0] < 1e-5
    assert len(payload["joint_names"]) == 18
    coordinates = payload["full_body_fit"]["coordinates"]
    for name in ("arm_flex_l", "arm_flex_r", "elbow_flex_l", "elbow_flex_r"):
        values = [value for value, supported in zip(coordinates[name]["values"], coordinates[name]["support"]) if supported]
        assert len(values) >= 15
        assert np.ptp(values) > 0.15
    assert not coordinates["elbow_flex_l"]["support"][-2]
    assert coordinates["elbow_flex_l"]["reasons"][-2] == "required_landmark_missing"
    assert coordinates["elbow_flex_l"]["values"][-2] == 0
    support = payload["full_body_fit"]["segment_support"]
    assert support["left_upper_arm"][-2] == "partially_constrained"
    assert support["left_hand"][-2] == "assumed"
    assert support["head"] == ["assumed"] * len(fit.frame_indices)
    assert (directory / "scaled.osim").read_bytes() == stored_model
    frozen, adapter = load_person_model(directory)
    assert frozen["semantic_sha256"] == original_person["semantic_sha256"]
    assert adapter.coordinates["arm_flex_l"].getDefaultLocked()


def test_whole_body_fit_rejects_a_reconstruction_with_tampered_landmarks(fixture):
    pose, fit, diagnostics, directory, protocol, *_ = fixture
    changed = deepcopy(fit)
    changed.positions[0, 0] += 0.01
    with pytest.raises(ValueError, match="landmark replay"):
        interpret_full_body(pose, changed, diagnostics, directory, protocol)
