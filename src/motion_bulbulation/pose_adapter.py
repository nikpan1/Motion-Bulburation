"""Streaming visual inference with explicit selection and content-addressed caching."""

from collections import Counter
from importlib.metadata import version
import json
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np

from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .pose_smoke import LANDMARK_NAMES, ensure_full_model, file_sha256
from .video_reader import get_case, iter_repetition, load_manifest

ADAPTER_REVISION = "mediapipe-record-1"
DEFAULT_OPTIONS = {"visibility_threshold": 0.5, "presence_threshold": 0.5,
                   "detection_threshold": 0.5, "tracking_threshold": 0.5,
                   "num_poses": 2, "delegate": "CPU", "running_mode": "VIDEO"}


def validate_options(options: dict) -> None:
    if set(options) != set(DEFAULT_OPTIONS):
        raise ValueError("Unknown or missing pose adapter options")
    for name in ("visibility_threshold", "presence_threshold", "detection_threshold", "tracking_threshold"):
        value = options[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
            raise ValueError(f"Invalid {name}")
    if options["num_poses"] != 2 or options["delegate"] != "CPU" or options["running_mode"] != "VIDEO":
        raise ValueError("Adapter requires two-pose ambiguity detection, CPU and VIDEO mode")


def selection_roi(case: dict) -> list[float]:
    selection = case["selection"]
    if selection.get("method") != "single_annotated_performer":
        raise ValueError("Unsupported person-selection method")
    roi = np.asarray(selection.get("roi_normalized_xyxy"), dtype=float)
    if roi.shape != (4,) or not np.isfinite(roi).all() or not (0 <= roi[0] < roi[2] <= 1 and 0 <= roi[1] < roi[3] <= 1):
        raise ValueError("ROI must be finite normalized [left, top, right, bottom]")
    return roi.tolist()


def select_pose(poses, roi: list[float]) -> tuple[int | None, str]:
    """Select by hip midpoint inside the original-image ROI; never choose by score."""
    candidates = []
    for index, points in enumerate(poses):
        if len(points) != 33:
            raise ValueError("MediaPipe returned an unexpected landmark layout")
        x = (points[23].x + points[24].x) / 2
        y = (points[23].y + points[24].y) / 2
        if roi[0] <= x <= roi[2] and roi[1] <= y <= roi[3]:
            candidates.append(index)
    if len(candidates) == 1:
        return candidates[0], "selected"
    return None, "ambiguous" if candidates else "missing_or_outside_roi"


def cache_descriptor(case: dict, manifest_hash: str, model_hash: str, options: dict) -> dict:
    return {"adapter_revision": ADAPTER_REVISION, "manifest_sha256": manifest_hash,
            "case": case, "model_sha256": model_hash, "options": options,
            "software": {name: version(name) for name in ("mediapipe", "opencv-contrib-python", "numpy")}}


def load_cache(directory: Path, descriptor: dict) -> dict | None:
    """A corrupt or incomplete cache is a miss; original assets are checked by caller."""
    try:
        entry = json.loads((directory / "cache.json").read_text(encoding="utf-8"))
        if entry["descriptor"] != descriptor:
            return None
        expected = {"world.json", "image.json", "overlay.jpg"}
        if set(entry["checksums"]) != expected:
            return None
        if any(file_sha256(directory / name) != checksum for name, checksum in entry["checksums"].items()):
            return None
        case = descriptor["case"]
        for name in ("world.json", "image.json"):
            record = MovementRecord.load(directory / name)
            if record.metadata["cache_key"] != semantic_hash(descriptor):
                return None
            if not np.array_equal(record.frame_indices, np.arange(case["first_frame"], case["last_frame"] + 1)):
                return None
            if not np.allclose(record.timestamps_s, record.frame_indices / case["fps"], rtol=0, atol=1e-12):
                return None
        return entry["summary"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def infer_records(dataset_root: Path, case: dict, model: Path, directory: Path,
                  descriptor: dict) -> dict:
    import mediapipe as mp

    options = descriptor["options"]
    roi = selection_roi(case)
    task_options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model.resolve()), delegate=mp.tasks.BaseOptions.Delegate.CPU),
        running_mode=mp.tasks.vision.RunningMode.VIDEO, num_poses=2,
        min_pose_detection_confidence=options["detection_threshold"],
        min_pose_presence_confidence=options["presence_threshold"],
        min_tracking_confidence=options["tracking_threshold"])
    arrays = {name: {"positions": [], "visibility": [], "presence": [], "valid": []} for name in ("world", "image")}
    indices, times, statuses, detected_counts = [], [], [], []
    inference_seconds = 0.0
    directory.mkdir(parents=True, exist_ok=True)
    overlay_saved = False
    with mp.tasks.vision.PoseLandmarker.create_from_options(task_options) as landmarker:
        for frame in iter_repetition(dataset_root, case):
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame.bgr, cv2.COLOR_BGR2RGB))
            started = perf_counter()
            result = landmarker.detect_for_video(image, round(frame.timestamp_s * 1000))
            inference_seconds += perf_counter() - started
            selected, status = select_pose(result.pose_landmarks, roi)
            indices.append(frame.index)
            times.append(frame.timestamp_s)
            statuses.append(status)
            detected_counts.append(len(result.pose_landmarks))
            for name, poses, dimensions in (("world", result.pose_world_landmarks, 3), ("image", result.pose_landmarks, 2)):
                positions = np.full((33, dimensions), np.nan)
                visibility, presence = np.full(33, np.nan), np.full(33, np.nan)
                if selected is not None:
                    if len(poses) <= selected or len(poses[selected]) != 33:
                        raise ValueError("Image/world landmark correspondence is incomplete")
                    for j, point in enumerate(poses[selected]):
                        positions[j] = [point.x, point.y, point.z][:dimensions]
                        visibility[j] = point.visibility if point.visibility is not None else np.nan
                        presence[j] = point.presence if point.presence is not None else np.nan
                valid = np.isfinite(positions).all(axis=1) & (visibility >= options["visibility_threshold"]) & (presence >= options["presence_threshold"])
                arrays[name]["positions"].append(positions)
                arrays[name]["visibility"].append(visibility)
                arrays[name]["presence"].append(presence)
                arrays[name]["valid"].append(valid)
            if not overlay_saved:
                preview = frame.bgr.copy()
                height, width = preview.shape[:2]
                cv2.rectangle(preview, (round(roi[0]*width), round(roi[1]*height)), (round(roi[2]*width)-1, round(roi[3]*height)-1), (255, 200, 0), 2)
                if selected is not None:
                    points = result.pose_landmarks[selected]
                    for connection in mp.tasks.vision.PoseLandmarksConnections.POSE_LANDMARKS:
                        a, b = points[connection.start], points[connection.end]
                        cv2.line(preview, (round(a.x*width), round(a.y*height)), (round(b.x*width), round(b.y*height)), (0, 255, 0), 2)
                cv2.putText(preview, f"{case['case_id']} | frame {frame.index} | {status}", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, .65, (255,255,255), 2)
                if not cv2.imwrite(str(directory / "overlay.jpg"), preview):
                    raise ValueError("Could not save pose overlay")
                overlay_saved = True
    key = semantic_hash(descriptor)
    for name, values in arrays.items():
        presence = np.asarray(values["presence"])
        nullable_presence = presence.astype(object)
        nullable_presence[np.isnan(presence)] = None
        record = MovementRecord(
            positions=values["positions"], joint_names=LANDMARK_NAMES, timestamps_s=times,
            frame_indices=indices, valid=values["valid"], units="m" if name == "world" else "normalized",
            source={"kind": "video_estimate", "id": case["case_id"], "provenance": descriptor},
            coordinate_frame={"name": "mediapipe_world" if name == "world" else "image",
                "axes": "Native model orientation; gravity and laboratory alignment uncalibrated" if name == "world" else "x right, y down; normalized original image width/height",
                "origin": "Hip midpoint" if name == "world" else "Top-left image corner"},
            confidence=values["visibility"], confidence_meaning="MediaPipe visibility likelihood; not calibrated geometric error",
            metadata={"cache_key": key, "metric_ready": False, "gravity_axis": None,
                "uncertainty": "Monocular scale/orientation unvalidated; annotation synchronization remains provisional",
                "validity_rule": "finite positions AND visibility >= threshold AND presence >= threshold",
                "person_selection": "Exactly one detected hip midpoint inside normalized ROI; no identity recognition",
                "image_depth": "Native relative z intentionally excluded from the separate 2D image record"},
            extras={"presence": nullable_presence.tolist(), "presence_meaning": "MediaPipe landmark presence likelihood",
                "selection_status": statuses, "detected_pose_count": detected_counts})
        record.save(directory / f"{name}.json")
    return {"case_id": case["case_id"], "cache_key": key, "frame_count": len(indices),
            "selection_counts": dict(Counter(statuses)), "inference_seconds": inference_seconds,
            "world_record": str(directory / "world.json"), "image_record": str(directory / "image.json"),
            "overlay": str(directory / "overlay.jpg")}


def export_pose(dataset_root: Path, manifest_path: Path, case_id: str, model: Path,
                output: Path, *, options: dict | None = None,
                allow_excluded: bool = False, allow_held_out: bool = False) -> dict:
    options = {**DEFAULT_OPTIONS, **(options or {})}
    validate_options(options)
    manifest = load_manifest(manifest_path)
    case = get_case(manifest, case_id, allow_excluded=allow_excluded, allow_held_out=allow_held_out)
    selection_roi(case)
    root, output = dataset_root.resolve(), output.resolve()
    video = (root / case["video_path"]).resolve()
    if not video.is_relative_to(root) or output.is_relative_to(root):
        raise ValueError("Source/output paths violate dataset boundaries")
    # These checks precede every cache lookup, including hits.
    if file_sha256(video) != case["video_sha256"]:
        raise ValueError("Video checksum differs from the frozen manifest")
    model_info = ensure_full_model(model)
    descriptor = cache_descriptor(case, manifest["semantic_sha256"], model_info["sha256"], options)
    directory = output / semantic_hash(descriptor)
    summary = load_cache(directory, descriptor)
    if summary is not None:
        return {**summary, "cache_hit": True}
    summary = infer_records(root, case, model, directory, descriptor)
    entry = {"descriptor": descriptor, "summary": summary,
             "checksums": {name: file_sha256(directory / name) for name in ("world.json", "image.json", "overlay.jpg")}}
    (directory / "cache.json").write_text(json.dumps(entry, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {**summary, "cache_hit": False}
