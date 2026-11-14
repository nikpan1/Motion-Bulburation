from copy import deepcopy
import json
from pathlib import Path
import shutil

import numpy as np
import pytest

from motion_bulbulation.features import extract_features
from motion_bulbulation.opensim_model import OpenSimModel
from motion_bulbulation.opensim_ik import (create_person_model, export_fit, fit_record,
    load_person_model, orient_observations, synthetic_recovery, _points)


@pytest.fixture(scope="module")
def ik_fixture(tmp_path_factory):
    model = Path("data/poc/models/Rajagopal2016.osim")
    if not model.exists():
        pytest.skip("Acquire the official asset with model-smoke")
    directory = tmp_path_factory.mktemp("ik")
    adapter = OpenSimModel(model)
    configurations = [{"hip_flexion_l": .3, "hip_flexion_r": .3,
                       "knee_angle_l": .5 + i / 100, "knee_angle_r": .5 + i / 100} for i in range(35)]
    record = adapter.forward_record(configurations, source_id="synthetic-camera-fixture")
    record.source = {"kind": "video_estimate", "id": "synthetic-camera-fixture",
                     "provenance": {"case": {"person_id": 4}, "synthetic_fixture": True}}
    record.metadata["up_axis"] = {"verified": False}
    r1 = directory / "r1"
    person = create_person_model(record, model, r1, 4)
    return model, directory, record, r1, person


def test_synthetic_native_recovery_and_local_rank(ik_fixture):
    model, directory, *_ = ik_fixture
    result = synthetic_recovery(model, directory / "recovery.json")
    assert result["passes"]
    assert result["jacobian_rank_at_tested_pose"] == 14
    assert max(result["native_coordinate_errors"].values()) < 1e-3
    assert max(result["marker_rms_m"]) < 1e-4


def test_person_scale_is_frozen_and_reference_calibration_rejected(ik_fixture):
    model, directory, record, r1, person = ik_fixture
    assert person["descriptor"]["uniform_scale"] == pytest.approx(1., abs=1e-10)
    assert person["descriptor"]["calibration_frames"] == list(range(15))
    assert not person["mass_note"]["person_mass_measured"]
    assert create_person_model(record, model, r1, 4)["semantic_sha256"] == person["semantic_sha256"]
    changed = deepcopy(record); changed.positions[0] += .001
    with pytest.raises(ValueError, match="different frozen"):
        create_person_model(changed, model, r1, 4)
    changed.source["kind"] = "reference"
    with pytest.raises(ValueError, match="reference"):
        create_person_model(changed, model, directory / "bad", 4)


def test_k2_reuses_input_calibration_policy_without_changing_k1(ik_fixture):
    from motion_bulbulation.opensim_model import K2_SHA256
    model, directory, record, r1, original = ik_fixture
    k2_model = model.with_name("RajagopalLaiUhlrich2023.osim")
    if not k2_model.exists():
        pytest.skip("Pinned K2 asset required")
    person = create_person_model(record, k2_model, directory / "k2", 4, model_id="K2")
    assert person["descriptor"]["base_asset"]["sha256"] == K2_SHA256
    assert person["asset"]["id"] == "R1-person-4-K2"
    for key in ("calibration_observation_sha256", "calibration_frames", "calibration_policy", "free_coordinates", "solver_options", "coordinate_policy"):
        assert person["descriptor"][key] == original["descriptor"][key]
    assert person["descriptor"]["uniform_scale"] != original["descriptor"]["uniform_scale"]
    fitted, diagnostics = fit_record(record, directory / "k2")
    assert diagnostics["accepted_frames"] == len(record.frame_indices)
    assert diagnostics["body_local_geometry_sha256_before"] == diagnostics["body_local_geometry_sha256_after"]
    assert fitted.source["provenance"]["person_model_sha256"] == person["semantic_sha256"]
    assert create_person_model(record, model, r1, 4) == original
    assert load_person_model(r1)[0] == original


def test_fit_preserves_missing_frame_and_body_geometry(ik_fixture):
    _, _, record, r1, person = ik_fixture
    changed = deepcopy(record); changed.valid[20, :] = False
    fitted, diagnostics = fit_record(changed, r1)
    assert not fitted.valid[20].any()
    assert np.isnan(fitted.positions[20]).all()
    assert diagnostics["statuses"][20] == "invalid_input_observations"
    assert diagnostics["accepted_frames"] == 34
    np.testing.assert_array_equal(fitted.frame_indices, changed.frame_indices)
    np.testing.assert_array_equal(fitted.timestamps_s, changed.timestamps_s)
    assert diagnostics["scaled_model_sha256"] == person["model_sha256"]
    assert diagnostics["body_local_geometry_sha256_before"] == diagnostics["body_local_geometry_sha256_after"]
    features = extract_features(fitted)
    assert not features.valid[:, 2].any()
    assert not features.valid[20].any()


def test_insufficient_input_coverage_withholds_entire_case(ik_fixture):
    _, _, record, r1, _ = ik_fixture
    changed = deepcopy(record); changed.valid[:10] = False
    fitted, diagnostics = fit_record(changed, r1)
    assert not fitted.valid.any()
    assert diagnostics["accepted_frames"] == 0
    assert all(status.startswith("preparation_failure") for status in diagnostics["statuses"])


def test_case_rotation_is_fixed_and_angle_preserving(ik_fixture):
    _, _, record, r1, _ = ik_fixture
    _, adapter = load_person_model(r1)
    points, valid = _points(record)
    transformed, transform = orient_observations(record, points, valid, adapter, 15)
    basis = np.array(transform["input_to_model_rotation"])
    assert basis.shape == (3, 3)
    np.testing.assert_allclose(basis.T @ basis, np.eye(3), atol=1e-12)
    assert np.linalg.det(basis) == pytest.approx(1.)
    changed = deepcopy(record); changed.positions = transformed
    np.testing.assert_allclose(extract_features(changed).values[:, :2], extract_features(record).values[:, :2], atol=1e-10)
    assert transform["gravity_verified"] is False


def test_changed_model_hash_and_wrong_person_rejected(ik_fixture):
    _, directory, record, r1, _ = ik_fixture
    copy = directory / "changed-r1"; shutil.copytree(r1, copy)
    with (copy / "scaled.osim").open("a") as stream:
        stream.write("\n")
    with pytest.raises(ValueError, match="hash"):
        load_person_model(copy)
    changed = deepcopy(record); changed.source["provenance"]["case"]["person_id"] = 5
    with pytest.raises(ValueError, match="person"):
        fit_record(changed, r1)


def test_real_solver_cache_reuse_and_malformed_entry_recovery(ik_fixture):
    _, directory, record, r1, _ = ik_fixture
    source = directory / "observations.json"; record.save(source)
    first = export_fit(source, r1, directory / "fits")
    assert first["accepted_frames"] == 35 and not first["cache_hit"]
    second = export_fit(source, r1, directory / "fits")
    assert second["cache_hit"] and second["cache_key"] == first["cache_key"]
    cache = Path(first["movement_record"]).parent / "cache.json"
    cache.write_text("{broken", encoding="utf-8")
    repaired = export_fit(source, r1, directory / "fits")
    assert not repaired["cache_hit"] and repaired["accepted_frames"] == 35
    entry = json.loads(cache.read_text(encoding="utf-8")); entry.pop("summary")
    cache.write_text(json.dumps(entry), encoding="utf-8")
    assert not export_fit(source, r1, directory / "fits")["cache_hit"]


def test_unfit_observation_does_not_become_valid_geometry(ik_fixture):
    _, _, record, r1, _ = ik_fixture
    changed = deepcopy(record)
    changed.positions[25, changed.joint_index("left_ankle"), 0] += 2.0
    fitted, diagnostics = fit_record(changed, r1)
    assert not fitted.valid[25].any()
    assert np.isnan(fitted.positions[25]).all()
    assert diagnostics["statuses"][25] in ("residual_threshold_exceeded", "model_constraint_failure")
    assert diagnostics["native_coordinates"][25] is not None
