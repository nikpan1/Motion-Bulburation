from pathlib import Path

import pytest

from motion_bulbulation.pose_smoke import ensure_full_model, run_pose_smoke


def test_unknown_model_is_not_silently_accepted(tmp_path):
    model = tmp_path / "wrong.task"
    model.write_bytes(b"unrecognized weights")
    with pytest.raises(ValueError, match="hash mismatch"):
        ensure_full_model(model)
    assert model.read_bytes() == b"unrecognized weights"


@pytest.mark.parametrize("start,count", [(-1, 1), (0, 0)])
def test_invalid_frame_request_fails_before_asset_download(tmp_path, start, count):
    with pytest.raises(ValueError, match="start_frame"):
        run_pose_smoke(tmp_path / "video.mp4", tmp_path / "model.task", tmp_path / "output", start, count)
    assert not (tmp_path / "output").exists()
