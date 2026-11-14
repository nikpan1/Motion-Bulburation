"""Version and isolate S3 protocols and generated artifacts."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from .data_audit import digest
from .experiment_manifest import semantic_hash

REPOSITORY = Path(__file__).resolve().parents[2]
CONFIG_ROOT = REPOSITORY / "configs" / "s3"
RUN_ROOT = REPOSITORY / "data" / "poc" / "runs" / "s3"
REVISION = "model-guided-1"
SECTIONS = {"alignment", "parameters", "quality", "criterion", "search", "evaluation"}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                            delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(content)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def verify_baseline(directory: Path) -> dict:
    baseline = read_json(CONFIG_ROOT / "baseline.json")
    for name, expected in baseline["files"].items():
        if digest(directory / name) != expected:
            raise ValueError(f"S2.26 baseline checksum mismatch: {name}")
    protocol = read_json(directory / "protocol.json")
    checksum = protocol.pop("semantic_sha256")
    summary = read_json(directory / "summary.json")
    if (checksum != semantic_hash(protocol) or checksum != baseline["protocol_semantic_sha256"]
            or summary["protocol_sha256"] != checksum or summary["status"] != baseline["status"]):
        raise ValueError("S2.26 baseline protocol or acceptance status differs")
    return baseline


def _complete(value) -> bool:
    if isinstance(value, dict):
        return bool(value) and all(_complete(item) for item in value.values())
    if isinstance(value, list):
        return bool(value) and all(_complete(item) for item in value)
    return value is not None


def load_s3_protocol(path: Path, *, evaluation: bool = False) -> dict:
    protocol = read_json(path)
    fields = SECTIONS | {"schema_version", "revision", "status", "baseline_protocol_sha256"}
    if (set(protocol) != fields or type(protocol["schema_version"]) is not int
            or protocol["schema_version"] != 1 or protocol["revision"] != REVISION
            or protocol["status"] not in ("draft", "frozen")):
        raise ValueError("Unsupported S3 protocol schema, revision or status")
    baseline = read_json(CONFIG_ROOT / "baseline.json")
    if protocol["baseline_protocol_sha256"] != baseline["protocol_semantic_sha256"]:
        raise ValueError("S3 protocol refers to a different S2 baseline")
    if any(value is not None and not isinstance(value, dict)
           for key, value in protocol.items() if key in SECTIONS):
        raise ValueError("S3 policy sections must be objects or explicitly pending")
    if evaluation and protocol["status"] != "frozen":
        raise ValueError("S3 evaluation requires a frozen protocol")
    if protocol["status"] == "frozen" and not _complete(protocol):
        raise ValueError("Frozen S3 protocol has incomplete policies")
    return protocol


def output_directory(path: Path) -> Path:
    path = path.resolve()
    if not path.is_relative_to(RUN_ROOT.resolve()):
        raise ValueError("S3 artifacts must stay under data/poc/runs/s3")
    return path


def checkpoint_key(protocol: dict, revision: str, sources: dict) -> str:
    return semantic_hash({"schema": REVISION, "protocol": semantic_hash(protocol),
                          "stage_revision": revision, "sources": sources})
