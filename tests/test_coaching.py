from copy import deepcopy
import re

from motion_bulbulation.coaching import SOURCE_CHAIN, build_coaching
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.explanation_evidence import pointer_value
from motion_bulbulation.s5_demo import descriptive_result, diffusion_outcome

from test_s3_explanation_audit import fixture


OUTCOME = {"case_id": "q", "reference_case_id": "r", "route": "P1", "model": "K1",
           "method": "linear", "status": "ok", "reasons": []}


def relink(records):
    for dependent, sources in SOURCE_CHAIN.items():
        records[dependent]["sources"] = {key: semantic_hash(records[source]) for key, source in sources.items()}


def coaching_records(status="selected", *, known_phase=True):
    _, records = fixture(status)
    records["interpretation-query"] = records.pop("interpretation")
    records["interpretation-reference"] = records.pop("reference_interpretation")
    records["alignment"] = {"status": "ok", "payload": {"path": {"pairs": [[0, 0]]}}}
    paired = records["paired"]
    timing, mapping = paired["timing"], paired["payload"]["mapping"]
    timing["reference"] = {"frame_indices": [71, 73, 75], "timestamps_s": [2.0, 2.2, 2.4]}
    for i, row in enumerate(mapping.copy()):
        mapping[i] = {**row, "query_frame": timing["query"]["frame_indices"][i],
                      "query_timestamp_s": timing["query"]["timestamps_s"][i], "reference_timestamp_s": 2.1}
    for code in ("interpretation-query", "interpretation-reference"):
        records[code]["status"] = "ok"
    records["deviations"] = {"payload": {"episodes": [], "deepest_supported_query_row": 2 if known_phase else None,
                                        "valid_pairs_by_parameter": {"left_knee_shape_angle": 3}}}
    if status:
        episode = records["proposals"]["payload"]["episodes"][0]
        criterion = episode["criterion"]
        criterion["phase"] = "bottom"
        records["deviations"]["payload"]["episodes"].append({
            "episode_id": episode["episode_id"], "frame_indices": criterion["frame_indices"],
            "reference_matches": deepcopy(mapping), "phase": criterion["phase"],
        })
        for row in episode["alternatives"][1]["frames"]:
            row["semantic_before"] = {"left_knee_shape_angle": 20.0}
    relink(records)
    return records


def test_s4_one_bilingual_cue_with_resolvable_evidence_and_exact_seek():
    records = coaching_records()
    feedback = build_coaching(OUTCOME, records, "a" * 64)
    episode, = feedback["episodes"]
    assert feedback["primary_episode_id"] == episode["episode_id"]
    assert episode["side"] == "left" and episode["direction"] == "more"
    assert episode["text"]["pl"]["cue"].startswith("W pobliżu najniższej pozycji")
    assert "left knee a little more" in episode["text"]["en"]["cue"]
    assert episode["interval"]["anchor_query_s"] == 1.1
    assert episode["interval"]["anchor_reference_s"] == 2.1
    assert all(pointer_value(records, pointer) is not None for pointer in episode["evidence"])
    assert build_coaching(OUTCOME, records, "a" * 64) == feedback


def test_wrong_saved_time_or_wrong_direction_suppresses_action():
    records = coaching_records()
    records["paired"]["payload"]["mapping"][0]["reference_timestamp_s"] += .05
    relink(records)
    assert build_coaching(OUTCOME, records, "a" * 64)["status"] == "unverified_evidence"
    records = coaching_records()
    for sample in records["proposals"]["payload"]["episodes"][0]["alternatives"][1]["frames"]:
        sample["semantic_after"]["left_knee_shape_angle"] = 19.0
    assert build_coaching(OUTCOME, records, "a" * 64)["status"] == "unverified_evidence"


def test_negative_outcomes_stay_distinct():
    no_change = build_coaching(OUTCOME, coaching_records("no_change"), "a" * 64)
    empty = build_coaching(OUTCOME, coaching_records(None), "a" * 64)
    states = [result["status"] for result in (no_change, empty)]
    states.append(build_coaching({**OUTCOME, "status": "unavailable"},
                                 {"alignment": {"status": "unavailable"}}, "a" * 64)["status"])
    states.append(build_coaching({**OUTCOME, "status": "failed"}, {}, "a" * 64)["status"])
    states.append(build_coaching(OUTCOME, {"alignment": {"status": "ok"}}, "a" * 64)["status"])
    assert states == ["insufficient_improvement", "no_qualifying_interval", "alignment_unavailable",
                      "processing_error", "unverified_evidence"]
    assert "Sprawdzone zmiany" in descriptive_result(no_change)["text"]["pl"]


def test_standalone_text_avoids_inventing_phase_and_objective_only_action():
    records = coaching_records(known_phase=False)
    feedback = build_coaching(OUTCOME, records, "a" * 64)
    result = descriptive_result(feedback)
    assert feedback["episodes"][0]["phase"] is None
    assert result["proposal_id"] == feedback["episodes"][0]["proposal_id"]
    assert result["text"]["pl"].startswith("Spróbuj zginać lewe kolano")
    assert result["text"]["en"].startswith("Try bending your left knee")
    assert all(re.search(r"[\d°]", text) is None for text in result["text"].values())

    for sample in records["proposals"]["payload"]["episodes"][0]["alternatives"][1]["frames"]:
        sample["semantic_after"]["left_knee_shape_angle"] = 65.0
    coaching = build_coaching(OUTCOME, records, "a" * 64)
    assert not coaching["episodes"][0]["measurements"]["closer"]
    assert "overall model score" in coaching["episodes"][0]["text"]["en"]["reason"]
    withheld = descriptive_result(coaching)
    assert withheld["episode_id"] is None and withheld["proposal_id"] is None


def test_diffusion_status_requires_the_screened_proposal_and_source_records():
    variant = {"evidence": {"proposals": {"sha256": "a" * 64},
                            "interpretation-query": {"sha256": "b" * 64}}}
    result = descriptive_result(build_coaching(OUTCOME, coaching_records(), "a" * 64))
    check = {"case_id": result["case_id"], "variant": "P1-K1-linear",
             "proposal_id": result["proposal_id"], "proposals_sha256": "a" * 64,
             "interpretation_sha256": "b" * 64, "status": "conversion_failed"}
    report = {"checks": [check]}
    assert diffusion_outcome(report, result, variant) == check
    variant["evidence"]["interpretation-query"]["sha256"] = "c" * 64
    assert diffusion_outcome(report, result, variant) == {"status": "not_validated"}
    assert diffusion_outcome(report, {**result, "status": "withheld"}, variant) == {"status": "no_cue"}
