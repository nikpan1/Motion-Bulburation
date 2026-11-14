"""Read-only audit of the pinned two-recording REHAB24-6 sample."""

import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

SOURCE = "https://zenodo.org/records/13305826"
RECORDINGS = {"PM_038": 4, "PM_043": 5}


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_annotations(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    integer_fields = ("repetition_number", "exercise_id", "person_id", "first_frame",
                      "last_frame", "mocap_erroneous", "lights_on",
                      "extra_person_in_cam17", "extra_person_in_cam18", "correctness")
    for row in rows:
        for field in integer_fields:
            row[field] = int(row[field])
    return rows


def inspect_array(path: Path) -> dict:
    values = np.load(path, allow_pickle=False)
    components = 4 if "3d_joints" in path.parts else 2
    valid_shape = values.ndim == 3 and values.shape[1:] == (26, components)
    result = {"shape": list(values.shape), "dtype": str(values.dtype),
              "valid_shape": valid_shape, "finite": bool(np.isfinite(values).all())}
    if valid_shape and values.size and result["finite"]:
        result.update(component_min=values.min(axis=(0, 1)).tolist(),
                      component_max=values.max(axis=(0, 1)).tolist())
        if components == 4:
            result["fourth_component"] = {"all_one": bool(np.all(values[:, :, 3] == 1)),
                "interpretation": "Consistent with homogeneous coordinates; source does not confirm semantics."}
    return result


def inspect_video(path: Path) -> dict:
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise ValueError(f"Cannot open video: {path}")
    try:
        result = {"fps": capture.get(cv2.CAP_PROP_FPS),
                  "metadata_frame_count": int(capture.get(cv2.CAP_PROP_FRAME_COUNT)),
                  "width": int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                  "height": int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))}
        count = 0
        while capture.grab():
            count += 1
        result["decoded_frame_count"] = count
        return result
    finally:
        capture.release()


def check_annotation_bounds(rows: list[dict], frame_counts: dict[str, int]) -> list[str]:
    errors = []
    seen = set()
    for row in rows:
        key = (row["video_id"], row["repetition_number"])
        if key in seen:
            errors.append(f"Duplicate annotation {key}")
        seen.add(key)
        count = frame_counts.get(row["video_id"])
        first, last = row["first_frame"], row["last_frame"]
        # Test both plausible source bases, without claiming that either is verified.
        valid_zero = count is not None and 0 <= first <= last < count
        valid_one = count is not None and 1 <= first <= last <= count
        if not (valid_zero or valid_one):
            errors.append(f"Annotation outside available video frames: {key} [{first}, {last}]")
        if row["person_id"] != RECORDINGS.get(row["video_id"]):
            errors.append(f"Unexpected participant: {key}")
        if row["exercise_id"] != 6 or row["correctness"] not in (0, 1):
            errors.append(f"Invalid exercise or correctness: {key}")
    return errors


def audit_dataset(root: Path, output: Path) -> dict:
    root, output = root.resolve(), output.resolve()
    if output.is_relative_to(root):
        raise ValueError("Audit output must be outside the source dataset directory")
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors, warnings, files, arrays, videos = [], [], [], {}, {}
    for entry in manifest["files"]:
        relative = entry["path"]
        path = (root / relative).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Manifest path escapes dataset: {relative}")
        item = {"path": relative, "exists": path.is_file()}
        if not item["exists"]:
            errors.append(f"Missing file: {relative}")
        else:
            item.update(bytes=path.stat().st_size, sha256=digest(path))
            item["checksum_matches"] = item["sha256"] == entry["sha256"]
            item["size_matches"] = item["bytes"] == entry["bytes"]
            if not item["checksum_matches"] or not item["size_matches"]:
                errors.append(f"Integrity mismatch: {relative}")
            try:
                if relative.endswith("30fps.npy"):
                    arrays[relative] = inspect_array(path)
                    if not arrays[relative]["valid_shape"] or not arrays[relative]["finite"]:
                        errors.append(f"Invalid trajectory values or shape: {relative}")
                elif relative.endswith(".mp4"):
                    videos[relative] = inspect_video(path)
                    video = videos[relative]
                    if video["decoded_frame_count"] != video["metadata_frame_count"]:
                        errors.append(f"Video decode count mismatch: {relative}")
                    if not np.isclose(video["fps"], 30) or not video["decoded_frame_count"]:
                        errors.append(f"Invalid frame rate or empty video: {relative}")
            except (OSError, ValueError) as exc:
                errors.append(f"Cannot inspect {relative}: {exc}")
        files.append(item)
    expected_videos = {f"videos/Ex6/{r}-Camera{c}-30fps{'-transposed' if c == 18 else ''}.mp4"
                       for r in RECORDINGS for c in (17, 18)}
    expected_arrays = {f"3d_joints/Ex6/{r}-30fps.npy" for r in RECORDINGS} | {
        f"2d_joints/Ex6/{r}-c{c}-30fps.npy" for r in RECORDINGS for c in (17, 18)}
    if set(videos) != expected_videos:
        errors.append("Expected four sample videos")
    if set(arrays) != expected_arrays:
        errors.append("Expected six sample 30 FPS joint arrays")
    def annotations_or_error(filename: str) -> list[dict]:
        try:
            return read_annotations(root / filename)
        except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
            errors.append(f"Cannot read annotations {filename}: {exc}")
            return []

    rows = annotations_or_error("sample-segmentation.csv")
    original_rows = [row for row in annotations_or_error("Segmentation.csv")
                     if row.get("video_id") in RECORDINGS]
    if rows != original_rows:
        errors.append("Sample annotations differ from the original table selection")
    if len(rows) != 40:
        errors.append(f"Expected 40 sample annotations, found {len(rows)}")
    frame_counts = {}
    for recording in RECORDINGS:
        counts = [v["decoded_frame_count"] for p, v in videos.items() if recording in p]
        if counts:
            frame_counts[recording] = min(counts)
            if len(set(counts)) != 1:
                errors.append(f"Camera video counts differ: {recording}")
            for path, array in arrays.items():
                if recording in path and array["shape"] and array["shape"][0] != min(counts):
                    warnings.append(f"Video/trajectory length mismatch: {path} has {array['shape'][0]}, video has {min(counts)}")
    errors.extend(check_annotation_bounds(rows, frame_counts))
    semantics = {
        "annotation_fps": {"value": 30, "status": "documented", "source": SOURCE},
        "annotation_end": {"value": "inclusive", "status": "supported_by_field_description",
                           "source": "Segmentation.txt: number of the last frame of the repetition"},
        "annotation_index_base": {"value": None, "status": "unresolved",
                                  "reason": "Neither source page nor Segmentation.txt states zero versus one based indexing; both fit sample bounds."},
        "video_decoder_index_base": {"value": 0, "status": "implementation_convention"},
        "provisional_video_reader": {"index_base": 0, "end_inclusive": True,
                                     "status": "experimental_assumption",
                                     "rule": "Decode original first_frame through last_frame inclusive, only if last_frame is below the actual decoded count; do not shift or pad trajectories to match video."},
        "joint_order": {"status": "documented", "source": "joints_names.txt"},
        "stored_3d_units": {"value": None, "status": "unresolved",
                            "reason": "Source describes upstream virtual centimeters, but stored head heights near 1.5 and body spans near 1.8 suggest a later metric conversion; this is not documented."},
        "stored_3d_axes": {"value": None, "status": "unresolved",
                           "reason": "Y appears vertical from head/toe ordering; handedness and global axes are not documented."},
        "fourth_3d_component": {"value": "see per-array observations", "status": "observed_not_documented",
                               "reason": "Consistent with homogeneous coordinates; not evidence of a confidence score."},
        "stored_2d_units": {"value": "pixels", "status": "documented", "source": SOURCE},
        "stored_2d_projection": {"value": "c17/c18 identify cameras", "status": "partially_documented",
                                 "reason": "Mapping to the transposed Camera18 display and exact synchronization need an overlay check."},
    }
    warnings.extend(f"Unresolved semantics: {key}" for key, value in semantics.items()
                    if value["status"] in ("unresolved", "observed_not_documented", "partially_documented"))
    result = {"schema_version": 1, "dataset_root": str(root), "source": SOURCE,
              "manifest_sha256": digest(manifest_path),
              "sample_annotations_sha256": digest(root / "sample-segmentation.csv") if (root / "sample-segmentation.csv").is_file() else None,
              "status": "failed" if errors else "passed_with_warnings",
              "summary": {"files": len(files), "videos": len(videos), "arrays_30fps": len(arrays),
                          "annotations": len(rows), "correct": sum(r["correctness"] == 1 for r in rows),
                          "incorrect": sum(r["correctness"] == 0 for r in rows)},
              "files": files, "videos": videos, "arrays": arrays, "annotations": rows,
              "semantics": semantics, "errors": errors, "warnings": warnings,
              "reference_metrics_ready": False,
              "policy": "Preserve raw reference values. Unresolved units, frame origin and projection prohibit verified metric evaluation; explicit diagnostic assumptions must be labeled and cannot count as resolved semantics."}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return result
