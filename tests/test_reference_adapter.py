import json

import numpy as np
import pytest

from motion_bulbulation.data_audit import audit_dataset, digest
from motion_bulbulation.experiment_manifest import freeze_manifest, semantic_hash
from motion_bulbulation.reference_adapter import import_reference
from test_data_audit import sample

NAMES = ["Hips", "Spine", "Spine1", "Neck", "Head", "Head_end", "LeftShoulder", "LeftArm",
         "LeftForeArm", "LeftHand", "LeftHand_end", "RightShoulder", "RightArm", "RightForeArm",
         "RightHand", "RightHand_end", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase",
         "LeftToeBase_end", "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase", "RightToeBase_end"]


@pytest.fixture
def reference_sample(sample):
    root, audit_path = sample
    labels = root / "joints_names.txt"
    labels.write_text("\n".join(f"{i}: {name}" for i, name in enumerate(NAMES)))
    values = np.arange(26 * 26 * 4, dtype=float).reshape(26, 26, 4) / 100
    values[:, :, 3] = 1
    path = root / "3d_joints/Ex6/PM_038-30fps.npy"
    np.save(path, values)
    source_path = root / "manifest.json"
    source = json.loads(source_path.read_text())
    source["files"].append({"path": "joints_names.txt", "bytes": labels.stat().st_size, "sha256": digest(labels)})
    for entry in source["files"]:
        if entry["path"] == "3d_joints/Ex6/PM_038-30fps.npy":
            entry.update(bytes=path.stat().st_size, sha256=digest(path))
    source_path.write_text(json.dumps(source))
    audit_dataset(root, audit_path)
    manifest_path = root.parent / "frozen.json"
    freeze_manifest(root, audit_path, manifest_path)
    return root, manifest_path, audit_path


def test_exact_slice_native_fields_and_source_identity(reference_sample):
    root, manifest, audit = reference_sample
    record = import_reference(root, manifest, audit, "PM_038-r002-c17", allow_excluded=True)
    raw = np.load(root / "3d_joints/Ex6/PM_038-30fps.npy")
    np.testing.assert_array_equal(record.positions, raw[2:3, :, :3])
    np.testing.assert_array_equal(record.extras["native_fourth_component"], raw[2:3, :, 3])
    assert record.frame_indices.tolist() == [2]
    assert record.valid.all()
    assert record.source["kind"] == "reference"
    assert record.units == "dataset_native" and not record.metadata["metric_ready"]
    assert record.joint_index("left_hip") == 16
    assert record.joint_index("left_shoulder") == 7
    assert record.joint_index("LeftShoulder") == 6
    assert record.metadata["native_joint_names"] == NAMES


def test_2d_remains_separate_and_projection_unverified(reference_sample):
    root, manifest, audit = reference_sample
    record = import_reference(root, manifest, audit, "PM_038-r002-c18", dimension=2, allow_excluded=True)
    assert record.positions.shape == (1, 26, 2)
    assert record.units == "px" and record.coordinate_frame["name"] == "image"
    assert not record.metadata["projection_verified"]
    assert not record.metadata["reference_metrics_ready"]
    assert "c18" in record.source["provenance"]["source_path"]


def test_changed_array_or_audit_is_rejected(reference_sample):
    root, manifest, audit = reference_sample
    source = root / "3d_joints/Ex6/PM_038-30fps.npy"
    source.write_bytes(source.read_bytes() + b"mutation")
    with pytest.raises(ValueError, match="changed or missing"):
        import_reference(root, manifest, audit, "PM_038-r002-c17", allow_excluded=True)
    audit.write_text(audit.read_text() + "\n")
    with pytest.raises(ValueError, match="Audit differs"):
        import_reference(root, manifest, audit, "PM_038-r002-c17", allow_excluded=True)


def test_case_boundaries_must_match_audited_annotation(reference_sample):
    root, manifest_path, audit = reference_sample
    manifest = json.loads(manifest_path.read_text())
    case = next(c for c in manifest["cases"] if c["case_id"] == "PM_038-r002-c17")
    case["last_frame"] = 999
    manifest.pop("semantic_sha256")
    manifest["semantic_sha256"] = semantic_hash(manifest)
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="disagrees with audited annotation"):
        import_reference(root, manifest_path, audit, "PM_038-r002-c17", allow_excluded=True)


def test_held_out_reference_import_is_disabled_by_default(reference_sample):
    root, manifest, audit = reference_sample
    with pytest.raises(ValueError, match="Held-out"):
        import_reference(root, manifest, audit, "PM_043-r002-c17", allow_excluded=True)
