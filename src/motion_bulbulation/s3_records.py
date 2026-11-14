"""JSON envelopes and identity checks for S3 evidence."""

import math
from pathlib import Path
import re

from .experiment_manifest import semantic_hash
from .s3_protocol import read_json, write_json

SCHEMAS = {
    "observations": "alignment-observations-1",
    "alignment": "temporal-correspondence-1",
    "interpretation": "native-interpretation-1",
    "paired": "paired-parameters-1",
    "deviations": "deviation-episodes-1",
    "criteria": "reference-criteria-1",
    "proposals": "model-proposals-1",
    "explanation": "claim-evidence-1",
    "run": "s3-run-1",
}
SHA256 = re.compile(r"[0-9a-f]{64}")
UNITS = {"deg", "rad", "m", "model_normalized", "s", "frame", "dimensionless"}


def validate_hash(value: str) -> None:
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise ValueError("S3 source hashes must be lowercase SHA-256 digests")


def identity(case_id: str, person_id: int, route: str, observation_sha256: str,
             *, model: str | None = None, model_sha256: str | None = None) -> dict:
    if not isinstance(case_id, str) or not case_id or type(person_id) is not int or person_id < 1:
        raise ValueError("S3 requires a case and positive integer person ID")
    if route not in ("P1", "P2", "synthetic"):
        raise ValueError("Unsupported observation route")
    validate_hash(observation_sha256)
    if (model is None) != (model_sha256 is None) or model not in (None, "K1", "K2", "synthetic"):
        raise ValueError("S3 model family and person model hash must be set together")
    if model_sha256 is not None:
        validate_hash(model_sha256)
    return {"case_id": case_id, "person_id": person_id, "route": route,
            "observation_sha256": observation_sha256, "model": model, "model_sha256": model_sha256}


def validate_timing(timing: dict) -> None:
    frames, times = timing["frame_indices"], timing["timestamps_s"]
    if not frames or len(times) != len(frames):
        raise ValueError("S3 timing requires matching, nonempty frame and time arrays")
    if any(type(i) is not int or i < 0 for i in frames) or any(
        b <= a for a, b in zip(frames, frames[1:])
    ):
        raise ValueError("S3 frames must be nonnegative increasing integers")
    if any(type(t) not in (int, float) or not math.isfinite(t) or t < 0 for t in times) or any(
        b <= a for a, b in zip(times, times[1:])
    ):
        raise ValueError("S3 timestamps must be finite, nonnegative and strictly increasing")


def make_record(kind: str, protocol: dict, *, identities: dict, sources: dict,
                timing: dict, units: dict, payload: dict, status: str = "ok",
                reasons: list[str] | None = None) -> dict:
    if kind not in SCHEMAS:
        raise ValueError(f"Unknown S3 record kind: {kind}")
    return validate_record({
        "schema_version": 1, "kind": kind, "revision": SCHEMAS[kind],
        "protocol_sha256": semantic_hash(protocol), "identities": identities,
        "sources": sources, "timing": timing, "units": units,
        "status": status, "reasons": reasons or [], "payload": payload,
    })


def validate_record(value: dict, *, kind: str | None = None,
                    protocol_sha256: str | None = None) -> dict:
    expected = {"schema_version", "kind", "revision", "protocol_sha256",
                "identities", "sources", "timing", "units", "status", "reasons", "payload"}
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError("Malformed S3 record envelope")
    actual_kind = value["kind"]
    if (type(value["schema_version"]) is not int or value["schema_version"] != 1
            or actual_kind not in SCHEMAS or value["revision"] != SCHEMAS[actual_kind]
            or (kind is not None and actual_kind != kind)):
        raise ValueError("Unexpected S3 record kind or revision")
    validate_hash(value["protocol_sha256"])
    if protocol_sha256 is not None and value["protocol_sha256"] != protocol_sha256:
        raise ValueError("S3 protocol identity changed")
    for field in ("identities", "sources", "timing", "units", "payload"):
        if not isinstance(value[field], dict):
            raise ValueError(f"S3 {field} must be an object")
    if value["status"] not in ("ok", "failed", "unavailable", "withheld"):
        raise ValueError("Unexpected S3 record status")
    reasons = value["reasons"]
    if (not isinstance(reasons, list) or any(not isinstance(reason, str) or not reason for reason in reasons)
            or (value["status"] != "ok" and not reasons)):
        raise ValueError("An unavailable S3 record requires explicit reasons")
    if value["timing"].keys() - value["identities"].keys():
        raise ValueError("S3 timing role has no source identity")
    for source in value["identities"].values():
        if not isinstance(source, dict):
            raise ValueError("S3 role identity must be an object")
        try:
            identity(**source)
        except TypeError as exc:
            raise ValueError("Malformed S3 role identity") from exc
    for checksum in value["sources"].values():
        validate_hash(checksum)
    for timing in value["timing"].values():
        if not isinstance(timing, dict) or set(timing) != {"frame_indices", "timestamps_s"}:
            raise ValueError("Malformed S3 timing")
        validate_timing(timing)
    if any(unit not in UNITS for unit in value["units"].values()):
        raise ValueError("Unsupported S3 unit")
    semantic_hash(value)
    return value


def verify_role(first: dict, first_role: str, second: dict, second_role: str) -> None:
    """Join records only when they describe the same original observations."""
    left, right = first["identities"][first_role], second["identities"][second_role]
    keys = ("case_id", "person_id", "route", "observation_sha256")
    if any(left[key] != right[key] for key in keys):
        raise ValueError("S3 observation identities differ")
    if first["timing"][first_role] != second["timing"][second_role]:
        raise ValueError("S3 original frame indices or timestamps differ")
    if left["model"] and right["model"] and left != right:
        raise ValueError("S3 person-model identities differ")
    if first["protocol_sha256"] != second["protocol_sha256"]:
        raise ValueError("S3 protocol identities differ")
    common = first["units"].keys() & second["units"].keys()
    if any(first["units"][key] != second["units"][key] for key in common):
        raise ValueError("S3 units differ")


def load_record(path: Path, **expectations) -> dict:
    return validate_record(read_json(path), **expectations)


def save_record(path: Path, value: dict) -> None:
    write_json(path, validate_record(value))
