import json

import cv2
import numpy as np
import pytest

from motion_bulbulation.data_audit import digest
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.video_reader import get_case, inspect_repetition, load_manifest, read_repetition


@pytest.fixture
def video_case(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    video = root / "sample.mp4"
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), 30, (32, 24))
    assert writer.isOpened()
    for index in range(5):
        writer.write(np.full((24, 32, 3), index * 30, dtype=np.uint8))
    writer.release()
    case = dict(case_id="sample-r001-c17", role="query", partition="development",
                video_path="sample.mp4", video_sha256=digest(video), first_frame=1,
                last_frame=3, frame_count=3, fps=30)
    manifest = {"schema_version": 1, "cases": [case],
                "selection_policy": {"reader": {"index_base": 0, "end_inclusive": True}}}
    manifest["semantic_sha256"] = semantic_hash(manifest)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return root, case, manifest_path


def test_inclusive_boundaries_timestamps_and_repeatability(video_case):
    root, case, _ = video_case
    first, second = read_repetition(root, case), read_repetition(root, case)
    assert [frame.index for frame in first] == [1, 2, 3]
    assert [frame.timestamp_s for frame in first] == pytest.approx([1 / 30, 2 / 30, 3 / 30])
    assert all(np.array_equal(a.bgr, b.bgr) for a, b in zip(first, second))
    assert first[0].bgr.mean() < first[-1].bgr.mean()


def test_inspection_exports_expected_endpoints(video_case, tmp_path):
    root, case, manifest_path = video_case
    output = tmp_path / "inspection"
    result = inspect_repetition(root, manifest_path, case["case_id"], output)
    assert result["frame_count"] == 3
    assert result["repeated_read_indices_identical"]
    assert cv2.imread(str(output / "first.jpg")).mean() < cv2.imread(str(output / "last.jpg")).mean()
    assert json.loads((output / "repetition.json").read_text())["indices"] == [1, 2, 3]


def test_manifest_tampering_is_rejected(video_case):
    _, _, path = video_case
    manifest = json.loads(path.read_text())
    manifest["cases"][0]["last_frame"] = 4
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="semantic hash"):
        load_manifest(path)


def test_excluded_and_held_out_require_explicit_overrides(video_case):
    _, case, path = video_case
    manifest = load_manifest(path)
    manifest["cases"][0]["role"] = "excluded"
    with pytest.raises(ValueError, match="excluded"):
        get_case(manifest, case["case_id"])
    assert get_case(manifest, case["case_id"], allow_excluded=True)
    manifest["cases"][0]["partition"] = "held_out"
    with pytest.raises(ValueError, match="Held-out"):
        get_case(manifest, case["case_id"], allow_excluded=True)


def test_missing_changed_and_short_video_errors(video_case):
    root, case, _ = video_case
    with pytest.raises(ValueError, match="beyond available"):
        read_repetition(root, {**case, "last_frame": 5, "frame_count": 5})
    video = root / case["video_path"]
    video.write_bytes(video.read_bytes()[:100])
    with pytest.raises(ValueError, match="checksum"):
        read_repetition(root, case)
    video.unlink()
    with pytest.raises(ValueError, match="missing"):
        read_repetition(root, case)


def test_single_last_frame_is_allowed(video_case):
    root, case, _ = video_case
    frames = read_repetition(root, {**case, "first_frame": 4, "last_frame": 4, "frame_count": 1})
    assert [f.index for f in frames] == [4]
