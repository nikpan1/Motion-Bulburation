import json

import numpy as np
import pytest

from motion_bulbulation.alignment import align_linear
from motion_bulbulation.dtw import DtwFailure, align_dtw, export_dtw
from motion_bulbulation.features import FeatureRecord


def record(warp=False, n=51):
    time = np.linspace(0, 1, n)
    phase = time ** 1.5 if warp else time
    knee = 60 * np.sin(np.pi * phase)
    values = np.column_stack((knee, knee * .9, np.full(n, np.nan)))
    valid = np.isfinite(values)
    return FeatureRecord(values=values, valid=valid, reasons=np.where(valid, "", "up_axis_unverified"),
        feature_names=("left_knee_flexion", "right_knee_flexion", "trunk_inclination"),
        timestamps_s=time + 1, frame_indices=np.arange(n) + 30,
        source={"kind": "synthetic", "id": "warped" if warp else "reference", "provenance": {"phase_power": 1.5 if warp else 1}})


def test_identity_and_optional_invalid_trunk():
    source = record()
    result = align_dtw(source, source, 51, 5)
    assert result["pairs"] == [[i, i] for i in range(51)]
    assert result["path_diagnostics"]["total_cost_deg2"] == 0
    assert result["differences"]["diagnostics"]["trunk_inclination"]["valid_pairs"] == 0
    assert result["cost_features"] == ["left_knee_flexion", "right_knee_flexion"]


def test_known_time_warp_and_bounded_monotonic_path():
    query, reference = record(True), record()
    result = align_dtw(query, reference, 51, 10)
    linear = align_linear(query, reference, 51)
    dtw_error = result["differences"]["diagnostics"]["left_knee_flexion"]["rmse_deg"]
    linear_error = linear["differences"]["diagnostics"]["left_knee_flexion"]["rmse_deg"]
    assert dtw_error < linear_error * .3
    path = np.array(result["pairs"])
    assert path[0].tolist() == [0, 0] and path[-1].tolist() == [50, 50]
    assert np.max(np.abs(path[:, 0] - path[:, 1])) <= 10
    assert all(tuple(step) in ((1, 1), (1, 0), (0, 1)) for step in np.diff(path, axis=0))
    assert result["path_diagnostics"]["off_diagonal_pairs"] > 0
    assert len(result["matched_frames"]) == len(path)
    assert result["matched_frames"][0]["query_frame_position"] == 30


def test_zero_radius_and_deterministic_diagonal_ties():
    query, reference = record(True), record()
    result = align_dtw(query, reference, 51, 0)
    assert result["pairs"] == [[i, i] for i in range(51)]
    query.values[:, :2] = 0
    reference.values[:, :2] = 0
    tied = align_dtw(query, reference, 51, 10)
    assert tied["pairs"] == [[i, i] for i in range(51)]
    assert tied == align_dtw(query, reference, 51, 10)


def test_invalid_row_cannot_be_jumped_even_above_coverage_minimum():
    query = record()
    query.values[25, 0] = np.nan
    query.valid[25, 0] = False
    query.reasons[25, 0] = "invalid_observation"
    with pytest.raises(DtwFailure) as error:
        align_dtw(query, record(), 51, 10)
    assert error.value.code == "no_admissible_path"
    assert error.value.details["coverage"]["query_original"] > .8


def test_missing_original_frame_gap_has_no_path():
    query = record()
    query.frame_indices[26:] += 1
    with pytest.raises(DtwFailure) as error:
        align_dtw(query, record(), 101, 10)
    assert error.value.code == "no_admissible_path"


@pytest.mark.parametrize("gap", ["observation", "frame"])
def test_native_gaps_hidden_by_coarser_grid_still_fail(gap):
    query = record(n=201)
    if gap == "observation":
        query.values[1, 0] = np.nan
        query.valid[1, 0] = False
        query.reasons[1, 0] = "invalid_observation"
    else:
        query.frame_indices[1:] += 1
    with pytest.raises(DtwFailure) as error:
        align_dtw(query, record(n=201), 101, 10)
    assert error.value.code == "no_admissible_path"
    assert error.value.details["coverage"]["query_resampled"] == 1


def test_low_coverage_has_explicit_failure():
    query = record()
    query.values[:20, :2] = np.nan
    query.valid[:20, :2] = False
    query.reasons[:20, :2] = "invalid_observation"
    with pytest.raises(DtwFailure) as error:
        align_dtw(query, record(), 51, 10)
    assert error.value.code == "insufficient_observations"


def test_single_feature_policy_requires_explicit_selection():
    query = record()
    query.values[:, 1] = np.nan
    query.valid[:, 1] = False
    query.reasons[:, 1] = "missing_joint"
    with pytest.raises(DtwFailure):
        align_dtw(query, record(), 51, 10)
    result = align_dtw(query, record(), 51, 10, cost_features=("left_knee_flexion",))
    assert result["cost_features"] == ["left_knee_flexion"]
    assert result["differences"]["diagnostics"]["right_knee_flexion"]["valid_pairs"] == 0


@pytest.mark.parametrize("radius", [-1, 51, 1.5, True])
def test_invalid_band_rejected(radius):
    with pytest.raises(ValueError, match="radius"):
        align_dtw(record(), record(), 51, radius)


def test_missing_cost_feature_rejected():
    query = record()
    query.feature_names = ("different_feature", *query.feature_names[1:])
    with pytest.raises(DtwFailure) as error:
        align_dtw(query, record(), 51, 10)
    assert error.value.code == "missing_cost_feature"


def test_export_failure_has_no_fabricated_score(tmp_path):
    query, reference = record(), record()
    query.valid[25, :2] = False
    query.values[25, :2] = np.nan
    query.reasons[25, :2] = "invalid_observation"
    q, r, out = tmp_path / "query.json", tmp_path / "reference.json", tmp_path / "alignment.json"
    query.save(q)
    reference.save(r)
    summary = export_dtw(q, r, out, 51, 10)
    saved = json.loads(out.read_text())
    assert summary["status"] == "failed"
    assert saved["failure"]["code"] == "no_admissible_path"
    assert "path_diagnostics" not in saved and "differences" not in saved
    assert saved["query_feature_sha256"]
