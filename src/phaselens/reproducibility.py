"""Capture immutable run provenance without copying private media into Git."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import uuid
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any, Mapping

from phaselens.contracts import RunManifest


def canonical_json(value: Any) -> bytes:
    """Encode semantic JSON consistently, independent of dictionary insertion order."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def dependency_snapshot() -> dict[str, str]:
    """Record installed package versions only, never credentials or local paths."""
    packages = sorted({
        (dist.metadata["Name"].lower(), dist.version)
        for dist in metadata.distributions()
        if dist.metadata.get("Name")
    })
    return {
        "python": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "dependencies_json": canonical_json(packages).decode("utf-8"),
        "dependencies_sha256": sha256_json(packages),
    }


def git_state(repo: str | Path) -> tuple[str | None, bool]:
    """Return revision and dirty status; untracked source files count as dirty."""
    root = Path(repo)
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, check=False,
        capture_output=True, text=True,
    )
    if revision.returncode != 0:
        return None, True
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=normal"],
        cwd=root, check=False, capture_output=True, text=True,
    )
    return revision.stdout.strip(), status.returncode != 0 or bool(status.stdout.strip())


def make_run_manifest(
    *,
    repo: str | Path,
    config: Mapping[str, Any],
    data_manifest: str | Path,
    split_manifest: str | Path,
    seed: int,
    input_artifacts: tuple[dict[str, str], ...],
    output_ids: tuple[str, ...],
    semantic_output: Any,
    status: str = "ok",
    reason_codes: tuple[str, ...] = (),
    model_file: str | Path | None = None,
    provenance: dict[str, str] | None = None,
) -> RunManifest:
    """Build a validated manifest after a run has produced its semantic output.

    The caller owns input authorization and must keep raw media in ignored
    storage. ``semantic_output`` excludes volatile timestamps and run IDs.
    """
    revision, dirty = git_state(repo)
    return RunManifest(
        run_id=str(uuid.uuid4()),
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        status=status,
        random_seed=seed,
        config_sha256=sha256_json(dict(config)),
        data_manifest_sha256=sha256_file(data_manifest),
        split_manifest_sha256=sha256_file(split_manifest),
        input_artifacts=input_artifacts,
        output_ids=output_ids,
        environment=dependency_snapshot(),
        code_revision=revision,
        code_dirty=dirty,
        model_sha256=sha256_file(model_file) if model_file else None,
        semantic_output_sha256=sha256_json(semantic_output),
        reason_codes=reason_codes,
        provenance=provenance or {},
    )


def save_run_manifest(manifest: RunManifest, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target
