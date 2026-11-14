from copy import deepcopy
import json

import numpy as np
import pytest

from motion_bulbulation.alignment import align_linear, export_linear, paired_differences, resample_features
from motion_bulbulation.features import FeatureRecord


def feature_record():
    values = np.column_stack(([0, 20, 60, 20, 0], np.full(5, np.nan)))
    valid = np.isfinite(values)
    return FeatureRecord(values=values, valid=valid,
        reasons=np.where(valid, "", "up_axis_unverified"),
        feature_names=("left_knee_flexion", "trunk_inclination"),
        timestamps_s=np.arange(5) / 2 + 1, frame_indices=np.arange(10, 15),
        source={"kind": "synthetic", "id": "linear-alignment", "provenance": {"fixture": "known-progress"}})


def test_self_alignment_and_optional_missing_feature():
    record = feature_record()
    result = align_linear(record, record)
    diagnostics = result["differences"]["diagnostics"]
    assert diagnostics["left_knee_flexion"] == {"valid_pairs": 101, "coverage": 1, "rmse_deg": 0}
    assert diagnostics["trunk_inclination"]["valid_pairs"] == 0
    assert diagnostics["trunk_inclination"]["rmse_deg"] is None
    assert result["pairs"][0] == [0, 0] and result["pairs"][-1] == [100, 100]


def test_time_stretch_retains_original_duration_and_times():
    reference = feature_record()
    query = deepcopy(reference)
    query.timestamps_s = (reference.timestamps_s - 1) * 3 + 10
    result = align_linear(query, reference)
    assert result["query"]["duration_s"] == 6
    assert result["reference"]["duration_s"] == 2
    assert result["query"]["mapping"]["timestamps_s"][0] == 10
    assert result["query"]["mapping"]["timestamps_s"][-1] == 16
    assert result["differences"]["diagnostics"]["left_knee_flexion"]["rmse_deg"] < 1e-12


def test_original_frame_brackets_and_weights():
    result = resample_features(feature_record(), 9)
    mapping = result["mapping"]
    assert mapping["left_frame_indices"][0] == mapping["right_frame_indices"][0] == 10
    assert mapping["left_frame_indices"][1] == 10 and mapping["right_frame_indices"][1] == 11
    assert mapping["right_weights"][1] == .5
    assert mapping["frame_positions"][1] == 10.5
    assert mapping["timestamps_s"][1] == 1.25
    assert result["values"][1][0] == 10
    assert mapping["left_frame_indices"][-1] == mapping["right_frame_indices"][-1] == 14


def test_missing_observation_is_not_interpolated_across():
    record = feature_record()
    record.values[2, 0] = np.nan
    record.valid[2, 0] = False
    record.reasons[2, 0] = "invalid_observation"
    result = resample_features(record, 9)
    assert [row[0] for row in result["valid"]] == [True, True, True, False, False, False, True, True, True]
    assert result["reasons"][4][0] == "source:invalid_observation"


def test_missing_original_frame_is_not_bridged():
    record = feature_record()
    record.frame_indices = np.array([10, 11, 13, 14, 15])
    result = resample_features(record, 9)
    assert result["reasons"][3][0] == "missing_frame_gap"
    assert result["mapping"]["left_frame_indices"][3] == 11
    assert result["mapping"]["right_frame_indices"][3] == 13
    assert result["valid"][2][0] and result["valid"][4][0]


def test_difference_sign_and_feature_name_matching():
    query, reference = feature_record(), feature_record()
    query.values[:, 0] += 5
    reference.values = reference.values[:, ::-1]
    reference.valid = reference.valid[:, ::-1]
    reference.reasons = reference.reasons[:, ::-1]
    reference.feature_names = reference.feature_names[::-1]
    result = align_linear(query, reference, 9)
    assert all(row[0] == 5 for row in result["differences"]["values"])
    assert result["differences"]["definition"] == "query minus reference"


@pytest.mark.parametrize("samples", [1, 0, True, 2.5])
def test_invalid_grid_rejected(samples):
    with pytest.raises(ValueError, match="sample count"):
        resample_features(feature_record(), samples)


def test_insufficient_or_entirely_missing_input_rejected():
    record = feature_record()
    one = FeatureRecord(values=record.values[:1], valid=record.valid[:1], reasons=record.reasons[:1],
        feature_names=record.feature_names, timestamps_s=record.timestamps_s[:1], frame_indices=record.frame_indices[:1], source=record.source)
    with pytest.raises(ValueError, match="at least two"):
        align_linear(one, record)
    record.values[:] = np.nan
    record.valid[:] = False
    record.reasons[:] = "invalid_observation"
    with pytest.raises(ValueError, match="no jointly valid"):
        align_linear(record, record)


def test_invalid_pair_indices_rejected():
    series = resample_features(feature_record(), 9)
    with pytest.raises(ValueError, match="exceeds"):
        paired_differences(series, series, [[0, 9]])


def test_serialized_export_preserves_source_hash_and_inputs(tmp_path):
    path = tmp_path / "features.json"
    output = tmp_path / "alignment.json"
    feature_record().save(path)
    summary = export_linear(path, path, output, 9)
    result = json.loads(output.read_text())
    assert summary["samples"] == 9
    assert result["query"]["source_feature_sha256"] == result["reference"]["source_feature_sha256"]
    assert "NaN" not in output.read_text()
    with pytest.raises(ValueError, match="overwrite"):
        export_linear(path, path, path)
