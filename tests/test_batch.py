from pathlib import Path
import subprocess

import pytest

from motion_bulbulation import batch
from motion_bulbulation.cli import build_parser


@pytest.fixture
def setup_batch(tmp_path, monkeypatch):
    cases = [dict(case_id=name, reference_case_id="ref", partition=partition, role=role,
                  scored=role == "query", person_id=4, video_sha256="video", exclusion_reasons=["excluded"] if role == "excluded" else [])
             for name, partition, role in (("ref", "development", "reference"), ("bad", "development", "query"),
                                           ("good", "development", "query"), ("excluded", "development", "excluded"),
                                           ("held", "held_out", "query"))]
    monkeypatch.setattr(batch, "load_manifest", lambda _: {"cases": cases, "semantic_sha256": "manifest"})
    monkeypatch.setattr(batch, "load_protocol", lambda _: {"semantic_sha256": "protocol"})
    monkeypatch.setattr(batch, "person_model_identity", lambda _: {"person_id": 4, "person_model_sha256": "person"})
    monkeypatch.setattr(batch, "get_case", lambda manifest, name: next(c for c in manifest["cases"] if c["case_id"] == name))
    monkeypatch.setattr(batch, "_budget", lambda *args: {"case_timeout_seconds": 120, "smoke_sources": []})
    model = tmp_path / "model.task"; model.write_text("model")
    kwargs = dict(dataset_root=tmp_path / "dataset", manifest_path=tmp_path / "manifest.json",
                  protocol_path=tmp_path / "protocol.json", person_directory=tmp_path / "person", output=tmp_path / "output",
                  partition="development", model=model, pose_cache=tmp_path / "pose", fit_cache=tmp_path / "fits", audit_path=tmp_path / "audit.json")
    return kwargs, cases


def test_failure_isolation_partition_inventory_and_separate_diagnostics(setup_batch, monkeypatch):
    kwargs, _ = setup_batch
    processed, diagnosed = [], []
    def process(context, case, output):
        processed.append(case["case_id"])
        if case["case_id"] == "bad":
            raise RuntimeError("deliberate test failure")
        return {"status": "complete", "source_kind": "video", "variants": {v: {"status": "complete"} for v in ("B0", "B1", "B2")}}
    def diagnostic(context, case, output):
        diagnosed.append(case["case_id"])
        return {"case_id": case["case_id"], "source_kind": "reference", "status": "diagnostic_only"}
    monkeypatch.setattr(batch, "_execute_case", process)
    monkeypatch.setattr(batch, "_diagnostic", diagnostic)
    result = batch.run_batch(**kwargs)
    assert processed == diagnosed == ["bad", "good"]
    assert result["finished"] and len(result["outcomes"]) == 4
    assert result["counts"] == {"reference_metadata": 1, "failed": 1, "complete": 1, "excluded": 1}
    assert result["outcomes"][1]["failure"]["message"] == "deliberate test failure"
    assert result["outcomes"][2]["source_kind"] == "video"
    assert result["reference_input_diagnostics"][1]["source_kind"] == "reference"
    for name in ("ref", "bad", "good", "excluded"):
        assert (kwargs["output"] / "cases" / name / "outcome.json").exists()
    for language in ("en", "pl"):
        html = (kwargs["output"] / f"index.{language}.html").read_text(encoding="utf-8")
        assert 'cases/good/outcome.json' in html and "held" not in html
    batch.run_batch(**kwargs)
    kwargs["model"].write_text("changed")
    with pytest.raises(ValueError, match="Frozen batch configuration"):
        batch.run_batch(**kwargs)


def test_held_out_rejected_before_reading_anything(setup_batch, monkeypatch):
    kwargs, _ = setup_batch
    kwargs["partition"] = "held_out"
    monkeypatch.setattr(batch, "load_manifest", lambda _: pytest.fail("must not read"))
    with pytest.raises(ValueError, match="held-out targets"):
        batch.run_batch(**kwargs)


def test_cross_partition_reference_and_wrong_model_rejected(setup_batch):
    kwargs, cases = setup_batch
    cases[1]["reference_case_id"] = "held"
    with pytest.raises(ValueError, match="partition and fixed person model"):
        batch.run_batch(**kwargs)
    cases[1]["reference_case_id"] = "ref"
    cases[1]["person_id"] = 5
    with pytest.raises(ValueError, match="partition and fixed person model"):
        batch.run_batch(**kwargs)


def test_batch_cli_is_explicit():
    args = build_parser().parse_args(["run-batch", "--partition", "development", "--person-model", "r1"])
    assert args.command == "run-batch" and args.partition == "development"


def test_worker_timeout_recorded_and_remaining_case_runs(setup_batch, monkeypatch):
    kwargs, _ = setup_batch
    invoked = []
    def run(command, **options):
        request = Path(command[-1]); payload = batch.read(request)
        invoked.append(payload["case"]["case_id"])
        assert options["timeout"] == 120
        if invoked[-1] == "bad":
            raise subprocess.TimeoutExpired(command, options["timeout"])
        batch.write(request.parent / "worker-result.json", {"status": "complete", "variants": {}})
        return subprocess.CompletedProcess(command, 0)
    monkeypatch.setattr(batch.subprocess, "run", run)
    monkeypatch.setattr(batch, "_diagnostic", lambda context, case, output: {"case_id": case["case_id"], "status": "diagnostic_only"})
    result = batch.run_batch(**kwargs)
    assert invoked == ["bad", "good"]
    assert result["outcomes"][1]["failure"]["type"] == "TimeoutExpired"
    assert result["outcomes"][2]["status"] == "complete"
    batch.run_batch(**kwargs)
    previous = batch.read(kwargs["output"] / "history" / "summary-001.json")
    assert previous == result


def test_smoke_budget_freezes_and_checks_its_source(tmp_path):
    cache = tmp_path / "pose"
    source = cache / "entry" / "cache.json"
    batch.write(source, {"descriptor": {"model_sha256": "model", "case": {"partition": "development"}},
                         "summary": {"inference_seconds": 4, "frame_count": 80}})
    budget = batch._budget(cache, "model", [{"frame_count": 100}], None)
    assert budget["case_timeout_seconds"] == 200
    assert batch._budget(cache, "model", [], budget) == budget
    source.write_text("changed")
    with pytest.raises(ValueError, match="smoke evidence changed"):
        batch._budget(cache, "model", [], budget)


def test_validation_cache_rehashes_sources_and_output(tmp_path, monkeypatch):
    from motion_bulbulation import validation
    paths = {}
    for name in ("candidates", "reference_features", "alignment", "protocol"):
        path = tmp_path / f"{name}.json"; path.write_text("{}"); paths[name] = str(path)
    observation, reconstruction = tmp_path / "observation", tmp_path / "reconstruction"
    observation.write_text("observation"); reconstruction.write_text("reconstruction")
    output = tmp_path / "out" / "validation.json"
    calls = []
    monkeypatch.setattr(batch, "person_model_identity", lambda _: {"person_id": 4})
    def export(*args):
        calls.append(True); batch.write(args[-1], {"status": "validated"})
    monkeypatch.setattr(validation, "export_validation", export)
    run = lambda: batch._validation(paths, observation, reconstruction, tmp_path, output)
    assert not run()["cache_hit"] and run()["cache_hit"] and len(calls) == 1
    output.write_text("changed")
    with pytest.raises(ValueError, match="cache changed"):
        run()
    batch.write(output, {"status": "validated"})
    observation.write_text("changed observation")
    with pytest.raises(ValueError, match="cache changed"):
        run()
