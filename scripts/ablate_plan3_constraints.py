"""Reproduce small synthetic checks of constrained-DTW engineering controls."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, replace
from pathlib import Path

from phaselens.alignment import AlignmentConfig, frame_cost
from phaselens.comparison import ComparisonConfig, compare_features
from phaselens.comparison_features import FeatureFrame
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("output exists; choose a new path")
    baseline = AlignmentConfig()
    variants = {
        "versioned_default": baseline,
        "wide_band": replace(baseline, band_fraction=1.0),
        "expensive_skips": replace(baseline, skip_penalty=1.0),
        "no_coverage_gate_or_penalty": replace(baseline, min_joint_coverage=0.0,
                                               missing_coverage_penalty=0.0),
    }
    rows = []
    for variant, alignment in variants.items():
        for case in ("omitted_phase", "reordered_movements", "occlusion", "start_offset"):
            payload = generate_fixture(case, samples_per_sequence=61, seed=20261018)
            result = compare_features(fixture_features(payload, "reference"),
                                      fixture_features(payload, "execution"),
                                      pair_id=f"ablation-{case}", method="constrained-dtw",
                                      config=ComparisonConfig(alignment=alignment))
            trace = result["trace"]
            rows.append({"variant": variant, "case": case, "status": result["status"],
                         "reason_codes": result["reason_codes"],
                         "unmatched_reference": len(trace["unmatched_reference_indices"]),
                         "unmatched_execution": len(trace["unmatched_execution_indices"]),
                         "timing_event_kinds": [event["kind"] for event in result["timing"]["events"]],
                         "movement_events": len(result["events"])})
    a = FeatureFrame(((0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0)), (),
                     (None,) * 4, (1.0,) * 4)
    b = FeatureFrame(((0.0, 0.0), None, None, None), (), (None,) * 4,
                     (1.0, None, None, None))
    coverage_example = {
        "versioned_default": frame_cost(a, b, baseline),
        "no_coverage_gate_or_penalty": frame_cost(a, b, variants["no_coverage_gate_or_penalty"]),
    }
    assert coverage_example["versioned_default"][0] is None
    assert coverage_example["no_coverage_gate_or_penalty"][0] == 0.0
    output = {"data_kind": "synthetic_development_only", "seed": 20261018,
              "cases": ["omitted_phase", "reordered_movements", "occlusion", "start_offset"],
              "variants": {name: asdict(value) for name, value in variants.items()},
              "rows": rows, "coverage_example": coverage_example,
              "research_validation": False}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "rows": len(rows),
                      "coverage_example": coverage_example}, indent=2))


if __name__ == "__main__":
    main()
