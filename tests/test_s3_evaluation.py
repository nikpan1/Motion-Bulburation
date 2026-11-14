from copy import deepcopy

import pytest

from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.s3_evaluation import GENERATORS, _aggregate, _compatibility_row, legacy_windows
from motion_bulbulation.s3_records import identity, make_record


@pytest.fixture
def experiment():
    protocol = {"alignment": {"minimum_coverage": 0.8},
                "evaluation": {"legacy": {"deepest_frames": 5, "difference_tolerance_deg": 10}}}
    timing = {"frame_indices": list(range(20, 27)), "timestamps_s": [i / 30 for i in range(20, 27)]}
    query_values = [24, 45, 56, 83, 59, 62, 40]
    reference_values = [24, 60, 71, 98, 74, 77, 40]
    identities = {"query": identity("test", 1, "P1", "a" * 64, model="K1", model_sha256="b" * 64),
                  "reference": identity("reference", 2, "P1", "c" * 64, model="K1", model_sha256="d" * 64)}

    def role(name, trajectory):
        return make_record("interpretation", protocol, identities={"input": identities[name]},
                           sources={}, timing={"input": timing}, units={"angles": "deg"},
                           payload={"parameters": {f"{side}_knee_shape_angle": {
                               "unit": "deg", "valid": [True] * len(trajectory), "values": trajectory}
                               for side in ("left", "right")}})

    query, reference = role("query", query_values), role("reference", reference_values)
    matches = [{"valid": True, "query": q, "reference": r} for q, r in zip(query_values, reference_values)]
    paired = make_record("paired", protocol, identities=identities, timing={"query": timing, "reference": timing},
                         units={"angles": "deg"}, sources={"query_interpretation": semantic_hash(query),
                                                         "reference_interpretation": semantic_hash(reference)},
                         payload={"parameters": {f"{side}_knee_shape_angle": {"unit": "deg", "rows": matches}
                                                 for side in ("left", "right")}})
    return paired, query, reference, protocol


def test_legacy_detector_uses_same_native_window_and_paired_values(experiment):
    actions = legacy_windows(*experiment)
    assert actions["left"]["status"] == "candidate"
    assert actions["left"]["center_source_row"] == 3
    assert actions["left"]["episode"]["frame_indices"] == [21, 22, 23, 24, 25]
    assert actions["left"]["delta_deg"] == pytest.approx(15)


def test_legacy_withholds_a_gap_and_rejects_different_interpretation(experiment):
    paired, query, reference, protocol = experiment
    paired["payload"]["parameters"]["left_knee_shape_angle"]["rows"][3]["valid"] = False
    assert legacy_windows(paired, query, reference, protocol)["left"]["status"] == "withheld"
    changed = deepcopy(query)
    changed["payload"]["parameters"]["left_knee_shape_angle"]["values"][3] += 1
    with pytest.raises(ValueError, match="shared pairing"):
        legacy_windows(paired, changed, reference, protocol)


def test_aggregation_weights_performances_equally_and_retains_unavailability():
    cases = []
    for case, performance, improvement in (("a17", "a", 1), ("a18", "a", 3), ("b", "b", 4), ("c", "c", None)):
        result = ({"status": "selected", "selected_effects": [{"improvement": improvement}]}
                  if improvement is not None else {"status": "unavailable"})
        cases.append({"case_id": case, "performance_id": performance, "method": "linear",
                      "generators": {name: result for name in GENERATORS}})
    result = _aggregate(cases, ("linear",))["linear/model_guided"]
    assert result["case_statuses"] == {"selected": 3, "unavailable": 1}
    assert result["performance_count"] == 3
    assert result["performances_with_selected_action"] == 2
    assert result["mean_performance_objective_improvement_when_selected"] == 3


def test_compatibility_withholds_physical_p2_and_keeps_dtw_failure():
    case = {"case_id": "test", "reference_case_id": "reference", "route": "P2", "model": "K2",
            "method": "dtw", "status": "unavailable", "reasons": ["boundary_fraction"],
            "elapsed_s": 0.1, "artifacts": {}}
    result = _compatibility_row(case, {})
    assert result["roles"] == {}
    assert result["status"] == "unavailable"
    assert result["reasons"] == ["boundary_fraction"]
    assert result["physical_p2_fit"] == {"status": "unavailable",
                                         "reason": "missing_independent_scale_calibration"}


def test_compatibility_requires_nonmetric_p2_positions(monkeypatch):
    case = {"case_id": "test", "reference_case_id": "reference", "route": "P2", "model": "K2",
            "method": "linear", "status": "ok", "reasons": [], "elapsed_s": 0.1,
            "artifacts": {"interpretation-query": "fixture.json"}}
    record = {"units": {"landmarks": "m"}, "payload": {}}
    monkeypatch.setattr("motion_bulbulation.s3_evaluation._load_stage", lambda *_: record)
    with pytest.raises(ValueError, match="cannot report"):
        _compatibility_row(case, {})
