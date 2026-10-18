"""Oracle checks for the synthetic correspondence suite (no human labels)."""

import json
import tempfile
import unittest
from pathlib import Path

from phaselens.fixtures import (
    CHANNELS,
    SCHEMA_VERSION,
    SPECS,
    fixture_manifest,
    generate_fixture,
    write_suite,
)


class FixtureSuiteTests(unittest.TestCase):
    def test_manifest_covers_all_required_transformations(self):
        ids = {spec.fixture_id for spec in SPECS}
        self.assertEqual(ids, {
            "global_speed", "start_offset", "local_deviation", "shortened_hold",
            "omitted_phase", "reordered_movements", "occlusion", "repeated_ambiguous_pose",
        })
        self.assertEqual(len(ids), len(SPECS))
        manifest = fixture_manifest()
        self.assertEqual(manifest["schema_version"], SCHEMA_VERSION)
        self.assertFalse(manifest["clinical_ground_truth"])
        self.assertEqual({item["fixture_id"] for item in manifest["specifications"]}, ids)

    def test_generated_sequences_have_provenance_and_valid_observations(self):
        for spec in SPECS:
            with self.subTest(spec.fixture_id):
                case = generate_fixture(spec.fixture_id)
                self.assertEqual(case["channels"], list(CHANNELS))
                self.assertEqual(case["oracle"]["task_relevance"],
                                 "unlabelled_requires_expert_or_prescription")
                self.assertIsNone(case["oracle"]["recommendation"])
                for side in ("reference", "execution"):
                    frames = case[side]["frames"]
                    self.assertEqual(len(frames), 101)
                    self.assertEqual(frames[0]["timestamp_s"], 0.0)
                    self.assertAlmostEqual(frames[-1]["timestamp_s"], case[side]["duration_s"])
                    self.assertTrue(all(a["timestamp_s"] < b["timestamp_s"]
                                        for a, b in zip(frames, frames[1:])))
                    for frame in frames:
                        self.assertEqual(set(frame["values"]), set(CHANNELS))
                        self.assertEqual(set(frame["visible"]), set(CHANNELS))
                        for channel in CHANNELS:
                            self.assertEqual(frame["values"][channel] is None,
                                             not frame["visible"][channel])
                self.assertEqual(len(case["oracle"]["expected_reference_phase_per_execution_frame"]), 101)

    def test_seed_is_repeatable_and_noise_changes_with_seed(self):
        a = generate_fixture("local_deviation", seed=3)
        b = generate_fixture("local_deviation", seed=3)
        c = generate_fixture("local_deviation", seed=4)
        self.assertEqual(a, b)
        self.assertNotEqual(a["execution"]["frames"], c["execution"]["frames"])
        self.assertEqual(a["reference"]["frames"], c["reference"]["frames"])

    def test_global_speed_preserves_phase_but_is_task_dependent(self):
        case = generate_fixture("global_speed")
        self.assertEqual(case["execution"]["duration_s"], 2.8)
        self.assertEqual(case["oracle"]["observed_class"], "task_dependent")
        self.assertEqual(case["oracle"]["expected_reference_phase_per_execution_frame"][50], 0.5)

    def test_start_offset_has_unmatched_prefix(self):
        case = generate_fixture("start_offset", samples_per_sequence=231)
        phases = case["oracle"]["expected_reference_phase_per_execution_frame"]
        self.assertTrue(any(phase is None for phase in phases))
        self.assertAlmostEqual(next(phase for phase in phases if phase is not None), 0.0)
        self.assertEqual(phases[-1], 1.0)
        self.assertEqual(case["oracle"]["observed_class"], "nuisance")

    def test_local_deviation_is_regional_and_time_limited(self):
        case = generate_fixture("local_deviation")
        frames = case["execution"]["frames"]
        reference = case["reference"]["frames"]
        self.assertEqual(case["oracle"]["affected_regions"], ["right_upper_limb"])
        self.assertEqual(case["oracle"]["reference_interval_phase"], [0.45, 0.70])
        self.assertEqual(case["oracle"]["affected_execution_intervals_s"], [[1.8, 2.8]])
        peak = 57  # phase 0.57, inside the local modification interval
        delta = frames[peak]["values"]["right_upper_limb"][0] - reference[peak]["values"]["right_upper_limb"][0]
        self.assertGreater(delta, 0.14)
        outside = 20
        delta_outside = frames[outside]["values"]["right_upper_limb"][0] - reference[outside]["values"]["right_upper_limb"][0]
        self.assertLess(abs(delta_outside), 0.01)

    def test_shortened_hold_changes_time_not_phase_order(self):
        case = generate_fixture("shortened_hold", samples_per_sequence=177)
        phases = case["oracle"]["generation_reference_phase_per_execution_frame"]
        self.assertEqual(case["execution"]["duration_s"], 3.52)
        self.assertTrue(all(a <= b for a, b in zip(phases, phases[1:])))
        # The held interval is 0.32 s versus 0.80 s in the reference.
        self.assertAlmostEqual(case["execution"]["duration_s"] - 3.2, 0.32)

    def test_omitted_phase_leaves_reference_gap(self):
        case = generate_fixture("omitted_phase", samples_per_sequence=101)
        phases = case["oracle"]["generation_reference_phase_per_execution_frame"]
        self.assertFalse(any(0.45 < phase < 0.70 for phase in phases))
        self.assertTrue(any(b - a > 0.2 for a, b in zip(phases, phases[1:])))
        self.assertEqual(case["oracle"]["expected_correspondence"], "partial_monotone")
        self.assertEqual(case["oracle"]["affected_execution_intervals_s"], [])

    def test_reordered_movements_need_nonmonotone_correspondence(self):
        case = generate_fixture("reordered_movements")
        phases = case["oracle"]["generation_reference_phase_per_execution_frame"]
        self.assertTrue(any(b < a for a, b in zip(phases, phases[1:])))
        self.assertEqual(case["oracle"]["expected_correspondence"], "non_monotone")

    def test_occlusion_is_null_observation_not_zero_coordinates(self):
        case = generate_fixture("occlusion")
        covered = case["execution"]["frames"][50]
        self.assertIsNone(covered["values"]["right_upper_limb"])
        self.assertFalse(covered["visible"]["right_upper_limb"])
        self.assertIsNotNone(covered["values"]["left_upper_limb"])
        self.assertEqual(case["oracle"]["observed_class"], "observation_gap")

    def test_repeated_pose_is_identical_but_observation_oracle_abstains(self):
        case = generate_fixture("repeated_ambiguous_pose")
        frames = case["reference"]["frames"]
        self.assertEqual(frames[25]["values"], frames[75]["values"])
        expected = case["oracle"]["expected_reference_phase_per_execution_frame"]
        self.assertTrue(all(phase is None for phase in expected))
        self.assertEqual(case["oracle"]["generation_reference_phase_per_execution_frame"][25], 0.25)
        self.assertEqual(case["oracle"]["observed_class"], "alignment_ambiguity")

    def test_serialized_suite_matches_manifest_and_is_byte_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_suite(tmp, samples_per_sequence=21, seed=9)
            self.assertEqual(len(paths), len(SPECS) + 1)
            before = {path.name: path.read_bytes() for path in paths}
            write_suite(tmp, samples_per_sequence=21, seed=9)
            self.assertEqual(before, {path.name: path.read_bytes() for path in paths})
            self.assertEqual(json.loads((Path(tmp) / "manifest.json").read_text()),
                             fixture_manifest(samples_per_sequence=21, seed=9))


if __name__ == "__main__":
    unittest.main()
