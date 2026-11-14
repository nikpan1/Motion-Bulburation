from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.features import extract_features
from motion_bulbulation.opensim_model import K1_SHA256, OpenSimModel, ensure_k1, export_forward, probe_constraints


@pytest.fixture(scope="module")
def adapter():
    path = Path("data/poc/models/Rajagopal2016.osim")
    if not path.exists():
        pytest.skip("Run model-smoke once to acquire the pinned official asset")
    return OpenSimModel(path)


def test_asset_hash_rejects_changed_file(tmp_path):
    path = tmp_path / "changed.osim"
    path.write_text("changed")
    with pytest.raises(ValueError, match="pinned"):
        ensure_k1(path)
    with pytest.raises(ValueError, match="hash"):
        OpenSimModel(path)


def test_native_inventory_and_attached_stations(adapter):
    inventory = adapter.inventory()
    assert inventory["asset"]["sha256"] == K1_SHA256
    assert len(inventory["bodies"]) == 22
    assert len(inventory["coordinates"]) == 39
    assert len(inventory["constraints"]) == 2
    assert all(c["enforced"] for c in inventory["constraints"])
    for station in inventory["observation_mapping"].values():
        assert np.isfinite(station["body_local_position_m"]).all()
        assert np.linalg.norm(station["body_local_position_m"]) < 2
    assert inventory["observation_mapping"]["left_knee"]["body"] == "femur_l"
    assert inventory["observation_mapping"]["left_ankle"]["body"] == "tibia_l"


def test_forward_native_and_geometric_angles_are_distinct(adapter):
    record = adapter.forward_record([{}, {"knee_angle_r": 1., "knee_angle_l": 1.}])
    features = extract_features(record)
    np.testing.assert_allclose(features.values[:, 0], features.values[:, 1], atol=1e-8)
    assert 0 < features.values[0, 0] < 2
    assert 50 < features.values[1, 0] < 60
    assert not np.isclose(features.values[1, 0], np.degrees(1), atol=.1)
    assert record.units == "m"
    assert record.extras["coordinate_units"]["knee_angle_r"] == "rad"
    assert record.extras["coordinate_units"]["pelvis_ty"] == "m"
    assert all(report["passes"] for report in record.extras["constraint_reports"])
    assert set(record.extras["constraint_reports"][0]["range_checks_omitted"]) == {"knee_angle_l_beta", "knee_angle_r_beta"}


def test_body_station_rigidity_and_native_knee_translation(adapter):
    record = adapter.forward_record([{}, {"knee_angle_l": 1.}])
    hip, knee, ankle = [record.joint_index("left_" + name) for name in ("hip", "knee", "ankle")]
    upper = np.linalg.norm(record.positions[:, hip] - record.positions[:, knee], axis=1)
    lower = np.linalg.norm(record.positions[:, ankle] - record.positions[:, knee], axis=1)
    np.testing.assert_allclose(upper[0], upper[1], atol=1e-10)
    assert abs(lower[0] - lower[1]) > 1e-4


def test_range_lock_and_coupling_api_behavior(adapter):
    probes = probe_constraints(adapter)
    unchecked, clamped, unclamped = probes["range_cases"]
    assert unchecked["realized_rad"] == unchecked["requested_rad"]
    assert clamped["realized_rad"] < clamped["requested_rad"] - .1
    assert unclamped["realized_rad"] == pytest.approx(unclamped["requested_rad"], abs=1e-7)
    assert probes["locked_case"]["realized_rad"] == 0
    coupling = probes["coupling_case"]
    assert coupling["dependent_before_assembly_rad"] == 0
    assert coupling["dependent_after_assembly_rad"] == pytest.approx(1., abs=1e-7)


@pytest.mark.parametrize("configuration,reason", [
    ({"knee_angle_r": 3.}, "range"), ({"subtalar_angle_r": .1}, "locked"),
    ({"knee_angle_r_beta": .1}, "dependent"), ({"absent": 0.}, "Unknown"),
    ({"knee_angle_r": float("nan")}, "finite"), ({"knee_angle_r": True}, "finite")])
def test_invalid_requests_are_not_silently_projected(adapter, configuration, reason):
    with pytest.raises(ValueError, match=reason):
        adapter.evaluate(configuration)


def test_forward_starts_from_same_initial_state(adapter):
    before = adapter.evaluate({})
    adapter.evaluate({"knee_angle_r": .7})
    after = adapter.evaluate({})
    np.testing.assert_allclose(before["positions"], after["positions"], atol=1e-12)


@pytest.mark.parametrize("target", ["model", "configurations"])
def test_forward_export_cannot_overwrite_inputs(tmp_path, target):
    model, configurations = tmp_path / "model.osim", tmp_path / "poses.json"
    with pytest.raises(ValueError, match="overwrite"):
        export_forward(model, configurations, model if target == "model" else configurations)
