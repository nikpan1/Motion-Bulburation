import csv
import json

import cv2
import numpy as np
import pytest

from motion_bulbulation.data_audit import audit_dataset, check_annotation_bounds, digest, inspect_array


@pytest.fixture
def sample(tmp_path):
    root = tmp_path / "dataset"
    root.mkdir()
    files, rows = [], []
    for recording, person in (("PM_038", 4), ("PM_043", 5)):
        for camera in (17, 18):
            name = f"videos/Ex6/{recording}-Camera{camera}-30fps{'-transposed' if camera == 18 else ''}.mp4"
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, (32, 32))
            assert writer.isOpened()
            for _ in range(25):
                writer.write(np.zeros((32, 32, 3), dtype=np.uint8))
            writer.release()
            files.append(path)
            path = root / f"2d_joints/Ex6/{recording}-c{camera}-30fps.npy"
            path.parent.mkdir(parents=True, exist_ok=True)
            np.save(path, np.ones((25, 26, 2)))
            files.append(path)
        path = root / f"3d_joints/Ex6/{recording}-30fps.npy"
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, np.ones((26, 26, 4)))
        files.append(path)
        for rep in range(1, 21):
            rows.append(dict(video_id=recording, repetition_number=rep, person_id=person,
                             exercise_id=6, first_frame=rep, last_frame=rep,
                             mocap_erroneous=0, lights_on=1, extra_person_in_cam17=0,
                             extra_person_in_cam18=0, correctness=1))
    for filename in ("sample-segmentation.csv", "Segmentation.csv"):
        path = root / filename
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=";")
            writer.writeheader()
            writer.writerows(rows)
        if filename == "Segmentation.csv":
            files.append(path)
    entries = [{"path": str(p.relative_to(root)).replace("\\", "/"),
                "bytes": p.stat().st_size, "sha256": digest(p)} for p in files]
    (root / "manifest.json").write_text(json.dumps({"files": entries}), encoding="utf-8")
    return root, tmp_path / "audit.json"


def test_audit_distinguishes_integrity_from_semantics(sample):
    result = audit_dataset(*sample)
    assert result["errors"] == []
    assert result["summary"]["annotations"] == 40
    assert result["summary"]["videos"] == 4
    assert result["videos"]["videos/Ex6/PM_038-Camera17-30fps.mp4"]["decoded_frame_count"] == 25
    assert any("length mismatch" in item for item in result["warnings"])
    assert not result["reference_metrics_ready"]
    assert result["semantics"]["annotation_index_base"]["value"] is None
    assert result["semantics"]["provisional_video_reader"]["status"] == "experimental_assumption"


def test_audit_flags_corruption_and_missing_files(sample):
    root, output = sample
    (root / "3d_joints/Ex6/PM_038-30fps.npy").write_bytes(b"bad")
    (root / "2d_joints/Ex6/PM_043-c17-30fps.npy").unlink()
    result = audit_dataset(root, output)
    assert result["status"] == "failed"
    assert any("Integrity mismatch" in item for item in result["errors"])
    assert any("Missing file" in item for item in result["errors"])


def test_nonfinite_trajectory_and_annotation_bounds(tmp_path):
    path = tmp_path / "3d_joints" / "bad.npy"
    path.parent.mkdir()
    values = np.ones((3, 26, 4))
    values[0, 0, 0] = np.nan
    np.save(path, values)
    assert inspect_array(path)["finite"] is False
    row = dict(video_id="PM_038", repetition_number=1, first_frame=20, last_frame=30,
               person_id=4, exercise_id=6, correctness=1)
    assert check_annotation_bounds([row], {"PM_038": 10})


def test_reject_output_inside_source(sample):
    root, _ = sample
    with pytest.raises(ValueError, match="outside"):
        audit_dataset(root, root / "audit.json")


def test_missing_annotations_and_scalar_array_still_write_report(sample):
    root, output = sample
    (root / "sample-segmentation.csv").unlink()
    (root / "Segmentation.csv").write_text("wrong;columns\n1;2\n", encoding="utf-8")
    np.save(root / "3d_joints/Ex6/PM_038-30fps.npy", np.array(1.0))
    result = audit_dataset(root, output)
    assert result["status"] == "failed"
    assert output.is_file()
    assert sum("Cannot read annotations" in message for message in result["errors"]) == 2
    assert any("Invalid trajectory values or shape" in message for message in result["errors"])
