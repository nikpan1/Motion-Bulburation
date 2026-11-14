"""Shared geometric features with explicit validity and source timing."""

from copy import deepcopy
from dataclasses import dataclass, field
import json
from pathlib import Path

import numpy as np

from .experiment_manifest import semantic_hash
from .movement import MovementRecord

FEATURE_NAMES = ("left_knee_flexion", "right_knee_flexion", "trunk_inclination")
DEFINITIONS = {
    "left_knee_flexion": "180 degrees minus the left hip-knee-ankle interior angle",
    "right_knee_flexion": "180 degrees minus the right hip-knee-ankle interior angle",
    "trunk_inclination": "Angle between hip-midpoint to shoulder-midpoint and a verified upward axis",
}


@dataclass
class FeatureRecord:
    values: np.ndarray
    valid: np.ndarray
    reasons: np.ndarray
    feature_names: tuple[str, ...]
    timestamps_s: np.ndarray
    frame_indices: np.ndarray
    source: dict
    metadata: dict = field(default_factory=dict)
    units: str = "deg"

    def __post_init__(self) -> None:
        self.values = np.asarray(self.values, dtype=float)
        self.valid = np.asarray(self.valid)
        self.reasons = np.asarray(self.reasons, dtype=object)
        self.feature_names = tuple(self.feature_names)
        self.timestamps_s = np.asarray(self.timestamps_s, dtype=float)
        self.frame_indices = np.asarray(self.frame_indices)
        self.validate()

    def validate(self) -> None:
        if self.values.ndim != 2 or 0 in self.values.shape:
            raise ValueError("Feature values require a nonempty [frames, features] array")
        frames, features = self.values.shape
        if len(self.feature_names) != features or any(not isinstance(n, str) or not n for n in self.feature_names) or len(set(self.feature_names)) != features:
            raise ValueError("Feature names must be unique and match the feature dimension")
        if self.valid.shape != self.values.shape or self.valid.dtype.kind != "b":
            raise ValueError("Feature validity must be a matching boolean mask")
        if self.reasons.shape != self.values.shape or any(not isinstance(r, str) for r in self.reasons.flat):
            raise ValueError("Feature reasons must be matching strings")
        if np.any(self.reasons[self.valid] != "") or np.any(self.reasons[~self.valid] == ""):
            raise ValueError("Invalid features require a reason; valid features must have no failure reason")
        if not np.isfinite(self.values[self.valid]).all() or not np.isnan(self.values[~self.valid]).all():
            raise ValueError("Valid feature values must be finite and invalid values must be missing")
        if self.timestamps_s.shape != (frames,) or not np.isfinite(self.timestamps_s).all() or np.any(self.timestamps_s < 0) or np.any(np.diff(self.timestamps_s) <= 0):
            raise ValueError("Feature timestamps must be finite, nonnegative and strictly increasing")
        if self.frame_indices.shape != (frames,) or self.frame_indices.dtype.kind not in "iu" or np.any(self.frame_indices < 0) or np.any(np.diff(self.frame_indices.astype(np.int64)) <= 0):
            raise ValueError("Feature frame indices must be nonnegative increasing integers")
        if self.units != "deg":
            raise ValueError("Shared angular features require degrees")
        if not isinstance(self.source, dict) or not all(self.source.get(k) for k in ("kind", "id", "provenance")) or not isinstance(self.metadata, dict):
            raise ValueError("Feature source identity, provenance and metadata must be explicit")
        json.dumps({"source": self.source, "metadata": self.metadata}, allow_nan=False)

    def feature_index(self, name: str) -> int:
        try:
            return self.feature_names.index(name)
        except ValueError as exc:
            raise ValueError(f"Unknown feature: {name}") from exc

    def to_dict(self) -> dict:
        self.validate()
        values = self.values.astype(object)
        values[~self.valid] = None
        return {"schema_version": 1, "values": values.tolist(), "valid": self.valid.tolist(),
                "reasons": self.reasons.tolist(), "feature_names": list(self.feature_names),
                "timestamps_s": self.timestamps_s.tolist(), "frame_indices": self.frame_indices.tolist(),
                "source": self.source, "metadata": self.metadata, "units": self.units}

    @classmethod
    def from_dict(cls, value: dict) -> "FeatureRecord":
        if not isinstance(value, dict) or value.get("schema_version") != 1:
            raise ValueError("Unsupported feature-record schema")
        try:
            return cls(**{k: v for k, v in value.items() if k != "schema_version"})
        except TypeError as exc:
            raise ValueError(f"Invalid feature-record fields: {exc}") from exc

    def save(self, path: Path) -> None:
        content = json.dumps(self.to_dict(), indent=2, allow_nan=False) + "\n"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "FeatureRecord":
        return cls.from_dict(json.loads(path.read_text(encoding="utf-8")))


def _angle_degrees(a: np.ndarray, b: np.ndarray) -> float | None:
    lengths = np.linalg.norm(a), np.linalg.norm(b)
    if not np.isfinite(lengths).all() or min(lengths) <= np.finfo(float).tiny:
        return None
    a, b = a / lengths[0], b / lengths[1]
    return float(np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), np.clip(np.dot(a, b), -1, 1))))


def extract_features(record: MovementRecord) -> FeatureRecord:
    record.validate()
    if record.positions.shape[2] != 3 or record.units in ("px", "normalized") or record.coordinate_frame["name"] == "image":
        raise ValueError("Shared features require 3D spatial observations, not image projections")
    if record.units == "model_normalized" and record.metadata.get("angular_diagnostic_only") is not True:
        raise ValueError("Native normalized 3D requires explicit angular_diagnostic_only metadata")
    n = len(record.frame_indices)
    values = np.full((n, len(FEATURE_NAMES)), np.nan)
    valid = np.zeros_like(values, dtype=bool)
    reasons = np.full(values.shape, "missing_joint", dtype=object)
    for column, side in enumerate(("left", "right")):
        names = [f"{side}_{joint}" for joint in ("hip", "knee", "ankle")]
        if not all(name in record.joint_names for name in names):
            continue
        indices = [record.joint_index(name) for name in names]
        for frame in range(n):
            if not record.valid[frame, indices].all():
                reasons[frame, column] = "invalid_observation"
                continue
            hip, knee, ankle = record.positions[frame, indices]
            angle = _angle_degrees(hip - knee, ankle - knee)
            if angle is None:
                reasons[frame, column] = "degenerate_segment"
                continue
            values[frame, column], valid[frame, column], reasons[frame, column] = 180 - angle, True, ""
    up = record.metadata.get("up_axis")
    verified_up = isinstance(up, dict) and up.get("verified") is True
    trunk_names = ("left_hip", "right_hip", "left_shoulder", "right_shoulder")
    if not verified_up:
        reasons[:, 2] = "up_axis_unverified"
    else:
        vector = np.asarray(up.get("vector"), dtype=float)
        if vector.shape != (3,) or not np.isfinite(vector).all() or np.linalg.norm(vector) <= np.finfo(float).tiny or not isinstance(up.get("source"), str) or not up["source"].strip():
            raise ValueError("Verified up_axis requires a finite nonzero 3D vector and verification source")
        if all(name in record.joint_names for name in trunk_names):
            indices = [record.joint_index(name) for name in trunk_names]
            for frame in range(n):
                if not record.valid[frame, indices].all():
                    reasons[frame, 2] = "invalid_observation"
                    continue
                left_hip, right_hip, left_shoulder, right_shoulder = record.positions[frame, indices]
                trunk = (left_shoulder + right_shoulder - left_hip - right_hip) / 2
                angle = _angle_degrees(trunk, vector)
                if angle is None:
                    reasons[frame, 2] = "degenerate_segment"
                else:
                    values[frame, 2], valid[frame, 2], reasons[frame, 2] = angle, True, ""
    return FeatureRecord(values=values, valid=valid, reasons=reasons, feature_names=FEATURE_NAMES,
                         timestamps_s=record.timestamps_s.copy(), frame_indices=record.frame_indices.copy(),
                         source=deepcopy(record.source), metadata={"extractor_revision": "shared-geometry-1",
                             "movement_record_sha256": semantic_hash(record.to_dict()),
                             "definitions": DEFINITIONS.copy(), "source_units": record.units,
                             "source_coordinate_frame": deepcopy(record.coordinate_frame),
                             "source_metadata": deepcopy(record.metadata),
                             "up_axis": deepcopy(up) if verified_up else None,
                             "note": "Unsigned geometric angles, not anatomical joint coordinates or a correctness judgment; no smoothing or gap interpolation."})


def export_features(movement_path: Path, output: Path) -> dict:
    if movement_path.resolve() == output.resolve():
        raise ValueError("Feature output must not overwrite its movement source")
    features = extract_features(MovementRecord.load(movement_path))
    features.save(output)
    return {"artifact": str(output), "source_id": features.source["id"], "frames": len(features.frame_indices),
            "valid_frames": {name: int(features.valid[:, j].sum()) for j, name in enumerate(features.feature_names)}}
