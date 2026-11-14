from copy import deepcopy
import json
from types import SimpleNamespace

import numpy as np
import pytest

from motion_bulbulation import pose_adapter as adapter
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.movement import MovementRecord


def pose(x=.5, y=.5):
    return [SimpleNamespace(x=x, y=y) for _ in range(33)]


def test_selection_never_picks_arbitrary_person():
    assert adapter.select_pose([], [0, 0, 1, 1]) == (None, "missing_or_outside_roi")
    assert adapter.select_pose([pose(), pose()], [0, 0, 1, 1]) == (None, "ambiguous")
    assert adapter.select_pose([pose(.8), pose(.2)], [0, 0, .4, 1]) == (1, "selected")


@pytest.mark.parametrize("roi", [[0, 0, 2, 1], [1, 0, 0, 1], [0, 0, float('nan'), 1]])
def test_invalid_roi(roi):
    with pytest.raises(ValueError, match="ROI"):
        adapter.selection_roi({"selection": {"method": "single_annotated_performer", "roi_normalized_xyxy": roi}})


def test_cache_key_covers_inputs_and_options():
    case = {"video_sha256": "a", "first_frame": 1, "last_frame": 3, "person_id": 4,
            "selection": {"roi_normalized_xyxy": [0, 0, 1, 1]}}
    original = adapter.cache_descriptor(case, "manifest", "model", dict(adapter.DEFAULT_OPTIONS))
    key = semantic_hash(original)
    for field, value in (("video_sha256", "b"), ("first_frame", 2), ("person_id", 5),
                         ("selection", {"roi_normalized_xyxy": [0, 0, .5, 1]})):
        changed = deepcopy(original)
        changed["case"][field] = value
        assert semantic_hash(changed) != key
    for field in ("model_sha256", "adapter_revision", "software", "options"):
        changed = deepcopy(original)
        changed[field] = "changed"
        assert semantic_hash(changed) != key


@pytest.fixture
def cached(tmp_path_factory, monkeypatch):
    # Keep the fixture path short under Windows' deeply nested sandbox temp root.
    tmp_path = tmp_path_factory.mktemp("pa")
    root = tmp_path / "source"
    root.mkdir()
    (root / "video.mp4").write_bytes(b"video")
    model = tmp_path / "model.task"
    model.write_bytes(b"weights")
    case = {"case_id": "sample", "role": "query", "partition": "development",
            "video_path": "video.mp4", "video_sha256": adapter.file_sha256(root / "video.mp4"),
            "first_frame": 1, "last_frame": 2, "fps": 30, "frame_count": 2,
            "selection": {"method": "single_annotated_performer", "roi_normalized_xyxy": [0,0,1,1]}}
    manifest = {"schema_version": 1, "cases": [case], "selection_policy": {"reader": {"index_base": 0, "end_inclusive": True}}}
    manifest["semantic_sha256"] = semantic_hash(manifest)
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    expected_model_hash = adapter.file_sha256(model)
    def checked_model(path):
        digest = adapter.file_sha256(path)
        if digest != expected_model_hash:
            raise ValueError("Model hash mismatch")
        return {"sha256": digest}
    monkeypatch.setattr(adapter, "ensure_full_model", checked_model)
    calls = []
    def infer(root, case, model, directory, descriptor):
        calls.append(1)
        directory.mkdir(parents=True, exist_ok=True)
        record = MovementRecord(np.zeros((2, 1, 3)), ("nose",), np.array([1,2])/30,
            np.array([1,2]), np.ones((2,1), dtype=bool),
            {"kind": "video_estimate", "id": "sample", "provenance": descriptor},
            {"name": "mediapipe_world", "axes": "native", "origin": "hips"}, "m",
            metadata={"cache_key": semantic_hash(descriptor)})
        for name in ("world.json", "image.json"):
            record.save(directory / name)
        (directory / "overlay.jpg").write_bytes(b"preview")
        return {"world_record": str(directory / "world.json"), "cache_key": semantic_hash(descriptor)}
    monkeypatch.setattr(adapter, "infer_records", infer)
    args = root, path, "sample", model, tmp_path / "cache"
    return args, calls


def test_cache_hit_corruption_and_option_invalidation(cached):
    args, calls = cached
    first = adapter.export_pose(*args)
    assert not first["cache_hit"]
    assert adapter.export_pose(*args)["cache_hit"]
    from pathlib import Path
    Path(first["world_record"]).write_text("{}")
    assert not adapter.export_pose(*args)["cache_hit"]
    assert not adapter.export_pose(*args, options={"visibility_threshold": .8})["cache_hit"]
    assert len(calls) == 3


@pytest.mark.parametrize("asset", ["video", "model"])
def test_changed_source_rejected_even_with_cache(cached, asset):
    args, calls = cached
    adapter.export_pose(*args)
    path = args[0] / "video.mp4" if asset == "video" else args[3]
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum|hash"):
        adapter.export_pose(*args)
    assert len(calls) == 1
