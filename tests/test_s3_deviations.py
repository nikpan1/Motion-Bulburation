from motion_bulbulation.deviations import identify_deviations
from motion_bulbulation.s3_records import identity, make_record


def test_detects_supported_descent_and_breaks_episodes_at_gaps():
    protocol = {"criterion": {"difference_tolerance_deg": 10, "minimum_episode_frames": 3,
                              "minimum_episode_duration_s": .06}}
    angles = [15, 30, 50, 60, 68, 90, 69, 55, 25, 15]
    reference = [0, 15, 35, 45, 68, 90, 54, None, 10, 0]
    rows = [{"query": q, "reference": r, "difference": q-r if r is not None else None,
             "valid": r is not None, "reasons": [] if r is not None else ["unsupported"]}
            for q, r in zip(angles, reference)]
    timing = {"frame_indices": list(range(10)), "timestamps_s": [i / 30 for i in range(10)]}
    record = make_record("paired", protocol, identities={"query": identity("q", 1, "P1", "a" * 64)},
                         sources={"alignment": "b" * 64}, timing={"query": timing},
                         units={"angles": "deg"}, payload={"mapping": list(range(10)),
                         "parameters": {"left_knee_flexion": {"unit": "deg", "rows": rows}}})
    result = identify_deviations(record, protocol)
    assert [e["frame_indices"] for e in result["payload"]["episodes"]] == [[0, 1, 2, 3]]
    assert result["payload"]["episodes"][0]["phase"] == "descent"
    assert len(result["payload"]["withheld"]) == 2
