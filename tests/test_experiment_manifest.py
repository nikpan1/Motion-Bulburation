import json

import pytest

from motion_bulbulation.data_audit import audit_dataset
from motion_bulbulation.experiment_manifest import build_manifest, freeze_manifest, semantic_hash
from test_data_audit import sample


def audited(sample):
    root, path = sample
    result = audit_dataset(root, path)
    for row in result["annotations"]:
        row["cam17_orientation"] = "front"
    return result


def test_partition_reference_leakage_and_view_specific_exclusions(sample):
    audit = audited(sample)
    audit["annotations"][1]["extra_person_in_cam17"] = 2
    audit["annotations"][2]["cam17_orientation"] = "half-profile"
    result = build_manifest(audit)
    cases = result["cases"]
    assert len(cases) == 80
    for person, partition in ((4, "development"), (5, "held_out")):
        assert {c["partition"] for c in cases if c["person_id"] == person} == {partition}
    reference_performances = {c["performance_id"] for c in cases if c["role"] == "reference"}
    assert all(not c["scored"] for c in cases if c["performance_id"] in reference_performances)
    selected = {c["case_id"]: c for c in cases}
    assert selected["PM_038-r002-c17"]["role"] == "excluded"
    assert selected["PM_038-r002-c18"]["role"] == "query"
    assert selected["PM_038-r003-c17"]["role"] == "reference"
    assert all(selected[c["reference_case_id"]]["partition"] == "development"
               for c in cases if c["reference_case_id"])


def test_no_eligible_reference_does_not_fall_back_to_held_out(sample):
    audit = audited(sample)
    for row in audit["annotations"]:
        if row["person_id"] == 4:
            row["correctness"] = 0
    result = build_manifest(audit)
    assert result["references"] == {}
    assert all(c["role"] == "excluded" for c in result["cases"])


def test_stable_selection_independent_of_annotation_order(sample):
    audit = audited(sample)
    first = build_manifest(audit)
    audit["annotations"].reverse()
    second = build_manifest(audit)
    assert semantic_hash(first) == semantic_hash(second)
    assert first["references"] == second["references"]


def test_freeze_verifies_sources_and_preserves_existing_manifest(sample):
    root, audit_path = sample
    audit_dataset(root, audit_path)
    output = root.parent / "manifest.json"
    first = freeze_manifest(root, audit_path, output)
    before = output.read_bytes()
    assert freeze_manifest(root, audit_path, output)["semantic_sha256"] == first["semantic_sha256"]
    assert output.read_bytes() == before
    # A changed file must fail even when the old audit still says passed.
    source = root / "2d_joints/Ex6/PM_038-c17-30fps.npy"
    source.write_bytes(source.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="changed since audit"):
        freeze_manifest(root, audit_path, output)
    assert output.read_bytes() == before


def test_reject_failed_or_tampered_audit(sample):
    root, audit_path = sample
    audit = audit_dataset(root, audit_path)
    audit["errors"].append("test integrity error")
    audit_path.write_text(json.dumps(audit))
    with pytest.raises(ValueError, match="without integrity errors"):
        freeze_manifest(root, audit_path, root.parent / "manifest.json")
    audit["errors"] = []
    audit["annotations"][0]["first_frame"] = 99
    audit_path.write_text(json.dumps(audit))
    with pytest.raises(ValueError, match="annotations disagree"):
        freeze_manifest(root, audit_path, root.parent / "manifest.json")
