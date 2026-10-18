"""Interchange-contract invariants that protect alignment and provenance."""

from dataclasses import replace
import json
from pathlib import Path

import pytest

from phaselens.contracts import (
    AlignmentResult,
    ContractError,
    DifferenceEvent,
    PairSpec,
    PoseSequence,
    RunManifest,
    VideoAsset,
)


EXAMPLES = Path(__file__).resolve().parents[2] / "configs/contracts/examples/contracts-v1.json"
TYPES = {
    "video_asset": VideoAsset,
    "execution_video_asset": VideoAsset,
    "reference_pose": PoseSequence,
    "execution_pose": PoseSequence,
    "pair": PairSpec,
    "alignment": AlignmentResult,
    "difference_event": DifferenceEvent,
    "run_manifest": RunManifest,
}


@pytest.fixture
def sample():
    raw = json.loads(EXAMPLES.read_text(encoding="utf-8"))
    return {name: TYPES[name].from_dict(value) for name, value in raw.items()}


def test_versioned_examples_round_trip_and_cross_validate(sample):
    for name, value in sample.items():
        assert TYPES[name].from_dict(value.to_dict()) == value
        assert value.to_dict()["schema_version"] == "1.0.0"
        json.dumps(value.to_dict(), allow_nan=False)
    sample["pair"].validate_sequences(sample["reference_pose"], sample["execution_pose"])
    sample["alignment"].validate_against(sample["pair"])
    sample["difference_event"].validate_against(sample["alignment"])


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("timestamps_s", [0.0, 0.0, 2.0], "strictly increasing"),
        ("timestamps_s", [0.0, 2.0, 1.0], "strictly increasing"),
        ("units", "meters", "requires units='pixels'"),
        ("coordinate_frame", "camera_metric", "requires coordinate_frame='image_pixels'"),
        ("source_interval_s", [2.0, 1.0], "end must be after start"),
    ],
)
def test_pose_rejects_contradictory_units_bad_time_or_intervals(sample, field, value, message):
    with pytest.raises(ContractError, match=message):
        replace(sample["reference_pose"], **{field: value})


def test_mismatched_joint_order_is_not_silently_reindexed(sample):
    execution = sample["execution_pose"]
    swapped = replace(
        execution,
        joint_names=tuple(reversed(execution.joint_names)),
        positions=tuple(tuple(reversed(frame)) for frame in execution.positions),
        visibility=tuple(tuple(reversed(frame)) for frame in execution.visibility),
    )
    with pytest.raises(ContractError, match="joint_names order mismatch"):
        sample["pair"].validate_sequences(sample["reference_pose"], swapped)


def test_missing_3d_is_null_and_never_implicit_zero_depth(sample):
    pose = sample["reference_pose"]
    valid = replace(
        pose,
        representation_type="camera_3d",
        coordinate_frame="camera_metric",
        units="meters",
        positions=(((0.1, 0.2, 0.3), None), ((0.2, 0.3, 0.4), None), ((0.3, 0.4, 0.5), None)),
        visibility=((0.95, None), (0.9, None), (0.8, None)),
    )
    assert valid.positions[0][1] is None
    with pytest.raises(ContractError, match="exactly 3 coordinates"):
        replace(valid, positions=(((0.1, 0.2), None), *valid.positions[1:]))
    with pytest.raises(ContractError, match="visibility is zero or missing"):
        replace(valid, positions=(((0.1, 0.2, 0.0), None), *valid.positions[1:]),
                visibility=((0.0, None), *valid.visibility[1:]))


def test_asset_rejects_out_of_bounds_source_interval(sample):
    with pytest.raises(ContractError, match="exceeds duration_s"):
        replace(sample["video_asset"], source_interval_s=(0.0, 11.0))


def test_pair_rejects_pose_interval_without_sample(sample):
    pair = replace(sample["pair"], reference_interval_s=(0.2, 0.4))
    with pytest.raises(ContractError, match="contains no observed pose timestamp"):
        pair.validate_sequences(sample["reference_pose"], sample["execution_pose"])


def test_alignment_failure_has_reason_and_no_path(sample):
    alignment = sample["alignment"]
    with pytest.raises(ContractError, match="non-ok alignment must not claim a path"):
        replace(alignment, status="ambiguous_alignment", reason_codes=("repeated_pose",))
    with pytest.raises(ContractError, match="requires a reason_code"):
        replace(alignment, status="insufficient_observation", correspondences_s=())
    failed = replace(alignment, status="ambiguous_alignment", correspondences_s=(),
                     reason_codes=("repeated_pose",))
    with pytest.raises(ContractError, match="require an ok alignment"):
        sample["difference_event"].validate_against(failed)


def test_correspondences_reject_nonmonotonic_time(sample):
    with pytest.raises(ContractError, match="not monotone"):
        replace(sample["alignment"], correspondences_s=((0.0, 0.0), (1.0, 2.0), (0.5, 2.5)))


def test_event_rejects_outside_source_interval(sample):
    event = replace(sample["difference_event"], execution_interval_s=(3.0, 5.0))
    with pytest.raises(ContractError, match="exceeds alignment interval"):
        event.validate_against(sample["alignment"])


def test_run_manifest_requires_valid_hashes_and_utc(sample):
    run = sample["run_manifest"]
    with pytest.raises(ContractError, match="UTC timezone"):
        replace(run, created_at_utc="2026-10-18T12:00:00")
    with pytest.raises(ContractError, match="SHA-256"):
        replace(run, config_sha256="not-a-hash")
    with pytest.raises(ContractError, match="artifact_type"):
        replace(run, input_artifacts=({"artifact_id": "a"},))


def test_unknown_schema_and_fields_fail_instead_of_silent_migration(sample):
    data = sample["pair"].to_dict()
    data["schema_version"] = "2.0.0"
    with pytest.raises(ContractError, match="unsupported"):
        PairSpec.from_dict(data)
    data["schema_version"] = "1.0.0"
    data["unexpected"] = 1
    with pytest.raises(ContractError, match="unknown fields"):
        PairSpec.from_dict(data)
