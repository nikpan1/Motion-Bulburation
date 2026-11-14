import pytest

from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.s3_protocol import (
    CONFIG_ROOT, RUN_ROOT, checkpoint_key, load_s3_protocol, output_directory, read_json, write_json,
)


def test_full_body_protocol_is_separate_from_original_evaluation(tmp_path):
    full_body = load_s3_protocol(CONFIG_ROOT / "full-body.json")
    assert full_body["parameters"]["full_body_fit"] == "s3-full-body-ik-1"
    evaluation = load_s3_protocol(CONFIG_ROOT / "evaluation.json", evaluation=True)
    evaluation["parameters"] = full_body["parameters"]
    path = tmp_path / "evaluation.json"
    write_json(path, evaluation)
    with pytest.raises(ValueError, match="original S3 fit"):
        load_s3_protocol(path, evaluation=True)


def test_s3_protocol_isolated_and_pending(tmp_path):
    protocol = load_s3_protocol(CONFIG_ROOT / "draft.json")
    with pytest.raises(ValueError, match="requires a frozen"):
        load_s3_protocol(CONFIG_ROOT / "draft.json", evaluation=True)
    protocol["status"] = "frozen"
    path = tmp_path / "protocol.json"
    write_json(path, protocol)
    with pytest.raises(ValueError, match="incomplete"):
        load_s3_protocol(path, evaluation=True)
    before = checkpoint_key(protocol, "alignment-1", {"input": "x"})
    protocol["alignment"]["samples"] = 201
    assert before != checkpoint_key(protocol, "alignment-1", {"input": "x"})
    assert output_directory(RUN_ROOT / "trial") == RUN_ROOT / "trial"
    with pytest.raises(ValueError, match="must stay under"):
        output_directory(RUN_ROOT.parent / "s2-26")


def test_frozen_protocol_validates_without_mutating_policy():
    path = CONFIG_ROOT / "evaluation.json"
    saved = read_json(path)
    assert semantic_hash(load_s3_protocol(path, evaluation=True)) == semantic_hash(saved)


@pytest.mark.parametrize("redirect", ["cases", "s3", "runs"])
def test_s3_json_writes_reject_redirects(tmp_path, monkeypatch, redirect):
    from motion_bulbulation import s3_protocol

    runs, outside = tmp_path / "runs", tmp_path / "outside"
    outside.mkdir()
    root = runs / "s3"
    link = {"runs": runs, "s3": root, "cases": root / "cases"}[redirect]
    link.parent.mkdir(parents=True, exist_ok=True)
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory links are not permitted on this test host")
    monkeypatch.setattr(s3_protocol, "RUN_ROOT", root)
    destination = root / "cases" / "unexpected.json"
    resolved = destination.resolve()
    assert resolved.is_relative_to(outside)
    with pytest.raises(ValueError, match="must stay under"):
        write_json(destination, {"test": True})
    assert not resolved.exists()
    write_json(outside / "explicit.json", {"test": True})
    assert (outside / "explicit.json").is_file()


@pytest.mark.parametrize("keys, invalid, reason", [
    (("alignment", "samples"), True, "alignment samples"),
    (("alignment", "radii"), [10, 5], "alignment radii"),
    (("alignment", "selected_radius"), None, "selected radius"),
    (("alignment", "limits"), {"arbitrary": 1}, "alignment quality limits"),
    (("alignment", "minimum_coverage"), 1.1, "minimum coverage"),
    (("parameters", "supported_routes"), ["P1/K1", "P1/K1"], "parameter routes"),
    (("quality", "routes", "P2/K2"), {"arbitrary": 1}, "quality route P2/K2"),
    (("quality", "routes", "P1/K1", "maximum_marker_rms"), -1, "quality limits"),
    (("criterion", "weights"), {"reference": 1}, "objective"),
    (("search", "amplitudes_deg"), [-181, 4], "search amplitudes"),
    (("search", "coordinate_tolerance"), 0, "coordinate_tolerance"),
    (("evaluation",), {"arbitrary": 1}, "evaluation"),
    (("evaluation", "alignments"), ["linear"], "factorial"),
    (("evaluation", "compatibility"), ["P1/K1"], "compatibility routes"),
])
def test_frozen_protocol_rejects_malformed_policies(tmp_path, keys, invalid, reason):
    protocol = read_json(CONFIG_ROOT / "evaluation.json")
    section = protocol
    for key in keys[:-1]:
        section = section[key]
    section[keys[-1]] = invalid
    path = tmp_path / "protocol.json"
    write_json(path, protocol)
    with pytest.raises(ValueError, match=reason):
        load_s3_protocol(path, evaluation=True)
