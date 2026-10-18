"""Pinned YOLO11n pose adapter and conservative single-subject policy."""

from __future__ import annotations

import hashlib
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from phaselens.skeleton import JOINT_NAMES


class BackendError(RuntimeError):
    pass


class PersonPolicyError(BackendError):
    def __init__(self, reason_code: str):
        super().__init__(reason_code)
        self.reason_code = reason_code


@dataclass(frozen=True)
class PersonDetection:
    box_xyxy: tuple[float, float, float, float]
    box_score: float
    xy_pixels: tuple[tuple[float, float], ...]
    keypoint_scores: tuple[float, ...]


def parse_yolo_result(result: Any) -> tuple[PersonDetection, ...]:
    """Reject output-shape changes rather than silently remapping landmarks."""
    if result.boxes is None or result.keypoints is None:
        raise BackendError("pose result lacks boxes or keypoints")
    boxes = result.boxes.xyxy.tolist()
    box_scores = result.boxes.conf.tolist()
    points = result.keypoints.xy.tolist()
    confidences = result.keypoints.conf
    if confidences is None:
        raise BackendError("pose result lacks per-keypoint scores")
    scores = confidences.tolist()
    if not (len(boxes) == len(box_scores) == len(points) == len(scores)):
        raise BackendError("pose result person arrays have inconsistent lengths")
    detections = []
    for index, (box, box_score, xy, kp_scores) in enumerate(zip(boxes, box_scores, points, scores)):
        if len(box) != 4 or len(xy) != len(JOINT_NAMES) or len(kp_scores) != len(JOINT_NAMES):
            raise BackendError(f"person {index} does not have a COCO-17 pose")
        if not all(math.isfinite(float(v)) for v in (*box, box_score, *(n for point in xy for n in point), *kp_scores)):
            raise BackendError(f"person {index} has non-finite pose values")
        detections.append(PersonDetection(tuple(map(float, box)), float(box_score),
                                          tuple(tuple(map(float, pair)) for pair in xy),
                                          tuple(map(float, kp_scores))))
    return tuple(detections)


class YoloPoseBackend:
    """Local-weight-only adapter; construction never accepts a model alias."""

    def __init__(self, weight_path: str | Path, expected_sha256: str, *, device: str = "cpu", imgsz: int = 640,
                 detection_confidence: float = 0.25, settings_dir: str | Path = ".artifacts/phaselens/ultralytics-settings"):
        path = Path(weight_path)
        if not path.is_file():
            raise BackendError(f"missing local model file: {path}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != expected_sha256:
            raise BackendError(f"model SHA-256 mismatch: expected {expected_sha256}, got {digest}")
        if device != "cpu" and not device.startswith("cuda:"):
            raise BackendError("device must be cpu or an explicit cuda:N identifier")
        if imgsz <= 0 or not 0 < detection_confidence < 1:
            raise BackendError("invalid model image size or confidence threshold")
        os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(settings_dir).resolve()))
        try:
            from ultralytics import YOLO
            self.model = YOLO(str(path))
        except Exception as exc:
            raise BackendError(f"model failed to load: {type(exc).__name__}: {exc}") from exc
        self.model_sha256 = digest
        self.device = device
        self.imgsz = imgsz
        self.detection_confidence = detection_confidence

    def predict(self, rgb: bytes, width: int, height: int) -> tuple[PersonDetection, ...]:
        import numpy as np

        if len(rgb) != width * height * 3:
            raise BackendError("RGB byte count does not match display dimensions")
        image_bgr = np.frombuffer(rgb, dtype=np.uint8).reshape((height, width, 3))[:, :, ::-1].copy()
        try:
            result = self.model.predict(image_bgr, device=self.device, imgsz=self.imgsz,
                                        conf=self.detection_confidence, verbose=False)[0]
        except Exception as exc:
            raise BackendError(f"pose inference failed: {type(exc).__name__}: {exc}") from exc
        return parse_yolo_result(result)


class SinglePersonTracker:
    """Fail closed on multiple detections or a discontinuous post-loss return."""

    def __init__(self, *, max_missing_s: float = 0.6, max_center_jump_fraction: float = 0.25):
        self.max_missing_s = max_missing_s
        self.max_center_jump_fraction = max_center_jump_fraction
        self.last_box: tuple[float, float, float, float] | None = None
        self.last_seen_s: float | None = None
        self.ever_seen = False
        self.lost_after_seen = False

    def select(self, detections: tuple[PersonDetection, ...], *, timestamp_s: float,
               width: int, height: int) -> PersonDetection | None:
        if len(detections) > 1:
            raise PersonPolicyError("multiple_people_detected")
        if not detections:
            if self.ever_seen:
                self.lost_after_seen = True
            if self.last_seen_s is not None and timestamp_s - self.last_seen_s > self.max_missing_s:
                raise PersonPolicyError("tracking_gap_exceeded")
            return None
        person = detections[0]
        # A nearby new person can occupy the old box after even a short loss.
        # Geometry alone cannot prove identity, so end this sequence explicitly.
        if self.lost_after_seen:
            raise PersonPolicyError("identity_after_detection_loss_ambiguous")
        if self.last_box is not None:
            if self.last_seen_s is not None and timestamp_s - self.last_seen_s > self.max_missing_s:
                raise PersonPolicyError("identity_after_long_gap_ambiguous")
            old_x = (self.last_box[0] + self.last_box[2]) / 2
            old_y = (self.last_box[1] + self.last_box[3]) / 2
            new_x = (person.box_xyxy[0] + person.box_xyxy[2]) / 2
            new_y = (person.box_xyxy[1] + person.box_xyxy[3]) / 2
            jump = math.hypot((new_x - old_x) / width, (new_y - old_y) / height)
            if jump > self.max_center_jump_fraction:
                raise PersonPolicyError("identity_jump_ambiguous")
        self.last_box = person.box_xyxy
        self.last_seen_s = timestamp_s
        self.ever_seen = True
        return person
