import pytest
from dataclasses import replace

from phaselens.comparison import ComparisonConfig, compare_features
from phaselens.comparison_features import FeatureFrame, FeatureSequence
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture


def compare_case(case: str, method: str = "dtw", *, samples: int = 61) -> dict:
    payload = generate_fixture(case, samples_per_sequence=samples)
    return compare_features(fixture_features(payload, "reference"),
                            fixture_features(payload, "execution"),
                            pair_id="synthetic-" + case, method=method,
                            config=ComparisonConfig())


def test_tempo_only_and_local_difference_stay_distinct() -> None:
    speed = compare_case("global_speed")
    assert speed["status"] == "ok" and not speed["events"]
    assert speed["timing"]["execution_to_reference_duration_ratio"] == pytest.approx(.7)
    assert any(item["kind"] == "global_duration_difference" for item in speed["timing"]["events"])
    deviation = compare_case("local_deviation")
    assert deviation["status"] == "ok"
    assert any(event["body_region"] == "right_upper_limb" for event in deviation["events"])
    assert all(event["task_relevance"] == "unknown" for event in deviation["events"])


def test_local_deviation_survives_global_tempo_change() -> None:
    payload = generate_fixture("local_deviation", samples_per_sequence=61)
    ref = fixture_features(payload, "reference")
    execution = fixture_features(payload, "execution")
    compressed = replace(execution,
                         times_s=tuple(round(t * .7, 7) for t in execution.times_s),
                         source_interval_s=(0.0, execution.source_interval_s[1] * .7))
    output = compare_features(ref, compressed, pair_id="local-and-tempo",
                              method="dtw", config=ComparisonConfig())
    assert output["status"] == "ok"
    assert any(event["body_region"] == "right_upper_limb" for event in output["events"])
    assert output["timing"]["execution_to_reference_duration_ratio"] == pytest.approx(.7)


def test_resampling_false_observation_from_leading_idle_is_not_hidden() -> None:
    linear = compare_case("start_offset", "resample")
    warped = compare_case("start_offset", "dtw")
    assert linear["status"] == warped["status"] == "ok"
    assert len(linear["events"]) > 0 and not warped["events"]


def test_constrained_wrong_order_abstains_and_omission_has_unmatched_frames() -> None:
    wrong = compare_case("reordered_movements", "constrained-dtw")
    assert wrong["status"] == "insufficient_observation"
    assert not wrong["events"]
    omitted = compare_case("omitted_phase", "constrained-dtw")
    assert omitted["trace"]["unmatched_reference_indices"]
    assert any(item["kind"] == "unmatched_interval" for item in omitted["timing"]["events"])


def test_occluded_region_has_nulls_and_traceable_source_frames() -> None:
    output = compare_case("occlusion", "dtw")
    assert output["status"] == "ok"
    rows = output["residual_map"]
    assert any(row["regions"]["right_upper_limb"]["mean_joint_distance"] is None for row in rows)
    assert all("reference_source_index" in row for row in output["trace"]["matches"])
    assert all(row["execution_source_indices"] for row in output["trace"]["matches"])


def test_repeated_cycle_flags_empirical_ambiguity_without_events() -> None:
    output = compare_case("repeated_ambiguous_pose")
    assert output["status"] == "ambiguous_alignment"
    assert output["ambiguity"]["separated_local_cost_minima_fraction"] > .20
    assert output["events"] == []
    assert output["alignment"]["correspondences_s"] == []


def test_hold_and_global_duration_are_separate_records() -> None:
    shortened = compare_case("shortened_hold", "dtw")
    kinds = {item["kind"] for item in shortened["timing"]["events"]}
    assert "longest_hold_duration_difference" in kinds
    assert shortened["timing"]["reference_holds"]
    assert shortened["timing"]["execution_holds"]


def test_manual_incomplete_review_prevents_fake_comparison() -> None:
    payload = generate_fixture("global_speed", samples_per_sequence=31)
    output = compare_features(fixture_features(payload, "reference"),
                              fixture_features(payload, "execution"), pair_id="manual-incomplete",
                              method="dtw", config=ComparisonConfig(), completion_review="incomplete")
    assert output["status"] == "insufficient_observation"
    assert output["reason_codes"] == ("reviewed_incomplete_repetition",)
    assert output["trace"] is None and output["events"] == []


def test_one_shared_path_preserves_inter_limb_coordination_difference() -> None:
    def build(delay: float, role: str) -> FeatureSequence:
        times = tuple(i / 20 for i in range(21))
        frames = []
        for t in times:
            a = max(0.0, 1 - abs(t - .5) / .2) * .3
            b = max(0.0, 1 - abs(t - (.5 + delay)) / .2) * .3
            frames.append(FeatureFrame(((a, .3 + .2 * t), (b, .7 + .2 * t)), (),
                                       (None, None), (1.0, 1.0)))
        return FeatureSequence(role, ("left_upper_limb", "right_upper_limb"), "unit_interval",
                               "real_pose", (0.0, 1.0), tuple(range(21)), times, tuple(frames), (),
                               {"left_upper_limb": (0,), "right_upper_limb": (1,)})

    output = compare_features(build(0, "reference"), build(.2, "execution"),
                              pair_id="coordination", method="dtw", config=ComparisonConfig())
    assert output["status"] == "ok"
    assert any(event["body_region"] == "right_upper_limb" for event in output["events"])
