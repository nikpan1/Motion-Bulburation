"""Reproducible native MediaPipe inference before the common-record adapter."""

from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
from time import perf_counter
from urllib.request import urlopen


MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task"
MODEL_SHA256 = "5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1"
LANDMARK_NAMES = (
    "nose", "left_eye_inner", "left_eye", "left_eye_outer", "right_eye_inner",
    "right_eye", "right_eye_outer", "left_ear", "right_ear", "mouth_left", "mouth_right",
    "left_shoulder", "right_shoulder", "left_elbow", "right_elbow", "left_wrist", "right_wrist",
    "left_pinky", "right_pinky", "left_index", "right_index", "left_thumb", "right_thumb",
    "left_hip", "right_hip", "left_knee", "right_knee", "left_ankle", "right_ankle",
    "left_heel", "right_heel", "left_foot_index", "right_foot_index",
)


def file_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_full_model(path: Path) -> dict:
    """Fetch the versioned official asset and refuse unrecognized local weights."""
    path = path.resolve()
    if not path.exists():
        with urlopen(MODEL_URL, timeout=60) as response:
            content = response.read(16 * 1024 * 1024 + 1)
        if sha256(content).hexdigest() != MODEL_SHA256:
            raise ValueError("Downloaded MediaPipe Full model does not match the pinned SHA-256.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    digest = file_sha256(path)
    if digest != MODEL_SHA256:
        raise ValueError(f"Model hash mismatch for {path}; use the official pinned Full asset.")
    return {"path": str(path), "source_url": MODEL_URL, "sha256": digest, "bytes": path.stat().st_size}


def _landmarks(points) -> list[dict]:
    return [
        {"name": LANDMARK_NAMES[index], **{
            field: float(getattr(point, field)) if getattr(point, field) is not None else None
            for field in ("x", "y", "z", "visibility", "presence")
        }}
        for index, point in enumerate(points)
    ]


def run_pose_smoke(video: Path, model: Path, output: Path, start_frame: int = 130, frame_count: int = 10) -> dict:
    """Run consecutive decoded frames in VIDEO mode, retaining native coordinates."""
    if start_frame < 0 or frame_count < 1:
        raise ValueError("start_frame must be nonnegative and frame_count must be positive.")
    video = video.resolve()
    if not video.is_file():
        raise ValueError(f"Video not found: {video}")
    import cv2
    import mediapipe as mp

    model_record = ensure_full_model(model)
    capture = cv2.VideoCapture(str(video))
    if not capture.isOpened():
        raise ValueError(f"Cannot open video: {video}")
    fps = float(capture.get(cv2.CAP_PROP_FPS))
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    if not 0 < fps <= 1000 or start_frame + frame_count > total_frames:
        capture.release()
        raise ValueError("Invalid FPS or requested frame interval exceeds video bounds.")
    output.mkdir(parents=True, exist_ok=True)
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model.resolve()), delegate=mp.tasks.BaseOptions.Delegate.CPU),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
        output_segmentation_masks=False,
    )
    frames, preview = [], None
    initialization_start = perf_counter()
    try:
        with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
            initialization_seconds = perf_counter() - initialization_start
            capture.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
            for offset in range(frame_count):
                ok, frame = capture.read()
                if not ok:
                    raise ValueError(f"Cannot decode frame {start_frame + offset}.")
                index = start_frame + offset
                timestamp_ms = round(index * 1000 / fps)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                started = perf_counter()
                result = landmarker.detect_for_video(image, timestamp_ms)
                seconds = perf_counter() - started
                frames.append({
                    "frame_index": index, "timestamp_ms": timestamp_ms,
                    "inference_seconds": seconds, "pose_count": len(result.pose_landmarks),
                    "image_landmarks": [_landmarks(points) for points in result.pose_landmarks],
                    "world_landmarks": [_landmarks(points) for points in result.pose_world_landmarks],
                })
                if preview is None and result.pose_landmarks:
                    preview = frame.copy()
                    height, width = preview.shape[:2]
                    points = result.pose_landmarks[0]
                    for connection in mp.tasks.vision.PoseLandmarksConnections.POSE_LANDMARKS:
                        a, b = points[connection.start], points[connection.end]
                        cv2.line(preview, (round(a.x * width), round(a.y * height)), (round(b.x * width), round(b.y * height)), (0, 255, 0), 2)
                    for point in points:
                        cv2.circle(preview, (round(point.x * width), round(point.y * height)), 3, (0, 0, 255), -1)
                    cv2.putText(preview, f"MediaPipe Full | frame {index} | CPU", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    if not cv2.imwrite(str(output / "preview.jpg"), preview):
                        raise OSError("Could not write preview image.")
    finally:
        capture.release()
    payload = {
        "schema_version": 1, "estimator": "mediapipe_pose_landmarker_full", "running_mode": "VIDEO",
        "delegate": "CPU", "model": model_record,
        "software": {name: version(name) for name in ("mediapipe", "opencv-contrib-python", "numpy")},
        "video": {"path": str(video), "sha256": file_sha256(video), "fps": fps, "frame_count": total_frames},
        "frame_index_convention": "zero_based_decoded_video; annotation mapping not yet audited",
        "coordinates": {
            "image": "x/y normalized by image width/height; z is relative estimated depth",
            "world": "estimated meters, origin at hip midpoint; native MediaPipe frame, not calibrated laboratory or gravity frame",
        },
        "options": {"num_poses": 1, "min_pose_detection_confidence": 0.5, "min_pose_presence_confidence": 0.5, "min_tracking_confidence": 0.5},
        "landmark_names": list(LANDMARK_NAMES), "initialization_seconds": initialization_seconds,
        "total_inference_seconds": sum(frame["inference_seconds"] for frame in frames),
        "detected_frames": sum(frame["pose_count"] > 0 for frame in frames), "frames": frames,
        "preview": str((output / "preview.jpg").resolve()) if preview is not None else None,
    }
    artifact = output / "native-pose.json"
    artifact.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {"artifact": str(artifact.resolve()), "frame_count": len(frames), "detected_frames": payload["detected_frames"], "total_inference_seconds": payload["total_inference_seconds"], "model_sha256": model_record["sha256"]}
