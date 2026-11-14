"""Endpoint-constrained DTW with a fixed knee-feature cost and explicit failures."""

import json
from pathlib import Path

import numpy as np

from .alignment import paired_differences, resample_features
from .experiment_manifest import semantic_hash
from .features import FeatureRecord

DEFAULT_COST_FEATURES = ("left_knee_flexion", "right_knee_flexion")


class DtwFailure(ValueError):
    def __init__(self, code: str, message: str, details: dict):
        super().__init__(message)
        self.code = code
        self.details = details


def align_dtw(query: FeatureRecord, reference: FeatureRecord, samples: int = 101,
              radius: int = 10, *, cost_features: tuple[str, ...] = DEFAULT_COST_FEATURES,
              min_coverage: float = .8) -> dict:
    q, r = resample_features(query, samples), resample_features(reference, samples)
    if type(radius) is not int or not 0 <= radius < samples:
        raise ValueError("DTW radius must be an integer from zero through samples minus one")
    if isinstance(min_coverage, bool) or not isinstance(min_coverage, (int, float)) or not 0 < min_coverage <= 1:
        raise ValueError("DTW minimum coverage must be in (0, 1]")
    if not cost_features or len(set(cost_features)) != len(cost_features) or any(name not in DEFAULT_COST_FEATURES for name in cost_features):
        raise ValueError("DTW cost features must be a nonempty unique selection of shared knee features")
    if any(name not in query.feature_names or name not in reference.feature_names for name in cost_features):
        raise DtwFailure("missing_cost_feature", "A fixed DTW cost feature is absent from one input", {"cost_features": list(cost_features)})
    qi = [query.feature_index(name) for name in cost_features]
    ri = [reference.feature_index(name) for name in cost_features]
    q_valid = np.asarray(q["valid"])[:, qi].all(axis=1)
    r_valid = np.asarray(r["valid"])[:, ri].all(axis=1)
    coverage = {"query_original": float(query.valid[:, qi].all(axis=1).mean()),
                "reference_original": float(reference.valid[:, ri].all(axis=1).mean()),
                "query_resampled": float(q_valid.mean()), "reference_resampled": float(r_valid.mean())}
    if min(coverage.values()) < min_coverage:
        raise DtwFailure("insufficient_observations", "DTW cost-feature coverage is below the declared minimum",
                         {"coverage": coverage, "minimum": min_coverage})
    # A coarse grid can omit a native invalid row entirely. Endpoint-to-endpoint
    # correspondence still crosses that interval, so grid validity cannot waive it.
    native_gaps = {"query_invalid_rows": int((~query.valid[:, qi].all(axis=1)).sum()),
                   "reference_invalid_rows": int((~reference.valid[:, ri].all(axis=1)).sum()),
                   "query_frame_gaps": int(np.count_nonzero(np.diff(query.frame_indices) != 1)),
                   "reference_frame_gaps": int(np.count_nonzero(np.diff(reference.frame_indices) != 1))}
    if any(native_gaps.values()):
        raise DtwFailure("no_admissible_path", "Native gaps prevent complete DTW correspondence, including gaps hidden by resampling",
                         {"coverage": coverage, "native_gaps": native_gaps, "radius": radius})
    q_values = np.asarray(q["values"], dtype=float)[:, qi]
    r_values = np.asarray(r["values"], dtype=float)[:, ri]
    accumulated = np.full((samples, samples), np.inf)
    predecessors = np.full((samples, samples, 2), -1, dtype=int)
    admissible_cells = 0
    for i in range(samples):
        for j in range(max(0, i - radius), min(samples, i + radius + 1)):
            if not (q_valid[i] and r_valid[j]):
                continue
            cost = float(np.mean((q_values[i] - r_values[j]) ** 2))
            if not np.isfinite(cost):
                raise ValueError("DTW local cost is not finite")
            admissible_cells += 1
            if i == 0 and j == 0:
                accumulated[i, j] = cost
                continue
            # Stable minimum preserves diagonal, then vertical, then horizontal ties.
            previous = [(i - 1, j - 1), (i - 1, j), (i, j - 1)]
            previous = [(a, b) for a, b in previous if a >= 0 and b >= 0]
            a, b = min(previous, key=lambda position: accumulated[position])
            if np.isfinite(accumulated[a, b]):
                accumulated[i, j] = accumulated[a, b] + cost
                predecessors[i, j] = (a, b)
    if not np.isfinite(accumulated[-1, -1]):
        raise DtwFailure("no_admissible_path", "No endpoint-to-endpoint DTW path satisfies the band and complete-observation policy",
                         {"radius": radius, "coverage": coverage, "admissible_cells": admissible_cells,
                          "missing_data_rule": "Every visited cell requires all fixed cost features; unit steps cannot jump invalid rows or columns."})
    pairs, i, j = [], samples - 1, samples - 1
    while True:
        pairs.append([int(i), int(j)])
        if i == 0 and j == 0:
            break
        i, j = predecessors[i, j]
    pairs.reverse()
    differences = paired_differences(q, r, pairs)
    matched_frames = [{"query_frame_position": q["mapping"]["frame_positions"][i],
                       "reference_frame_position": r["mapping"]["frame_positions"][j],
                       "query_timestamp_s": q["mapping"]["timestamps_s"][i],
                       "reference_timestamp_s": r["mapping"]["timestamps_s"][j]} for i, j in pairs]
    return {"schema_version": 1, "status": "ok", "method": "dtw", "alignment_revision": "bounded-dtw-1",
            "samples": samples, "radius": radius, "cost_features": list(cost_features),
            "minimum_coverage": min_coverage, "local_cost": "Mean squared difference of the fixed selected knee features, in degrees squared",
            "missing_data_rule": "Require all fixed cost features at every cell, at least minimum coverage before and after resampling, and no jumps across invalid observations or original frame gaps.",
            "tie_order": ["diagonal", "vertical", "horizontal"],
            "query": q, "reference": r, "pairs": pairs, "matched_frames": matched_frames,
            "differences": differences, "path_diagnostics": {"length": len(pairs),
                "off_diagonal_pairs": sum(i != j for i, j in pairs),
                "max_progress_index_shift": max(abs(i - j) for i, j in pairs),
                "total_cost_deg2": float(accumulated[-1, -1]),
                "mean_path_cost_deg2": float(accumulated[-1, -1] / len(pairs)),
                "admissible_cells": admissible_cells, "coverage": coverage},
            "note": "Lower optimized discrepancy does not establish better correspondence or correction quality; primary alignment selection is deferred."}


def export_dtw(query_path: Path, reference_path: Path, output: Path,
               samples: int = 101, radius: int = 10) -> dict:
    if output.resolve() in (query_path.resolve(), reference_path.resolve()):
        raise ValueError("DTW output must not overwrite input features")
    query, reference = FeatureRecord.load(query_path), FeatureRecord.load(reference_path)
    try:
        result = align_dtw(query, reference, samples, radius)
    except DtwFailure as exc:
        result = {"schema_version": 1, "status": "failed", "method": "dtw", "samples": samples,
                  "radius": radius, "cost_features": list(DEFAULT_COST_FEATURES), "minimum_coverage": .8,
                  "query_feature_sha256": semantic_hash(query.to_dict()),
                  "reference_feature_sha256": semantic_hash(reference.to_dict()),
                  "failure": {"code": exc.code, "reason": str(exc), "details": exc.details}}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    summary = {"artifact": str(output), "status": result["status"], "radius": radius}
    if result["status"] == "ok":
        summary.update(path_diagnostics=result["path_diagnostics"], diagnostics=result["differences"]["diagnostics"])
    else:
        summary["failure"] = result["failure"]
    return summary
