import pytest

from motion_bulbulation.correspondence import pair_parameters
from motion_bulbulation.s3_alignment import align_observations, observation_features
from motion_bulbulation.s3_protocol import CONFIG_ROOT, load_s3_protocol
from motion_bulbulation.s3_records import make_record
from test_s3_alignment import synthetic_motion


def test_original_frames_and_reference_gap_are_preserved():
    protocol = load_s3_protocol(CONFIG_ROOT / "draft.json")
    q = observation_features(synthetic_motion([15, 45, 80, 45, 15], duration=1), protocol)
    r = observation_features(synthetic_motion([15, 45, 80, 45, 15], duration=2), protocol)
    alignment = align_observations(q, r, protocol)
    def interpretation(source, gap):
        values = [15, 45, None if gap else 80, 45, 15]
        parameter = {"unit": "deg", "values": values, "valid": [v is not None for v in values],
                     "reasons": ["unsupported" if v is None else "" for v in values]}
        return make_record("interpretation", protocol, identities=source["identities"],
                           sources=source["sources"], timing=source["timing"], units={"angles": "deg"},
                           payload={"parameters": {"left_knee_flexion": parameter}})
    result = pair_parameters(alignment, interpretation(q, False), interpretation(r, True), protocol)
    assert [row["query_frame"] for row in result["payload"]["mapping"]] == [3, 4, 5, 6, 7]
    assert result["payload"]["mapping"][2]["reference_timestamp_s"] == pytest.approx(1.1)
    assert result["payload"]["mapping"][2]["reference_bracket"]["left_frame"] == 5
    assert not result["payload"]["parameters"]["left_knee_flexion"]["rows"][2]["valid"]
    assert result["sources"]["alignment"]
    alignment["status"] = "unavailable"
    alignment["reasons"] = ["ambiguous"]
    with pytest.raises(ValueError, match="cannot reach"):
        pair_parameters(alignment, interpretation(q, False), interpretation(r, False), protocol)
