from copy import deepcopy
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.comparison import (compare_pair, export_comparison, freeze_protocol,
    load_protocol, person_model_identity, verify_reconstruction)
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.movement import MovementRecord


@pytest.fixture
def inputs():
    names = ("left_hip", "left_knee", "left_ankle", "right_hip", "right_knee", "right_ankle")
    positions = []
    for angle in np.radians([0, 60, 0]):
        left = np.array([[0, 1, 0], [0, 0, 0], [np.sin(angle), -np.cos(angle), 0]])
        positions.append(np.vstack((left, left + [2, 0, 0])))
    observations = []
    for case_id in ("query", "reference"):
        observations.append(MovementRecord(positions=positions, joint_names=names,
            frame_indices=[10, 11, 12], timestamps_s=[1, 1.1, 1.2], valid=np.ones((3, 6), bool), units="m",
            coordinate_frame={"name": "mediapipe_world", "axes": "synthetic axes", "origin": "synthetic origin"},
            source={"kind": "video_estimate", "id": case_id, "provenance": {
                "case": {"person_id": 4, "reference_case_id": "reference"}, "model_sha256": "pose-model",
                "adapter_revision": "test", "options": {"threshold": .5}, "software": {"test": "1"}, "manifest_sha256": "manifest"}}))
    identity = {"person_id": 4, "person_model_sha256": "person", "scaled_model_sha256": "model", "base_asset": {"sha256": "base"}}
    fits = []
    for observation in observations:
        reconstruction = deepcopy(observation)
        reconstruction.source = {"kind": "model_reconstruction", "id": observation.source["id"], "provenance": {
            "observation_sha256": semantic_hash(observation.to_dict()), "observation_source": deepcopy(observation.source),
            "person_model_sha256": identity["person_model_sha256"], "scaled_model_sha256": identity["scaled_model_sha256"]}}
        fits.append(reconstruction)
    return observations, fits, identity


def test_declared_switches_preserve_controls(inputs):
    observations, fits, identity = inputs
    result = compare_pair(*observations, load_protocol(Path("configs/comparison.json")),
        query_reconstruction=fits[0], reference_reconstruction=fits[1], query_model=identity, reference_model=identity)
    assert len(result["runs"]) == 8 and result["status"] == "complete"
    controls = [run["controlled_comparison"] for run in result["runs"].values()]
    assert {item["common_sha256"] for item in controls} == {result["common_sha256"]}
    assert {item["protocol_sha256"] for item in controls} == {result["common"]["protocol_sha256"]}
    assert result["features"]["B0"]["query"]["metadata"]["extractor_revision"] == result["features"]["B1"]["query"]["metadata"]["extractor_revision"]
    assert result["reconstruction_path_changes"]["linear"]["identical"]
    assert result["primary_alignment"] == "linear"


@pytest.mark.parametrize("field", ["observation", "timing", "model", "source"])
def test_reconstruction_mismatch_rejected(inputs, field):
    observations, fits, identity = inputs
    fitted = fits[0]
    if field == "observation":
        fitted.source["provenance"]["observation_sha256"] = "different"
    elif field == "timing":
        fitted.timestamps_s += .01
    elif field == "model":
        fitted.source["provenance"]["scaled_model_sha256"] = "different"
    else:
        fitted.source["provenance"]["observation_source"]["id"] = "different"
    with pytest.raises(ValueError):
        verify_reconstruction(observations[0], fitted, identity)


def test_reference_or_estimator_changes_rejected(inputs):
    observations, _, _ = inputs
    protocol = load_protocol(Path("configs/comparison.json"))
    observations[1].source["provenance"]["options"]["threshold"] = .8
    with pytest.raises(ValueError, match="same pose"):
        compare_pair(*observations, protocol, variants=("B0",))
    observations[1].source["provenance"]["options"]["threshold"] = .5
    observations[0].source["provenance"]["case"]["reference_case_id"] = "other"
    with pytest.raises(ValueError, match="manifest-selected"):
        compare_pair(*observations, protocol, variants=("B0",))


def test_protocol_tampering_and_replacement_rejected(tmp_path):
    protocol = load_protocol(Path("configs/comparison.json"))
    destination = tmp_path / "protocol.json"
    freeze_protocol(protocol, destination)
    protocol["feedback"]["candidate_tolerance_deg"] = 20
    with pytest.raises(ValueError, match="hash"):
        freeze_protocol(protocol, destination)
    protocol["semantic_sha256"] = semantic_hash({k: v for k, v in protocol.items() if k != "semantic_sha256"})
    with pytest.raises(ValueError, match="different frozen"):
        freeze_protocol(protocol, destination)


def test_explicit_b0_export_and_artifact_tampering(inputs, tmp_path):
    observations, _, _ = inputs
    source = tmp_path / "inputs"
    query, reference = source / "query.json", source / "reference.json"
    observations[0].save(query); observations[1].save(reference)
    output = tmp_path / "comparison"
    kwargs = {"variants": ("B0",), "alignments": ("linear",)}
    result = export_comparison(query, reference, Path("configs/comparison.json"), output, **kwargs)
    assert result["runs"] == 1
    assert export_comparison(query, reference, Path("configs/comparison.json"), output, **kwargs) == result
    (output / "B0-linear.json").write_text("{}")
    with pytest.raises(ValueError, match="frozen comparison artifact"):
        export_comparison(query, reference, Path("configs/comparison.json"), output, **kwargs)


def test_frozen_model_identity_validates_model_file(tmp_path):
    model = tmp_path / "scaled.osim"
    model.write_text("synthetic model asset")
    person = {"descriptor": {"person_id": 4, "base_asset": {"sha256": "base"}},
        "model_file": "scaled.osim", "model_sha256": hashlib.sha256(model.read_bytes()).hexdigest()}
    person["semantic_sha256"] = semantic_hash(person)
    (tmp_path / "person.json").write_text(json.dumps(person))
    assert person_model_identity(tmp_path)["person_id"] == 4
    model.write_text("changed")
    with pytest.raises(ValueError, match="scaled model"):
        person_model_identity(tmp_path)
