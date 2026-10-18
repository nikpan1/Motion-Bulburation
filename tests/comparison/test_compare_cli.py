import json
import hashlib
import csv
from pathlib import Path

from phaselens.comparison_cli import compare_to_directory
from phaselens.contracts import PoseSequence
from phaselens.reproducibility import make_run_manifest, save_run_manifest, sha256_file


def _write(path: Path, value) -> None:
    path.write_text(json.dumps(value), encoding="utf-8")


def _observation_run(root: Path, label: str, *, start: float,
                     source_frame_stride: int = 1) -> Path:
    run = root / label
    run.mkdir()
    times = (start, start + .5, start + 1)
    video_sha = hashlib.sha256(f"video-{label}".encode()).hexdigest()
    pose = PoseSequence(f"pose-{label}", f"video-{label}", "abstract-marker-v1",
                        ("marker",), "normalized_2d", "normalized_image", "unit_interval",
                        times, (((0.0, .3),), ((.5, .3),), ((1.0, .3),)),
                        ((1.0,), (1.0,), (1.0,)), (start, start + 1),
                        provenance={"video_sha256": video_sha})
    _write(run / "pose.json", pose.to_dict())
    _write(run / "metadata.json", {"input_sha256": video_sha})
    _write(run / "frame-mapping.json", [
        {"sample_index": i, "source_frame_index": i * source_frame_stride, "source_timestamp_s": t}
        for i, t in enumerate(times)])
    manifest = make_run_manifest(
        repo=Path(__file__).resolve().parents[2], config={"synthetic": True},
        data_manifest="configs/data/development.yaml", split_manifest="configs/data/development.yaml",
        seed=0, input_artifacts=({"artifact_id": pose.video_asset_id, "artifact_type": "rgb_video"},),
        output_ids=(pose.sequence_id,), semantic_output=pose.to_dict(), status="ok",
    )
    save_run_manifest(manifest, run / "run-manifest.json")
    _write(run / "success.json", {"file_sha256": {
        name: sha256_file(run / name) for name in ("pose.json", "frame-mapping.json", "metadata.json")}})
    return run


def test_comparison_cli_writes_contract_source_pairs_and_abstention(tmp_path) -> None:
    ref = _observation_run(tmp_path, "ref", start=2, source_frame_stride=10)
    exe = _observation_run(tmp_path, "exe", start=8, source_frame_stride=7)
    pair = {
        "schema_version": "phaselens.compare-pair.v1", "pair_id": "test-pair", "task_id": "test-task",
        "data_role": "synthetic_test", "reference_run": str(ref), "execution_run": str(exe),
        "reference_asset_alias": "video-ref", "execution_asset_alias": "video-exe",
        "reference_interval_s": [2, 3], "execution_interval_s": [8, 9],
        "completion_review": "complete", "completion_basis": "deterministic test fixture",
        "source_group_id": "test-group",
        "expected_reference_video_sha256": hashlib.sha256(b"video-ref").hexdigest(),
        "expected_execution_video_sha256": hashlib.sha256(b"video-exe").hexdigest(),
    }
    pair_file = tmp_path / "pair.json"
    _write(pair_file, pair)
    result = compare_to_directory(pair_file, "configs/comparison-baselines.json", "dtw", tmp_path / "good")
    assert result["status"] == "ok"
    assert (tmp_path / "good/success.json").is_file()
    alignment = json.loads((tmp_path / "good/alignment.json").read_text())
    assert alignment["correspondences_s"][0] == [2.0, 8.0]
    pairs = (tmp_path / "good/frame-pairs.csv").read_text()
    assert "reference_source_frame_index" in pairs and "2.0,8.0" in pairs
    with (tmp_path / "good/frame-pairs.csv").open(newline="", encoding="utf-8") as stream:
        exported = list(csv.DictReader(stream))
    assert [int(row["reference_source_frame_index"]) for row in exported] == [0, 10, 20]
    assert [row["execution_source_frame_indices"] for row in exported] == ["0", "7", "14"]
    pair["completion_review"] = "incomplete"
    _write(pair_file, pair)
    abstained = compare_to_directory(pair_file, "configs/comparison-baselines.json", "dtw", tmp_path / "abstained")
    assert abstained["status"] == "insufficient_observation"
    assert not (tmp_path / "abstained/success.json").exists()
    assert json.loads((tmp_path / "abstained/movement-events.json").read_text()) == []


def test_pair_rejects_wrong_pinned_video_hash(tmp_path) -> None:
    ref = _observation_run(tmp_path, "ref", start=2)
    exe = _observation_run(tmp_path, "exe", start=8)
    pair = {
        "schema_version": "phaselens.compare-pair.v1", "pair_id": "test-pair", "task_id": "test-task",
        "data_role": "synthetic_test", "reference_run": str(ref), "execution_run": str(exe),
        "reference_asset_alias": "video-ref", "execution_asset_alias": "video-exe",
        "reference_interval_s": [2, 3], "execution_interval_s": [8, 9],
        "completion_review": "complete", "completion_basis": "deterministic test fixture",
        "source_group_id": "test-group", "expected_reference_video_sha256": "0" * 64,
        "expected_execution_video_sha256": hashlib.sha256(b"video-exe").hexdigest(),
    }
    pair_file = tmp_path / "pair.json"
    _write(pair_file, pair)
    result = compare_to_directory(pair_file, "configs/comparison-baselines.json", "dtw", tmp_path / "failed")
    assert result["status"] == "unsupported_input"
    assert not (tmp_path / "failed/alignment.json").exists()


def test_tampered_input_produces_only_diagnostic(tmp_path) -> None:
    ref = _observation_run(tmp_path, "ref", start=2)
    exe = _observation_run(tmp_path, "exe", start=8)
    (exe / "pose.json").write_text("{}", encoding="utf-8")
    pair = {
        "schema_version": "phaselens.compare-pair.v1", "pair_id": "test-pair", "task_id": "test-task",
        "data_role": "synthetic_test", "reference_run": str(ref), "execution_run": str(exe),
        "reference_asset_alias": "video-ref", "execution_asset_alias": "video-exe",
        "reference_interval_s": [2, 3], "execution_interval_s": [8, 9],
        "completion_review": "complete", "completion_basis": "deterministic test fixture",
        "source_group_id": "test-group",
        "expected_reference_video_sha256": hashlib.sha256(b"video-ref").hexdigest(),
        "expected_execution_video_sha256": hashlib.sha256(b"video-exe").hexdigest(),
    }
    pair_file = tmp_path / "pair.json"
    _write(pair_file, pair)
    result = compare_to_directory(pair_file, "configs/comparison-baselines.json", "dtw", tmp_path / "failed")
    assert result["status"] == "unsupported_input"
    assert (tmp_path / "failed/diagnostic.json").is_file()
    assert not (tmp_path / "failed/alignment.json").exists()
    assert not (tmp_path / "failed/success.json").exists()
