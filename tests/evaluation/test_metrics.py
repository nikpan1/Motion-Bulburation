"""Hand-checkable evaluation cases and zero-denominator rules."""

import json
from pathlib import Path
import unittest

from phaselens.evaluation import (
    CorrespondenceAnchor,
    EvaluationConfig,
    RegionTimeEvent,
    RepetitionEvaluation,
    evaluate_correspondence,
    evaluate_repetitions,
    evaluate_research_target,
    region_jaccard,
    temporal_iou,
)


CONFIG = EvaluationConfig(min_temporal_iou=0.3, min_region_jaccard=0.5)


def event(event_id, start, end, regions=("left_arm",), kind="movement"):
    return RegionTimeEvent(event_id, start, end, frozenset(regions), kind)


def repetition(rep_id, truths=(), predictions=(), **kwargs):
    return RepetitionEvaluation(rep_id, truths, predictions, **kwargs)


class EventMetricTests(unittest.TestCase):
    def test_hand_calculated_micro_macro_false_rate_and_timing(self):
        # A: TP=2, FP=1 (duplicate), FN=0, F1=4/5.
        # B: TP=0, FP=1, FN=0, F1=0 (reviewed no-event repetition).
        # Overall: TP=2, FP=2, FN=0, micro F1=4/6, macro F1=.4.
        a = repetition(
            "A",
            (event("g1", 0, 1), event("g2", 2, 3, ("trunk",), "timing")),
            (event("p1", 0, 1), event("p1-duplicate", 0, 1), event("p2", 2, 3, ("trunk",), "timing")),
        )
        b = repetition("B", (), (event("p3", 0, 1),))
        result = evaluate_repetitions((a, b), CONFIG)
        self.assertEqual((result.true_positives, result.false_positives, result.false_negatives), (2, 2, 0))
        self.assertAlmostEqual(result.micro_precision, 0.5)
        self.assertAlmostEqual(result.micro_recall, 1.0)
        self.assertAlmostEqual(result.micro_f1, 2 / 3)
        self.assertAlmostEqual(result.macro_f1, 0.4)
        self.assertEqual(result.macro_f1_denominator, 2)
        self.assertAlmostEqual(result.false_observations_per_repetition, 1.0)
        self.assertEqual((result.timing_true_positives, result.timing_ground_truth), (1, 1))
        self.assertAlmostEqual(result.timing_event_recall, 1.0)

    def test_duplicate_prediction_counts_once(self):
        result = evaluate_repetitions(
            (repetition("R", (event("g", 0, 1),), (event("p1", 0, 1), event("p2", 0, 1))),), CONFIG
        )
        self.assertEqual((result.true_positives, result.false_positives, result.false_negatives), (1, 1, 0))
        self.assertEqual(len(result.per_repetition[0].matched_pairs), 1)

    def test_augmenting_path_preserves_maximum_cardinality(self):
        result = evaluate_repetitions(
            (
                repetition(
                    "R",
                    (event("g1", 0, 2), event("g2", 1, 3)),
                    (event("a-flexible", 0, 3), event("b-specific", 0, 1)),
                ),
            ),
            CONFIG,
        )
        self.assertEqual(result.true_positives, 2)
        self.assertEqual(result.per_repetition[0].matched_pairs, (("a-flexible", "g2"), ("b-specific", "g1")))

    def test_threshold_kind_and_region_compatibility(self):
        truth = event("g", 0, 2, ("left_arm", "trunk"), "timing")
        partial = event("p", 1, 3, ("trunk",), "timing")
        self.assertAlmostEqual(temporal_iou(truth, partial), 1 / 3)
        self.assertAlmostEqual(region_jaccard(truth, partial), 0.5)
        score = evaluate_repetitions((repetition("R", (truth,), (partial,)),), CONFIG)
        self.assertEqual(score.true_positives, 1)
        strict = EvaluationConfig(min_temporal_iou=0.4, min_region_jaccard=0.5)
        self.assertEqual(evaluate_repetitions((repetition("R", (truth,), (partial,)),), strict).true_positives, 0)
        wrong_kind = event("p2", 0, 2, ("left_arm", "trunk"), "movement")
        self.assertEqual(evaluate_repetitions((repetition("R", (truth,), (wrong_kind,)),), CONFIG).true_positives, 0)
        wrong_region = event("p3", 0, 2, ("right_arm",), "timing")
        self.assertEqual(evaluate_repetitions((repetition("R", (truth,), (wrong_region,)),), CONFIG).true_positives, 0)

    def test_empty_positive_sets_and_missing_availability(self):
        rows = (
            repetition("empty", (), ()),
            repetition("missed", (event("g", 0, 1),), ()),
            repetition("no-ref", (), (event("p", 0, 1),), reference_available=False),
            repetition("no-execution", (), (), observation_available=False),
            repetition("neither", (), (), reference_available=False, observation_available=False),
        )
        score = evaluate_repetitions(rows, CONFIG)
        self.assertEqual(score.total_repetitions, 5)
        self.assertEqual(score.eligible_repetitions, 2)
        self.assertEqual((score.excluded_reference_unavailable, score.excluded_observation_unavailable, score.excluded_both_unavailable), (1, 1, 1))
        self.assertEqual(score.reviewed_empty_repetitions, 1)
        self.assertEqual(score.false_observations_per_repetition, 0.0)
        self.assertEqual(score.macro_f1_denominator, 1)
        self.assertEqual(score.macro_f1, 0.0)
        self.assertIsNone(score.per_repetition[0].f1)
        self.assertIsNone(score.micro_precision)
        self.assertEqual(score.micro_recall, 0.0)
        self.assertIsNone(score.timing_event_recall)
        empty = evaluate_repetitions((repetition("only-empty", (), ()),), CONFIG)
        self.assertIsNone(empty.micro_f1)
        self.assertIsNone(empty.macro_f1)
        self.assertIsNone(evaluate_repetitions((), CONFIG).false_observations_per_repetition)

    def test_kind_filter_and_temporal_family(self):
        row = repetition(
            "R",
            (event("gm", 0, 1), event("gt", 2, 3, kind="timing"), event("go", 4, 5, kind="order"), event("gx", 6, 7, kind="omission")),
            (event("pm", 0, 1), event("pt", 2, 3, kind="timing"), event("po", 4, 5, kind="order")),
        )
        all_kinds = evaluate_repetitions((row,), CONFIG)
        self.assertEqual((all_kinds.timing_true_positives, all_kinds.timing_ground_truth), (2, 3))
        self.assertAlmostEqual(all_kinds.timing_event_recall, 2 / 3)
        movement = evaluate_repetitions((row,), CONFIG, kinds={"movement"})
        self.assertEqual(movement.included_event_kinds, ("movement",))
        self.assertEqual((movement.true_positives, movement.false_positives, movement.false_negatives), (1, 0, 0))
        self.assertIsNone(movement.timing_event_recall)

    def test_input_validation(self):
        with self.assertRaisesRegex(ValueError, "positive duration"):
            event("bad", 1, 1)
        with self.assertRaisesRegex(ValueError, "finite nonnegative"):
            event("bad", float("nan"), 1)
        with self.assertRaisesRegex(ValueError, "not a string"):
            RegionTimeEvent("bad", 0, 1, "trunk")
        with self.assertRaisesRegex(ValueError, "uncertain labels are not scorable"):
            event("bad", 0, 1, kind="uncertain")
        with self.assertRaisesRegex(ValueError, "unique"):
            repetition("R", (event("g", 0, 1), event("g", 1, 2)), ())
        with self.assertRaisesRegex(ValueError, "unique"):
            evaluate_repetitions((repetition("R"), repetition("R")), CONFIG)

    def test_config_matches_machine_readable_file(self):
        root = Path(__file__).resolve().parents[2]
        path = root / "configs/evaluation/operating_point.json"
        config = EvaluationConfig.from_json(path)
        self.assertEqual(config, CONFIG)
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(payload["schema_version"], "1.0.0")
        self.assertEqual(payload["baseline_id"], "linear_resampling_same_representation")


class CorrespondenceMetricTests(unittest.TestCase):
    def test_hand_calculated_error_and_missing_anchor(self):
        true = (
            CorrespondenceAnchor("a", 0.0, 0.0),
            CorrespondenceAnchor("b", 1.0, 1.5),
            CorrespondenceAnchor("c", 2.0, 3.0),
        )
        predicted = (
            CorrespondenceAnchor("a", 0.0, 0.2),
            CorrespondenceAnchor("b", 1.0, 1.8),
            CorrespondenceAnchor("extra", 9.0, 9.0),
        )
        score = evaluate_correspondence(true, predicted)
        self.assertEqual((score.matched_anchors, score.missing_anchors, score.unmatched_predictions), (2, 1, 1))
        self.assertAlmostEqual(score.coverage, 2 / 3)
        self.assertAlmostEqual(score.mean_absolute_error_s, 0.25)
        absent = evaluate_correspondence(true, ())
        self.assertIsNone(absent.mean_absolute_error_s)
        self.assertEqual(absent.coverage, 0.0)
        self.assertIsNone(evaluate_correspondence((), ()).coverage)

    def test_conflicting_reference_time_rejected(self):
        with self.assertRaisesRegex(ValueError, "inconsistent reference time"):
            evaluate_correspondence(
                (CorrespondenceAnchor("a", 1.0, 2.0),),
                (CorrespondenceAnchor("a", 1.1, 2.1),),
            )


class ResearchTargetTests(unittest.TestCase):
    def test_zero_baseline_false_observations_requires_zero_candidate(self):
        baseline = evaluate_repetitions((repetition("R", (event("g", 0, 1),), (event("p", 0, 1),)),), CONFIG, kinds={"movement"})
        candidate = evaluate_repetitions(
            (repetition("R", (event("g", 0, 1),), (event("p", 0, 1), event("extra", 2, 3))),), CONFIG, kinds={"movement"}
        )
        score = evaluate_research_target(baseline, candidate, baseline, candidate)
        self.assertTrue(score.baseline_zero_false_observations)
        self.assertFalse(score.false_observation_target_met)
        self.assertIsNone(score.relative_false_observation_reduction)
        self.assertFalse(score.joint_target_met)
        same = evaluate_research_target(baseline, baseline, baseline, baseline)
        self.assertTrue(same.false_observation_target_met)
        self.assertIsNone(same.relative_false_observation_reduction)
        unfiltered = evaluate_repetitions((repetition("R", (event("g", 0, 1),), (event("p", 0, 1),)),), CONFIG)
        with self.assertRaisesRegex(ValueError, "movement-only"):
            evaluate_research_target(unfiltered, candidate, baseline, candidate)

    def test_thresholds_and_same_repetition_set(self):
        truths = tuple(event(f"g{i}", 2 * i, 2 * i + 1) for i in range(20))
        baseline_predictions = tuple(event(f"p{i}", 2 * i, 2 * i + 1) for i in range(20)) + tuple(
            event(f"fp{i}", 100 + 2 * i, 101 + 2 * i) for i in range(5)
        )
        candidate_predictions = tuple(event(f"p{i}", 2 * i, 2 * i + 1) for i in range(19)) + tuple(
            event(f"fp{i}", 100 + 2 * i, 101 + 2 * i) for i in range(4)
        )
        baseline = evaluate_repetitions((repetition("tempo-R", (), baseline_predictions[-5:]),), CONFIG, kinds={"movement"})
        candidate = evaluate_repetitions((repetition("tempo-R", (), candidate_predictions[-4:]),), CONFIG, kinds={"movement"})
        baseline_local = evaluate_repetitions((repetition("local-R", truths, baseline_predictions[:20]),), CONFIG, kinds={"movement"})
        candidate_local = evaluate_repetitions((repetition("local-R", truths, candidate_predictions[:19]),), CONFIG, kinds={"movement"})
        score = evaluate_research_target(baseline, candidate, baseline_local, candidate_local)
        self.assertAlmostEqual(score.relative_false_observation_reduction, 0.2)
        self.assertAlmostEqual(score.sensitivity_loss_percentage_points, 5.0)
        self.assertTrue(score.joint_target_met)
        different = evaluate_repetitions((repetition("other", (), candidate_predictions[-4:]),), CONFIG, kinds={"movement"})
        with self.assertRaisesRegex(ValueError, "identical eligible tempo-only repetitions"):
            evaluate_research_target(baseline, different, baseline_local, candidate_local)


if __name__ == "__main__":
    unittest.main()
