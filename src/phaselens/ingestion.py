"""Video probing and source-timestamp-preserving sampling with FFmpeg.

Frame indices are retained only as reversible decoder addresses. All crop and
result times use original presentation timestamps, never index / nominal FPS.
"""

from __future__ import annotations

import bisect
import hashlib
import json
import math
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterator


class VideoDecodeError(ValueError):
    """An input cannot produce a trustworthy sampled RGB video stream."""


@dataclass(frozen=True)
class SourceFrame:
    index: int
    timestamp_s: float


@dataclass(frozen=True)
class VideoProbe:
    path: Path
    sha256: str
    codec: str
    encoded_width: int
    encoded_height: int
    display_width: int
    display_height: int
    rotation_degrees: int
    nominal_fps: float
    duration_s: float
    frames: tuple[SourceFrame, ...]


@dataclass(frozen=True)
class SampledFrame:
    source_index: int
    source_timestamp_s: float
    display_width: int
    display_height: int
    rgb: bytes


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _run_probe(path: Path) -> dict:
    command = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries",
        "stream=codec_name,width,height,avg_frame_rate,duration:stream_tags=rotate:stream_side_data=rotation:"
        "format=duration:frame=best_effort_timestamp_time,pkt_duration_time",
        "-show_streams", "-show_frames", "-show_format", "-of", "json", str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        raise VideoDecodeError("ffprobe is required but unavailable") from exc
    if result.returncode:
        raise VideoDecodeError(f"ffprobe failed: {result.stderr.strip()[:300]}")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise VideoDecodeError("ffprobe returned invalid JSON") from exc


def probe_video(path: str | Path) -> VideoProbe:
    video = Path(path).resolve()
    if not video.is_file() or video.stat().st_size == 0:
        raise VideoDecodeError("video file is missing or empty")
    payload = _run_probe(video)
    streams = payload.get("streams") or []
    if len(streams) != 1:
        raise VideoDecodeError("no primary video stream")
    stream = streams[0]
    width, height = int(stream.get("width", 0)), int(stream.get("height", 0))
    if width <= 0 or height <= 0:
        raise VideoDecodeError("video dimensions are unavailable")
    rotation = int(stream.get("tags", {}).get("rotate", 0))
    for item in stream.get("side_data_list", []):
        if "rotation" in item:
            rotation = int(round(float(item["rotation"])))
    rotation %= 360
    if rotation not in (0, 90, 180, 270):
        raise VideoDecodeError(f"unsupported non-orthogonal display rotation: {rotation}")
    dw, dh = (height, width) if rotation in (90, 270) else (width, height)
    try:
        nominal_fps = float(Fraction(stream.get("avg_frame_rate", "0/1")))
    except (ValueError, ZeroDivisionError):
        nominal_fps = 0.0

    frames: list[SourceFrame] = []
    for item in payload.get("frames", []):
        raw = item.get("best_effort_timestamp_time")
        if raw is None:
            raise VideoDecodeError("a decoded frame lacks a presentation timestamp")
        timestamp = float(raw)
        if not math.isfinite(timestamp) or timestamp < 0:
            raise VideoDecodeError("source timestamps must be nonnegative finite seconds")
        if frames and timestamp <= frames[-1].timestamp_s:
            raise VideoDecodeError("source presentation timestamps are not strictly increasing")
        frames.append(SourceFrame(len(frames), timestamp))
    if not frames:
        raise VideoDecodeError("video has no decodable frames")
    try:
        duration = float(stream.get("duration") or payload.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        duration = 0.0
    if duration <= frames[-1].timestamp_s:
        last_duration = float(payload["frames"][-1].get("pkt_duration_time") or 0)
        duration = frames[-1].timestamp_s + max(last_duration, 1 / nominal_fps if nominal_fps > 0 else 0.001)
    return VideoProbe(video, _sha256(video), str(stream.get("codec_name", "unknown")),
                      width, height, dw, dh, rotation, nominal_fps, duration, tuple(frames))


def choose_frames(
    probe: VideoProbe, *, start_s: float = 0.0, end_s: float | None = None,
    sample_fps: float = 5.0,
) -> tuple[SourceFrame, ...]:
    """Choose first real frame at/after each crop-relative regular grid point."""
    end_s = probe.duration_s if end_s is None else end_s
    if not all(math.isfinite(v) for v in (start_s, end_s, sample_fps)):
        raise VideoDecodeError("crop and sampling parameters must be finite")
    if start_s < 0 or end_s <= start_s or end_s > probe.duration_s + 1e-6:
        raise VideoDecodeError("invalid source-time crop interval")
    if sample_fps <= 0 or sample_fps > 120:
        raise VideoDecodeError("sample_fps must be in (0, 120]")
    stamps = [frame.timestamp_s for frame in probe.frames]
    selected: list[SourceFrame] = []
    k = 0
    while start_s + k / sample_fps < end_s - 1e-9:
        grid_time = start_s + k / sample_fps
        position = bisect.bisect_left(stamps, grid_time - 1e-9)
        if position == len(stamps) or stamps[position] >= end_s:
            break
        frame = probe.frames[position]
        if not selected or selected[-1].index != frame.index:
            selected.append(frame)
        k += 1
    if not selected:
        raise VideoDecodeError("crop contains no sampleable source frame")
    return tuple(selected)


def decode_frames(probe: VideoProbe, selected: tuple[SourceFrame, ...]) -> Iterator[SampledFrame]:
    """Decode selected frames in display orientation as RGB; preserve probe PTS."""
    if not selected or any(b.index <= a.index for a, b in zip(selected, selected[1:])):
        raise VideoDecodeError("selected frame indices must be nonempty and strictly increasing")
    if any(frame.index >= len(probe.frames) or probe.frames[frame.index] != frame for frame in selected):
        raise VideoDecodeError("selected frames do not belong to this video probe")
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(probe.path),
        "-map", "0:v:0", "-fps_mode", "passthrough", "-frames:v", str(selected[-1].index + 1),
        "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1",
    ]
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError as exc:
        raise VideoDecodeError("ffmpeg is required but unavailable") from exc
    frame_size = probe.display_width * probe.display_height * 3
    try:
        assert process.stdout is not None
        target_index = 0
        for source_index in range(selected[-1].index + 1):
            chunks = bytearray()
            while len(chunks) < frame_size:
                part = process.stdout.read(frame_size - len(chunks))
                if not part:
                    break
                chunks.extend(part)
            if len(chunks) != frame_size:
                stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
                raise VideoDecodeError(f"ffmpeg decoded only {len(chunks)} of {frame_size} bytes for source frame {source_index}: {stderr.strip()[-300:]}")
            if source_index == selected[target_index].index:
                frame = selected[target_index]
                yield SampledFrame(frame.index, frame.timestamp_s, probe.display_width, probe.display_height, bytes(chunks))
                target_index += 1
        process.stdout.close()
        stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
        if process.wait() != 0:
            raise VideoDecodeError(f"ffmpeg frame decode failed: {stderr.strip()[:300]}")
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
