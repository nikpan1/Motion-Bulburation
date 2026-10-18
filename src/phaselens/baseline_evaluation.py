"""Synthetic development matrix and explicitly unlabeled real engineering rows."""

from __future__ import annotations

import bisect
import json
from dataclasses import replace
from pathlib import Path

from phaselens.comparison import ComparisonConfig, compare_features
from phaselens.comparison_cli import _comparison_config, compare_to_directory
from phaselens.config import load_config
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture
from phaselens.reproducibility import sha256_file, sha256_json


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _event_iou(interval: tuple[float, float], truth: tuple[float, float]) -> float:
    intersection = max(0.0, min(interval[1], truth[1]) - max(interval[0], truth[0]))
    union = max(interval[1], truth[1]) - min(interval[0], truth[0])
    return intersection / union if union else 0.0


def _local_hit(output: dict, payload: dict) -> bool:
    target = payload["oracle"]["reference_interval_phase"]
    if target is None:
        return False
    duration = payload["reference"]["duration_s"]
    truth = (target[0] * duration, target[1] * duration)
    return any(event["body_region"] == "right_upper_limb"
               and _event_iou(tuple(event["reference_interval_s"]), truth) >= 0.30
               for event in output["events"])


def _oracle_correspondence(output: dict, payload: dict) -> dict:
    """Compare predicted source-time mapping to generator phases where defined."""
    trace = output["trace"]
    oracle = payload["oracle"]["expected_reference_phase_per_execution_frame"]
    eligible = sum(value is not None for value in oracle)
    if trace is None or eligible == 0:
        return {"mae_s": None, "coverage": None, "eligible_frames": eligible,
                "matched_frames": 0}
    grouped: dict[float, list[float]] = {}
    for match in trace["matches"]:
        grouped.setdefault(match["execution_time_s"], []).append(match["reference_time_s"])
    times = sorted(grouped)
    means = [sum(grouped[t]) / len(grouped[t]) for t in times]
    if not times:
        return {"mae_s": None, "coverage": 0.0, "eligible_frames": eligible,
                "matched_frames": 0}
    ref_duration = payload["reference"]["duration_s"]
    errors = []
    for row, expected in zip(payload["execution"]["frames"], oracle):
        if expected is None:
            continue
        t = row["timestamp_s"]
        right = bisect.bisect_left(times, t)
        if right < len(times) and abs(times[right] - t) <= 1e-6:
            predicted = means[right]
        elif right and right < len(times) and trace["method"] == "resample":
            alpha = (t - times[right - 1]) / (times[right] - times[right - 1])
            predicted = means[right - 1] * (1 - alpha) + means[right] * alpha
        else:
            continue
        errors.append(abs(predicted - expected * ref_duration))
    return {"mae_s": sum(errors) / len(errors) if errors else None,
            "coverage": len(errors) / eligible if eligible else None,
            "eligible_frames": eligible, "matched_frames": len(errors)}


def _one_fixture(case: str, seed: int, samples: int, method: str,
                 config: ComparisonConfig) -> tuple[dict, dict]:
    payload = generate_fixture(case, samples_per_sequence=samples, seed=seed)
    result = compare_features(fixture_features(payload, "reference"),
                              fixture_features(payload, "execution"),
                              pair_id=f"synthetic-{case}-{seed}", method=method, config=config)
    kinds = [item["kind"] for item in result["timing"]["events"]] if result["timing"] else []
    region_unavailable = sum(row["regions"].get("right_upper_limb", {}).get("mean_joint_distance") is None
                             for row in result["residual_map"])
    row = {
        "case": case, "seed": seed, "method": method, "data_kind": "synthetic",
        "status": result["status"], "reason_codes": result["reason_codes"],
        "movement_event_count": len(result["events"]),
        "movement_regions": [event["body_region"] for event in result["events"]],
        "local_movement_hit": _local_hit(result, payload) if case == "local_deviation" else None,
        "timing_event_kinds": kinds,
        "expected_timing_detected": {
            "global_speed": "global_duration_difference" in kinds,
            "shortened_hold": "longest_hold_duration_difference" in kinds,
            "omitted_phase": "unmatched_interval" in kinds,
            "reordered_movements": result["status"] != "ok",
        }.get(case),
        "correspondence": _oracle_correspondence(result, payload),
        "empirical_alignment_ambiguity": result["ambiguity"]["ambiguous"] if result["ambiguity"] else None,
        "max_alternative_mapping_range_s": result["ambiguity"]["max_mapping_range_s"] if result["ambiguity"] else None,
        "unmatched_reference_frames": len(result["trace"]["unmatched_reference_indices"]) if result["trace"] else None,
        "unmatched_execution_frames": len(result["trace"]["unmatched_execution_indices"]) if result["trace"] else None,
        "right_upper_limb_unavailable_rows": region_unavailable,
        "oracle_is_expert_label": False,
    }
    return row, result


def calibrate_synthetic(protocol: dict, methods: tuple[str, ...],
                        base: ComparisonConfig) -> dict:
    """Apply P1's fixed selection rule only to held-aside synthetic seeds."""
    candidates = protocol["threshold_candidates"]
    seeds = protocol["synthetic_validation_seeds"]
    samples = protocol["synthetic_fixture_samples"]
    floor = protocol["minimum_local_movement_recall"]
    scores = {}
    chosen = {}
    for method in methods:
        rows = []
        for threshold in candidates:
            config = replace(base, movement_threshold=threshold,
                             threshold_origin="synthetic_validation_only")
            false_count, negatives, hits, positives = 0, 0, 0, 0
            for seed in seeds:
                for case in protocol["tempo_only_cases"]:
                    row, _ = _one_fixture(case, seed, samples, method, config)
                    false_count += row["movement_event_count"]
                    negatives += 1
                for case in protocol["local_movement_cases"]:
                    row, _ = _one_fixture(case, seed, samples, method, config)
                    hits += int(row["local_movement_hit"])
                    positives += 1
            recall = hits / positives if positives else 0.0
            rows.append({"threshold": threshold, "tempo_only_false_events": false_count,
                         "tempo_only_repetitions": negatives,
                         "false_events_per_tempo_only_repetition": false_count / negatives if negatives else None,
                         "local_movement_recall": recall,
                         "local_movement_cases": positives,
                         "recall_floor_met": recall >= floor})
        eligible = [row for row in rows if row["recall_floor_met"]]
        if eligible:
            selected = min(eligible, key=lambda row: (
                row["false_events_per_tempo_only_repetition"],
                -row["local_movement_recall"], -row["threshold"]))
        else:
            selected = min(rows, key=lambda row: (
                -row["local_movement_recall"],
                row["false_events_per_tempo_only_repetition"], -row["threshold"]))
        scores[method] = rows
        chosen[method] = selected["threshold"]
    return {"validation_role": "synthetic_only_not_research_validation",
            "validation_seeds": seeds, "selection_rule": "P1: min tempo-only false events at recall floor; tie higher recall then higher threshold",
            "recall_floor": floor, "candidates": candidates,
            "selected_threshold_by_method": chosen, "candidate_scores": scores,
            "locked_research_test_eligible": False}


def evaluate_development(protocol_path: str | Path, config_path: str | Path,
                         methods: tuple[str, ...], output_dir: str | Path) -> dict:
    protocol = load_config(protocol_path)
    config_data = load_config(config_path)
    if protocol.get("schema_version") != "phaselens.plan3-development.v1":
        raise ValueError("unsupported P3 development protocol")
    real_keys = ("real_complete_pair", "real_incomplete_pair")
    if sum(key in protocol for key in real_keys) not in (0, len(real_keys)):
        raise ValueError("real engineering pairs must be configured together")
    if not methods or any(method not in config_data["method_ids"] for method in methods):
        raise ValueError("unknown or empty baseline method list")
    out = Path(output_dir)
    if out.exists():
        raise FileExistsError(f"evaluation output already exists: {out}")
    out.mkdir(parents=True)
    base = _comparison_config(config_data)
    calibration = calibrate_synthetic(protocol, methods, base)
    _write(out / "calibration.json", calibration)
    selected = calibration["selected_threshold_by_method"]
    if any(abs(selected[method] - base.movement_threshold) > 1e-12 for method in methods):
        raise ValueError("versioned engineering threshold differs from synthetic validation selection")
    rows = []
    raw_hashes = {}
    for method in methods:
        for case in protocol["synthetic_cases"]:
            row, raw = _one_fixture(case, protocol["synthetic_development_seed"],
                                    protocol["synthetic_fixture_samples"], method, base)
            rows.append(row)
            path = out / "raw" / "synthetic" / f"{method}-{case}.json"
            _write(path, raw)
            raw_hashes[str(path.relative_to(out))] = sha256_file(path)
    real_rows = []
    real_pairs = (("complete_same_recording_cycles", protocol["real_complete_pair"]),
                  ("incomplete_two_file_pair", protocol["real_incomplete_pair"])) if real_keys[0] in protocol else ()
    for method in methods:
        for label, pair in real_pairs:
            run = out / "raw" / "real" / f"{method}-{label}"
            result = compare_to_directory(pair, config_path, method, run)
            expected_status = "ok" if label == "complete_same_recording_cycles" else "insufficient_observation"
            if result["status"] != expected_status:
                raise ValueError(f"real engineering row {method}/{label} returned {result['status']}; "
                                 "materialize and verify P2 input runs before evaluating")
            real_rows.append({"case": label, "method": method, "data_kind": "real_engineering",
                              "status": result["status"], "reason_codes": result["reason_codes"],
                              "movement_event_count": result.get("movement_events"),
                              "timing_event_count": result.get("timing_events"),
                              "expert_movement_label": None, "expert_timing_label": None,
                              "false_observations": None, "correspondence_error_s": None,
                              "source_group_independent": False,
                              "run_path": str(run.relative_to(out))})
            # Bind the matrix to the actual deterministic path/frame evidence,
            # not just the top-level status counters. Runtime metadata and
            # manifests contain wall time and run UUIDs, so exclude them here.
            for name in ("comparison.json", "pair.json", "alignment.json", "trace.json",
                         "frame-pairs.csv", "timing.json", "movement-events.json",
                         "residual-map.json", "ambiguity.json"):
                file = run / name
                raw_hashes[str(file.relative_to(out))] = sha256_file(file)
    summaries = {}
    for method in methods:
        table = [row for row in rows if row["method"] == method]
        tempo = [row for row in table if row["case"] in protocol["tempo_only_cases"]]
        local = [row for row in table if row["case"] in protocol["local_movement_cases"]]
        correspondence = [row["correspondence"]["mae_s"] for row in table
                          if row["correspondence"]["mae_s"] is not None]
        summaries[method] = {
            "synthetic_tempo_only_false_observations_per_repetition":
                sum(row["movement_event_count"] for row in tempo) / len(tempo) if tempo else None,
            "synthetic_local_movement_recall":
                sum(bool(row["local_movement_hit"]) for row in local) / len(local) if local else None,
            "synthetic_timing_case_hits": sum(row["expected_timing_detected"] is True for row in table),
            "synthetic_timing_cases_labeled": sum(row["expected_timing_detected"] is not None for row in table),
            "mean_synthetic_correspondence_mae_s_over_defined_cases":
                sum(correspondence) / len(correspondence) if correspondence else None,
            "correspondence_mae_defined_cases": len(correspondence),
        }
    report = {
        "schema_version": "phaselens.plan3-baseline-evaluation.v1",
        "data_role": protocol["data_role"],
        "protocol_sha256": sha256_json(protocol), "comparison_config_sha256": sha256_json(config_data),
        "synthetic_rows": rows, "real_engineering_rows": real_rows,
        "method_summaries": summaries, "selected_synthetic_thresholds": selected,
        "raw_output_sha256": raw_hashes,
        "research_test_eligible": False,
        "warning": ("Synthetic generator oracle is not expert evidence; real engineering footage has no reference labels or independent complete execution."
                    if real_pairs else "Synthetic generator oracle is not expert evidence; no real engineering footage was evaluated."),
    }
    _write(out / "matrix.json", report)
    _write(out / "success.json", {"matrix_sha256": sha256_file(out / "matrix.json"),
                                  "calibration_sha256": sha256_file(out / "calibration.json")})
    return {"out": str(out), "methods": methods,
            "synthetic_rows": len(rows), "real_rows": len(real_rows),
            "matrix_sha256": sha256_file(out / "matrix.json"),
            "selected_thresholds": selected}
