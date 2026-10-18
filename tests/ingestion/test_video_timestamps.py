"""Integration checks against tiny FFmpeg-encoded time/rotation fixtures."""

from pathlib import Path
import shutil
import subprocess

import pytest

from phaselens.ingestion import VideoDecodeError, choose_frames, decode_frames, probe_video


pytestmark = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and FFprobe are required for video integration tests",
)


def _run(*args: str) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
                   check=True, capture_output=True)


@pytest.fixture
def clips(tmp_path: Path) -> tuple[Path, Path, Path]:
    cfr = tmp_path / "cfr.mp4"
    _run("-f", "lavfi", "-i", "testsrc=size=64x48:rate=10:duration=1",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cfr))
    vfr = tmp_path / "vfr.mkv"
    _run("-i", str(cfr), "-vf", "select=eq(n\\,0)+eq(n\\,1)+eq(n\\,4)+eq(n\\,9)",
         "-fps_mode", "vfr", "-c:v", "libx264", str(vfr))
    rotated = tmp_path / "rotated.mp4"
    _run("-display_rotation:v:0", "90", "-i", str(cfr), "-c", "copy", str(rotated))
    return cfr, vfr, rotated


def test_preserves_original_vfr_pts_and_source_crop(clips) -> None:
    _, vfr, _ = clips
    probe = probe_video(vfr)
    stamps = [round(frame.timestamp_s, 2) for frame in probe.frames]
    assert stamps == [0.0, 0.1, 0.4, 0.9]
    selected = choose_frames(probe, start_s=0.35, end_s=0.85, sample_fps=5)
    assert [round(frame.timestamp_s, 2) for frame in selected] == [0.4]
    decoded = list(decode_frames(probe, selected))
    assert [(frame.source_index, round(frame.source_timestamp_s, 2)) for frame in decoded] == [(2, 0.4)]
    assert len(decoded[0].rgb) == 64 * 48 * 3


def test_rotation_metadata_changes_display_shape(clips) -> None:
    _, _, rotated = clips
    probe = probe_video(rotated)
    assert probe.rotation_degrees in (90, 270)
    assert (probe.encoded_width, probe.encoded_height) == (64, 48)
    assert (probe.display_width, probe.display_height) == (48, 64)
    one = tuple(decode_frames(probe, choose_frames(probe, start_s=0, end_s=0.1, sample_fps=10)))
    assert len(one) == 1
    assert len(one[0].rgb) == 48 * 64 * 3


def test_empty_corrupt_and_invalid_crop_fail(clips, tmp_path) -> None:
    empty = tmp_path / "empty.mp4"
    empty.write_bytes(b"")
    with pytest.raises(VideoDecodeError, match="missing or empty"):
        probe_video(empty)
    corrupt = tmp_path / "bad.mp4"
    corrupt.write_bytes(b"not a video")
    with pytest.raises(VideoDecodeError, match="ffprobe failed"):
        probe_video(corrupt)
    probe = probe_video(clips[0])
    with pytest.raises(VideoDecodeError, match="invalid source-time crop"):
        choose_frames(probe, start_s=0.5, end_s=0.5)


def test_cfr_sampling_retains_indices_and_pts(clips) -> None:
    probe = probe_video(clips[0])
    sampled = choose_frames(probe, start_s=0.2, end_s=0.8, sample_fps=5)
    assert [frame.index for frame in sampled] == [2, 4, 6]
    assert [round(frame.timestamp_s, 2) for frame in sampled] == [0.2, 0.4, 0.6]


def test_long_selection_streams_without_ffmpeg_expression_limit(tmp_path) -> None:
    video = tmp_path / "long.mp4"
    _run("-f", "lavfi", "-i", "testsrc=size=32x24:rate=20:duration=12",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video))
    probe = probe_video(video)
    sampled = choose_frames(probe, sample_fps=10)
    assert len(sampled) == 120
    decoded = list(decode_frames(probe, sampled))
    assert len(decoded) == 120
    assert decoded[-1].source_index == sampled[-1].index
