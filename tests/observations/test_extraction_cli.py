"""Cache and failure semantics through the actual video decoder, fake pose model."""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest

import phaselens.extraction as extraction
from phaselens.contracts import PoseSequence, RunManifest
from phaselens.observation_backend import PersonDetection
from phaselens.skeleton import JOINT_NAMES


pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
                                reason="FFmpeg required")


class FakeBackend:
    calls = 0

    def __init__(self, model_path, expected_sha256, **kwargs):
        self.model_sha256 = expected_sha256

    def predict(self, rgb, width, height):
        FakeBackend.calls += 1
        points = []
        for name in JOINT_NAMES:
            x = .4 if name.startswith("left_") else .6
            y = .3 if "shoulder" in name else .55 if "hip" in name else .7
            points.append((x * width, y * height))
        return (PersonDetection((width * .2, height * .1, width * .8, height * .95), .9,
                                tuple(points), tuple(.8 for _ in JOINT_NAMES)),)


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    pytest.importorskip("ultralytics")
    video = tmp_path / "clip.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", "testsrc=size=64x48:rate=10:duration=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
    model = tmp_path / "local.pt"
    model.write_bytes(b"fake local fixture weight")
    data = tmp_path / "data.json"
    data.write_text('{"source":"synthetic-test"}', encoding="utf-8")
    config = json.loads((Path(__file__).resolve().parents[2] / "configs/observation.yaml").read_text())
    config.update(model_path=str(model), model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
                  data_manifest=str(data), split_manifest=str(data), cache_dir=str(tmp_path / "cache"),
                  sample_fps=5.0, preview_every_s=.4)
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    monkeypatch.setattr(extraction, "YoloPoseBackend", FakeBackend)
    FakeBackend.calls = 0
    return video, config_path, config


def test_extraction_cache_hit_and_parameter_invalidation(inputs, tmp_path) -> None:
    video, config_path, config = inputs
    first = extraction.extract_to_directory(video, config_path, tmp_path / "run-one")
    assert first["status"] == "ok" and not first["cache_hit"]
    pose = PoseSequence.from_dict(json.loads((tmp_path / "run-one/pose.json").read_text()))
    assert len(pose.timestamps_s) == 5
    assert pose.timestamps_s[0] == 0.0
    manifest = RunManifest.from_dict(json.loads((tmp_path / "run-one/run-manifest.json").read_text()))
    assert manifest.status == "ok"
    calls = FakeBackend.calls
    second = extraction.extract_to_directory(video, config_path, tmp_path / "run-two")
    assert second["cache_hit"] and FakeBackend.calls == calls
    assert second["cache_key"] == first["cache_key"]
    config["sample_fps"] = 2.0
    config_path.write_text(json.dumps(config), encoding="utf-8")
    third = extraction.extract_to_directory(video, config_path, tmp_path / "run-three")
    assert not third["cache_hit"] and third["cache_key"] != first["cache_key"]
    assert FakeBackend.calls > calls


def test_missing_model_yields_diagnostic_not_valid_pose(inputs, tmp_path) -> None:
    video, config_path, config = inputs
    config["model_path"] = str(tmp_path / "absent.pt")
    config_path.write_text(json.dumps(config), encoding="utf-8")
    result = extraction.extract_to_directory(video, config_path, tmp_path / "failed")
    assert result["status"] == "unsupported_input"
    assert (tmp_path / "failed/diagnostic.json").is_file()
    assert (tmp_path / "failed/run-manifest.json").is_file()
    assert not (tmp_path / "failed/pose.json").exists()
    assert not (tmp_path / "failed/success.json").exists()
