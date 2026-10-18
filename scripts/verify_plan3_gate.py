"""Verify the P3 two-video engineering gate and its synthetic control."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import replace
from pathlib import Path

from phaselens.comparison import ComparisonConfig, compare_features
from phaselens.contracts import AlignmentResult, DifferenceEvent, PairSpec
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture
from phaselens.reproducibility import sha256_file

from verify_observation_gate import verify as verify_observation


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(root: Path, reference_mapping: list[dict], execution_mapping: list[dict],
                  *, expected_status: str) -> dict:
    result = read(root / "comparison.json")
    assert result["status"] == expected_status
    pair = PairSpec.from_dict(read(root / "pair.json"))
    alignment = AlignmentResult.from_dict(read(root / "alignment.json"))
    alignment.validate_against(pair)
    for raw in read(root / "movement-events.json"):
        DifferenceEvent.from_dict(raw).validate_against(alignment)
    assert read(root / "metadata.json")["timestamps"] == "original_source_seconds"
    if expected_status == "ok":
        success = read(root / "success.json")
        assert all(sha256_file(root / name) == digest
                   for name, digest in success["file_sha256"].items())
        assert read(root / "timing.json")["units"] == "original_source_seconds"
        trace = read(root / "trace.json")
        assert trace["matches"]
        reference_by_frame = {row["source_frame_index"]: row for row in reference_mapping}
        execution_by_frame = {row["source_frame_index"]: row for row in execution_mapping}
        assert len(reference_by_frame) == len(reference_mapping)
        assert len(execution_by_frame) == len(execution_mapping)
        for match in trace["matches"]:
            r_index = match["reference_source_index"]
            assert reference_by_frame[r_index]["source_timestamp_s"] == match["reference_time_s"]
            assert match["execution_source_indices"]
            for e_index in match["execution_source_indices"]:
                assert e_index in execution_by_frame
            times = [execution_by_frame[i]["source_timestamp_s"]
                     for i in match["execution_source_indices"]]
            assert min(times) - 1e-8 <= match["execution_time_s"] <= max(times) + 1e-8
        with (root / "frame-pairs.csv").open(newline="", encoding="utf-8") as stream:
            exported = list(csv.DictReader(stream))
        assert len(exported) == len(trace["matches"])
        for row, match in zip(exported, trace["matches"]):
            assert int(row["reference_source_frame_index"]) == match["reference_source_index"]
            assert [int(i) for i in row["execution_source_frame_indices"].split(",")] == match["execution_source_indices"]
        assert (root / "diagnostic.svg").is_file()
    else:
        assert not (root / "success.json").exists()
        assert not alignment.correspondences_s
        assert read(root / "movement-events.json") == []
        assert read(root / "timing.json") is None
    return {"status": result["status"], "source_frame_pairs": len(alignment.correspondences_s),
            "movement_events": result["movement_event_count"],
            "timing_events": result["timing_event_count"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation", type=Path, required=True)
    parser.add_argument("--derived-media", type=Path,
                        default=Path(".artifacts/phaselens/media/plan3-derived-complete-cycles"))
    args = parser.parse_args()
    matrix = read(args.evaluation / "matrix.json")
    success = read(args.evaluation / "success.json")
    assert sha256_file(args.evaluation / "matrix.json") == success["matrix_sha256"]
    assert sha256_file(args.evaluation / "calibration.json") == success["calibration_sha256"]
    assert all(sha256_file(args.evaluation / name) == digest
               for name, digest in matrix["raw_output_sha256"].items())
    derivation = read(args.derived_media / "derivation.json")
    assert not derivation["independent_recordings"] and not derivation["expert_quality_labels"]
    assert all(sha256_file(args.derived_media / clip["name"]) == clip["sha256"]
               for clip in derivation["clips"])
    complete = read(Path("configs/pairs/engineering-derived-two-videos.json"))
    incomplete = read(Path("configs/pairs/engineering-incomplete.json"))
    assert complete["source_group_id"] == derivation["origin_recording_id"]
    assert [complete["expected_reference_video_sha256"], complete["expected_execution_video_sha256"]] == [
        clip["sha256"] for clip in derivation["clips"]]
    observations = [verify_observation(Path(complete[key]), args.derived_media / clip["name"])
                    for key, clip in zip(("reference_run", "execution_run"), derivation["clips"])]
    mappings = [read(Path(complete[key]) / "frame-mapping.json")
                for key in ("reference_run", "execution_run")]
    incomplete_mappings = [read(Path(incomplete[key]) / "frame-mapping.json")
                           for key in ("reference_run", "execution_run")]
    results = {}
    for method in ("resample", "dtw", "constrained-dtw"):
        real = args.evaluation / "raw" / "real"
        results[method] = {
            "complete": verify_bundle(real / f"{method}-complete_same_recording_cycles",
                                      *mappings, expected_status="ok"),
            "incomplete": verify_bundle(real / f"{method}-incomplete_two_file_pair",
                                        *incomplete_mappings, expected_status="insufficient_observation"),
        }
    fixture = generate_fixture("local_deviation", samples_per_sequence=61, seed=20261018)
    reference = fixture_features(fixture, "reference")
    execution = fixture_features(fixture, "execution")
    compressed = replace(execution, times_s=tuple(round(t * .7, 7) for t in execution.times_s),
                         source_interval_s=(0.0, execution.source_interval_s[1] * .7))
    control = compare_features(reference, compressed, pair_id="gate-local-and-tempo",
                               method="dtw", config=ComparisonConfig())
    assert control["status"] == "ok"
    assert any(item["body_region"] == "right_upper_limb" for item in control["events"])
    assert abs(control["timing"]["execution_to_reference_duration_ratio"] - .7) < 1e-8
    print(json.dumps({"gate": "passed_engineering_only", "matrix_sha256": success["matrix_sha256"],
                      "derived_observations": observations, "comparison_runs": results,
                      "synthetic_local_with_tempo": {"status": control["status"],
                                                     "movement_events": len(control["events"]),
                                                     "duration_ratio": control["timing"]["execution_to_reference_duration_ratio"]}},
                     indent=2))


if __name__ == "__main__":
    main()
