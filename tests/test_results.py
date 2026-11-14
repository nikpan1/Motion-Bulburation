from copy import deepcopy

import numpy as np
import pytest

from motion_bulbulation.batch import digest, write
from motion_bulbulation.features import FeatureRecord
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.results import Evidence, candidate_changes, checked_fit, fit_statistics, provisional_angles, runtime, unique_fits, summarize_batch


def candidate(side, delta, frames, rank=1):
    return {"candidate_id": f"{side}:{delta}", "side": side, "reference_minus_observed_deg": delta,
            "direction": "increase" if delta > 0 else "decrease", "rank": rank,
            "phase": {"query_frames": frames, "center_mean_knee_flexion_deg": abs(delta)}}


def test_matching_uses_side_and_original_window_not_branch_specific_id_or_peak_value():
    b0 = {"candidates": [candidate("left", -20, [10, 11, 12, 13, 14]), candidate("right", -30, [10, 11, 12, 13, 14], 2)]}
    b1 = {"candidates": [candidate("right", -25, [11, 12, 13, 14, 15]), candidate("left", -22, [10, 11, 12, 13, 14], 2)]}
    rows = candidate_changes(b0, b1)["matched"]
    assert rows[0]["side"] == "left" and rows[0]["same_original_phase"]
    assert rows[0]["magnitude_change_deg"] == 2 and rows[0]["rank_changed"]
    assert rows[1]["magnitude_change_deg"] == -5 and not rows[1]["same_original_phase"]
    assert candidate_changes(b0, {"candidates": []})["b0_only_sides"] == ["left", "right"]


def test_reference_deduplication_and_conflicting_cache_detection():
    a = {"case_id": "ref", "cache_key": "same"}
    outcomes = [{"stages": {"fit_reference": a}}, {"stages": {"fit_reference": deepcopy(a)}}]
    assert unique_fits(outcomes, "reference") == [a]
    outcomes[1]["stages"]["fit_reference"]["cache_key"] = "changed"
    with pytest.raises(ValueError, match="different reconstruction"):
        unique_fits(outcomes, "reference")


def test_cached_solver_time_is_not_counted_as_new_runtime():
    summary = {"elapsed_seconds": 2., "outcomes": [{"timings_s": {"fit_query": .1},
                "stages": {"fit_query": {"solver_seconds": 100., "cache_hit": True}}}]}
    result = runtime(summary)
    assert result["stage_elapsed_seconds"]["fit_query"] == .1
    assert result["calls"]["fit_query"] == {"calls": 1, "cache_hits": 1}


def test_checksums_protect_fit_statistics(tmp_path):
    stage = {"case_id": "q", "cache_key": "key", "accepted_frames": 1, "diagnostics": str(tmp_path / "diagnostics.json")}
    write(tmp_path / "diagnostics.json", {"case_id": "q", "accepted_frames": 1})
    for name in ("reconstruction.json", "features.json"): write(tmp_path / name, {})
    checksums = {name: digest(tmp_path / name) for name in ("diagnostics.json", "reconstruction.json", "features.json")}
    write(tmp_path / "cache.json", {"summary": stage, "checksums": checksums})
    assert checked_fit(stage, Evidence())["accepted_frames"] == 1
    write(tmp_path / "diagnostics.json", {"case_id": "q", "accepted_frames": 2})
    with pytest.raises(ValueError, match="checksum mismatch"):
        checked_fit(stage, Evidence())


def test_uncomputed_frames_are_not_passing_constraints_or_zero_residuals():
    result = fit_statistics([{"frames": 2, "accepted_frames": 1, "statuses": ["fitted", "invalid_input_observations"],
          "constraint_reports": [{"passes": True, "range_violations": [], "lock_violations": [], "coupling_residuals_rad": {"c": 0.}}, None],
          "residuals_m": [[3., 4.], [None, None]], "body_local_geometry_sha256_before": "same", "body_local_geometry_sha256_after": "same"}])
    assert result["constraint_frames_checked"] == 1 and result["finite_marker_distances"] == 2
    assert result["marker_rms_native_m"] == pytest.approx(np.sqrt(12.5))


def feature(values, mask, kind="video_estimate"):
    return FeatureRecord(values=values, valid=mask, reasons=np.where(mask, "", "invalid_observation"),
        feature_names=("left_knee_flexion", "right_knee_flexion"), timestamps_s=np.arange(5)/30, frame_indices=np.arange(5),
        source={"kind": kind, "id": "q", "provenance": {"test": "synthetic"}}, metadata={"source_metadata": {"case_id": "q"}}, units="deg")


def test_native_comparison_uses_same_validity_mask_and_rejects_shifted_slice():
    mask = np.ones((5, 2), bool)
    b0 = feature(np.full((5, 2), 30.), mask)
    limited = mask.copy(); limited[2] = False
    b1 = feature(np.where(limited, 20., np.nan), limited, "model_reconstruction")
    native = feature(np.full((5, 2), 10.), mask, "reference")
    result = provisional_angles(b0, b1, native)
    for stat in result["features"].values():
        count = stat["paired_progress_samples"]
        assert 0 < count < 101
        assert stat["B0"]["absolute_sum_deg"] / count == pytest.approx(20.)
        assert stat["B1"]["absolute_sum_deg"] / count == pytest.approx(10.)
    assert result["validated_ground_truth_accuracy"] is None and not result["used_for_tuning"]
    native.frame_indices += 1
    with pytest.raises(ValueError, match="original-frame slice"):
        provisional_angles(b0, b1, native)


def test_failed_case_without_artifacts_is_preserved_but_false_complete_fails(tmp_path):
    cases = [dict(case_id=name, role=role, scored=role == "query", partition="development", frame_count=5)
             for name, role in (("q", "query"), ("ref", "reference"))]
    manifest = {"schema_version": 1, "cases": cases, "selection_policy": {"reader": {"index_base": 0, "end_inclusive": True}}}
    manifest["semantic_sha256"] = semantic_hash(manifest)
    manifest_path = tmp_path / "manifest.json"; write(manifest_path, manifest)
    config = {"partition": "development", "manifest_sha256": manifest["semantic_sha256"], "paths": {"manifest_path": str(manifest_path)}}
    config["semantic_sha256"] = semantic_hash(config)
    root = tmp_path / "batch"
    summary = {"finished": True, "configuration": config, "elapsed_seconds": 2., "outcomes": [
        {"case_id": "q", "reference_case_id": "ref", "status": "failed", "failure": {"type": "TimeoutExpired"},
         "variants": {v: {"status": "failed"} for v in ("B0", "B1", "B2")}},
        {"case_id": "ref", "status": "reference_metadata"}]}
    write(root / "batch-config.json", config)
    for path in (root / "summary.json", root / "history/summary-001.json"): write(path, summary)
    result = summarize_batch(root, tmp_path / "out")
    assert result["cases"][0]["failure"]["type"] == "TimeoutExpired"
    assert result["feature_coverage_queries"]["B1"]["left_knee_flexion"] == {"valid_frames": 0, "total_frames": 5, "unavailable_frames": 5}
    assert result["unavailable_native_case_diagnostics"] == 1 and result["reconstruction"]["query"]["marker_rms_native_m"] is None
    summary["outcomes"][0]["variants"]["B0"]["status"] = "complete"
    for path in (root / "summary.json", root / "history/summary-001.json"): write(path, summary)
    with pytest.raises(FileNotFoundError):
        summarize_batch(root, tmp_path / "out")
