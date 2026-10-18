"""Reference-derived synthetic interventions for model faithfulness diagnostics."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

from phaselens.comparison_features import FeatureFrame, FeatureSequence
from phaselens.learning_data import LearningPair, generate_pairs
from phaselens.learned_inference import align_learned, load_frozen_model
from phaselens.learning import DualHeadEncoder
from phaselens.config import load_config


def _feature(pair: LearningPair, side: str) -> FeatureSequence:
    points = pair.reference if side == "reference" else pair.execution
    masks = pair.reference_mask if side == "reference" else pair.execution_mask
    times = pair.reference_times_s if side == "reference" else pair.execution_times_s
    names = tuple(f"abstract_region_{i}" for i in range(points.shape[1]))
    frames = tuple(FeatureFrame(tuple(tuple(map(float, points[t, j])) if masks[t, j] else None
                                      for j in range(points.shape[1])), (),
                                (None,) * points.shape[1], tuple(float(v) for v in masks[t]))
                   for t in range(len(times)))
    return FeatureSequence(f"{pair.source_group}-{pair.pair_index}-{side}", names,
                           "arbitrary_normalized_units", "synthetic_fixture",
                           (float(times[0]), float(times[-1])), tuple(range(len(times))),
                           tuple(map(float, times)), frames, (),
                           {name: (i,) for i, name in enumerate(names)})


def _mean_target_logit(model, reference: FeatureSequence, execution: FeatureSequence,
                       path, target_joint: int, target_reference_times: tuple[float, float]) -> float | None:
    from phaselens.learned_inference import _model_input

    with torch.no_grad():
        _, ref_movement = model(_model_input(reference))
        _, exe_movement = model(_model_input(execution))
        values = []
        for match in path.matches:
            if not target_reference_times[0] <= match.reference_time_s <= target_reference_times[1]:
                continue
            if (reference.frames[match.reference_index].positions[target_joint] is None or
                    execution.frames[match.execution_index].positions[target_joint] is None):
                continue
            logits = model.movement_logits(
                ref_movement[:, match.reference_index:match.reference_index + 1],
                exe_movement[:, match.execution_index:match.execution_index + 1])
            values.append(float(logits[0, 0, target_joint]))
    return float(np.mean(values)) if values else None


def _boundary_jump(before: np.ndarray, after: np.ndarray, affected: np.ndarray,
                   joint: int) -> float:
    changes = np.flatnonzero(np.diff(affected.astype("int8")))
    if not len(changes):
        return 0.0
    return max(float(np.linalg.norm(after[i + 1, joint] - after[i, joint]) -
                     np.linalg.norm(before[i + 1, joint] - before[i, joint]))
               for i in changes)


def intervention_diagnostic(model, pair: LearningPair) -> dict:
    if not pair.local_deviation or not np.any(pair.movement_label):
        raise ValueError("a generator-labeled local deviation is required")
    reference = _feature(pair, "reference")
    execution = _feature(pair, "execution")
    path, _ = align_learned(reference, execution, model)
    if path.status != "ok":
        return {"status": "abstained", "reason": path.reason_code}
    target_joint = int(np.argmax(pair.movement_label.sum(axis=0)))
    affected = pair.movement_label[:, target_joint] > 0
    left = float(pair.reference_times_s[max(0, round(float(pair.execution_phase[affected].min()) *
                                                     (len(pair.reference_times_s) - 1)) - 2)])
    right = float(pair.reference_times_s[min(len(pair.reference_times_s) - 1,
                                             round(float(pair.execution_phase[affected].max()) *
                                                   (len(pair.reference_times_s) - 1)) + 2)])
    interval = (left, right)
    base = _mean_target_logit(model, reference, execution, path, target_joint, interval)
    if base is None:
        return {"status": "abstained", "reason": "target_region_unobserved_on_path"}
    edited = pair.execution.copy()
    phase_grid = np.linspace(0, 1, len(pair.reference_times_s))
    for dimension in range(2):
        edited[affected, target_joint, dimension] = np.interp(
            pair.execution_phase[affected], phase_grid, pair.reference[:, target_joint, dimension])
    random_joint = (target_joint + 1) % pair.execution.shape[1]
    region_edit = pair.execution.copy()
    for dimension in range(2):
        region_edit[affected, random_joint, dimension] = np.interp(
            pair.execution_phase[affected], phase_grid, pair.reference[:, random_joint, dimension])
    random_edit = pair.execution.copy()
    correction = edited[affected, target_joint] - pair.execution[affected, target_joint]
    norms = np.linalg.norm(correction, axis=1)
    rng = np.random.default_rng(20261018 + sum(ord(ch) for ch in pair.source_group) * 31 + pair.pair_index)
    angle = float(rng.uniform(0, 2 * np.pi))
    random_edit[affected, target_joint, 0] += norms * np.cos(angle)
    random_edit[affected, target_joint, 1] += norms * np.sin(angle)
    random_edit = np.clip(random_edit, 0, 1)

    def evaluate_edit(values: np.ndarray, changed_joint: int) -> dict:
        candidate = _feature(replace(pair, execution=values), "execution")
        fixed = _mean_target_logit(model, reference, candidate, path, target_joint, interval)
        new_path, _ = align_learned(reference, candidate, model)
        realigned = (_mean_target_logit(model, reference, candidate, new_path, target_joint, interval)
                     if new_path.status == "ok" else None)
        original_pairs = {(item.reference_index, item.execution_index) for item in path.matches}
        new_pairs = {(item.reference_index, item.execution_index) for item in new_path.matches}
        return {"fixed_path_target_raw_logit": fixed,
                "realigned_target_raw_logit": realigned,
                "realigned_status": new_path.status,
                "path_cell_jaccard": len(original_pairs & new_pairs) / len(original_pairs | new_pairs),
                "boundary_jump_increase_units": _boundary_jump(pair.execution, values,
                                                                 affected, changed_joint)}

    repair = evaluate_edit(edited, target_joint)
    random_control = evaluate_edit(random_edit, target_joint)
    random_region_control = evaluate_edit(region_edit, random_joint)
    unchanged = evaluate_edit(pair.execution.copy(), target_joint)
    return {"status": "synthetic_model_diagnostic_only", "source_group": pair.source_group,
            "pair_index": pair.pair_index, "target_joint": target_joint,
            "target_reference_interval_s": interval,
            "target_execution_frame_count": int(affected.sum()),
            "baseline_target_raw_logit": base, "reference_derived_edit": repair,
            "matched_size_random_direction_control": random_control,
            "random_region_control": random_region_control,
            "unchanged_control": unchanged,
            "effect_fixed_path": base - repair["fixed_path_target_raw_logit"],
            "effect_after_realign": (base - repair["realigned_target_raw_logit"]
                                     if repair["realigned_target_raw_logit"] is not None else None),
            "random_effect_fixed_path": base - random_control["fixed_path_target_raw_logit"],
            "raw_logits_are_probabilities": False,
            "human_correction": False,
            "plausibility_note": "Reference-derived abstract-signal replacement and equal-magnitude random-direction control; boundary jump and coordinate clipping are reported; no physical biomechanics."}


def run_interventions(model_dir: str | Path, config_path: str | Path,
                      output_dir: str | Path) -> dict:
    torch.set_num_threads(min(2, torch.get_num_threads()))
    output = Path(output_dir)
    if output.exists():
        raise FileExistsError(f"output exists: {output}")
    config = load_config(config_path)
    model, card = load_frozen_model(model_dir, config_path)
    pairs = generate_pairs(config)["validation"]
    cases = [pair for pair in pairs if pair.local_deviation]
    rows = [intervention_diagnostic(model, pair) for pair in cases]
    with torch.random.fork_rng():
        torch.manual_seed(config["seed"] + 991)
        randomized = DualHeadEncoder(**{key: config["model"][key]
                                        for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    random_parameter_rows = [intervention_diagnostic(randomized, pair) for pair in cases]
    swap_deltas = []
    wrong_interval_deltas = []
    for pair, row in zip(cases, rows):
        if row["status"] != "synthetic_model_diagnostic_only":
            continue
        execution = _feature(pair, "execution")
        reference = _feature(pair, "reference")
        path, _ = align_learned(reference, execution, model)
        joint = row["target_joint"]
        wrong_score = _mean_target_logit(model, reference, execution, path, joint, (0.0, .5))
        wrong_interval_deltas.append(abs(row["baseline_target_raw_logit"] - wrong_score)
                                if wrong_score is not None else None)
        other = next(candidate for candidate in pairs if candidate.source_group != pair.source_group)
        swapped = _feature(other, "reference")
        swapped_path, _ = align_learned(swapped, execution, model)
        swapped_score = (_mean_target_logit(model, swapped, execution, swapped_path, joint,
                                           row["target_reference_interval_s"])
                         if swapped_path.status == "ok" else None)
        swap_deltas.append(abs(row["baseline_target_raw_logit"] - swapped_score)
                           if swapped_score is not None else None)
    output.mkdir(parents=True)
    result = {"schema_version": "phaselens.synthetic-intervention-diagnostic.v1",
              "data_role": "procedural_synthetic_only", "model_sha256": card["weights_sha256"],
              "real_expert_labels": 0, "cases": rows,
              "sanity": {"randomized_parameter_cases": random_parameter_rows,
                         "reference_swap_abs_raw_logit_delta": swap_deltas,
                         "wrong_interval_abs_raw_logit_delta": wrong_interval_deltas},
              "interpretation": "Model faithfulness checks on abstract generated signals; no clinical or real-motion explanation claim."}
    (output / "interventions.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    completed = [row for row in rows if row["status"] == "synthetic_model_diagnostic_only"]
    summary = {"out": str(output), "cases": len(rows), "completed": len(completed),
               "repair_beats_random_fixed": sum(row["effect_fixed_path"] > row["random_effect_fixed_path"]
                                                for row in completed),
               "repair_effect_positive_after_realign": sum(row["effect_after_realign"] is not None and
                                                            row["effect_after_realign"] > 0
                                                            for row in completed),
               "randomized_repair_beats_random_fixed": sum(row.get("status") == "synthetic_model_diagnostic_only"
                                                           and row["effect_fixed_path"] > row["random_effect_fixed_path"]
                                                           for row in random_parameter_rows),
               "reference_swap_changed_score": sum(value is not None and value > 1e-5
                                                      for value in swap_deltas),
               "wrong_interval_changed_score": sum(value is not None and value > 1e-5
                                                     for value in wrong_interval_deltas),
               "research_test_eligible": False}
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return summary
