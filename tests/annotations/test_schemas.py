"""Illustrative schema fixtures; these are not collected human annotations."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator


SCHEMA_DIR = Path(__file__).resolve().parents[2] / "configs" / "annotations"


def validator(name: str) -> Draft202012Validator:
    schema = json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def observation() -> dict:
    return {
        "schema_version": "1.0.0",
        "observation_record_id": "illustrative-observation-1",
        "revision": 1,
        "pair_id": "illustrative-pair-1",
        "reference_asset_id": "illustrative-reference",
        "execution_asset_id": "illustrative-execution",
        "annotator_id": "illustrative-observer",
        "label_source": "human_observation",
        "blinding": {
            "saw_model_output": False,
            "saw_perturbation_identity": False,
            "saw_other_labels": False,
        },
        "status": "ok",
        "visibility": [
            {"video_role": "reference", "interval_s": [0.0, 2.0], "region": "right_arm", "state": "visible"},
            {"video_role": "execution", "interval_s": [0.0, 2.2], "region": "right_arm", "state": "visible"},
        ],
        "phase_anchors": [
            {
                "anchor_id": "start",
                "kind": "repetition_start",
                "ordinal": 0,
                "reference_time_s": 0.0,
                "execution_time_s": 0.0,
                "confidence": "high",
                "note": "Both repetitions begin.",
            },
            {
                "anchor_id": "end",
                "kind": "repetition_end",
                "ordinal": 0,
                "reference_time_s": 2.0,
                "execution_time_s": 2.2,
                "confidence": "high",
                "note": "Both repetitions end.",
            },
        ],
        "temporal_events": [],
        "differences": [
            {
                "difference_id": "d1",
                "kind": "movement",
                "regions": ["right_arm"],
                "reference_interval_s": [0.7, 1.2],
                "execution_interval_s": [0.8, 1.3],
                "confidence": "high",
                "evidence_note": "Arm trajectories differ with both arms visible.",
            }
        ],
        "notes": "Illustrative positive event only; not a real label.",
    }


def expert_review() -> dict:
    return {
        "schema_version": "1.0.0",
        "review_record_id": "illustrative-review-1",
        "revision": 1,
        "pair_id": "illustrative-pair-1",
        "observation_record_id": "illustrative-observation-1",
        "reviewer_id": "illustrative-expert",
        "reviewer_role": "trainer",
        "task_instruction_id": "illustrative-instruction-1",
        "label_source": "human_expert",
        "blinding": {
            "saw_model_output": False,
            "saw_perturbation_identity": False,
            "saw_other_labels": False,
        },
        "ratings": [
            {
                "difference_id": "d1",
                "relevance": "consequential",
                "observation_supported": True,
                "rationale": "Hypothetical task instruction requires matching the arm path.",
            }
        ],
        "notes": "Illustrative review only; not expert evidence.",
    }


def test_positive_observation_and_separate_expert_review_are_valid() -> None:
    assert list(validator("observation-v1.schema.json").iter_errors(observation())) == []
    assert list(validator("expert-review-v1.schema.json").iter_errors(expert_review())) == []


def test_negative_observation_does_not_require_a_fabricated_event() -> None:
    record = observation()
    record["differences"] = []
    record["notes"] = "No observed local difference."
    assert list(validator("observation-v1.schema.json").iter_errors(record)) == []


def test_ambiguous_alignment_can_abstain_without_a_fabricated_event() -> None:
    record = observation()
    record["status"] = "ambiguous_alignment"
    record["phase_anchors"] = []
    record["visibility"] = []
    record["differences"] = []
    record["notes"] = "Repeated pose allows two plausible phase mappings."
    assert list(validator("observation-v1.schema.json").iter_errors(record)) == []


def test_omitted_phase_can_have_no_execution_interval_but_movement_cannot() -> None:
    record = observation()
    record["differences"][0]["kind"] = "omission"
    record["differences"][0]["execution_interval_s"] = None
    record["temporal_events"] = [
        {
            "event_id": "omitted-hold",
            "kind": "omitted_phase",
            "reference_interval_s": [0.7, 1.2],
            "execution_interval_s": None,
            "confidence": "high",
            "note": "No corresponding hold phase is visible.",
        }
    ]
    check = validator("observation-v1.schema.json")
    assert list(check.iter_errors(record)) == []
    record["differences"][0]["kind"] = "movement"
    assert list(check.iter_errors(record))


@pytest.mark.parametrize(
    "mutation",
    [
        lambda record: record.update(label_source="synthetic_ground_truth"),
        lambda record: record["differences"][0].update(reference_interval_s=None, execution_interval_s=None),
        lambda record: record["phase_anchors"][0].update(reference_time_s=None, execution_time_s=None),
        lambda record: record["differences"][0].update(regions=[]),
        lambda record: record["visibility"][0].update(state="guessed_visible"),
    ],
)
def test_invalid_or_confounded_observation_is_rejected(mutation) -> None:
    record = deepcopy(observation())
    mutation(record)
    assert list(validator("observation-v1.schema.json").iter_errors(record))


def test_expert_relevance_cannot_be_written_as_an_observer_field() -> None:
    record = observation()
    record["differences"][0]["relevance"] = "consequential"
    assert list(validator("observation-v1.schema.json").iter_errors(record))


def test_expert_review_requires_task_instruction_and_separate_provenance() -> None:
    review = expert_review()
    review["task_instruction_id"] = ""
    review["label_source"] = "human_observation"
    assert list(validator("expert-review-v1.schema.json").iter_errors(review))
