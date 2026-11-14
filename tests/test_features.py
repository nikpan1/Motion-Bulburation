from copy import deepcopy

import numpy as np
import pytest

from motion_bulbulation.features import FeatureRecord, export_features, extract_features
from motion_bulbulation.movement import MovementRecord


def synthetic_record():
    names = ("left_hip", "left_knee", "left_ankle", "right_hip", "right_knee", "right_ankle",
             "left_shoulder", "right_shoulder")
    poses = []
    for degrees in (0, 90, 60):
        angle = np.radians(degrees)
        left = np.array([[0, 1, 0], [0, 0, 0], [np.sin(angle), -np.cos(angle), 0]])
        poses.append(np.vstack((left, left + [2, 0, 0], [[0, 2, 0], [2, 2, 0]])))
    return MovementRecord(positions=poses, joint_names=names, timestamps_s=[1, 1.1, 1.2],
        frame_indices=[10, 11, 12], valid=np.ones((3, 8), bool), units="m",
        source={"kind": "synthetic", "id": "known-flexion", "provenance": {"angles_deg": [0, 90, 60]}},
        coordinate_frame={"name": "synthetic", "axes": "x right, y up, z forward", "origin": "test origin"})


def test_known_angles_and_unverified_trunk():
    features = extract_features(synthetic_record())
    np.testing.assert_allclose(features.values[:, :2], [[0, 0], [90, 90], [60, 60]], atol=1e-12)
    assert features.valid[:, :2].all()
    assert not features.valid[:, 2].any()
    assert set(features.reasons[:, 2]) == {"up_axis_unverified"}
    assert features.units == "deg"


@pytest.mark.parametrize("scale", [.001, 10, 1000])
def test_translation_and_scale_invariance(scale):
    original = synthetic_record()
    moved = deepcopy(original)
    moved.positions = moved.positions * scale + [7, -3, 2]
    np.testing.assert_allclose(extract_features(moved).values[:, :2],
                               extract_features(original).values[:, :2], atol=1e-9)


def test_invalid_and_degenerate_observations_are_distinct():
    record = synthetic_record()
    record.valid[0, record.joint_index("left_ankle")] = False
    record.positions[1, record.joint_index("right_hip")] = record.positions[1, record.joint_index("right_knee")]
    result = extract_features(record)
    assert result.reasons[0, 0] == "invalid_observation"
    assert result.reasons[1, 1] == "degenerate_segment"
    assert np.isnan(result.values[0, 0]) and np.isnan(result.values[1, 1])
    assert result.valid[0, 1] and result.valid[1, 0]


def test_missing_joint_does_not_invent_a_feature():
    record = synthetic_record()
    record.joint_names = tuple("unmapped" if name == "left_knee" else name for name in record.joint_names)
    result = extract_features(record)
    assert not result.valid[:, 0].any()
    assert set(result.reasons[:, 0]) == {"missing_joint"}
    assert result.valid[:, 1].all()


def test_trunk_requires_explicit_verified_axis():
    record = synthetic_record()
    record.metadata["up_axis"] = {"vector": [0, 1, 0], "verified": True, "source": "Synthetic fixture coordinate definition"}
    result = extract_features(record)
    np.testing.assert_allclose(result.values[:, 2], 0, atol=1e-12)
    record.metadata["up_axis"]["vector"] = [1, 1, 0]
    np.testing.assert_allclose(extract_features(record).values[:, 2], 45, atol=1e-12)
    record.metadata["up_axis"]["verified"] = False
    assert not extract_features(record).valid[:, 2].any()


def test_malformed_verified_axis_rejected():
    record = synthetic_record()
    record.metadata["up_axis"] = {"vector": [0, 0, 0], "verified": True, "source": "test"}
    with pytest.raises(ValueError, match="up_axis"):
        extract_features(record)


def test_roundtrip_retains_timing_masks_and_source(tmp_path):
    movement = synthetic_record()
    result = extract_features(movement)
    path = tmp_path / "features.json"
    result.save(path)
    loaded = FeatureRecord.load(path)
    np.testing.assert_array_equal(loaded.frame_indices, movement.frame_indices)
    np.testing.assert_array_equal(loaded.timestamps_s, movement.timestamps_s)
    np.testing.assert_allclose(loaded.values, result.values, equal_nan=True)
    assert loaded.to_dict() == result.to_dict()
    assert loaded.source == movement.source
    assert "NaN" not in path.read_text()
    assert loaded.metadata["movement_record_sha256"]


def test_projected_points_cannot_be_used_as_3d_features():
    movement = synthetic_record()
    movement.positions = movement.positions[:, :, :2]
    movement.coordinate_frame["name"] = "image"
    movement.units = "px"
    with pytest.raises(ValueError, match="3D"):
        extract_features(movement)


@pytest.mark.parametrize("mutation", ["time", "reason", "missing"])
def test_invalid_feature_records_rejected(mutation):
    payload = extract_features(synthetic_record()).to_dict()
    if mutation == "time":
        payload["timestamps_s"][1] = payload["timestamps_s"][0]
    elif mutation == "reason":
        payload["reasons"][0][2] = ""
    else:
        payload["values"][0][2] = 0
    with pytest.raises(ValueError):
        FeatureRecord.from_dict(payload)


def test_export_keeps_source_and_rejects_overwrite(tmp_path):
    source = tmp_path / "movement.json"
    synthetic_record().save(source)
    summary = export_features(source, tmp_path / "features.json")
    assert summary["valid_frames"]["left_knee_flexion"] == 3
    with pytest.raises(ValueError, match="overwrite"):
        export_features(source, source)
