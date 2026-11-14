from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.alignment import align_linear
from motion_bulbulation.comparison import load_protocol
from motion_bulbulation.corrections import generate_candidates
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.features import FeatureRecord
from motion_bulbulation.feedback import export_feedback, render_feedback


def bundle(offset=20, missing=False, one_side=False):
    base = np.array([20, 30, 40, 60, 80, 60, 40, 30, 20], dtype=float)
    records = []
    for name, values in (("query", base), ("reference", base + offset)):
        records.append(FeatureRecord(values=np.column_stack((values, values)), valid=np.ones((9, 2), bool),
            reasons=np.full((9, 2), "", dtype=object), feature_names=("left_knee_flexion", "right_knee_flexion"),
            timestamps_s=np.arange(9) / 30 + 1, frame_indices=np.arange(100, 109),
            source={"kind": "synthetic", "id": name, "provenance": {"fixture": "feedback-offset"}}))
    if missing:
        records[0].values[:3] = np.nan; records[0].valid[:3] = False; records[0].reasons[:3] = "invalid_observation"
    if one_side:
        records[0].values[:, 1] = np.nan; records[0].valid[:, 1] = False; records[0].reasons[:, 1] = "missing_joint"
    return generate_candidates(*records, align_linear(*records), load_protocol(Path("configs/comparison.json")))


def validation(source):
    results = []
    for candidate in source["candidates"]:
        delta = candidate["reference_minus_observed_deg"]
        frames = []
        for sample in candidate["evidence"]["samples"]:
            before = sample["query_value_deg"]
            frames.append({"original_frame": sample["query_frame"], "status": "accepted", "reason": "declared_model_checks_passed",
                "before_deg": before, "target_deg": before + delta, "requested_delta_deg": delta,
                "after_deg": before + delta, "realized_delta_deg": delta,
                "baseline_constraints": {"passes": True}, "constraints": {"passes": True},
                "landmark_effects": {"ankle": {"before_m": [0, 0, 0], "after_m": [.1, 0, 0], "displacement_m": .1}},
                "shared_feature_effects": {candidate["side"] + "_knee_flexion": {"before_deg": before, "after_deg": before + delta, "change_deg": delta}}})
        results.append({"candidate_id": candidate["candidate_id"], "rank": candidate["rank"], "side": candidate["side"],
            "status": "accepted", "reason": "declared_model_checks_passed", "frames": frames,
            "observed_mean_deg": candidate["observed_deg"], "reference_mean_deg": candidate["reference_deg"],
            "requested_mean_delta_deg": delta, "realized_mean_deg": candidate["reference_deg"], "realized_mean_delta_deg": delta})
    return {"schema_version": 1, "variant": "B2", "synthetic_fixture": True,
        "source_candidates_sha256": semantic_hash(source), "source_candidate_ids": [c["candidate_id"] for c in source["candidates"]],
        "source_status": source["status"], "no_candidate_reasons": deepcopy(source["no_candidate_reasons"]),
        "source_hashes": {k: source[k] for k in ("query_feature_sha256", "reference_feature_sha256", "alignment_sha256", "protocol_sha256")},
        "validation_results": results, "candidates": deepcopy(source["candidates"]), "policy": {"feature_tolerance_deg": .001},
        "unsupported_checks": ["Ground contact", "Balance", "Combined application of multiple candidates"]}


@pytest.mark.parametrize("offset,word", [(20, "increase"), (-20, "decrease")])
def test_bilingual_proposals_keep_measurements_and_sign(offset, word):
    source = bundle(offset)
    result = render_feedback(source, "B0")
    assert result["suggestion_count"] == 2
    for candidate, record in zip(source["candidates"], result["records"]):
        assert record["status"] == "proposed" and record["display_as_suggestion"]
        assert record["candidate_id"] == candidate["candidate_id"]
        assert record["measurements"]["reference_minus_observed_deg"] == offset
        assert record["measurements"]["units"] == "deg"
        assert word in record["text"]["en"]
        assert "20.0°" in record["text"]["en"] and "20,0°" in record["text"]["pl"]
        assert "102-106" in record["text"]["en"]
        assert record["evidence"]["source_candidates_sha256"] == semantic_hash(source)


def test_model_acceptance_exposes_effects_and_scope():
    source = bundle()
    checks = validation(source)
    result = render_feedback(source, "B2", checks)
    assert result["suggestion_count"] == 2
    assert all(item["status"] == "accepted_by_model" for item in result["records"])
    assert result["source_validation_sha256"] == semantic_hash(checks)
    item = result["records"][0]
    assert item["coupled_effects"]["maximum_landmark_displacement"]["displacement_m"] == .1
    assert "0.100 m" in item["text"]["en"] and "0,100 m" in item["text"]["pl"]
    assert "Combined application" in result["scope_note"]["en"]
    assert "łączne zastosowanie" in result["scope_note"]["pl"]


@pytest.mark.parametrize("status,reason,expected", [
    ("rejected", "target_not_attainable_in_bounded_search", "rejected"),
    ("unsupported", "ambiguous_native_realization", "withheld")])
def test_rejected_or_ambiguous_never_becomes_suggestion(status, reason, expected):
    source = bundle()
    checks = validation(source)
    first = checks["validation_results"][0]
    first["status"] = "rejected"; first["reason"] = "at_least_one_frame_or_mean_failed"
    first["frames"][0]["status"] = status; first["frames"][0]["reason"] = reason
    checks["candidates"] = checks["candidates"][1:]
    result = render_feedback(source, "B2", checks)
    rejected, accepted = result["records"]
    assert rejected["status"] == expected and not rejected["display_as_suggestion"]
    assert "Proposal relative" not in rejected["text"]["en"]
    assert "Propozycja względem" not in rejected["text"]["pl"]
    assert "impossible" not in rejected["text"]["en"]
    assert accepted["rank"] == 2 and accepted["display_as_suggestion"]
    assert result["suggestion_count"] == 1


@pytest.mark.parametrize("change", ["hash", "retained_rank", "accepted_frame"])
def test_inconsistent_validation_rejected(change):
    source = bundle()
    checks = validation(source)
    if change == "hash":
        checks["source_candidates_sha256"] = "other"
    elif change == "retained_rank":
        checks["candidates"][0]["rank"] = 3
    else:
        checks["validation_results"][0]["frames"][0]["status"] = "unsupported"
    with pytest.raises(ValueError):
        render_feedback(source, "B2", checks)


@pytest.mark.parametrize("field,value", [("observed_deg", 99), ("units", "rad"), ("direction", "decrease_flexion")])
def test_inconsistent_candidate_evidence_rejected(field, value):
    source = bundle()
    candidate = source["candidates"][0]
    candidate[field] = value
    candidate["candidate_id"] = semantic_hash({k: v for k, v in candidate.items() if k not in ("rank", "candidate_id")})[:24]
    with pytest.raises(ValueError):
        render_feedback(source, "B0")


def test_within_tolerance_is_distinct_from_insufficient_evidence():
    within = render_feedback(bundle(5), "B0")
    withheld = render_feedback(bundle(missing=True), "B0")
    assert all(item["status"] == "within_tolerance" for item in within["records"])
    assert all(item["status"] == "withheld" for item in withheld["records"])
    assert within["suggestion_count"] == withheld["suggestion_count"] == 0
    assert "5.0°" in within["records"][0]["text"]["en"]
    assert "10,0°" in within["records"][0]["text"]["pl"]
    assert "within the experimental tolerance" not in withheld["records"][0]["text"]["en"]


def test_single_side_phase_note_and_b2_empty_outcome():
    source = bundle(one_side=True)
    result = render_feedback(source, "B1")
    assert result["suggestion_count"] == 1
    assert "left knee" in result["phase_note"]["en"]
    empty = bundle(missing=True)
    validated = render_feedback(empty, "B2", validation(empty))
    assert validated["source_status"] == "withheld" and validated["suggestion_count"] == 0


def test_export_creates_both_languages_and_source_links(tmp_path):
    source = tmp_path / "candidates.json"
    source.write_text(json.dumps(bundle()))
    result = export_feedback(source, tmp_path / "out", "B0")
    saved = json.loads(Path(result["artifact"]).read_text(encoding="utf-8"))
    assert saved["source_artifacts"]["candidates"] == str(source.resolve())
    assert (tmp_path / "out/feedback.en.txt").is_file()
    assert "kolano" in (tmp_path / "out/feedback.pl.txt").read_text(encoding="utf-8")
