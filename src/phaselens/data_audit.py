"""Audit PhaseLens data provenance and leakage boundaries.

The manifest is JSON syntax with a ``.yaml`` extension: JSON is a YAML 1.2
subset, and this keeps the foundational audit independent of a YAML parser.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
SPLITS = (
    "development",
    "train",
    "validation",
    "locked_test_new_person",
    "locked_test_new_exercise_family",
    "locked_test_combined",
)
BASE_SPLITS = frozenset(("development", "train", "validation"))
LOCKED_SPLITS = frozenset(SPLITS) - BASE_SPLITS
REQUIRED_ASSET_FIELDS = (
    "asset_id",
    "source_id",
    "origin_recording_id",
    "subject_id",
    "session_id",
    "exercise_family_id",
    "split",
    "modality",
    "access_status",
    "license",
    "permitted_uses",
)


def _load(path: str | Path) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError("manifest root must be a mapping")
    return data


def _id(asset: dict[str, Any], index: int) -> str:
    value = asset.get("asset_id")
    return str(value) if value else f"asset[{index}]"


def audit_manifest(path: str | Path) -> dict[str, Any]:
    """Return a JSON-serializable structural/leakage report, without I/O media checks.

    ``ok`` means that declared assets obey the split policy. It does *not* mean
    that a data slice is materialized or sufficiently populated for evaluation.
    ``ready`` additionally requires a local RGB reference/execution pair with
    declared hashes, and nonempty fit and locked-test partitions.
    """

    issues: list[str] = []
    warnings: list[str] = []
    try:
        manifest = _load(path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return {"ok": False, "ready": False, "issues": [f"cannot read manifest: {exc}"], "warnings": []}

    if manifest.get("schema_version") != SCHEMA_VERSION:
        issues.append(f"schema_version must be {SCHEMA_VERSION}")
    split_specs = manifest.get("splits")
    if not isinstance(split_specs, dict) or set(split_specs) != set(SPLITS):
        issues.append(f"splits must define exactly: {', '.join(SPLITS)}")
        split_specs = {}
    else:
        for split in SPLITS:
            spec = split_specs[split]
            if not isinstance(spec, dict):
                issues.append(f"split {split}: specification must be a mapping")
                continue
            expected_locked = split in LOCKED_SPLITS
            if spec.get("locked") is not expected_locked:
                issues.append(f"split {split}: locked must be {expected_locked}")
            expected_labels = "inference_only" if expected_locked else "development"
            if spec.get("label_access") != expected_labels:
                issues.append(f"split {split}: label_access must be {expected_labels}")

    assets = manifest.get("assets")
    if not isinstance(assets, list):
        issues.append("assets must be a list")
        assets = []
    seen_ids: set[str] = set()
    by_origin: dict[tuple[str, str], set[str]] = defaultdict(set)
    by_hash: dict[str, set[str]] = defaultdict(set)
    by_session: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    by_subject: dict[str, set[str]] = defaultdict(set)
    by_family: dict[str, set[str]] = defaultdict(set)
    counts = {split: 0 for split in SPLITS}
    verified_rgb_pairs: dict[str, set[str]] = defaultdict(set)
    pair_assets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    valid_assets: dict[str, dict[str, Any]] = {}
    for i, obj in enumerate(assets):
        if not isinstance(obj, dict):
            issues.append(f"asset[{i}] must be a mapping")
            continue
        aid = _id(obj, i)
        missing = [field for field in REQUIRED_ASSET_FIELDS if not obj.get(field)]
        if missing:
            issues.append(f"{aid}: missing {', '.join(missing)}")
            continue
        text_fields = REQUIRED_ASSET_FIELDS[:-1]
        invalid_text = [field for field in text_fields if not isinstance(obj[field], str)]
        if invalid_text or not isinstance(obj["permitted_uses"], list):
            issues.append(f"{aid}: invalid field types: {', '.join(invalid_text or ['permitted_uses'])}")
            continue
        if aid in seen_ids:
            issues.append(f"duplicate asset_id: {aid}")
        seen_ids.add(aid)
        valid_assets[aid] = obj
        split = obj["split"]
        if split not in SPLITS:
            issues.append(f"{aid}: unknown split {split!r}")
            continue
        counts[split] += 1
        by_origin[(obj["source_id"], obj["origin_recording_id"])].add(split)
        if isinstance(obj.get("sha256"), str):
            by_hash[obj["sha256"]].add(split)
        by_session[(obj["source_id"], obj["subject_id"], obj["session_id"])].add(split)
        by_subject[obj["subject_id"]].add(split)
        by_family[obj["exercise_family_id"]].add(split)
        if obj.get("pair_id"):
            pair_assets[str(obj["pair_id"])].append(obj)
        if split in LOCKED_SPLITS and obj.get("tuning_label_access") not in (None, "none"):
            issues.append(f"{aid}: locked-test tuning labels must be inaccessible")
        if obj["access_status"] not in ("planned", "downloaded_unverified", "verified"):
            issues.append(f"{aid}: invalid access_status")
        if obj["access_status"] == "verified":
            digest = obj.get("sha256")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                issues.append(f"{aid}: verified asset requires lowercase SHA-256")
            if not obj.get("local_path"):
                issues.append(f"{aid}: verified asset requires local_path")
            if obj["modality"] == "rgb_video" and obj.get("pair_id") and obj.get("pair_role") in ("reference", "execution"):
                verified_rgb_pairs[str(obj["pair_id"])].add(str(obj["pair_role"]))

    for (source, origin), partitions in sorted(by_origin.items()):
        if len(partitions) > 1:
            issues.append(f"source recording {source}/{origin} crosses splits: {sorted(partitions)}")
    for digest, partitions in sorted(by_hash.items()):
        if len(partitions) > 1:
            issues.append(f"identical SHA-256 {digest} crosses splits: {sorted(partitions)}")
    for aid, obj in valid_assets.items():
        parent_id = obj.get("derived_from_asset_id")
        if parent_id is None:
            continue
        parent = valid_assets.get(parent_id)
        if parent is None:
            issues.append(f"{aid}: derived_from_asset_id {parent_id!r} not found")
        elif (obj["split"], obj["origin_recording_id"]) != (parent["split"], parent["origin_recording_id"]):
            issues.append(f"{aid}: derivative crosses split or changes origin recording")
    for (source, subject, session), partitions in sorted(by_session.items()):
        if len(partitions) > 1:
            issues.append(f"session {source}/{subject}/{session} crosses splits: {sorted(partitions)}")
    # Development, train, and validation are subject-disjoint so a person cannot
    # tune or validate on their own training footage.
    for subject, partitions in sorted(by_subject.items()):
        if len(partitions & BASE_SPLITS) > 1:
            issues.append(f"subject {subject} crosses development/train/validation: {sorted(partitions & BASE_SPLITS)}")
        if "locked_test_new_person" in partitions and partitions & BASE_SPLITS:
            issues.append(f"subject {subject} leaks into locked_test_new_person")
        if "locked_test_combined" in partitions and partitions & BASE_SPLITS:
            issues.append(f"subject {subject} leaks into locked_test_combined")
    for family, partitions in sorted(by_family.items()):
        if "locked_test_new_exercise_family" in partitions and partitions & BASE_SPLITS:
            issues.append(f"exercise family {family} leaks into locked_test_new_exercise_family")
        if "locked_test_combined" in partitions and partitions & BASE_SPLITS:
            issues.append(f"exercise family {family} leaks into locked_test_combined")
    base_subjects = {subject for subject, partitions in by_subject.items() if partitions & BASE_SPLITS}
    base_families = {family for family, partitions in by_family.items() if partitions & BASE_SPLITS}
    for aid, obj in valid_assets.items():
        if obj["split"] == "locked_test_new_person" and obj["exercise_family_id"] not in base_families:
            issues.append(f"{aid}: new-person case also has a new family; use locked_test_combined")
        if obj["split"] == "locked_test_new_exercise_family" and obj["subject_id"] not in base_subjects:
            issues.append(f"{aid}: new-family case also has a new person; use locked_test_combined")
    for pair_id, pair in sorted(pair_assets.items()):
        roles = [str(item.get("pair_role")) for item in pair]
        if sorted(roles) != ["execution", "reference"]:
            issues.append(f"pair {pair_id}: requires exactly one reference and one execution")
        if len({item["exercise_family_id"] for item in pair}) > 1 or len({item.get("task_variant") for item in pair}) > 1:
            issues.append(f"pair {pair_id}: reference/execution tasks differ")
        if len({item["split"] for item in pair}) > 1:
            issues.append(f"pair {pair_id}: reference/execution cross splits")

    if not assets:
        warnings.append("no assets declared; split policy is structurally valid but unpopulated")
    if not counts["train"] or not counts["validation"]:
        warnings.append("train and validation partitions are not both populated")
    if not any(counts[s] for s in LOCKED_SPLITS):
        warnings.append("locked test partitions are unpopulated")
    pair_count = sum(roles == {"reference", "execution"} for roles in verified_rgb_pairs.values())
    if not pair_count:
        warnings.append("no verified real RGB reference/execution pair declared")
    # Pretraining corpora of future pose models cannot be inferred from this
    # manifest. Explicitly require a per-model audit before claiming novelty.
    warnings.append("pretrained-model dataset overlap is unknown until model selection and corpus audit")
    ready = not issues and pair_count > 0 and counts["train"] > 0 and counts["validation"] > 0 and any(counts[s] for s in LOCKED_SPLITS)
    return {
        "ok": not issues,
        "ready": bool(ready),
        "issues": issues,
        "warnings": warnings,
        "split_counts": counts,
        "verified_rgb_pairs_declared": pair_count,
        "schema_version": manifest.get("schema_version"),
    }


def audit_media(path: str | Path, *, root: str | Path | None = None) -> dict[str, Any]:
    """Check declared local media bytes and hashes; never fetch remote files.

    Video decoding is delegated to the ingestion adapter in Plan 2. This byte
    audit alone cannot certify a file as a readable RGB video.
    """

    try:
        manifest = _load(path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return {"ok": False, "issues": [f"cannot read manifest: {exc}"], "checked": 0}
    base = Path(root) if root is not None else Path(path).resolve().parents[2]
    issues: list[str] = []
    checked = 0
    for i, obj in enumerate(manifest.get("assets", [])):
        if not isinstance(obj, dict) or obj.get("access_status") != "verified":
            continue
        aid = _id(obj, i)
        rel = obj.get("local_path")
        if not isinstance(rel, str) or not rel:
            issues.append(f"{aid}: missing local_path")
            continue
        local = Path(rel)
        if local.is_absolute() or ".." in local.parts or not rel.startswith(".artifacts/"):
            issues.append(f"{aid}: local_path must be under .artifacts/ without traversal")
            continue
        target = (base / local).resolve()
        if not target.is_relative_to((base / ".artifacts").resolve()):
            issues.append(f"{aid}: local_path escapes artifact storage")
            continue
        if not target.is_file():
            issues.append(f"{aid}: missing file {rel}")
            continue
        digest = hashlib.sha256()
        with target.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        checked += 1
        if digest.hexdigest() != obj.get("sha256"):
            issues.append(f"{aid}: SHA-256 mismatch")
    return {"ok": not issues, "issues": issues, "checked": checked}
