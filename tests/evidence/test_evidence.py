import hashlib
import json

import pytest

from phaselens.comparison_cli import compare_to_directory
from phaselens.evidence import records_from_comparison, render_comparison_to_directory
from phaselens.reproducibility import sha256_file
from tests.comparison.test_compare_cli import _observation_run, _write


def test_statement_requires_signed_source_evidence(tmp_path):
    ref = _observation_run(tmp_path, "ref", start=2)
    exe = _observation_run(tmp_path, "exe", start=8)
    pair = {
        "schema_version": "phaselens.compare-pair.v1", "pair_id": "p", "task_id": "t",
        "data_role": "synthetic_test", "reference_run": str(ref), "execution_run": str(exe),
        "reference_asset_alias": "video-ref", "execution_asset_alias": "video-exe",
        "reference_interval_s": [2, 3], "execution_interval_s": [8, 9],
        "completion_review": "complete", "completion_basis": "test fixture",
        "source_group_id": "g",
        "expected_reference_video_sha256": hashlib.sha256(b"video-ref").hexdigest(),
        "expected_execution_video_sha256": hashlib.sha256(b"video-exe").hexdigest(),
    }
    pair_file = tmp_path / "pair.json"
    _write(pair_file, pair)
    run = tmp_path / "comparison"
    assert compare_to_directory(pair_file, "configs/comparison-baselines.json", "dtw", run)["status"] == "ok"
    timing_path = run / "timing.json"
    timing = json.loads(timing_path.read_text())
    timing["events"] = [{"kind": "unmatched_interval", "side": "reference",
                         "start_source_index": 1, "end_source_index": 1,
                         "start_s": 2.5, "end_s": 2.5, "sample_count": 1,
                         "task_relevance": "unknown"}]
    _write(timing_path, timing)
    success_path = run / "success.json"
    success = json.loads(success_path.read_text())
    success["file_sha256"]["timing.json"] = sha256_file(timing_path)
    _write(success_path, success)
    rendered = render_comparison_to_directory(run, tmp_path / "rendered")
    assert rendered["records"] == 1
    result = json.loads((tmp_path / "rendered/evidence.json").read_text())
    assert result["records"][0]["reference_source_frames"] == [1]
    assert result["records"][0]["joint_coverage"] is None
    assert "Czasu trwania nie da się wyznaczyć" in result["statements"][0]
    assert "diagnoz" not in result["statements"][0].lower()

    signed_timing = success["file_sha256"].pop("timing.json")
    _write(success_path, success)
    with pytest.raises(ValueError, match="lacks signed evidence"):
        records_from_comparison(run)
    success["file_sha256"]["timing.json"] = signed_timing
    _write(success_path, success)

    timing["events"] = []
    _write(timing_path, timing)
    with pytest.raises(ValueError, match="hash mismatch"):
        records_from_comparison(run)
    success["file_sha256"]["timing.json"] = sha256_file(timing_path)
    _write(success_path, success)
    assert records_from_comparison(run) == ("ok", [])


def test_incomplete_comparison_renders_no_statements(tmp_path):
    run = tmp_path / "incomplete"
    run.mkdir()
    _write(run / "comparison.json", {"status": "insufficient_observation"})
    result = render_comparison_to_directory(run, tmp_path / "rendered")
    assert result["records"] == 0
    assert json.loads((tmp_path / "rendered/evidence.json").read_text())["statements"] == []
