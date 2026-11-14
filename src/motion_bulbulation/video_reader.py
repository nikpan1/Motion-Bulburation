"""Read explicitly selected video repetitions without changing original indices."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Iterator

import cv2
import numpy as np

from .data_audit import digest
from .experiment_manifest import semantic_hash


@dataclass(frozen=True)
class VideoFrame:
    index: int
    timestamp_s: float
    bgr: np.ndarray


def load_manifest(path: Path) -> dict:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    payload = {key: value for key, value in manifest.items() if key != "semantic_sha256"}
    if manifest.get("semantic_sha256") != semantic_hash(payload):
        raise ValueError("Experiment manifest semantic hash is invalid")
    if manifest.get("schema_version") != 1 or not isinstance(manifest.get("cases"), list):
        raise ValueError("Unsupported experiment manifest schema")
    identifiers = [case.get("case_id") for case in manifest["cases"]]
    if any(not isinstance(identifier, str) for identifier in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Experiment manifest has invalid or duplicate case IDs")
    reader = manifest.get("selection_policy", {}).get("reader", {})
    if reader.get("index_base") != 0 or reader.get("end_inclusive") is not True:
        raise ValueError("Reader requires the declared zero-based inclusive convention")
    return manifest


def get_case(manifest: dict, case_id: str, *, allow_excluded: bool = False,
             allow_held_out: bool = False) -> dict:
    for case in manifest["cases"]:
        if case["case_id"] == case_id:
            if case["role"] == "excluded" and not allow_excluded:
                raise ValueError("Case is excluded; use an explicit diagnostic override")
            if case["partition"] == "held_out" and not allow_held_out:
                raise ValueError("Held-out decoding is disabled until the frozen final evaluation")
            return case
    raise ValueError(f"Unknown case ID: {case_id}")


def iter_repetition(dataset_root: Path, case: dict) -> Iterator[VideoFrame]:
    root = dataset_root.resolve()
    path = (root / case["video_path"]).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Video path escapes dataset directory")
    if not path.is_file():
        raise ValueError(f"Video is missing: {path}")
    if digest(path) != case["video_sha256"]:
        raise ValueError("Video checksum differs from the frozen manifest")
    first, last, fps = case["first_frame"], case["last_frame"], case["fps"]
    if type(first) is not int or type(last) is not int or first < 0 or last < first:
        raise ValueError("Invalid repetition frame bounds")
    if case["frame_count"] != last - first + 1 or not np.isfinite(fps) or fps <= 0:
        raise ValueError("Invalid repetition frame count or frame rate")
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise ValueError(f"Cannot decode video: {path}")
        actual_fps = capture.get(cv2.CAP_PROP_FPS)
        count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if not np.isclose(actual_fps, fps):
            raise ValueError("Video frame rate differs from the frozen manifest")
        if last >= count:
            raise ValueError("Repetition ends beyond available video frames")
        if not capture.set(cv2.CAP_PROP_POS_FRAMES, first):
            raise ValueError("Video decoder could not seek to the first frame")
        if int(round(capture.get(cv2.CAP_PROP_POS_FRAMES))) != first:
            raise ValueError("Video decoder seek position disagrees with requested frame")
        for index in range(first, last + 1):
            ok, bgr = capture.read()
            if not ok or bgr is None:
                raise ValueError(f"Video ended or failed decoding at frame {index}")
            if int(round(capture.get(cv2.CAP_PROP_POS_FRAMES))) != index + 1:
                raise ValueError(f"Video decoder position mismatch after frame {index}")
            yield VideoFrame(index=index, timestamp_s=index / fps, bgr=bgr)
    finally:
        capture.release()


def read_repetition(dataset_root: Path, case: dict) -> list[VideoFrame]:
    """Materialize a repetition; batch inference should prefer iter_repetition."""
    return list(iter_repetition(dataset_root, case))


def inspect_repetition(dataset_root: Path, manifest_path: Path, case_id: str,
                       output: Path, *, allow_excluded: bool = False,
                       allow_held_out: bool = False) -> dict:
    manifest = load_manifest(manifest_path)
    case = get_case(manifest, case_id, allow_excluded=allow_excluded, allow_held_out=allow_held_out)
    output = output.resolve()
    if output.is_relative_to(dataset_root.resolve()):
        raise ValueError("Inspection output must be outside the source dataset")
    first = last = None
    indices, timestamps = [], []
    for frame in iter_repetition(dataset_root, case):
        if first is None:
            first = frame
        last = frame
        indices.append(frame.index)
        timestamps.append(frame.timestamp_s)
    repeated_indices = [frame.index for frame in iter_repetition(dataset_root, case)]
    if indices != repeated_indices or len(indices) != case["frame_count"]:
        raise ValueError("Repeated reads or manifest frame count disagree")
    output.mkdir(parents=True, exist_ok=True)
    for name, frame in (("first.jpg", first), ("last.jpg", last)):
        if frame is None or not cv2.imwrite(str(output / name), frame.bgr):
            raise ValueError(f"Could not export {name}")
    result = {"case_id": case_id, "manifest_sha256": manifest["semantic_sha256"],
              "video_path": case["video_path"], "video_sha256": case["video_sha256"],
              "frame_count": len(indices), "indices": indices, "timestamps_s": timestamps,
              "repeated_read_indices_identical": True,
              "indexing": "Experimental zero-based inclusive video convention; reference synchronization remains unverified.",
              "diagnostic_excluded_override": allow_excluded, "held_out_override": allow_held_out,
              "first_image": "first.jpg", "last_image": "last.jpg"}
    (output / "repetition.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result
