from copy import deepcopy

from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.explanation import build_explanations
from motion_bulbulation.s3_explanation_audit import audit_explanation
from motion_bulbulation.s3_records import identity, make_record


def fixture(status):
    from math import radians

    protocol = {"criterion": {"improvement_margin": 0.02}}
    frames, times = [31, 32, 33], [1.033, 1.067, 1.1]
    parameter = "left_knee_shape_angle"
    criterion = {
        "parameter": parameter, "episode_id": "left", "criterion_id": "criterion-left",
        "query_deg": [20.0] * 3, "reference_deg": [40.0] * 3,
        "frame_indices": frames, "timestamps_s": times, "phase": "descent",
    }
    def interpretation(values):
        return {"payload": {"parameters": {parameter: {
            "values": values, "valid": [True] * 3, "unit": "deg",
        }}}}

    query, reference = interpretation([20.0] * 3), interpretation([35.0, 45.0, 50.0])
    paired = {
        "sources": {"reference_interpretation": semantic_hash(reference)},
        "timing": {"query": {"frame_indices": frames, "timestamps_s": times}},
        "payload": {
            "mapping": [{"reference_bracket": {"left": 0, "right": 1, "right_weight": 0.5}}] * 3,
            "parameters": {parameter: {"unit": "deg", "rows": [{"query": 20, "reference": 40, "valid": True}] * 3}},
        },
    }
    baseline = {"alternative_id": "baseline", "amplitudes_deg": {}, "objective": {"total": 4.0},
                "status": "evaluated"}
    selected = {
        "alternative_id": "selected", "amplitudes_deg": {"knee_angle_l": 5.0}, "objective": {"total": 2.5},
        "status": "evaluated", "continuity": {"passes": True},
        "frames": [{
            "frame_index": frame, "timestamp_s": time, "context": False, "constraints": {"passes": True},
            "native_before": {"knee_angle_l": 0.3}, "native_after": {"knee_angle_l": 0.3 + radians(5)},
            "semantic_after": {parameter: 26.0}, "delta_rad": {"knee_angle_l": radians(5)},
        } for frame, time in zip(frames, times)],
    }
    reasons = {"selected": "lowest_objective_with_sufficient_improvement",
               "withheld": "original_boundary_context_missing",
               "alternative": "duplicate_change", "no_change": "no_change_or_improvement_below_margin"}
    episode = {"episode_id": "left", "criterion": criterion, "status": status,
               "reason": reasons.get(status), "rank": 1, "rank_reason": "largest improvement",
               "improvement": 1.5, "selected_alternative_id": "selected",
               "combination_status": "evaluated_independently", "alternatives": [baseline, selected]}
    criteria = {"payload": {"eligible": [criterion] if status else [],
                            "policy": protocol["criterion"], "excluded": []}}
    records = {"criteria": criteria, "interpretation": query, "reference_interpretation": reference, "paired": paired}
    proposals = make_record(
        "proposals", protocol, identities={"query": identity("test", 4, "synthetic", "a" * 64)},
        sources={name: semantic_hash(value) for name, value in records.items()},
        timing={"query": {"frame_indices": frames, "timestamps_s": times}}, units={"angles": "deg"},
        payload={"criteria": criteria, "episodes": [episode] if status else [],
                 "search_policy": {"coordinate_tolerance": 1e-5}},
    )
    records["proposals"] = proposals
    return build_explanations(proposals, protocol), records


def test_audit_covers_selected_withheld_alternative_no_change_and_empty():
    for status in ("selected", "withheld", "alternative", "no_change", None):
        explanation, records = fixture(status)
        report = audit_explanation(explanation, records)
        assert not report["failures"]
        assert report["dispositions"] == ({status: 1} if status else {})


def test_audit_detects_wrong_text_direction_and_underlying_reference():
    explanation, records = fixture("selected")
    tampered = deepcopy(explanation)
    item = tampered["payload"]["episodes"][0]
    item["text"]["pl"] = item["text"]["pl"].replace("zwiększać", "zmniejszać")
    tampered["payload"]["text"]["pl"] = item["text"]["pl"]
    report = audit_explanation(tampered, records)
    assert [(item["check"], item["language"]) for item in report["failures"]] == [
        ("action_direction_amount_side", "pl"),
    ]
    records["reference_interpretation"]["payload"]["parameters"]["left_knee_shape_angle"]["values"][1] = 50.0
    report = audit_explanation(explanation, records)
    assert {item["check"] for item in report["failures"]} == {
        "source_hashes", "reference_interpretation_chain", "underlying_evidence",
    }
