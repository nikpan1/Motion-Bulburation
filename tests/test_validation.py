from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.alignment import align_linear
from motion_bulbulation.comparison import load_protocol, person_model_identity
from motion_bulbulation.corrections import generate_candidates
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.features import FeatureRecord, extract_features
from motion_bulbulation.movement import MovementRecord
from motion_bulbulation.opensim_ik import load_person_model
from motion_bulbulation.validation import realize_knee_delta, replay_coordinates, validate_candidates


@pytest.fixture(scope="module")
def actual():
    summary_path = Path("data/poc/runs/s2-13/summary.json")
    candidate_path = Path("data/poc/runs/s2-15/B1/tolerance-10/candidates.json")
    if not summary_path.exists() or not candidate_path.exists():
        pytest.skip("Run the documented S2.13-S2.15 development commands first")
    summary = json.loads(summary_path.read_text())
    query = next(run for run in summary["runs"] if run["case_id"] == "PM_038-r002-c17")
    observation = next(MovementRecord.load(p) for p in Path("data/poc/pose").glob("*/world.json")
                       if MovementRecord.load(p).source["id"] == "PM_038-r002-c17")
    return dict(bundle=json.loads(candidate_path.read_text()), observation=observation,
        reconstruction=MovementRecord.load(Path(query["movement_record"])),
        reference=FeatureRecord.load(Path("data/poc/runs/s2-14/B1-reference-features.json")),
        alignment=json.loads(Path("data/poc/runs/s2-14/B1-linear.json").read_text()),
        protocol=load_protocol(Path("configs/comparison.json")), person_directory=Path(summary["person_model_directory"]))


def test_actual_b1_candidates_keep_ids_order_and_five_frame_mean(actual):
    result = validate_candidates(**actual)
    assert result["candidates"] == actual["bundle"]["candidates"]
    assert [v["rank"] for v in result["validation_results"]] == [1, 2]
    for candidate, validation in zip(result["candidates"], result["validation_results"]):
        assert validation["status"] == "accepted"
        assert validation["realized_mean_delta_deg"] == pytest.approx(candidate["reference_minus_observed_deg"], abs=1e-3)
        assert [f["original_frame"] for f in validation["frames"]] == candidate["phase"]["query_frames"]
        assert all(f["constraints"]["passes"] for f in validation["frames"])
        assert all(abs(f["realized_delta_deg"] - candidate["reference_minus_observed_deg"]) < 1e-3 for f in validation["frames"])
        assert "Combined application of multiple candidates" in validation["unsupported_checks"]


@pytest.mark.parametrize("change", ["feature_hash", "source", "model_hash", "candidate_id", "ranking"])
def test_mismatched_inputs_cannot_be_validated(actual, change):
    data = deepcopy(actual)
    if change == "feature_hash": data["bundle"]["query_feature_sha256"] = "changed"
    elif change == "source": data["observation"].source["id"] = "another-case"
    elif change == "model_hash": data["reconstruction"].source["provenance"]["scaled_model_sha256"] = "changed"
    elif change == "candidate_id": data["bundle"]["candidates"][0]["observed_deg"] += 1
    else: data["bundle"]["candidates"].reverse()
    with pytest.raises(ValueError):
        validate_candidates(**data)


def test_withheld_empty_collection_stays_distinct_from_no_candidate(actual):
    for status in ("withheld", "no_candidate"):
        data = deepcopy(actual)
        data["bundle"]["candidates"] = []
        data["bundle"]["status"] = status
        result = validate_candidates(**data)
        assert result["status"] == status
        assert result["candidates"] == []


def test_bounded_search_admissible_impossible_and_ambiguous(actual):
    _, adapter = load_person_model(actual["person_directory"])
    movement = adapter.forward_record([{"knee_angle_r": 1., "knee_angle_l": 1.}])
    native = movement.extras["native_coordinates"][0]
    before = float(extract_features(movement).values[0, 1])
    admitted = realize_knee_delta(adapter, native, "right", before, 80 - before)
    assert admitted["status"] == "accepted" and admitted["after_deg"] == pytest.approx(80, abs=1e-3)
    impossible = realize_knee_delta(adapter, native, "right", before, 150 - before)
    assert impossible["status"] == "rejected" and "after_deg" not in impossible
    ambiguous = realize_knee_delta(adapter, native, "right", before, .9 - before)
    assert ambiguous["status"] == "unsupported" and ambiguous["root_count"] == 2


def test_numeric_boundary_normalization_is_recorded_and_bounded(actual):
    _, adapter = load_person_model(actual["person_directory"])
    native = adapter.evaluate({})["realized_coordinates"]
    maximum = adapter.coordinates["pelvis_tx"].getRangeMax()
    native["pelvis_tx"] = maximum + 1e-6
    values, notes = replay_coordinates(adapter, native)
    assert values["pelvis_tx"] == maximum
    assert any(n["coordinate"] == "pelvis_tx" for n in notes)
    native["pelvis_tx"] = maximum + .01
    with pytest.raises(ValueError, match="range"):
        replay_coordinates(adapter, native)


def test_unattainable_five_frame_candidate_is_filtered_not_clipped(actual):
    # Every source pose is within K1 limits, but applying the mean delta to a
    # sharp synthetic peak makes the center-frame target exceed K1's range.
    _, adapter = load_person_model(actual["person_directory"])
    identity = person_model_identity(actual["person_directory"])
    configurations = [{"knee_angle_r": 1.7 if i == 4 else .3,
                       "knee_angle_l": 1.7 if i == 4 else .3} for i in range(9)]
    observation = adapter.forward_record(configurations, source_id="synthetic-peak")
    observation.source = {"kind": "video_estimate", "id": "synthetic-peak",
        "provenance": {"case": {"person_id": identity["person_id"]}, "synthetic_fixture": True}}
    observation.metadata["up_axis"] = {"verified": False}
    reconstruction = deepcopy(observation)
    reconstruction.source = {"kind": "model_reconstruction", "id": observation.source["id"],
        "provenance": {"observation_sha256": semantic_hash(observation.to_dict()),
            "observation_source": deepcopy(observation.source),
            "person_model_sha256": identity["person_model_sha256"], "scaled_model_sha256": identity["scaled_model_sha256"]}}
    reference_record = adapter.forward_record([{"knee_angle_r": 1.9, "knee_angle_l": 1.9}] * 9, source_id="synthetic-reference")
    reference_record.source["kind"] = "model_reconstruction"
    query, reference = extract_features(reconstruction), extract_features(reference_record)
    alignment = align_linear(query, reference)
    bundle = generate_candidates(query, reference, alignment, actual["protocol"])
    assert len(bundle["candidates"]) == 2
    result = validate_candidates(bundle, observation, reconstruction, reference, alignment,
                                 actual["protocol"], actual["person_directory"])
    assert not result["candidates"]
    assert [v["candidate_id"] for v in result["validation_results"]] == [c["candidate_id"] for c in bundle["candidates"]]
    assert all(v["status"] == "rejected" for v in result["validation_results"])
    assert all(v["frames"][2]["status"] == "rejected" for v in result["validation_results"])
