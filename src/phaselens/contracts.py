"""Versioned, validated interchange contracts for the PhaseLens research pipeline.

Times are *original source-video seconds*, never resampled frame indices. A missing
joint is represented by ``None``; in particular, unavailable depth is not zero.
These contracts intentionally describe observations and provenance, not whether a
human movement is clinically correct or safe.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from datetime import datetime
from math import isfinite
import re
from typing import Any, Mapping


SCHEMA_VERSION = "1.0.0"
RESULT_STATUSES = frozenset(
    {"ok", "insufficient_observation", "ambiguous_alignment", "unsupported_input", "technical_failure"}
)
REPRESENTATIONS = {
    "image_2d": (2, "image_pixels", "pixels"),
    "normalized_2d": (2, "normalized_image", "unit_interval"),
    "camera_3d": (3, "camera_metric", "meters"),
    "world_3d": (3, "world_metric", "meters"),
}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class ContractError(ValueError):
    """Invalid or incompatible PhaseLens contract data."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def _id(value: str, name: str) -> None:
    _require(isinstance(value, str) and bool(value.strip()), f"{name} must be a non-empty string")


def _schema(value: str) -> None:
    _require(value == SCHEMA_VERSION, f"schema_version {value!r} is unsupported; expected {SCHEMA_VERSION}")


def _number(value: Any, name: str, *, minimum: float | None = None, maximum: float | None = None) -> None:
    _require(isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value),
             f"{name} must be a finite number")
    if minimum is not None:
        _require(value >= minimum, f"{name} must be >= {minimum}")
    if maximum is not None:
        _require(value <= maximum, f"{name} must be <= {maximum}")


def _interval(value: Any, name: str, *, allow_none: bool = False) -> tuple[float, float] | None:
    if value is None and allow_none:
        return None
    _require(isinstance(value, (tuple, list)) and len(value) == 2,
             f"{name} must contain [start_s, end_s]")
    start, end = value
    _number(start, f"{name}.start_s", minimum=0)
    _number(end, f"{name}.end_s", minimum=0)
    _require(start < end, f"{name} end must be after start")
    return (float(start), float(end))


def _timestamps(values: Any, name: str, *, allow_empty: bool = False) -> tuple[float, ...]:
    _require(isinstance(values, (list, tuple)), f"{name} must be a sequence")
    _require(allow_empty or bool(values), f"{name} must not be empty")
    result = tuple(values)
    for index, value in enumerate(result):
        _number(value, f"{name}[{index}]", minimum=0)
        if index:
            _require(result[index - 1] < value, f"{name} must be strictly increasing at index {index}")
    return tuple(float(value) for value in result)


def _hash(value: str | None, name: str, *, optional: bool = False) -> None:
    if value is None and optional:
        return
    _require(isinstance(value, str) and bool(_SHA256.fullmatch(value)),
             f"{name} must be a lowercase SHA-256 hex digest")


def _string_map(value: Any, name: str) -> None:
    _require(isinstance(value, Mapping), f"{name} must be an object")
    for key, item in value.items():
        _id(key, f"{name} key")
        _require(isinstance(item, str), f"{name}[{key!r}] must be a string")


class _Serializable:
    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-native dictionary; tuples become arrays."""
        import json

        return json.loads(json.dumps(asdict(self), allow_nan=False))

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]):
        _require(isinstance(data, Mapping), f"{cls.__name__} must be a JSON object")
        _require("schema_version" in data, f"{cls.__name__}.schema_version is required")
        allowed = {item.name for item in fields(cls)}
        extra = set(data) - allowed
        _require(not extra, f"{cls.__name__} has unknown fields: {sorted(extra)}")
        try:
            return cls(**data)
        except TypeError as exc:
            raise ContractError(f"{cls.__name__}: {exc}") from exc


@dataclass(frozen=True, slots=True)
class VideoAsset(_Serializable):
    asset_id: str
    source_uri: str
    source_id: str
    task_id: str
    exercise_family_id: str
    modality: str
    source_interval_s: tuple[float, float]
    license_id: str
    permitted_uses: tuple[str, ...]
    subject_id: str | None = None
    session_id: str | None = None
    duration_s: float | None = None
    original_frame_timestamps_s: tuple[float, ...] = ()
    sha256: str | None = None
    provenance: dict[str, str] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _schema(self.schema_version)
        for name in ("asset_id", "source_uri", "source_id", "task_id", "exercise_family_id", "license_id"):
            _id(getattr(self, name), name)
        for name in ("subject_id", "session_id"):
            value = getattr(self, name)
            if value is not None:
                _id(value, name)
        _require(self.modality == "rgb", "VideoAsset.modality must be 'rgb' in the PoC contract")
        interval = _interval(self.source_interval_s, "source_interval_s")
        object.__setattr__(self, "source_interval_s", interval)
        if self.duration_s is not None:
            _number(self.duration_s, "duration_s", minimum=0)
            _require(interval[1] <= self.duration_s, "source_interval_s exceeds duration_s")
        stamps = _timestamps(self.original_frame_timestamps_s, "original_frame_timestamps_s", allow_empty=True)
        _require(all(interval[0] <= t <= interval[1] for t in stamps),
                 "original_frame_timestamps_s must lie inside source_interval_s")
        object.__setattr__(self, "original_frame_timestamps_s", stamps)
        _require(isinstance(self.permitted_uses, (tuple, list)) and bool(self.permitted_uses),
                 "permitted_uses must not be empty")
        for use in self.permitted_uses:
            _id(use, "permitted_uses item")
        object.__setattr__(self, "permitted_uses", tuple(self.permitted_uses))
        _hash(self.sha256, "sha256", optional=True)
        _string_map(self.provenance, "provenance")


@dataclass(frozen=True, slots=True)
class PoseSequence(_Serializable):
    sequence_id: str
    video_asset_id: str
    skeleton_id: str
    joint_names: tuple[str, ...]
    representation_type: str
    coordinate_frame: str
    units: str
    timestamps_s: tuple[float, ...]
    positions: tuple[tuple[tuple[float, ...] | None, ...], ...]
    visibility: tuple[tuple[float | None, ...], ...]
    source_interval_s: tuple[float, float]
    provenance: dict[str, str] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _schema(self.schema_version)
        for name in ("sequence_id", "video_asset_id", "skeleton_id"):
            _id(getattr(self, name), name)
        _require(isinstance(self.joint_names, (tuple, list)) and bool(self.joint_names),
                 "joint_names must not be empty")
        for name in self.joint_names:
            _id(name, "joint_names item")
        _require(len(set(self.joint_names)) == len(self.joint_names), "joint_names must be unique")
        object.__setattr__(self, "joint_names", tuple(self.joint_names))
        _require(self.representation_type in REPRESENTATIONS,
                 f"representation_type must be one of {sorted(REPRESENTATIONS)}")
        dims, expected_frame, expected_units = REPRESENTATIONS[self.representation_type]
        _require(self.coordinate_frame == expected_frame,
                 f"{self.representation_type} requires coordinate_frame={expected_frame!r}")
        _require(self.units == expected_units,
                 f"{self.representation_type} requires units={expected_units!r}; got {self.units!r}")
        interval = _interval(self.source_interval_s, "source_interval_s")
        object.__setattr__(self, "source_interval_s", interval)
        stamps = _timestamps(self.timestamps_s, "timestamps_s")
        _require(all(interval[0] <= t <= interval[1] for t in stamps),
                 "timestamps_s must lie inside source_interval_s")
        object.__setattr__(self, "timestamps_s", stamps)
        _require(isinstance(self.positions, (tuple, list)) and len(self.positions) == len(stamps),
                 "positions must have one frame per timestamp")
        _require(isinstance(self.visibility, (tuple, list)) and len(self.visibility) == len(stamps),
                 "visibility must have one frame per timestamp")
        normalized_positions = []
        normalized_visibility = []
        for frame_index, (frame, visibility_frame) in enumerate(zip(self.positions, self.visibility)):
            _require(isinstance(frame, (tuple, list)) and len(frame) == len(self.joint_names),
                     f"positions[{frame_index}] must match joint_names order and length")
            _require(isinstance(visibility_frame, (tuple, list)) and len(visibility_frame) == len(self.joint_names),
                     f"visibility[{frame_index}] must match joint_names order and length")
            joints = []
            visibilities = []
            for joint_index, (position, visible) in enumerate(zip(frame, visibility_frame)):
                label = f"positions[{frame_index}][{joint_index}]"
                if position is None:
                    _require(visible is None or visible == 0,
                             f"{label} is missing but visibility is positive")
                    joints.append(None)
                else:
                    _require(isinstance(position, (tuple, list)) and len(position) == dims,
                             f"{label} must have exactly {dims} coordinates, or be null if missing")
                    for dimension, value in enumerate(position):
                        _number(value, f"{label}[{dimension}]")
                    _require(visible is not None and visible > 0,
                             f"{label} is present but visibility is zero or missing; use null for an unavailable joint")
                    joints.append(tuple(float(value) for value in position))
                if visible is not None:
                    _number(visible, f"visibility[{frame_index}][{joint_index}]", minimum=0, maximum=1)
                visibilities.append(None if visible is None else float(visible))
            normalized_positions.append(tuple(joints))
            normalized_visibility.append(tuple(visibilities))
        object.__setattr__(self, "positions", tuple(normalized_positions))
        object.__setattr__(self, "visibility", tuple(normalized_visibility))
        _string_map(self.provenance, "provenance")


@dataclass(frozen=True, slots=True)
class PairSpec(_Serializable):
    pair_id: str
    reference_asset_id: str
    execution_asset_id: str
    reference_sequence_id: str
    execution_sequence_id: str
    task_id: str
    reference_interval_s: tuple[float, float]
    execution_interval_s: tuple[float, float]
    provenance: dict[str, str] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _schema(self.schema_version)
        for name in ("pair_id", "reference_asset_id", "execution_asset_id", "reference_sequence_id",
                     "execution_sequence_id", "task_id"):
            _id(getattr(self, name), name)
        _require(self.reference_asset_id != self.execution_asset_id,
                 "reference_asset_id and execution_asset_id must differ")
        for name in ("reference_interval_s", "execution_interval_s"):
            object.__setattr__(self, name, _interval(getattr(self, name), name))
        _string_map(self.provenance, "provenance")

    def validate_sequences(self, reference: PoseSequence, execution: PoseSequence) -> None:
        """Validate cross-object identity and compatibility before correspondence."""
        _require(reference.sequence_id == self.reference_sequence_id, "reference sequence ID mismatch")
        _require(execution.sequence_id == self.execution_sequence_id, "execution sequence ID mismatch")
        _require(reference.video_asset_id == self.reference_asset_id, "reference video asset ID mismatch")
        _require(execution.video_asset_id == self.execution_asset_id, "execution video asset ID mismatch")
        _require(reference.skeleton_id == execution.skeleton_id, "skeleton_id mismatch")
        _require(reference.joint_names == execution.joint_names, "joint_names order mismatch")
        for name in ("representation_type", "coordinate_frame", "units"):
            _require(getattr(reference, name) == getattr(execution, name), f"{name} mismatch")
        for label, sequence, interval in (("reference", reference, self.reference_interval_s),
                                          ("execution", execution, self.execution_interval_s)):
            _require(sequence.source_interval_s[0] <= interval[0] < interval[1] <= sequence.source_interval_s[1],
                     f"{label}_interval_s exceeds pose source interval")
            _require(any(interval[0] <= t <= interval[1] for t in sequence.timestamps_s),
                     f"{label}_interval_s contains no observed pose timestamp")


@dataclass(frozen=True, slots=True)
class AlignmentResult(_Serializable):
    alignment_id: str
    pair_id: str
    reference_sequence_id: str
    execution_sequence_id: str
    status: str
    correspondences_s: tuple[tuple[float, float], ...]
    reference_interval_s: tuple[float, float]
    execution_interval_s: tuple[float, float]
    reason_codes: tuple[str, ...] = ()
    ambiguity_score: float | None = None
    method_id: str | None = None
    provenance: dict[str, str] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _schema(self.schema_version)
        for name in ("alignment_id", "pair_id", "reference_sequence_id", "execution_sequence_id"):
            _id(getattr(self, name), name)
        _require(self.status in RESULT_STATUSES, f"status must be one of {sorted(RESULT_STATUSES)}")
        if self.method_id is not None:
            _id(self.method_id, "method_id")
        ref_interval = _interval(self.reference_interval_s, "reference_interval_s")
        exec_interval = _interval(self.execution_interval_s, "execution_interval_s")
        object.__setattr__(self, "reference_interval_s", ref_interval)
        object.__setattr__(self, "execution_interval_s", exec_interval)
        _require(isinstance(self.correspondences_s, (tuple, list)), "correspondences_s must be a sequence")
        pairs = []
        for index, pair in enumerate(self.correspondences_s):
            _require(isinstance(pair, (tuple, list)) and len(pair) == 2,
                     f"correspondences_s[{index}] must be [reference_s, execution_s]")
            r, e = pair
            _number(r, f"correspondences_s[{index}].reference_s", minimum=ref_interval[0], maximum=ref_interval[1])
            _number(e, f"correspondences_s[{index}].execution_s", minimum=exec_interval[0], maximum=exec_interval[1])
            if pairs:
                _require(pairs[-1][0] <= r and pairs[-1][1] <= e and pairs[-1] != (r, e),
                         f"correspondences_s is not monotone at index {index}")
            pairs.append((float(r), float(e)))
        _require(bool(pairs) == (self.status == "ok"),
                 "ok alignment requires correspondences; non-ok alignment must not claim a path")
        object.__setattr__(self, "correspondences_s", tuple(pairs))
        _require(isinstance(self.reason_codes, (tuple, list)), "reason_codes must be a sequence")
        for code in self.reason_codes:
            _id(code, "reason_codes item")
        _require(self.status == "ok" or bool(self.reason_codes), "non-ok result requires a reason_code")
        object.__setattr__(self, "reason_codes", tuple(self.reason_codes))
        if self.ambiguity_score is not None:
            _number(self.ambiguity_score, "ambiguity_score", minimum=0, maximum=1)
        _string_map(self.provenance, "provenance")

    def validate_against(self, pair: PairSpec) -> None:
        _require(self.pair_id == pair.pair_id, "alignment pair ID mismatch")
        _require(self.reference_sequence_id == pair.reference_sequence_id,
                 "alignment reference sequence ID mismatch")
        _require(self.execution_sequence_id == pair.execution_sequence_id,
                 "alignment execution sequence ID mismatch")
        _require(self.reference_interval_s == pair.reference_interval_s,
                 "alignment reference interval mismatch")
        _require(self.execution_interval_s == pair.execution_interval_s,
                 "alignment execution interval mismatch")


@dataclass(frozen=True, slots=True)
class DifferenceEvent(_Serializable):
    event_id: str
    pair_id: str
    alignment_id: str
    body_region: str
    observed_feature: str
    reference_interval_s: tuple[float, float] | None
    execution_interval_s: tuple[float, float] | None
    confidence: float
    task_relevance: str = "unknown"
    explanation: str = ""
    provenance: dict[str, str] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _schema(self.schema_version)
        for name in ("event_id", "pair_id", "alignment_id", "body_region", "observed_feature"):
            _id(getattr(self, name), name)
        _require(self.reference_interval_s is not None or self.execution_interval_s is not None,
                 "a difference event needs at least one original source interval")
        for name in ("reference_interval_s", "execution_interval_s"):
            object.__setattr__(self, name, _interval(getattr(self, name), name, allow_none=True))
        _number(self.confidence, "confidence", minimum=0, maximum=1)
        _require(self.task_relevance in {"unknown", "expert_supported", "expert_rejected", "uncertain"},
                 "task_relevance must be unknown, expert_supported, expert_rejected, or uncertain")
        _require(isinstance(self.explanation, str), "explanation must be a string")
        _string_map(self.provenance, "provenance")

    def validate_against(self, alignment: AlignmentResult) -> None:
        _require(alignment.status == "ok", "difference events require an ok alignment")
        _require(self.pair_id == alignment.pair_id, "difference event pair ID mismatch")
        _require(self.alignment_id == alignment.alignment_id, "difference event alignment ID mismatch")
        for label in ("reference", "execution"):
            interval = getattr(self, f"{label}_interval_s")
            bounds = getattr(alignment, f"{label}_interval_s")
            if interval is not None:
                _require(bounds[0] <= interval[0] < interval[1] <= bounds[1],
                         f"difference event {label} interval exceeds alignment interval")


@dataclass(frozen=True, slots=True)
class RunManifest(_Serializable):
    run_id: str
    created_at_utc: str
    status: str
    random_seed: int
    config_sha256: str
    data_manifest_sha256: str
    split_manifest_sha256: str
    input_artifacts: tuple[dict[str, str], ...]
    output_ids: tuple[str, ...]
    environment: dict[str, str]
    code_revision: str | None = None
    code_dirty: bool = False
    model_sha256: str | None = None
    semantic_output_sha256: str | None = None
    reason_codes: tuple[str, ...] = ()
    provenance: dict[str, str] = field(default_factory=dict)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _schema(self.schema_version)
        _id(self.run_id, "run_id")
        try:
            moment = datetime.fromisoformat(self.created_at_utc.replace("Z", "+00:00"))
        except (ValueError, AttributeError) as exc:
            raise ContractError("created_at_utc must be an ISO 8601 timestamp with UTC timezone") from exc
        _require(moment.tzinfo is not None and moment.utcoffset().total_seconds() == 0,
                 "created_at_utc must have UTC timezone")
        _require(self.status in RESULT_STATUSES, f"status must be one of {sorted(RESULT_STATUSES)}")
        _require(isinstance(self.random_seed, int) and not isinstance(self.random_seed, bool) and self.random_seed >= 0,
                 "random_seed must be a nonnegative integer")
        for name in ("config_sha256", "data_manifest_sha256", "split_manifest_sha256"):
            _hash(getattr(self, name), name)
        _hash(self.model_sha256, "model_sha256", optional=True)
        _hash(self.semantic_output_sha256, "semantic_output_sha256", optional=True)
        if self.code_revision is not None:
            _require(bool(re.fullmatch(r"[0-9a-f]{7,40}", self.code_revision)),
                     "code_revision must be a 7–40 character lowercase hex Git revision")
        _require(isinstance(self.code_dirty, bool), "code_dirty must be a boolean")
        _require(isinstance(self.input_artifacts, (tuple, list)), "input_artifacts must be a sequence")
        normalized_artifacts = []
        for index, artifact in enumerate(self.input_artifacts):
            _require(isinstance(artifact, Mapping) and set(artifact) == {"artifact_id", "artifact_type"},
                     f"input_artifacts[{index}] needs artifact_id and artifact_type only")
            _id(artifact["artifact_id"], f"input_artifacts[{index}].artifact_id")
            _id(artifact["artifact_type"], f"input_artifacts[{index}].artifact_type")
            normalized_artifacts.append(dict(artifact))
        object.__setattr__(self, "input_artifacts", tuple(normalized_artifacts))
        for name in ("output_ids", "reason_codes"):
            items = getattr(self, name)
            _require(isinstance(items, (tuple, list)), f"{name} must be a sequence")
            for item in items:
                _id(item, f"{name} item")
            object.__setattr__(self, name, tuple(items))
        _require(self.status == "ok" or bool(self.reason_codes), "non-ok run requires a reason_code")
        _string_map(self.environment, "environment")
        _string_map(self.provenance, "provenance")
