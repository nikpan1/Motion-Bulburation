"""Empirical correspondence stability, without probability calibration."""

from __future__ import annotations

import random
import statistics

from phaselens.alignment import AlignmentConfig, AlignmentTrace, align_dtw, mean_mapping
from phaselens.comparison_features import FeatureSequence


def alignment_stability(reference: FeatureSequence, execution: FeatureSequence,
                        trace: AlignmentTrace, config: AlignmentConfig,
                        *, seed: int = 20261018, alternatives: int = 6,
                        perturbation_scale: float = 0.0002) -> dict:
    """Compare small near-optimal perturbations and separated local cost minima."""
    matrix = trace.cost_matrix
    n, m = len(matrix), len(matrix[0])
    duration = execution.times_s[-1] - execution.times_s[0]
    repeated_candidates = 0
    for row in matrix:
        valid = [(j, value) for j, value in enumerate(row) if value is not None]
        if not valid:
            continue
        best = min(value for _, value in valid)
        # Tight near-equality avoids treating ordinary start/end pose returns
        # and broad holds as a repeated *whole trajectory*.
        candidates = [execution.times_s[j] for j, value in valid if value <= best + 0.000001]
        if candidates and max(candidates) - min(candidates) >= .20 * duration:
            repeated_candidates += 1
    local_repetition_fraction = repeated_candidates / n
    baseline = dict(mean_mapping(trace))
    alternatives_used = []
    if trace.method == "dtw" and trace.status == "ok":
        rng = random.Random(seed)
        for index in range(alternatives):
            noise = tuple(tuple(rng.uniform(-perturbation_scale, perturbation_scale)
                                for _ in range(m)) for _ in range(n))
            tie = (("up", "left", "diagonal") if index % 2 else ("left", "up", "diagonal"))
            other = align_dtw(reference, execution, config, tie_order=tie, perturbation=noise)
            if other.status == "ok" and other.total_cost is not None and trace.total_cost is not None:
                # Exclude paths no longer near the unperturbed optimum.
                if other.total_cost <= trace.total_cost + max(.02 * trace.total_cost, n * perturbation_scale):
                    alternatives_used.append(dict(mean_mapping(other)))
    ranges = []
    for ref_index, time_s in baseline.items():
        choices = [time_s] + [mapping[ref_index] for mapping in alternatives_used if ref_index in mapping]
        if len(choices) > 1:
            ranges.append(max(choices) - min(choices))
    mean_range = statistics.mean(ranges) if ranges else 0.0
    max_range = max(ranges, default=0.0)
    normalized_range = max_range / duration if duration > 0 else 0.0
    ambiguous = local_repetition_fraction >= .20 or normalized_range >= .25
    return {
        "status": "empirical_stability_only", "seed": seed,
        "alternative_paths_requested": alternatives if trace.method == "dtw" else 0,
        "near_optimal_alternative_paths": len(alternatives_used),
        "alternative_mean_mappings_s": [list(sorted(mapping.items())) for mapping in alternatives_used],
        "mean_mapping_range_s": mean_range, "max_mapping_range_s": max_range,
        "max_mapping_range_fraction_of_execution": normalized_range,
        "separated_local_cost_minima_fraction": local_repetition_fraction,
        "ambiguous": ambiguous,
        "warning": "Stability is not a calibrated correctness probability; repeated poses may be globally endpoint-constrained.",
    }
