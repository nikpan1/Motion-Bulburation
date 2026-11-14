"""Import native reference trajectories as explicitly limited diagnostics."""

import json
from pathlib import Path

import numpy as np

from .data_audit import digest
from .movement import MovementRecord
from .video_reader import get_case, load_manifest

SHARED_JOINTS = {"LeftUpLeg": "left_hip", "LeftLeg": "left_knee", "LeftFoot": "left_ankle",
                 "RightUpLeg": "right_hip", "RightLeg": "right_knee", "RightFoot": "right_ankle",
                 "LeftArm": "left_shoulder", "RightArm": "right_shoulder"}
UNCERTAINTIES = ["Annotation index origin and video/reference synchronization are unverified.",
                 "PM_038 has one more trajectory frame than video frames; no silent shift or trimming is applied.",
                 "Stored 3D units and global axes are undocumented; no metric conversion is applied.",
                 "Shared anatomical joint mapping follows native skeleton labels and remains provisional."]


def checked_source(root: Path, relative: str, audit: dict) -> tuple[Path, str]:
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Reference path escapes dataset directory")
    entries = {entry["path"]: entry for entry in audit["files"]}
    if relative not in entries:
        raise ValueError(f"Reference source absent from audit: {relative}")
    entry = entries[relative]
    if not path.is_file() or path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
        raise ValueError(f"Reference source changed or missing: {relative}")
    return path, entry["sha256"]


def read_joint_names(path: Path) -> tuple[str, ...]:
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        index, name = line.split(":", 1)
        if int(index.strip()) != len(names) or not name.strip():
            raise ValueError("Native joint labels must have consecutive explicit indices")
        names.append(name.strip())
    if len(names) != 26 or len(set(names)) != 26:
        raise ValueError("Expected 26 unique native joint labels")
    return tuple(names)


def import_reference(dataset_root: Path, manifest_path: Path, audit_path: Path, case_id: str,
                     *, dimension: int = 3, allow_excluded: bool = False,
                     allow_held_out: bool = False) -> MovementRecord:
    if dimension not in (2, 3):
        raise ValueError("Reference dimension must be 2 or 3")
    root = dataset_root.resolve()
    manifest = load_manifest(manifest_path)
    if digest(audit_path) != manifest["provenance"]["audit_sha256"]:
        raise ValueError("Audit differs from frozen manifest provenance")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("errors") or audit.get("status") != "passed_with_warnings":
        raise ValueError("Reference import requires an audit without integrity errors")
    if Path(audit["dataset_root"]).resolve() != root:
        raise ValueError("Audit belongs to another dataset directory")
    case = get_case(manifest, case_id, allow_excluded=allow_excluded, allow_held_out=allow_held_out)
    original = next((row for row in audit["annotations"]
                     if row["video_id"] == case["recording_id"] and row["repetition_number"] == case["repetition_number"]), None)
    if original is None or any(original[key] != case[key] for key in ("first_frame", "last_frame", "person_id", "exercise_id")):
        raise ValueError("Manifest case disagrees with audited annotation")
    suffix = f"-c{case['camera']}" if dimension == 2 else ""
    relative = f"{dimension}d_joints/Ex{case['exercise_id']}/{case['recording_id']}{suffix}-30fps.npy"
    path, checksum = checked_source(root, relative, audit)
    names_path, names_hash = checked_source(root, "joints_names.txt", audit)
    native_names = read_joint_names(names_path)
    raw = np.load(path, allow_pickle=False)
    expected_components = 4 if dimension == 3 else 2
    if raw.ndim != 3 or raw.shape[1:] != (26, expected_components):
        raise ValueError("Reference array has an unexpected shape")
    first, last = case["first_frame"], case["last_frame"]
    if not 0 <= first <= last < raw.shape[0] or last >= audit["videos"][case["video_path"]]["decoded_frame_count"]:
        raise ValueError("Reference repetition bounds exceed available trajectory or video")
    selected = raw[first:last + 1].copy()
    positions = selected[:, :, :dimension]
    if not np.isfinite(selected).all():
        raise ValueError("Audited reference contains nonfinite values")
    names = tuple(SHARED_JOINTS.get(name, name) for name in native_names)
    metadata = {"metric_ready": False, "reference_metrics_ready": False,
                "diagnostic_only": True, "uncertainty": list(UNCERTAINTIES),
                "indexing": "Experimental zero-based inclusive slice; source synchronization unverified.",
                "case_id": case_id, "camera": case["camera"], "native_joint_names": list(native_names),
                "joint_mapping": dict(zip(native_names, names)),
                "joint_mapping_rationale": "UpLeg is the proximal upper-leg joint, Leg the knee, Foot the ankle. Arm is the upper-arm root used provisionally for shoulder center; Shoulder is retained separately as the clavicle-chain joint.",
                "joint_mapping_verified_anatomically": False,
                "projection_verified": False}
    if dimension == 2:
        metadata["uncertainty"].append("Stored pixel projection, including Camera18 transpose, has not been aligned to the decoded image.")
    frame = {"name": "dataset_native" if dimension == 3 else "image",
             "axes": "Unverified raw dataset axes" if dimension == 3 else "Native pixel projection axes; displayed-video transform unverified",
             "origin": "Unverified dataset origin" if dimension == 3 else "Native projection origin; displayed-video transform unverified"}
    extras = {"native_fourth_component": selected[:, :, 3].tolist()} if dimension == 3 else {}
    return MovementRecord(positions=positions, joint_names=names,
                          timestamps_s=np.arange(first, last + 1) / case["fps"],
                          frame_indices=np.arange(first, last + 1), valid=np.isfinite(positions).all(axis=-1),
                          source={"kind": "reference", "id": f"rehab24-6:{case_id}:{dimension}d",
                                  "provenance": {"source_path": relative, "sha256": checksum,
                                                 "joint_names_sha256": names_hash,
                                                 "audit_sha256": manifest["provenance"]["audit_sha256"],
                                                 "manifest_sha256": manifest["semantic_sha256"]}},
                          coordinate_frame=frame, units="dataset_native" if dimension == 3 else "px",
                          metadata=metadata, extras=extras)


def export_reference(dataset_root: Path, manifest_path: Path, audit_path: Path, case_id: str,
                     output: Path, *, allow_excluded: bool = False, allow_held_out: bool = False) -> dict:
    if output.resolve().is_relative_to(dataset_root.resolve()):
        raise ValueError("Reference output must be outside the source dataset")
    records = {dimension: import_reference(dataset_root, manifest_path, audit_path, case_id,
                    dimension=dimension, allow_excluded=allow_excluded, allow_held_out=allow_held_out)
               for dimension in (3, 2)}
    for dimension, record in records.items():
        record.save(output / f"reference-{dimension}d.json")
    return {"case_id": case_id, "frames": len(records[3].frame_indices),
            "first_frame": int(records[3].frame_indices[0]), "last_frame": int(records[3].frame_indices[-1]),
            "source_kind": "reference", "reference_metrics_ready": False,
            "diagnostic_only": True, "artifacts": [str(output / f"reference-{d}d.json") for d in (3, 2)]}
