import copy
import json

import numpy as np
import pytest

from motion_bulbulation.movement import MovementRecord


@pytest.fixture
def record_fields():
    return dict(positions=np.array([[[1., 2., 3.], [4., 5., 6.]],
                                    [[2., 3., 4.], [np.nan, np.nan, np.nan]]]),
                joint_names=("left_hip", "left_knee"), timestamps_s=np.array([1., 1.1]),
                frame_indices=np.array([30, 33]), valid=np.array([[True, True], [True, False]]),
                source={"kind": "synthetic", "id": "fixture", "provenance": {"generator": "unit-test"}},
                coordinate_frame={"name": "synthetic", "axes": "right-handed XYZ", "origin": "fixture origin"},
                units="m", confidence=np.array([[.9, .8], [.7, np.nan]]),
                confidence_meaning="Synthetic confidence, not comparable with model confidence",
                extras={"native_fourth_component": [[1, 1], [1, 1]]})


def test_roundtrip_preserves_values_missing_mask_and_source(record_fields, tmp_path):
    record = MovementRecord(**record_fields)
    path = tmp_path / "record.json"
    record.save(path)
    assert "NaN" not in path.read_text()
    assert json.loads(path.read_text())["positions"][1][1] == [None, None, None]
    restored = MovementRecord.load(path)
    np.testing.assert_equal(record.positions, restored.positions)
    np.testing.assert_equal(record.valid, restored.valid)
    np.testing.assert_equal(record.frame_indices, restored.frame_indices)
    np.testing.assert_equal(record.confidence, restored.confidence)
    assert restored.source == record.source
    assert restored.extras == record.extras
    assert restored.joint_index("left_knee") == 1


@pytest.mark.parametrize("change", [
    {"positions": np.ones((2, 2))},
    {"joint_names": ("same", "same")},
    {"timestamps_s": [1., 1.]},
    {"frame_indices": [30., 33.]},
    {"frame_indices": [33, 30]},
    {"valid": [[1, 1], [1, 0]]},
    {"valid": np.ones((2, 2), dtype=bool)},
    {"units": "unknown"},
    {"coordinate_frame": {"name": "unknown", "axes": "XYZ", "origin": "zero"}},
    {"source": {"kind": "synthetic", "id": "fixture", "provenance": {}}},
    {"confidence_meaning": ""},
    {"confidence": np.ones((2, 3))},
])
def test_reject_invalid_records(record_fields, change):
    with pytest.raises(ValueError):
        MovementRecord(**{**record_fields, **change})


def test_native_diagnostics_require_explicit_uncertainty(record_fields):
    fields = {**record_fields, "units": "dataset_native", "coordinate_frame": {
        "name": "dataset_native", "axes": "Unverified raw dataset axes", "origin": "Unverified dataset origin"}}
    with pytest.raises(ValueError, match="uncertainty"):
        MovementRecord(**fields)
    record = MovementRecord(**fields, metadata={"metric_ready": False, "uncertainty": ["Stored scale unverified"]})
    assert record.units == "dataset_native"
    assert record.to_dict()["metadata"]["metric_ready"] is False


def test_2d_and_finite_invalid_points_are_preserved(record_fields):
    fields = copy.deepcopy(record_fields)
    fields.update(positions=np.ones((2, 2, 2)), units="px",
                  coordinate_frame={"name": "image", "axes": "x right, y down", "origin": "top-left pixel"})
    record = MovementRecord(**fields)
    restored = MovementRecord.from_dict(record.to_dict())
    assert not restored.valid[1, 1]
    np.testing.assert_equal(restored.positions[1, 1], [1, 1])


def test_mutation_is_revalidated_before_serialization(record_fields):
    record = MovementRecord(**record_fields)
    record.positions[0, 0, 0] = np.inf
    with pytest.raises(ValueError, match="finite"):
        record.to_dict()
