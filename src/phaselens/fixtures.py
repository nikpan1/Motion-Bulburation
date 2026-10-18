"""Deterministic, exercise-agnostic synthetic correspondence fixtures.

The five channels are abstract 2D motion signals. They are deliberately *not*
an anatomical skeleton or RGB-derived poses. The generator's provenance is an
oracle for software tests, never an expert judgement about exercise safety.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal


SCHEMA_VERSION = "phaselens.synthetic-fixture.v1"
CHANNELS = (
    "trunk",
    "left_upper_limb",
    "right_upper_limb",
    "left_lower_limb",
    "right_lower_limb",
)
REFERENCE_DURATION_S = 4.0


@dataclass(frozen=True)
class FixtureSpec:
    fixture_id: str
    transformation: str
    observed_class: Literal[
        "nuisance", "observed_difference", "task_dependent", "observation_gap", "alignment_ambiguity"
    ]
    affected_regions: tuple[str, ...]
    reference_interval_phase: tuple[float, float] | None
    expected_correspondence: Literal[
        "monotone", "partial_monotone", "non_monotone", "locally_ambiguous"
    ]
    interpretation: str
    realism_limit: str


SPECS = (
    FixtureSpec(
        "global_speed", "Uniformly shorten execution from 4.0 to 2.8 s without changing its phase path.",
        "task_dependent", ("whole_body",), (0.0, 1.0), "monotone",
        "Timing difference is observable; acceptability depends on the prescribed cadence.",
        "A globally rescaled idealized 2D signal cannot represent inertia or muscle loading.",
    ),
    FixtureSpec(
        "start_offset", "Insert 0.6 s of neutral pose before the otherwise unchanged 4.0 s motion.",
        "nuisance", ("whole_body",), None, "partial_monotone",
        "The leading idle interval has no exercise-phase correspondence and is not a form deviation.",
        "The idle signal is exact and lacks natural preparation movements.",
    ),
    FixtureSpec(
        "local_deviation", "Add a localized right-upper-limb displacement during reference phase 0.45–0.70.",
        "observed_difference", ("right_upper_limb",), (0.45, 0.70), "monotone",
        "A visible regional motion difference is known; its task relevance remains unlabelled.",
        "Additive displacement does not obey skeletal lengths or dynamics.",
    ),
    FixtureSpec(
        "shortened_hold", "Compress the 0.25–0.45 reference hold from 0.8 to 0.32 s.",
        "observed_difference", ("whole_body",), (0.25, 0.45), "monotone",
        "The hold duration differs, but only a task prescription can classify it as an error.",
        "An exact plateau omits sway, fatigue, and uncertain phase boundaries.",
    ),
    FixtureSpec(
        "omitted_phase", "Skip reference phase 0.45–0.70 and join the retained portions.",
        "observed_difference", ("whole_body",), (0.45, 0.70), "partial_monotone",
        "No execution frames correspond to the omitted interval; do not hallucinate a match.",
        "The stitched motion may jump discontinuously and is not physically validated.",
    ),
    FixtureSpec(
        "reordered_movements", "Present reference intervals 0.45–0.70 and 0.00–0.25 in reverse order.",
        "observed_difference", ("whole_body",), (0.0, 0.70), "non_monotone",
        "The generating correspondence reverses order and cannot be represented by monotone DTW.",
        "Stitching idealized segments can create discontinuities; no biomechanics are simulated.",
    ),
    FixtureSpec(
        "occlusion", "Hide the right-upper-limb channel over reference phase 0.40–0.60.",
        "observation_gap", ("right_upper_limb",), (0.40, 0.60), "monotone",
        "Missing observation is not evidence of a motion deviation; regional assessment should abstain.",
        "Visibility is an exact mask rather than camera- and model-dependent uncertainty.",
    ),
    FixtureSpec(
        "repeated_ambiguous_pose", "Repeat an identical abstract motion cycle twice within one repetition.",
        "alignment_ambiguity", ("whole_body",), (0.0, 1.0), "locally_ambiguous",
        "Locally identical poses do not uniquely identify the first or second occurrence.",
        "Exact repeated cycles exaggerate ambiguity and omit natural between-cycle variation.",
    ),
)
SPECS_BY_ID = {spec.fixture_id: spec for spec in SPECS}


def _spec_as_json(spec: FixtureSpec) -> dict:
    item = asdict(spec)
    item["affected_regions"] = list(spec.affected_regions)
    item["reference_interval_phase"] = (list(spec.reference_interval_phase)
                                         if spec.reference_interval_phase is not None else None)
    item["affected_execution_intervals_s"] = _affected_execution_intervals(spec.fixture_id)
    return item


def _smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)


def _motion(phase: float, *, repeated: bool = False) -> dict[str, tuple[float, float]]:
    """Return arbitrary-unit 2D regional signals, not biomechanical joints."""
    if repeated:
        phase = (2.0 * phase) % 1.0
    a = _smoothstep(phase / 0.25)
    b = _smoothstep((phase - 0.45) / 0.25)
    release = 1.0 - _smoothstep((phase - 0.70) / 0.30)
    return {
        "trunk": (0.50 + 0.12 * b * release, 0.48 - 0.09 * b * release),
        "left_upper_limb": (0.25 - 0.08 * a * release, 0.45 + 0.27 * a * release),
        "right_upper_limb": (0.75 + 0.08 * a * release, 0.45 + 0.27 * a * release),
        "left_lower_limb": (0.40 - 0.08 * b * release, 0.83 - 0.08 * b * release),
        "right_lower_limb": (0.60 + 0.08 * b * release, 0.83 - 0.08 * b * release),
    }


def _execution_duration(fixture_id: str) -> float:
    return {
        "global_speed": 2.8,
        "start_offset": 4.6,
        "shortened_hold": 3.52,
        "omitted_phase": 3.0,
    }.get(fixture_id, REFERENCE_DURATION_S)


def _affected_execution_intervals(fixture_id: str) -> list[list[float]]:
    # Empty for omission: its diagnostic interval exists in the reference only.
    return {
        "global_speed": [[0.0, 2.8]],
        "start_offset": [[0.0, 0.6]],
        "local_deviation": [[1.8, 2.8]],
        "shortened_hold": [[1.0, 1.32]],
        "omitted_phase": [],
        "reordered_movements": [[0.0, 2.8]],
        "occlusion": [[1.6, 2.4]],
        "repeated_ambiguous_pose": [[0.0, 4.0]],
    }[fixture_id]


def _phase_at(fixture_id: str, timestamp_s: float, duration_s: float) -> float | None:
    if fixture_id == "start_offset":
        return None if timestamp_s < 0.6 - 1e-9 else min(1.0, (timestamp_s - 0.6) / 4.0)
    u = timestamp_s / duration_s
    if fixture_id == "shortened_hold":
        # Execution phase durations in seconds: 1.00, 0.32, 1.00, 1.20.
        knots = ((0.0, 0.0), (1.0, 0.25), (1.32, 0.45), (2.32, 0.70), (3.52, 1.0))
        for (t0, p0), (t1, p1) in zip(knots, knots[1:]):
            if timestamp_s <= t1 + 1e-9:
                return p0 + (p1 - p0) * (timestamp_s - t0) / (t1 - t0)
        return 1.0
    if fixture_id == "omitted_phase":
        return 0.75 * u if u < 0.6 else 0.70 + 0.75 * (u - 0.6)
    if fixture_id == "reordered_movements":
        segments = ((0.0, 0.25, 0.45, 0.70), (0.25, 0.45, 0.25, 0.45),
                    (0.45, 0.70, 0.00, 0.25), (0.70, 1.0, 0.70, 1.0))
        for left, right, phase_left, phase_right in segments:
            if u < right or right == 1.0:
                return phase_left + (u - left) * (phase_right - phase_left) / (right - left)
    return min(1.0, u)


def _frame(timestamp_s: float, phase: float, *, repeated: bool, rng: random.Random | None,
           deviation: bool = False, occluded: bool = False) -> dict:
    values = _motion(phase, repeated=repeated)
    if deviation:
        # Smooth, compact support: endpoints are unchanged and the peak is 0.16 units.
        bump = 0.16 * math.sin(math.pi * (phase - 0.45) / 0.25) ** 2
        x, y = values["right_upper_limb"]
        values["right_upper_limb"] = (x + bump, y)
    visible = {channel: not (occluded and channel == "right_upper_limb") for channel in CHANNELS}
    output = {}
    for channel in CHANNELS:
        if not visible[channel]:
            output[channel] = None
        else:
            x, y = values[channel]
            if rng is not None:
                x += rng.gauss(0.0, 0.001)
                y += rng.gauss(0.0, 0.001)
            output[channel] = [round(x, 6), round(y, 6)]
    return {"timestamp_s": round(timestamp_s, 6), "values": output, "visible": visible}


def fixture_manifest(*, samples_per_sequence: int = 101, seed: int = 20261018) -> dict:
    """Return the machine-readable suite specification; no media is generated."""
    if samples_per_sequence < 21:
        raise ValueError("samples_per_sequence must be at least 21")
    return {
        "schema_version": SCHEMA_VERSION,
        "seed": seed,
        "samples_per_sequence": samples_per_sequence,
        "representation": "abstract_normalized_2d_channels",
        "coordinate_frame": "synthetic_unit_square",
        "coordinate_units": "arbitrary_normalized_units",
        "time_units": "seconds",
        "channels": list(CHANNELS),
        "reference_duration_s": REFERENCE_DURATION_S,
        "measurement_noise_sd": 0.001,
        "clinical_ground_truth": False,
        "specifications": [_spec_as_json(spec) for spec in SPECS],
    }


def generate_fixture(fixture_id: str, *, samples_per_sequence: int = 101,
                     seed: int = 20261018) -> dict:
    """Generate two sequences and a deliberately separate oracle for one scenario."""
    if fixture_id not in SPECS_BY_ID:
        raise ValueError(f"unknown fixture_id {fixture_id!r}; choose from {sorted(SPECS_BY_ID)}")
    if samples_per_sequence < 21:
        raise ValueError("samples_per_sequence must be at least 21")
    spec = SPECS_BY_ID[fixture_id]
    repeated = fixture_id == "repeated_ambiguous_pose"
    duration = _execution_duration(fixture_id)
    rng = random.Random(seed)
    reference = [
        _frame(REFERENCE_DURATION_S * i / (samples_per_sequence - 1), i / (samples_per_sequence - 1),
               repeated=repeated, rng=None)
        for i in range(samples_per_sequence)
    ]
    execution = []
    generation_phases = []
    expected_phases = []
    for i in range(samples_per_sequence):
        time_s = duration * i / (samples_per_sequence - 1)
        phase = _phase_at(fixture_id, time_s, duration)
        generation_phases.append(None if phase is None else round(phase, 6))
        expected_phases.append(None if repeated or phase is None else round(phase, 6))
        motion_phase = 0.0 if phase is None else phase
        execution.append(_frame(
            time_s, motion_phase, repeated=repeated, rng=rng,
            deviation=fixture_id == "local_deviation" and 0.45 < motion_phase < 0.70,
            occluded=fixture_id == "occlusion" and 0.40 <= motion_phase <= 0.60,
        ))
    oracle = {
        "observed_class": spec.observed_class,
        "affected_regions": list(spec.affected_regions),
        "reference_interval_phase": (list(spec.reference_interval_phase)
                                     if spec.reference_interval_phase is not None else None),
        "affected_execution_intervals_s": _affected_execution_intervals(fixture_id),
        "expected_correspondence": spec.expected_correspondence,
        "expected_reference_phase_per_execution_frame": expected_phases,
        "generation_reference_phase_per_execution_frame": generation_phases,
        "task_relevance": "unlabelled_requires_expert_or_prescription",
        "recommendation": None,
    }
    return {
        "schema_version": SCHEMA_VERSION,
        "fixture_id": fixture_id,
        "seed": seed,
        "representation": "abstract_normalized_2d_channels",
        "coordinate_frame": "synthetic_unit_square",
        "coordinate_units": "arbitrary_normalized_units",
        "channels": list(CHANNELS),
        "reference": {"duration_s": REFERENCE_DURATION_S, "frames": reference},
        "execution": {"duration_s": duration, "frames": execution},
        "oracle": oracle,
    }


def write_suite(output_dir: str | Path, *, samples_per_sequence: int = 101,
                seed: int = 20261018) -> list[Path]:
    """Write a manifest and all eight cases as JSON files under ``output_dir``."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = [output_dir / "manifest.json"]
    paths[0].write_text(json.dumps(fixture_manifest(samples_per_sequence=samples_per_sequence, seed=seed),
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for spec in SPECS:
        path = output_dir / f"{spec.fixture_id}.json"
        path.write_text(json.dumps(generate_fixture(spec.fixture_id, samples_per_sequence=samples_per_sequence,
                                                     seed=seed), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        paths.append(path)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(".artifacts/fixtures"))
    parser.add_argument("--samples", type=int, default=101)
    parser.add_argument("--seed", type=int, default=20261018)
    args = parser.parse_args()
    for path in write_suite(args.out, samples_per_sequence=args.samples, seed=args.seed):
        print(path)


if __name__ == "__main__":
    main()
