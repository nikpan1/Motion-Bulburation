from copy import deepcopy

import pytest

from motion_bulbulation.s3_records import identity, load_record, make_record, save_record, verify_role


@pytest.fixture
def source():
    return make_record(
        "observations", {"protocol": "test"},
        identities={"input": identity("squat", 4, "P1", "a" * 64)},
        sources={"movement": "a" * 64},
        timing={"input": {"frame_indices": [10, 11], "timestamps_s": [0.4, 0.5]}},
        units={"angles": "deg"}, payload={"visible": [True, False], "values": [22, None]},
    )


def test_round_trip(tmp_path, source):
    path = tmp_path / "observations.json"
    save_record(path, source)
    assert load_record(path, kind="observations") == source


@pytest.mark.parametrize("section, field, invalid, reason", [
    ("identities", "person_id", 5, "observation identities"),
    ("identities", "observation_sha256", "b" * 64, "observation identities"),
    ("timing", "frame_indices", [9, 10], "frame indices"),
])
def test_reject_mismatched_sources(source, section, field, invalid, reason):
    other = deepcopy(source)
    other[section]["input"][field] = invalid
    with pytest.raises(ValueError, match=reason):
        verify_role(source, "input", other, "input")


def test_reject_units_and_invalid_timing(tmp_path, source):
    other = deepcopy(source)
    other["units"]["angles"] = "rad"
    with pytest.raises(ValueError, match="units differ"):
        verify_role(source, "input", other, "input")
    other["timing"]["input"]["frame_indices"] = [10, 10]
    with pytest.raises(ValueError, match="increasing integers"):
        save_record(tmp_path / "invalid.json", other)
