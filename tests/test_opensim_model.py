from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.features import extract_features
from motion_bulbulation.opensim_model import (K1_SHA256, K2_SHA256, MODEL_FILES, OpenSimModel,
    ensure_k1, ensure_model, export_forward, probe_constraints, compare_inventories)


@pytest.fixture(scope="module", params=["K1", "K2"])
def adapter(request):
    path = Path("data/poc/models") / MODEL_FILES[request.param]
    if not path.exists():
        pytest.skip("Run model-smoke once to acquire the pinned official asset")
    asset = ensure_model(path, request.param)
    return OpenSimModel(path, expected_sha256=asset["sha256"], asset=asset)


def test_asset_hash_rejects_changed_file(tmp_path):
    path = tmp_path / "changed.osim"
    path.write_text("changed")
    with pytest.raises(ValueError, match="pinned"):
        ensure_k1(path)
    with pytest.raises(ValueError, match="hash"):
        OpenSimModel(path)


def test_native_inventory_and_attached_stations(adapter):
    inventory = adapter.inventory()
    assert inventory["asset"]["sha256"] == {"K1": K1_SHA256, "K2": K2_SHA256}[adapter.asset["id"]]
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


def test_k2_asset_dispatch_rejects_corruption_and_wrong_model(tmp_path):
    path = tmp_path / "bad.osim"
    path.write_text("corrupt")
    with pytest.raises(ValueError, match="pinned"):
        ensure_model(path, "K2")
    assert path.read_text() == "corrupt"
    with pytest.raises(ValueError, match="Unknown"):
        ensure_model(path, "K3")
    k1 = Path("data/poc/models") / MODEL_FILES["K1"]
    if k1.exists():
        with pytest.raises(ValueError, match="K2.*pinned"):
            ensure_model(k1, "K2")


def test_k2_acquisition_checks_before_writing(tmp_path, monkeypatch):
    from io import BytesIO
    from motion_bulbulation import opensim_model
    calls = []
    def download(url, timeout):
        calls.append((url, timeout))
        return BytesIO(b"invalid model download")
    monkeypatch.setattr(opensim_model, "urlopen", download)
    path = tmp_path / "new.osim"
    with pytest.raises(ValueError, match="pinned size/hash"):
        ensure_model(path, "K2")
    assert not path.exists()
    assert calls == [(opensim_model.K2_URL, 60)]


def test_k2_inventory_differences_and_extended_range(tmp_path):
    import json
    from motion_bulbulation.movement import MovementRecord
    paths = {key: Path("data/poc/models") / value for key, value in MODEL_FILES.items()}
    if not all(p.exists() for p in paths.values()):
        pytest.skip("Pinned K1/K2 assets required")
    adapters = {}
    for key, path in paths.items():
        asset = ensure_model(path, key)
        adapters[key] = OpenSimModel(path, expected_sha256=asset["sha256"], asset=asset)
    difference = compare_inventories(adapters["K1"].inventory(), adapters["K2"].inventory())["differences"]
    assert difference["bodies"]["changes"] == difference["constraints"]["changes"] == {}
    assert set(difference["coordinates"]["changes"]) == {
        f"{name}_{side}" for name in ("knee_angle", "ankle_angle", "subtalar_angle", "mtp_angle", "pro_sup") for side in ("l", "r")}
    assert all(set(fields) == {"range"} for fields in difference["coordinates"]["changes"].values())
    assert set(difference["observation_mapping"]["changes"]) == {"left_knee", "right_knee"}
    assert all(set(fields) == {"body_local_position_m"} for fields in difference["observation_mapping"]["changes"].values())
    with pytest.raises(ValueError, match="range"):
        adapters["K1"].evaluate({"knee_angle_r": 2.3})
    assert adapters["K2"].evaluate({"knee_angle_r": 2.3})["constraints"]["passes"]
    out = tmp_path / "forward.json"
    export_forward(paths["K2"], Path("configs/k2-forward.json"), out, model_id="K2")
    record = MovementRecord.load(out)
    assert len(record.frame_indices) == 3
    assert record.source["id"] == "K2-forward"
    assert record.source["provenance"]["asset"]["sha256"] == K2_SHA256
    assert all(report["passes"] for report in record.extras["constraint_reports"])


def test_k2_cli_does_not_silently_use_k1_fitting(capsys):
    from motion_bulbulation.cli import main
    assert main(["create-person-model", "--body-model-id", "K2"]) != 0
    assert "only model-smoke and model-forward" in capsys.readouterr().err
