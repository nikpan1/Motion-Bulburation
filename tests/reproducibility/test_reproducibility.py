"""Verify provenance capture and actual seeded synthetic-output replay."""

from pathlib import Path

from phaselens.contracts import RunManifest
from phaselens.fixtures import generate_fixture
from phaselens.reproducibility import (
    make_run_manifest,
    save_run_manifest,
    sha256_file,
    sha256_json,
)


REPO = Path(__file__).resolve().parents[2]


def test_hash_is_canonical_and_file_hash_is_content_sensitive(tmp_path) -> None:
    assert sha256_json({"b": 2, "a": 1}) == sha256_json({"a": 1, "b": 2})
    data = tmp_path / "bytes.bin"
    data.write_bytes(b"one")
    first = sha256_file(data)
    data.write_bytes(b"two")
    assert sha256_file(data) != first


def test_two_seeded_runs_replay_same_semantic_fixture(tmp_path) -> None:
    data = tmp_path / "data.json"
    split = tmp_path / "split.json"
    data.write_text('{"dataset":"synthetic-test"}', encoding="utf-8")
    split.write_text('{"split":"development"}', encoding="utf-8")
    generated_a = generate_fixture("local_deviation", seed=20261018)
    generated_b = generate_fixture("local_deviation", seed=20261018)
    assert generated_a == generated_b
    parameters = dict(
        repo=REPO,
        config={"fixture_id": "local_deviation", "representation": "abstract_2d"},
        data_manifest=data,
        split_manifest=split,
        seed=20261018,
        input_artifacts=({"artifact_id": "synthetic-local-deviation", "artifact_type": "synthetic_fixture"},),
        output_ids=("local_deviation",),
        provenance={"coordinate_convention": "synthetic_unit_square", "input_type": "synthetic"},
    )
    manifest_a = make_run_manifest(**parameters, semantic_output=generated_a)
    manifest_b = make_run_manifest(**parameters, semantic_output=generated_b)
    assert manifest_a.semantic_output_sha256 == manifest_b.semantic_output_sha256
    assert manifest_a.config_sha256 == manifest_b.config_sha256
    assert manifest_a.data_manifest_sha256 == manifest_b.data_manifest_sha256
    assert manifest_a.run_id != manifest_b.run_id
    target = save_run_manifest(manifest_a, tmp_path / "run.json")
    import json

    assert RunManifest.from_dict(json.loads(target.read_text(encoding="utf-8"))) == manifest_a
