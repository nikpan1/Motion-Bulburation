from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from motion_bulbulation import p2_adapter as adapter
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.features import extract_features
from motion_bulbulation.movement import MovementRecord
from motion_bulbulation.p2_worker import synthetic_halpe_fixture


def coco():
    return synthetic_halpe_fixture(2)[:, :17].astype(float)


def descriptor():
    return {"case": {"case_id": "sample", "first_frame": 201, "last_frame": 202, "fps": 30},
            "options": dict(adapter.DEFAULT_OPTIONS), "adapter_revision": adapter.ADAPTER_REVISION}


def records():
    points = coco()
    mapped, support = adapter.coco_to_h36m(points)
    return adapter.build_records(points, mapped, support, descriptor(), ["selected"] * 2, {})


def test_mapping_locations_support_and_official_spine_channel():
    points = coco()
    points[:, 5, 2] = .2
    points[:, 11, 2] = .8
    mapped, support = adapter.coco_to_h36m(points)
    np.testing.assert_allclose(mapped[:, 0, :2], points[:, [11, 12], :2].mean(axis=1))
    np.testing.assert_allclose(mapped[:, 7, :2], points[:, [5, 6, 11, 12], :2].mean(axis=1))
    np.testing.assert_allclose(mapped[:, 10, :2], points[:, [1, 2], :2].mean(axis=1))
    np.testing.assert_allclose(mapped[:, 1], points[:, 12])
    np.testing.assert_allclose(mapped[:, 7, 2], .5)
    np.testing.assert_allclose(support[:, 7], .2)


def test_normalization_matches_documented_formula_and_ignores_zero_support():
    mapped, _ = adapter.coco_to_h36m(coco())
    mapped[:, 10] = [99999, 99999, 0]
    normalized, transform = adapter.normalize_sequence(mapped)
    assert transform["xmax_ymax"][0] < 1000
    expected = mapped.copy()
    expected[..., :2] = 2 * ((mapped[..., :2] - transform["square_origin_xy"]) / transform["scale_pixels"] - .5)
    np.testing.assert_array_equal(normalized, np.clip(expected, -1, 1).astype(np.float32))
    assert normalized.dtype == np.float32


@pytest.mark.parametrize("length,expected", [(1, [(0,1)]), (243, [(0,243)]), (244, [(0,243),(243,244)]), (486, [(0,243),(243,486)])])
def test_temporal_boundaries_without_padding(length, expected):
    assert adapter.temporal_windows(np.ones(length, bool), np.arange(length)) == expected


def test_windows_do_not_bridge_missing_or_frame_index_gaps():
    selected = np.array([True, True, False, True, True, True])
    indices = np.array([100, 101, 102, 103, 107, 108])
    assert adapter.temporal_windows(selected, indices) == [(0,2), (3,4), (4,6)]
    assert adapter.temporal_windows(np.zeros(4, bool), np.arange(4)) == []


def test_selection_preserves_reasons_and_rejects_ambiguity():
    person = coco()[0]
    partial = person.copy()
    partial[15, 2] = .1
    assert adapter.select_person(np.stack([partial, person]), (512,512), [0,0,1,1], .5) == (1,"selected",["incomplete_lower_body","eligible"])
    assert adapter.select_person(np.stack([person, person]), (512,512), [0,0,1,1], .5)[1] == "ambiguous"
    assert adapter.select_person(np.stack([person]), (512,512), [.8,0,1,1], .5) == (None,"no_eligible_person",["outside_roi"])
    assert adapter.select_person(np.empty((0,17,3)), (512,512), [0,0,1,1], .5) == (None,"missing",[])


def test_missing_frames_and_low_support_stay_invalid_with_finite_predictions(tmp_path):
    points = coco()
    points[0, 1, 2] = .1
    mapped, support = adapter.coco_to_h36m(points)
    points[1] = np.nan
    support[1] = np.nan
    native = mapped.copy()
    native[1] = np.nan
    world, image = adapter.build_records(points, native, support, descriptor(), ["selected","ambiguous"], {})
    assert np.isfinite(world.positions[0, 10]).all() and not world.valid[0, 10]
    assert not world.valid[1].any() and not image.valid[1].any()
    assert world.extras["derived_joints"][10] and not image.extras["derived_joints"][1]
    world.save(tmp_path / "record.json")
    restored = MovementRecord.load(tmp_path / "record.json")
    np.testing.assert_array_equal(restored.frame_indices, [201,202])
    np.testing.assert_allclose(restored.timestamps_s, np.array([201,202])/30)
    assert np.isnan(restored.positions[1]).all()
    assert not extract_features(restored).valid[1].any()


def test_native_units_allow_only_explicit_angular_diagnostics_and_reject_ik():
    from motion_bulbulation.opensim_ik import _points
    world, image = records()
    features = extract_features(world)
    assert features.valid[:, :2].all()
    assert not features.valid[:, 2].any()
    assert features.metadata["source_units"] == "model_normalized"
    with pytest.raises(ValueError, match="native meters"):
        _points(world)
    with pytest.raises(ValueError, match="image projections"):
        extract_features(image)
    world.metadata.pop("angular_diagnostic_only")
    with pytest.raises(ValueError, match="angular_diagnostic_only"):
        extract_features(world)


@pytest.mark.parametrize("field,value", [("units","m"), ("metadata",{"metric_ready":True,"uncertainty":"native"}), ("coordinate_frame",{"name":"camera","axes":"native","origin":"crop"})])
def test_native_units_cannot_be_silently_relabelled(field, value):
    world, _ = records()
    payload = world.to_dict()
    payload[field] = value
    with pytest.raises(ValueError, match="model_normalized|MotionBERT"):
        MovementRecord.from_dict(payload)


@pytest.fixture
def cached(tmp_path_factory, monkeypatch):
    directory = tmp_path_factory.mktemp("p2")
    root = directory / "source"
    root.mkdir()
    (root / "v.mp4").write_bytes(b"original video")
    case = {"case_id":"sample", "role":"query", "partition":"development", "video_path":"v.mp4",
            "video_sha256":adapter.sha256(root / "v.mp4"), "first_frame":201,"last_frame":202,"fps":30,"frame_count":2,
            "selection":{"method":"single_annotated_performer","roi_normalized_xyxy":[0,0,1,1]}}
    manifest = {"schema_version":1,"cases":[case],"selection_policy":{"reader":{"index_base":0,"end_inclusive":True}}}
    manifest["semantic_sha256"] = semantic_hash(manifest)
    manifest_path = directory / "manifest.json"
    adapter.write_json(manifest_path, manifest)
    asset_root = directory / "assets"
    asset_root.mkdir()
    assets = {}
    for name in ("yolo","checkpoint","source"):
        path = asset_root / name
        path.write_bytes(name.encode())
        assets[name] = {"path":str(path),"sha256":adapter.sha256(path)}
    def acquire(_):
        for value in assets.values():
            if adapter.sha256(Path(value["path"])) != value["sha256"]:
                raise ValueError("asset checksum mismatch")
        return assets
    def extract(archive, destination):
        target = destination / "configs/pose3d/MB_ft_h36m_global_lite.yaml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"verified config")
    monkeypatch.setattr(adapter, "acquire_assets", acquire)
    monkeypatch.setattr(adapter, "extract_source", extract)
    monkeypatch.setattr(adapter, "environment_identity", lambda _: {"python":"test","packages":{"torch":"test"}})
    calls = []
    def worker(command, **kwargs):
        calls.append(command)
        request = json.loads(Path(command[-1]).read_text())
        target = Path(request["directory"])
        desc = request["descriptor"]
        mapped, support = adapter.coco_to_h36m(coco())
        world, image = adapter.build_records(coco(), mapped, support, desc, ["selected"]*2, {})
        world.save(target / "world.json")
        image.save(target / "image.json")
        np.save(target / "native3d.npy", world.positions)
        np.save(target / "normalized-input.npy", mapped)
        (target / "overlay.jpg").write_bytes(b"overlay fixture")
        adapter.write_json(target / "native-detections.json", [])
        adapter.write_json(target / "transforms.json", {})
        adapter.write_json(target / "inference.json", {"descriptor_sha256":semantic_hash(desc),"yolo_seconds":1.,"lifting_seconds":.1,"worker_seconds":2.})
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(adapter.subprocess, "run", worker)
    python = directory / "python.exe"
    python.write_bytes(b"interpreter fixture")
    args = root, manifest_path, "sample", directory / "cache"
    kwargs = {"python":python,"asset_root":asset_root}
    return args, kwargs, calls, assets


def test_cache_hits_and_corrupted_native_recomputes(cached):
    args, kwargs, calls, _ = cached
    first = adapter.export_p2(*args, **kwargs)
    assert not first["cache_hit"]
    assert adapter.export_p2(*args, **kwargs)["cache_hit"]
    Path(first["native3d"]).write_bytes(b"corrupt")
    assert not adapter.export_p2(*args, **kwargs)["cache_hit"]
    assert len(calls) == 2


def test_cache_rejects_invalid_timing_even_with_updated_checksum(cached):
    args, kwargs, calls, _ = cached
    first = adapter.export_p2(*args, **kwargs)
    directory = Path(first["world_record"]).parent
    timing = json.loads((directory / "inference.json").read_text())
    timing["lifting_seconds"] = -1
    adapter.write_json(directory / "inference.json", timing)
    cache = json.loads((directory / "cache.json").read_text())
    cache["checksums"]["inference.json"] = adapter.sha256(directory / "inference.json")
    adapter.write_json(directory / "cache.json", cache)
    assert not adapter.export_p2(*args, **kwargs)["cache_hit"]
    assert len(calls) == 2


@pytest.mark.parametrize("asset", ["video","yolo","checkpoint","source"])
def test_input_assets_verified_before_cache_hits(cached, asset):
    args, kwargs, calls, assets = cached
    adapter.export_p2(*args, **kwargs)
    path = args[0] / "v.mp4" if asset == "video" else Path(assets[asset]["path"])
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum"):
        adapter.export_p2(*args, **kwargs)
    assert len(calls) == 1


def test_option_and_environment_changes_invalidate_cache(cached, monkeypatch):
    args, kwargs, calls, _ = cached
    first = adapter.export_p2(*args, **kwargs)
    changed = adapter.export_p2(*args, **kwargs, options={"keypoint_threshold":.7})
    assert first["cache_key"] != changed["cache_key"]
    monkeypatch.setattr(adapter,"environment_identity",lambda _: {"packages":{"torch":"changed"}})
    assert not adapter.export_p2(*args, **kwargs)["cache_hit"]
    assert len(calls) == 3


def test_descriptor_includes_configuration_mapping_roi_and_revision(cached):
    args, kwargs, _, _ = cached
    result = adapter.export_p2(*args, **kwargs)
    payload = json.loads((Path(result["world_record"]).parent / "cache.json").read_text())["descriptor"]
    for key in ("config_sha256","asset_sha256","implementation_sha256","adapter_revision","manifest_sha256"):
        changed = deepcopy(payload)
        changed[key] = "changed"
        assert semantic_hash(changed) != result["cache_key"]
    changed = deepcopy(payload)
    changed["case"]["selection"]["roi_normalized_xyxy"] = [0,0,.5,1]
    assert semantic_hash(changed) != result["cache_key"]


def test_held_out_is_rejected_before_worker(cached):
    args, kwargs, calls, _ = cached
    path = args[1]
    manifest = json.loads(path.read_text())
    manifest["cases"][0]["partition"] = "held_out"
    manifest.pop("semantic_sha256")
    manifest["semantic_sha256"] = semantic_hash(manifest)
    adapter.write_json(path, manifest)
    with pytest.raises(ValueError, match="Held-out"):
        adapter.export_p2(*args, **kwargs)
    assert not calls
