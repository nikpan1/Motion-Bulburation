"""Frozen, controlled B0/B1 comparisons over identical visual observations."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

import numpy as np

from .alignment import align_linear
from .dtw import DtwFailure, align_dtw
from .experiment_manifest import semantic_hash
from .features import extract_features
from .movement import MovementRecord


def _sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_protocol(value: dict) -> dict:
    payload = {k: v for k, v in value.items() if k != "semantic_sha256"}
    if value.get("semantic_sha256") != semantic_hash(payload):
        raise ValueError("Comparison protocol hash is invalid; do not silently modify a frozen protocol")
    if value.get("schema_version") != 1 or value.get("variants") != ["B0", "B1"]:
        raise ValueError("Unsupported comparison protocol")
    alignment = value["alignment"]
    if alignment["primary"] != "linear" or alignment["samples"] != 101 or alignment["diagnostic_dtw_radii"] != [5, 10, 15]:
        raise ValueError("This frozen S2 protocol requires linear 101 and diagnostic DTW radii 5/10/15")
    if value["features"]["extractor_revision"] != "shared-geometry-1" or value["features"]["cost_features"] != ["left_knee_flexion", "right_knee_flexion"]:
        raise ValueError("Protocol feature definitions differ from the implemented shared extractor")
    if alignment["minimum_coverage"] != .8:
        raise ValueError("Unsupported observation-coverage policy")
    return value


def load_protocol(path: Path) -> dict:
    return validate_protocol(json.loads(path.read_text(encoding="utf-8")))


def freeze_protocol(protocol: dict, destination: Path) -> None:
    validate_protocol(protocol)
    content = json.dumps(protocol, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if destination.exists() and destination.read_text(encoding="utf-8") != content:
        raise ValueError("A different frozen comparison protocol exists; use a new experiment directory")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")


def person_model_identity(directory: Path) -> dict:
    person = json.loads((directory / "person.json").read_text(encoding="utf-8"))
    if person.get("semantic_sha256") != semantic_hash({k: v for k, v in person.items() if k != "semantic_sha256"}):
        raise ValueError("Frozen person-model metadata hash is invalid")
    if person.get("model_file") != "scaled.osim" or _sha256(directory / "scaled.osim") != person["model_sha256"]:
        raise ValueError("Frozen scaled model has changed")
    return {"person_id": person["descriptor"]["person_id"], "person_model_sha256": person["semantic_sha256"],
            "scaled_model_sha256": person["model_sha256"], "base_asset": deepcopy(person["descriptor"]["base_asset"])}


def verify_reconstruction(observation: MovementRecord, reconstruction: MovementRecord, identity: dict) -> None:
    observation.validate(); reconstruction.validate()
    provenance = reconstruction.source["provenance"]
    if reconstruction.source["kind"] not in ("model_reconstruction", "biomechanical_reconstruction") or reconstruction.source["id"] != observation.source["id"]:
        raise ValueError("B1 must reconstruct the same named B0 case")
    if provenance.get("observation_sha256") != semantic_hash(observation.to_dict()) or provenance.get("observation_source") != observation.source:
        raise ValueError("B1 observation provenance does not match B0 exactly")
    if not np.array_equal(reconstruction.frame_indices, observation.frame_indices) or not np.array_equal(reconstruction.timestamps_s, observation.timestamps_s):
        raise ValueError("B1 timing differs from B0")
    if observation.source["provenance"]["case"]["person_id"] != identity["person_id"]:
        raise ValueError("R1 person does not match the visual observation")
    if any(provenance.get(key) != identity[key] for key in ("person_model_sha256", "scaled_model_sha256")):
        raise ValueError("B1 model hashes differ from the frozen R1 identity")
    if reconstruction.units != observation.units or reconstruction.units != "m":
        raise ValueError("Controlled primary comparison requires the same declared native meter units")


def verify_pair(query: MovementRecord, reference: MovementRecord) -> dict:
    for record in (query, reference):
        record.validate()
        if record.source["kind"] not in ("video_estimate", "video_pose"):
            raise ValueError("B0 must use visual observations, not reference trajectories")
    q, r = query.source["provenance"], reference.source["provenance"]
    if q["case"]["reference_case_id"] != reference.source["id"]:
        raise ValueError("The supplied reference differs from the manifest-selected reference")
    signature_keys = ("adapter_revision", "model_sha256", "options", "software", "manifest_sha256")
    if any(key not in q or key not in r or q[key] != r[key] for key in signature_keys):
        raise ValueError("Query and reference must use the same pose route, options, software and manifest")
    return {key: deepcopy(q[key]) for key in signature_keys}


def _path_change(b0: dict, b1: dict) -> dict:
    if b0.get("status") == "failed" or b1.get("status") == "failed":
        return {"available": False, "reason": "At least one alignment failed"}
    first, second = {tuple(pair) for pair in b0["pairs"]}, {tuple(pair) for pair in b1["pairs"]}
    mapping0, mapping1 = {}, {}
    for q, r in first:
        mapping0.setdefault(q, set()).add(r)
    for q, r in second:
        mapping1.setdefault(q, set()).add(r)
    return {"available": True, "identical": b0["pairs"] == b1["pairs"],
            "b0_path_length": len(first), "b1_path_length": len(second),
            "pair_symmetric_difference": len(first ^ second),
            "query_grid_rows_with_changed_reference_matches": sum(mapping0.get(q) != mapping1.get(q) for q in set(mapping0) | set(mapping1))}


def compare_pair(query: MovementRecord, reference: MovementRecord, protocol: dict, *,
                 query_reconstruction: MovementRecord | None = None,
                 reference_reconstruction: MovementRecord | None = None,
                 query_model: dict | None = None, reference_model: dict | None = None,
                 variants: tuple[str, ...] = ("B0", "B1"), alignments: tuple[str, ...] = ("linear", "dtw")) -> dict:
    validate_protocol(protocol)
    if not variants or len(set(variants)) != len(variants) or set(variants) - {"B0", "B1"}:
        raise ValueError("Comparison variants must be a unique nonempty selection of B0/B1")
    if not alignments or len(set(alignments)) != len(alignments) or set(alignments) - {"linear", "dtw"}:
        raise ValueError("Comparison alignments must be a unique nonempty selection of linear/DTW")
    signature = verify_pair(query, reference)
    identities = {}
    reconstruction_inputs = {}
    if "B1" in variants:
        if any(item is None for item in (query_reconstruction, reference_reconstruction, query_model, reference_model)):
            raise ValueError("B1 requires both reconstructions and frozen person-model identities")
        verify_reconstruction(query, query_reconstruction, query_model)
        verify_reconstruction(reference, reference_reconstruction, reference_model)
        if query_model["base_asset"]["sha256"] != reference_model["base_asset"]["sha256"]:
            raise ValueError("Query and reference use different body-model assets")
        if query_model["person_id"] == reference_model["person_id"] and query_model != reference_model:
            raise ValueError("The same person must reuse exactly one frozen R1 model")
        identities = {"query": query_model, "reference": reference_model}
        reconstruction_inputs = {"query": semantic_hash(query_reconstruction.to_dict()),
                                 "reference": semantic_hash(reference_reconstruction.to_dict())}
    common = {"protocol_sha256": protocol["semantic_sha256"], "query_case_id": query.source["id"],
              "reference_case_id": reference.source["id"], "pose_signature": signature,
              "query_observation_sha256": semantic_hash(query.to_dict()),
              "reference_observation_sha256": semantic_hash(reference.to_dict()),
              "feature_definitions": deepcopy(protocol["features"]), "selection_and_feedback_defaults": deepcopy(protocol["feedback"])}
    common_hash = semantic_hash(common)
    records = {"B0": (query, reference), "B1": (query_reconstruction, reference_reconstruction)}
    features, runs = {}, {}
    for variant in variants:
        qf, rf = (extract_features(record) for record in records[variant])
        features[variant] = {"query": qf.to_dict(), "reference": rf.to_dict()}
        configurations = [("linear", None)] if "linear" in alignments else []
        if "dtw" in alignments:
            configurations.extend(("dtw", radius) for radius in protocol["alignment"]["diagnostic_dtw_radii"])
        for method, radius in configurations:
            name = f"{variant}-{method}" + (f"-{radius}" if radius is not None else "")
            try:
                if method == "linear":
                    result = align_linear(qf, rf, protocol["alignment"]["samples"])
                else:
                    result = align_dtw(qf, rf, protocol["alignment"]["samples"], radius,
                        cost_features=tuple(protocol["features"]["cost_features"]), min_coverage=protocol["alignment"]["minimum_coverage"])
                result["status"] = "ok"
            except DtwFailure as exc:
                result = {"status": "failed", "method": method, "failure": {"code": exc.code, "reason": str(exc), "details": exc.details}}
            except ValueError as exc:
                result = {"status": "failed", "method": method, "failure": {"code": "alignment_input_failure", "reason": str(exc)}}
            result["controlled_comparison"] = {"common_sha256": common_hash, "protocol_sha256": protocol["semantic_sha256"],
                "variant": variant, "alignment": method, "radius": radius,
                "person_models": deepcopy(identities) if variant == "B1" else None}
            runs[name] = result
    path_changes = {}
    if set(variants) == {"B0", "B1"}:
        for name in runs:
            if name.startswith("B0-"):
                suffix = name[3:]
                path_changes[suffix] = _path_change(runs[name], runs["B1-" + suffix])
    return {"schema_version": 1, "status": "complete" if all(run["status"] == "ok" for run in runs.values()) else "partial",
            "common": common, "common_sha256": common_hash, "person_models": identities,
            "reconstruction_inputs": reconstruction_inputs,
            "features": features, "runs": runs, "reconstruction_path_changes": path_changes,
            "primary_alignment": protocol["alignment"]["primary"]}


def export_comparison(query_path: Path, reference_path: Path, protocol_path: Path, output: Path, *,
                      query_reconstruction_path: Path | None = None, reference_reconstruction_path: Path | None = None,
                      query_person_directory: Path | None = None, reference_person_directory: Path | None = None,
                      variants: tuple[str, ...] = ("B0", "B1"), alignments: tuple[str, ...] = ("linear", "dtw")) -> dict:
    protocol = load_protocol(protocol_path)
    inputs = [path for path in (query_path, reference_path, query_reconstruction_path, reference_reconstruction_path) if path is not None]
    if any(path.resolve().parent == output.resolve() for path in inputs):
        raise ValueError("Comparison output must use a directory separate from input records")
    protocol_output = output / "protocol.json"
    if protocol_output.exists() and json.loads(protocol_output.read_text(encoding="utf-8")) != protocol:
        raise ValueError("Run directory contains a different frozen comparison protocol")
    result = compare_pair(MovementRecord.load(query_path), MovementRecord.load(reference_path), protocol,
        query_reconstruction=MovementRecord.load(query_reconstruction_path) if query_reconstruction_path else None,
        reference_reconstruction=MovementRecord.load(reference_reconstruction_path) if reference_reconstruction_path else None,
        query_model=person_model_identity(query_person_directory) if query_person_directory else None,
        reference_model=person_model_identity(reference_person_directory) if reference_person_directory else None,
        variants=variants, alignments=alignments)
    previous_path = output / "summary.json"
    if previous_path.exists():
        previous = json.loads(previous_path.read_text(encoding="utf-8"))
        if previous.get("common_sha256") != result["common_sha256"] or previous.get("person_models") != result["person_models"] or previous.get("reconstruction_inputs") != result["reconstruction_inputs"]:
            raise ValueError("Comparison inputs or models changed; use a new experiment directory")
        for artifact in [*previous.get("runs", {}).values(), *previous.get("feature_artifacts", {}).values()]:
            if _sha256(Path(artifact["artifact"])) != artifact["sha256"]:
                raise ValueError("A frozen comparison artifact changed; preserve it and use a new experiment directory")
    freeze_protocol(protocol, protocol_output)
    feature_artifacts = {}
    for variant, pair in result["features"].items():
        for role, feature_record in pair.items():
            artifact = output / f"{variant}-{role}-features.json"
            artifact.write_text(json.dumps(feature_record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
            feature_artifacts[f"{variant}-{role}"] = {"artifact": str(artifact), "sha256": _sha256(artifact)}
    run_summaries = {}
    for name, run in result["runs"].items():
        artifact = output / f"{name}.json"
        artifact.write_text(json.dumps(run, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        run_summaries[name] = {"artifact": str(artifact), "sha256": _sha256(artifact), "status": run["status"],
            "controlled_comparison": run["controlled_comparison"],
            "diagnostics": run.get("differences", {}).get("diagnostics"), "failure": run.get("failure")}
    summary = {k: v for k, v in result.items() if k not in ("runs", "features")}
    summary["runs"] = run_summaries
    summary["feature_artifacts"] = feature_artifacts
    previous_path.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {"artifact": str(previous_path), "status": result["status"], "runs": len(run_summaries),
            "protocol_sha256": protocol["semantic_sha256"], "reconstruction_path_changes": result["reconstruction_path_changes"]}
