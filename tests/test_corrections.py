import json
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.alignment import align_linear
from motion_bulbulation.comparison import load_protocol
from motion_bulbulation.corrections import export_candidates, generate_candidates
from motion_bulbulation.dtw import align_dtw
from motion_bulbulation.features import FeatureRecord


def pair(offset=20):
    base = np.array([20, 30, 40, 60, 80, 60, 40, 30, 20], dtype=float)
    records = []
    for name, values in (("query", base), ("reference", base + offset)):
        records.append(FeatureRecord(values=np.column_stack((values, values)), valid=np.ones((9, 2), bool),
            reasons=np.full((9, 2), "", dtype=object), feature_names=("left_knee_flexion", "right_knee_flexion"),
            timestamps_s=np.arange(9) / 30 + 1, frame_indices=np.arange(100, 109),
            source={"kind": "synthetic", "id": name, "provenance": {"fixture": "known-offset"}}))
    return records


def generate(query, reference, **kwargs):
    return generate_candidates(query, reference, align_linear(query, reference), load_protocol(Path("configs/comparison.json")), **kwargs)


@pytest.mark.parametrize("offset,direction", [(20, "increase_flexion"), (-20, "decrease_flexion")])
def test_signed_candidates_and_original_window(offset, direction):
    result = generate(*pair(offset))
    assert result["phase"]["query_frames"] == [102, 103, 104, 105, 106]
    assert result["phase"]["center_frame"] == 104
    assert not result["phase"]["single_side_fallback"]
    assert [item["side"] for item in result["candidates"]] == ["left", "right"]
    for candidate in result["candidates"]:
        assert candidate["direction"] == direction
        assert candidate["reference_minus_observed_deg"] == pytest.approx(offset)
        samples = candidate["evidence"]["samples"]
        assert len(samples) == 5
        assert candidate["observed_deg"] == pytest.approx(np.mean([s["query_value_deg"] for s in samples]))
        assert candidate["reference_deg"] == pytest.approx(np.mean([s["reference"]["value_deg"] for s in samples]))
        assert candidate["center_observed_deg"] == 80
        assert candidate["observed_deg"] == 56
        for sample in samples:
            reference = sample["reference"]
            assert reference["value_deg"] == pytest.approx((1-reference["right_weight"])*reference["left_value_deg"] + reference["right_weight"]*reference["right_value_deg"])


def test_threshold_boundary_and_sensitivity():
    assert not generate(*pair(10))["candidates"]
    assert generate(*pair(10))["status"] == "no_candidate"
    assert len(generate(*pair(12), tolerance_deg=5)["candidates"]) == 2
    assert len(generate(*pair(12), tolerance_deg=10)["candidates"]) == 2
    assert not generate(*pair(12), tolerance_deg=15)["candidates"]


def test_invalid_deepest_window_not_relocated():
    query, reference = pair()
    query.values[3, 0] = np.nan; query.valid[3, 0] = False; query.reasons[3, 0] = "invalid_observation"
    result = generate(query, reference)
    assert result["phase"]["center_frame"] == 104
    assert not result["candidates"]
    assert result["no_candidate_reasons"][-1]["code"] == "query_phase_invalid_observation"


def test_query_frame_gap_withholds_phase():
    query, reference = pair()
    query.frame_indices[4:] += 1
    result = generate(query, reference)
    assert not result["candidates"]
    assert result["no_candidate_reasons"][-1]["code"] == "query_phase_frame_gap"


def test_single_side_fallback_is_explicit():
    query, reference = pair()
    query.values[:, 1] = np.nan; query.valid[:, 1] = False; query.reasons[:, 1] = "missing_joint"
    result = generate(query, reference)
    assert result["phase"]["single_side_fallback"]
    assert result["phase"]["selection_sides"] == ["left"]
    assert [c["side"] for c in result["candidates"]] == ["left"]
    assert result["no_candidate_reasons"][0]["code"] == "insufficient_side_coverage"


def test_insufficient_coverage_and_boundary_peak():
    query, reference = pair()
    query.values[:3] = np.nan; query.valid[:3] = False; query.reasons[:3] = "invalid_observation"
    result = generate(query, reference)
    assert result["phase"] is None and result["status"] == "withheld"
    query, reference = pair()
    query.values[0] = 100
    result = generate(query, reference)
    assert result["no_candidate_reasons"][-1]["code"] == "deepest_phase_lacks_centered_window"


def test_reference_invalid_interval_not_hidden_by_sparse_samples():
    query, short_reference = pair()
    times = np.linspace(1, short_reference.timestamps_s[-1], 81)
    values = np.interp(times, short_reference.timestamps_s, short_reference.values[:, 0])
    reference = FeatureRecord(values=np.column_stack((values, values)), valid=np.ones((81, 2), bool),
        reasons=np.full((81, 2), "", dtype=object), feature_names=query.feature_names,
        timestamps_s=times, frame_indices=np.arange(200, 281), source=short_reference.source)
    # Query-window samples land on rows20,30,40,50,60; row25 lies between samples.
    reference.values[25, 0] = np.nan; reference.valid[25, 0] = False; reference.reasons[25, 0] = "invalid_observation"
    result = generate(query, reference)
    assert [c["side"] for c in result["candidates"]] == ["right"]
    assert result["no_candidate_reasons"][0]["code"] == "reference_phase_invalid_interval"


def test_feature_source_hash_mismatch_rejected():
    query, reference = pair()
    alignment = align_linear(query, reference)
    query.values[0, 0] += 1
    with pytest.raises(ValueError, match="hash"):
        generate_candidates(query, reference, alignment, load_protocol(Path("configs/comparison.json")))


def test_dtw_correspondence_keeps_original_five_frames():
    query, reference = pair(40)
    alignment = align_dtw(query, reference, radius=10)
    result = generate_candidates(query, reference, alignment, load_protocol(Path("configs/comparison.json")))
    assert result["candidates"]
    assert result["phase"]["query_frames"] == [102, 103, 104, 105, 106]
    candidate = result["candidates"][0]
    for item in candidate["evidence"]["samples"]:
        for suffix in ("left", "right"):
            query_index = item["query_grid_" + suffix]
            assert item["reference_grid_matches_" + suffix] == [r for q, r in alignment["pairs"] if q == query_index]
    assert candidate["reference_minus_observed_deg"] == pytest.approx(candidate["reference_deg"] - candidate["observed_deg"])


def test_candidate_ranking_and_serialization(tmp_path):
    query, reference = pair()
    reference.values[:, 1] += 5
    q, r, a, out = [tmp_path / name for name in ("q.json", "r.json", "a.json", "out.json")]
    query.save(q); reference.save(r)
    a.write_text(json.dumps(align_linear(query, reference)))
    export_candidates(q, r, a, Path("configs/comparison.json"), out)
    result = json.loads(out.read_text())
    assert [(c["side"], c["rank"]) for c in result["candidates"]] == [("right", 1), ("left", 2)]
    assert "NaN" not in out.read_text()
    assert result == generate(query, reference)


def test_invalid_alignment_path_rejected():
    query, reference = pair()
    alignment = align_linear(query, reference)
    alignment["pairs"][1] = [2, 1]
    with pytest.raises(ValueError, match="monotonic"):
        generate_candidates(query, reference, alignment, load_protocol(Path("configs/comparison.json")))
