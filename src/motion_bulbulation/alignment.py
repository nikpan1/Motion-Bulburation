"""Normalized-progress alignment without bridging missing observations."""

from copy import deepcopy
import json
from pathlib import Path

import numpy as np

from .experiment_manifest import semantic_hash
from .features import FeatureRecord


def _nullable(values: np.ndarray) -> list:
    result = values.astype(object)
    result[~np.isfinite(values)] = None
    return result.tolist()


def resample_features(record: FeatureRecord, samples: int = 101) -> dict:
    record.validate()
    if type(samples) is not int or samples < 2:
        raise ValueError("Alignment needs an integer sample count of at least two")
    if len(record.timestamps_s) < 2:
        raise ValueError("Alignment needs at least two original frames")
    duration = float(record.timestamps_s[-1] - record.timestamps_s[0])
    if not np.isfinite(duration) or duration <= 0:
        raise ValueError("Alignment requires positive finite source duration")
    source_progress = (record.timestamps_s - record.timestamps_s[0]) / duration
    progress = np.linspace(0, 1, samples)
    values = np.full((samples, len(record.feature_names)), np.nan)
    valid = np.zeros(values.shape, dtype=bool)
    reasons = np.full(values.shape, "invalid_bracket", dtype=object)
    left, right, weights = [], [], []
    for output_index, point in enumerate(progress):
        upper = min(int(np.searchsorted(source_progress, point)), len(source_progress) - 1)
        lower = max(0, upper - 1)
        if np.isclose(source_progress[upper], point, rtol=0, atol=1e-12):
            lower = upper
        elif np.isclose(source_progress[lower], point, rtol=0, atol=1e-12):
            upper = lower
        weight = 0.0 if lower == upper else float((point - source_progress[lower]) / (source_progress[upper] - source_progress[lower]))
        left.append(lower)
        right.append(upper)
        weights.append(weight)
        for column in range(len(record.feature_names)):
            if lower != upper and record.frame_indices[upper] - record.frame_indices[lower] != 1:
                reasons[output_index, column] = "missing_frame_gap"
                continue
            if not (record.valid[lower, column] and record.valid[upper, column]):
                failures = [r for r in (record.reasons[lower, column], record.reasons[upper, column]) if r]
                reasons[output_index, column] = "source:" + "|".join(dict.fromkeys(failures))
                continue
            values[output_index, column] = (1 - weight) * record.values[lower, column] + weight * record.values[upper, column]
            valid[output_index, column] = True
            reasons[output_index, column] = ""
    left, right, weights = np.asarray(left), np.asarray(right), np.asarray(weights)
    return {"schema_version": 1, "feature_names": list(record.feature_names), "units": record.units,
            "progress": progress.tolist(), "values": _nullable(values), "valid": valid.tolist(),
            "reasons": reasons.tolist(), "source": deepcopy(record.source),
            "source_feature_sha256": semantic_hash(record.to_dict()),
            "source_metadata": deepcopy(record.metadata), "duration_s": duration,
            "original_frame_indices": record.frame_indices.tolist(),
            "original_timestamps_s": record.timestamps_s.tolist(),
            "mapping": {"timestamps_s": (record.timestamps_s[0] + progress * duration).tolist(),
                        "frame_positions": ((1 - weights) * record.frame_indices[left] + weights * record.frame_indices[right]).tolist(),
                        "left_frame_indices": record.frame_indices[left].tolist(),
                        "right_frame_indices": record.frame_indices[right].tolist(),
                        "left_source_rows": left.tolist(), "right_source_rows": right.tolist(),
                        "right_weights": weights.tolist()},
            "missing_data_rule": "Use exact valid observations or interpolate consecutive original frames only when both feature observations are valid; never bridge a gap."}


def paired_differences(query: dict, reference: dict, pairs: list[list[int]]) -> dict:
    """Compare declared grid pairs; shared features are matched by name."""
    names = [name for name in query["feature_names"] if name in reference["feature_names"]]
    if not names or query["units"] != reference["units"]:
        raise ValueError("Alignment needs shared features with matching units")
    indices = np.asarray(pairs)
    if indices.ndim != 2 or indices.shape[1] != 2 or not len(indices) or indices.dtype.kind not in "iu":
        raise ValueError("Alignment pairs must be a nonempty integer [pairs, 2] array")
    if np.any(indices < 0) or np.any(indices[:, 0] >= len(query["progress"])) or np.any(indices[:, 1] >= len(reference["progress"])):
        raise ValueError("Alignment pair index exceeds its progress grid")
    values = np.full((len(pairs), len(names)), np.nan)
    valid = np.zeros_like(values, dtype=bool)
    reasons = np.full(values.shape, "", dtype=object)
    for row, (qi, ri) in enumerate(indices):
        for column, name in enumerate(names):
            qj, rj = query["feature_names"].index(name), reference["feature_names"].index(name)
            if query["valid"][qi][qj] and reference["valid"][ri][rj]:
                values[row, column] = query["values"][qi][qj] - reference["values"][ri][rj]
                valid[row, column] = True
            else:
                failures = []
                if not query["valid"][qi][qj]:
                    failures.append("query:" + query["reasons"][qi][qj])
                if not reference["valid"][ri][rj]:
                    failures.append("reference:" + reference["reasons"][ri][rj])
                reasons[row, column] = ";".join(failures)
    return {"feature_names": names, "units": query["units"], "definition": "query minus reference",
            "values": _nullable(values), "valid": valid.tolist(), "reasons": reasons.tolist(),
            "diagnostics": {name: {"valid_pairs": int(valid[:, j].sum()),
                "coverage": float(valid[:, j].mean()),
                "rmse_deg": float(np.sqrt(np.mean(values[valid[:, j], j] ** 2))) if valid[:, j].any() else None}
                for j, name in enumerate(names)}}


def align_linear(query: FeatureRecord, reference: FeatureRecord, samples: int = 101) -> dict:
    q, r = resample_features(query, samples), resample_features(reference, samples)
    pairs = [[index, index] for index in range(samples)]
    differences = paired_differences(q, r, pairs)
    if not any(item["valid_pairs"] for item in differences["diagnostics"].values()):
        raise ValueError("Alignment has no jointly valid feature observations")
    return {"schema_version": 1, "method": "linear", "alignment_revision": "progress-1",
            "samples": samples, "query": q, "reference": r, "pairs": pairs,
            "differences": differences,
            "note": "Equal normalized elapsed-time progress; original durations and frame mappings are retained."}


def export_linear(query_path: Path, reference_path: Path, output: Path, samples: int = 101) -> dict:
    if output.resolve() in (query_path.resolve(), reference_path.resolve()):
        raise ValueError("Alignment output must not overwrite input features")
    result = align_linear(FeatureRecord.load(query_path), FeatureRecord.load(reference_path), samples)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return {"artifact": str(output), "samples": samples,
            "diagnostics": result["differences"]["diagnostics"],
            "query_duration_s": result["query"]["duration_s"], "reference_duration_s": result["reference"]["duration_s"]}
