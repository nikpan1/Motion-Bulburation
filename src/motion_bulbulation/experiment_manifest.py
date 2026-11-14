"""Deterministic sample partition and reference selection for video diagnostics."""

from collections import Counter
import hashlib
import json
from pathlib import Path

from .data_audit import digest, read_annotations


def semantic_hash(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode("utf-8")).hexdigest()


def verify_audit(root: Path, audit: dict) -> None:
    if audit.get("errors") or audit.get("status") != "passed_with_warnings":
        raise ValueError("Manifest requires an audit without integrity errors")
    if root.resolve() != Path(audit["dataset_root"]).resolve():
        raise ValueError("Audit belongs to a different dataset directory")
    if digest(root / "manifest.json") != audit["manifest_sha256"]:
        raise ValueError("Source manifest changed since audit; audit again")
    if digest(root / "sample-segmentation.csv") != audit["sample_annotations_sha256"]:
        raise ValueError("Sample annotations changed since audit; audit again")
    source = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    observed = {item["path"]: item for item in audit["files"]}
    if set(observed) != {item["path"] for item in source["files"]}:
        raise ValueError("Audit file inventory differs from source manifest")
    for entry in source["files"]:
        path = (root / entry["path"]).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError("Source path escapes dataset directory")
        if path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
            raise ValueError(f"Source changed since audit: {entry['path']}")
        if observed[entry["path"]].get("sha256") != entry["sha256"]:
            raise ValueError(f"Audit checksum disagrees with source: {entry['path']}")
    if read_annotations(root / "sample-segmentation.csv") != audit["annotations"]:
        raise ValueError("Audited annotations disagree with source table")


def build_manifest(audit: dict, development_person: int = 4, held_out_person: int = 5) -> dict:
    if development_person == held_out_person:
        raise ValueError("Development and held-out participants must differ")
    cases = []
    observed = {item["path"]: item for item in audit["files"]}
    for row in sorted(audit["annotations"], key=lambda r: (r["video_id"], r["first_frame"], r["repetition_number"])):
        person = row["person_id"]
        if person not in (development_person, held_out_person):
            raise ValueError(f"Unassigned participant {person}")
        partition = "development" if person == development_person else "held_out"
        performance = f"{row['video_id']}-r{row['repetition_number']:03d}"
        reasons = []
        if row["mocap_erroneous"]:
            reasons.append("mocap_erroneous_annotation")
        orientation = row.get("cam17_orientation", "unknown")
        if orientation not in ("front", "half-profile", "profile", "side"):
            reasons.append("unknown_orientation")
        for camera in (17, 18):
            video = f"videos/Ex6/{row['video_id']}-Camera{camera}-30fps{'-transposed' if camera == 18 else ''}.mp4"
            if video not in audit["videos"] or video not in observed:
                raise ValueError(f"Case does not resolve to audited video: {video}")
            first, last = row["first_frame"], row["last_frame"]
            own_reasons = list(reasons)
            extra = row[f"extra_person_in_cam{camera}"]
            if extra:
                own_reasons.append(f"extra_person_in_camera{camera}_annotation_{extra}")
            if not 0 <= first <= last < audit["videos"][video]["decoded_frame_count"]:
                own_reasons.append("outside_provisional_zero_based_inclusive_bounds")
            key = f"ex{row['exercise_id']}-c{camera}-cam17_{orientation}"
            cases.append({"case_id": f"{performance}-c{camera}", "performance_id": performance,
                          "partition": partition, "person_id": person, "recording_id": row["video_id"],
                          "repetition_number": row["repetition_number"], "exercise_id": row["exercise_id"],
                          "camera": camera, "cam17_orientation": orientation, "reference_group": key,
                          "video_path": video, "video_sha256": observed[video]["sha256"],
                          "first_frame": first, "last_frame": last, "frame_count": last - first + 1,
                          "fps": audit["videos"][video]["fps"], "annotation": dict(row),
                          "selection": {"method": "single_annotated_performer", "roi_normalized_xyxy": [0, 0, 1, 1],
                                        "rule": "Keep the annotated performer; reject ambiguous detections during pose adaptation."},
                          "reference_metrics_ready": False, "exclusion_reasons": own_reasons})
    if len({c["case_id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate case IDs")
    references = {}
    for case in cases:
        if case["partition"] == "development" and not case["exclusion_reasons"] and case["annotation"]["correctness"] == 1:
            references.setdefault(case["reference_group"], case["case_id"])
    reference_cases = set(references.values())
    reference_performances = {c["performance_id"] for c in cases if c["case_id"] in reference_cases}
    for case in cases:
        case["reference_case_id"] = references.get(case["reference_group"])
        if case["case_id"] in reference_cases:
            case["role"] = "reference"
            case["scored"] = False
        else:
            if case["performance_id"] in reference_performances:
                case["exclusion_reasons"].append("other_view_of_reference_performance")
            if case["reference_case_id"] is None:
                case["exclusion_reasons"].append("no_eligible_development_reference_for_view")
            case["role"] = "excluded" if case["exclusion_reasons"] else "query"
            case["scored"] = case["role"] == "query"
    return {"schema_version": 1, "partition": {"development_person": development_person,
            "held_out_person": held_out_person}, "cases": cases, "references": references,
            "selection_policy": {"reference": "Earliest correct eligible development performance, ordered by recording ID and first frame, separately for camera and raw cam17_orientation.",
                "exclusion": "Any extra-person annotation excludes its camera view; a mocap-error excludes both views; every reference performance is excluded from scored queries in both views.",
                "held_out": "Manifest selection uses annotation metadata only; no held-out pose inference or parameter tuning.",
                "reader": audit["semantics"]["provisional_video_reader"],
                "reference_metrics": "Quarantined until indexing, stored units and projection are verified; raw trajectories are separate diagnostic sources."},
            "summary": {"performances": len({c["performance_id"] for c in cases}), "view_cases": len(cases),
                        "roles": dict(Counter(c["role"] for c in cases)),
                        "scored_by_partition": dict(Counter(c["partition"] for c in cases if c["scored"]))}}


def freeze_manifest(root: Path, audit_path: Path, output: Path,
                    development_person: int = 4, held_out_person: int = 5) -> dict:
    root, output = root.resolve(), output.resolve()
    if output.is_relative_to(root) or output == audit_path.resolve():
        raise ValueError("Manifest output must not overwrite source data or the audit")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    verify_audit(root, audit)
    result = build_manifest(audit, development_person, held_out_person)
    result["provenance"] = {"audit_sha256": digest(audit_path),
                            "source_manifest_sha256": audit["manifest_sha256"],
                            "sample_annotations_sha256": audit["sample_annotations_sha256"]}
    result["semantic_sha256"] = semantic_hash(result)
    content = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if output.exists() and output.read_text(encoding="utf-8") != content:
        raise ValueError("A different frozen manifest exists; use a new output directory for a revised protocol")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")
    return result
