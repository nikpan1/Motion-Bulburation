"""Validated, source-preserving interchange format for movement trajectories."""

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

import numpy as np

UNITS = {"m", "cm", "mm", "px", "normalized", "dataset_native", "model_normalized"}
FRAMES = {"mediapipe_world", "image", "camera", "opensim_ground", "dataset_native", "synthetic", "motionbert_native"}
SOURCE_KINDS = {"video_estimate", "reference", "model_reconstruction", "synthetic",
                "video_pose", "reference_trajectory", "biomechanical_reconstruction"}


def _text(value: Any, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")


def _json_object(value: Any, label: str) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object")
    try:
        json.dumps(value, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must contain finite JSON-compatible values") from exc


@dataclass
class MovementRecord:
    positions: np.ndarray
    joint_names: tuple[str, ...]
    timestamps_s: np.ndarray
    frame_indices: np.ndarray
    valid: np.ndarray
    source: dict
    coordinate_frame: dict
    units: str
    confidence: np.ndarray | None = None
    confidence_meaning: str | None = None
    metadata: dict = field(default_factory=dict)
    extras: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.positions = np.asarray(self.positions, dtype=float)
        self.joint_names = tuple(self.joint_names)
        self.timestamps_s = np.asarray(self.timestamps_s, dtype=float)
        self.frame_indices = np.asarray(self.frame_indices)
        self.valid = np.asarray(self.valid)
        if self.confidence is not None:
            self.confidence = np.asarray(self.confidence, dtype=float)
        self.validate()

    def validate(self) -> None:
        if self.positions.ndim != 3 or self.positions.shape[-1] not in (2, 3):
            raise ValueError("positions must have shape [frames, joints, 2 or 3]")
        frames, joints, _ = self.positions.shape
        if frames == 0 or joints == 0:
            raise ValueError("Movement record must contain at least one frame and joint")
        if len(self.joint_names) != joints:
            raise ValueError("joint_names must match the positions joint dimension")
        for name in self.joint_names:
            _text(name, "Joint name")
        if len(set(self.joint_names)) != joints:
            raise ValueError("Joint names must be unique")
        if self.timestamps_s.shape != (frames,) or not np.isfinite(self.timestamps_s).all():
            raise ValueError("timestamps_s must contain one finite value per frame")
        if np.any(self.timestamps_s < 0) or np.any(np.diff(self.timestamps_s) <= 0):
            raise ValueError("timestamps_s must be nonnegative and strictly increasing")
        if self.frame_indices.shape != (frames,) or self.frame_indices.dtype.kind not in "iu":
            raise ValueError("frame_indices must contain one integer per frame")
        if np.any(self.frame_indices < 0) or np.any(np.diff(self.frame_indices.astype(np.int64)) <= 0):
            raise ValueError("frame_indices must be nonnegative and strictly increasing")
        if self.valid.shape != (frames, joints) or self.valid.dtype.kind != "b":
            raise ValueError("valid must be a boolean [frames, joints] mask")
        if np.isinf(self.positions).any() or not np.isfinite(self.positions[self.valid]).all():
            raise ValueError("Valid positions must be finite; missing NaN coordinates require valid=false")
        if not isinstance(self.units, str) or self.units not in UNITS:
            raise ValueError(f"Unsupported or unidentified units: {self.units}")
        _json_object(self.source, "source")
        if not isinstance(self.source.get("kind"), str) or self.source["kind"] not in SOURCE_KINDS:
            raise ValueError("source.kind must identify a supported source category")
        _text(self.source.get("id"), "source.id")
        _json_object(self.source.get("provenance"), "source.provenance")
        if not self.source["provenance"]:
            raise ValueError("source.provenance must identify source assets or generation parameters")
        _json_object(self.coordinate_frame, "coordinate_frame")
        if not isinstance(self.coordinate_frame.get("name"), str) or self.coordinate_frame["name"] not in FRAMES:
            raise ValueError("Unsupported or unidentified coordinate frame")
        for key in ("axes", "origin"):
            _text(self.coordinate_frame.get(key), f"coordinate_frame.{key}")
        _json_object(self.metadata, "metadata")
        _json_object(self.extras, "extras")
        if self.coordinate_frame["name"] == "dataset_native" and self.units != "dataset_native":
            raise ValueError("Unresolved dataset_native coordinates must retain dataset_native units")
        if self.units == "dataset_native" or self.coordinate_frame["name"] == "dataset_native":
            if self.metadata.get("metric_ready") is not False or not self.metadata.get("uncertainty"):
                raise ValueError("dataset_native requires uncertainty metadata and metric_ready=false")
        if self.coordinate_frame["name"] == "image" and self.units not in ("px", "normalized"):
            raise ValueError("Image coordinates require pixel or normalized units")
        if self.units == "model_normalized" or self.coordinate_frame["name"] == "motionbert_native":
            if self.units != "model_normalized" or self.coordinate_frame["name"] != "motionbert_native" or self.positions.shape[-1] != 3:
                raise ValueError("Native MotionBERT requires model_normalized 3D coordinates")
            if self.metadata.get("metric_ready") is not False or not self.metadata.get("uncertainty"):
                raise ValueError("model_normalized requires uncertainty metadata and metric_ready=false")
        if self.confidence is None:
            if self.confidence_meaning is not None:
                raise ValueError("confidence_meaning requires confidence observations")
        else:
            if self.confidence.shape != (frames, joints):
                raise ValueError("confidence must match [frames, joints]")
            if np.isinf(self.confidence).any() or not np.isfinite(self.confidence[self.valid]).all():
                raise ValueError("Confidence must be finite for valid observations")
            _text(self.confidence_meaning, "confidence_meaning")

    def joint_index(self, name: str) -> int:
        try:
            return self.joint_names.index(name)
        except ValueError as exc:
            raise ValueError(f"Unknown joint: {name}") from exc

    def to_dict(self) -> dict:
        self.validate()
        def nullable(array: np.ndarray) -> list:
            values = array.astype(object)
            values[np.isnan(array)] = None
            return values.tolist()
        return {"schema_version": 1, "positions": nullable(self.positions),
                "joint_names": list(self.joint_names), "timestamps_s": self.timestamps_s.tolist(),
                "frame_indices": self.frame_indices.tolist(), "valid": self.valid.tolist(),
                "source": self.source, "coordinate_frame": self.coordinate_frame, "units": self.units,
                "confidence": None if self.confidence is None else nullable(self.confidence),
                "confidence_meaning": self.confidence_meaning,
                "metadata": self.metadata, "extras": self.extras}

    @classmethod
    def from_dict(cls, value: dict) -> "MovementRecord":
        if not isinstance(value, dict) or value.get("schema_version") != 1:
            raise ValueError("Unsupported movement-record schema")
        allowed = set(cls.__dataclass_fields__) | {"schema_version"}
        if set(value) - allowed:
            raise ValueError(f"Unknown movement-record fields: {sorted(set(value) - allowed)}")
        try:
            return cls(**{key: item for key, item in value.items() if key != "schema_version"})
        except TypeError as exc:
            raise ValueError(f"Invalid movement-record fields: {exc}") from exc

    def save(self, path: Path) -> None:
        content = json.dumps(self.to_dict(), indent=2, allow_nan=False) + "\n"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "MovementRecord":
        return cls.from_dict(json.loads(path.read_text(encoding="utf-8")))
