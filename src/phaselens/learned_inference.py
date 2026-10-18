"""Uncalibrated learned alignment diagnostics on verified P2 pose runs."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import torch

from phaselens.alignment import AlignmentConfig, AlignmentTrace, Match
from phaselens.comparison_cli import _input_run, _write
from phaselens.comparison_features import FeatureSequence, extract_features
from phaselens.config import load_config
from phaselens.contracts import AlignmentResult, PairSpec
from phaselens.learning import DualHeadEncoder
from phaselens.reproducibility import make_run_manifest, save_run_manifest, sha256_file
from phaselens.timing import timing_profile


def load_frozen_model(model_dir: str | Path, config_path: str | Path) -> tuple[DualHeadEncoder, dict]:
    root = Path(model_dir)
    card = json.loads((root / "model-card.json").read_text())
    config = load_config(config_path)
    if card["role"] != "synthetic_generator_diagnostic_only" or card["real_training_pairs"] != 0:
        raise ValueError("unsupported or misrepresented model training provenance")
    if card["weights_sha256"] != sha256_file(root / "weights.pt"):
        raise ValueError("model weight hash mismatch")
    if card["config_sha256"] != sha256_file(config_path):
        raise ValueError("training configuration differs from the frozen model card")
    model = DualHeadEncoder(**{key: config["model"][key]
                               for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    model.load_state_dict(torch.load(root / "weights.pt", map_location="cpu", weights_only=True))
    model.eval()
    return model, card


def _model_input(sequence: FeatureSequence) -> torch.Tensor:
    rows = []
    for frame in sequence.frames:
        row = []
        for point in frame.positions:
            row.append((point[0], point[1], 1.0) if point is not None else (0.0, 0.0, 0.0))
        rows.append(row)
    return torch.from_numpy(np.asarray(rows, dtype="float32")).unsqueeze(0)


def align_learned(reference: FeatureSequence, execution: FeatureSequence,
                  model: DualHeadEncoder, *, min_joint_coverage: float = .60) -> tuple[AlignmentTrace, list[dict]]:
    if reference.joint_names != execution.joint_names or reference.units != execution.units:
        raise ValueError("learned inference requires compatible P2 observations")
    with torch.no_grad():
        r_phase, r_movement = model(_model_input(reference))
        e_phase, e_movement = model(_model_input(execution))
        costs = (1 - r_phase[0] @ e_phase[0].T).clamp_min(0).numpy()
    n, m = len(reference.frames), len(execution.frames)
    coverage = np.empty((n, m), dtype="float32")
    for i, a in enumerate(reference.frames):
        for j, b in enumerate(execution.frames):
            coverage[i, j] = sum(x is not None and y is not None
                                 for x, y in zip(a.positions, b.positions)) / len(a.positions)
    dp = np.full((n + 1, m + 1), np.inf, dtype="float64")
    previous = np.full((n + 1, m + 1), -1, dtype="int8")
    dp[0, 0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            local = float(costs[i - 1, j - 1]) if coverage[i - 1, j - 1] >= min_joint_coverage else 1.0
            predecessor = (dp[i - 1, j - 1], dp[i - 1, j], dp[i, j - 1])
            step = int(np.argmin(predecessor))  # diagonal, up, left on ties
            dp[i, j] = predecessor[step] + local
            previous[i, j] = step
    i, j = n, m
    path = []
    while i and j:
        ri, ej = i - 1, j - 1
        supported = bool(coverage[ri, ej] >= min_joint_coverage)
        path.append(Match(ri, ej, reference.times_s[ri], execution.times_s[ej],
                          reference.indices[ri], (execution.indices[ej],),
                          float(costs[ri, ej]) if supported else None, float(coverage[ri, ej])))
        step = int(previous[i, j])
        if step in (0, 1):
            i -= 1
        if step in (0, 2):
            j -= 1
    path.reverse()
    unsupported_fraction = sum(item.cost is None for item in path) / len(path)
    status = "ok" if unsupported_fraction <= .25 else "insufficient_observation"
    trace = AlignmentTrace("learned-dtw", status,
                           None if status == "ok" else "too_many_unsupported_matches",
                           tuple(path), (), (), float(dp[n, m]),
                           tuple(tuple(float(value) if coverage[i, j] >= min_joint_coverage else None
                                       for j, value in enumerate(row)) for i, row in enumerate(costs)))
    scores = []
    with torch.no_grad():
        for match in path:
            logits = model.movement_logits(r_movement[:, match.reference_index:match.reference_index + 1],
                                           e_movement[:, match.execution_index:match.execution_index + 1])[0, 0]
            regional = {}
            for name, members in reference.regions.items():
                eligible = [member for member in members
                            if reference.frames[match.reference_index].positions[member] is not None
                            and execution.frames[match.execution_index].positions[member] is not None]
                regional[name] = {"mean_raw_logit": float(logits[eligible].mean()) if eligible else None,
                                  "support_count": len(eligible),
                                  "declared_joint_count": len(members)}
            scores.append({"reference_source_frame_index": match.reference_source_index,
                           "execution_source_frame_index": match.execution_source_indices[0],
                           "reference_time_s": match.reference_time_s,
                           "execution_time_s": match.execution_time_s,
                           "joint_coverage": match.joint_coverage, "regions": regional})
    return trace, scores


def compare_learned_to_directory(pair_path: str | Path, model_dir: str | Path,
                                 training_config: str | Path, output_dir: str | Path) -> dict:
    out = Path(output_dir)
    if out.exists():
        raise FileExistsError(f"output exists: {out}")
    pair_config = load_config(pair_path)
    if pair_config.get("schema_version") != "phaselens.compare-pair.v1":
        raise ValueError("unsupported pair schema")
    model, card = load_frozen_model(model_dir, training_config)
    ref, ref_run, ref_sha, ref_video_sha, ref_mapping = _input_run(pair_config["reference_run"])
    exe, exe_run, exe_sha, exe_video_sha, exe_mapping = _input_run(pair_config["execution_run"])
    if (ref_video_sha != pair_config["expected_reference_video_sha256"] or
            exe_video_sha != pair_config["expected_execution_video_sha256"]):
        raise ValueError("video SHA differs from pinned pair")
    ref = replace(ref, video_asset_id=pair_config["reference_asset_alias"])
    exe = replace(exe, video_asset_id=pair_config["execution_asset_alias"])
    pair = PairSpec(pair_id=pair_config["pair_id"], task_id=pair_config["task_id"],
                    reference_asset_id=ref.video_asset_id, execution_asset_id=exe.video_asset_id,
                    reference_sequence_id=ref.sequence_id, execution_sequence_id=exe.sequence_id,
                    reference_interval_s=pair_config["reference_interval_s"],
                    execution_interval_s=pair_config["execution_interval_s"],
                    provenance={"data_role": pair_config["data_role"],
                                "source_group_id": pair_config["source_group_id"]})
    pair.validate_sequences(ref, exe)
    r = extract_features(ref, interval_s=pair.reference_interval_s)
    e = extract_features(exe, interval_s=pair.execution_interval_s)
    r = replace(r, indices=tuple(ref_mapping[i]["source_frame_index"] for i in r.indices))
    e = replace(e, indices=tuple(exe_mapping[i]["source_frame_index"] for i in e.indices))
    if pair_config["completion_review"] != "complete":
        status, reason = "insufficient_observation", "reviewed_incomplete_or_unreviewed_repetition"
        trace = None
        scores: list[dict] = []
        timing = None
    else:
        trace, scores = align_learned(r, e, model)
        status, reason = trace.status, trace.reason_code
        timing = timing_profile(r, e, trace) if status == "ok" else None
    alignment = AlignmentResult(
        f"alignment-{pair.pair_id}-learned-dtw", pair.pair_id, r.sequence_id, e.sequence_id,
        status, tuple((match.reference_time_s, match.execution_time_s) for match in trace.matches)
        if status == "ok" and trace else (), pair.reference_interval_s, pair.execution_interval_s,
        (reason,) if reason else (), method_id="learned-dtw",
        provenance={"model_role": "synthetic_generator_diagnostic_only",
                    "feedback_release": "blocked_uncalibrated_real_domain"})
    output = {"schema_version": "phaselens.learned-diagnostic.v1", "status": status,
              "pair_id": pair.pair_id, "feedback_release_status": "blocked_uncalibrated_real_domain",
              "research_test_eligible": False, "movement_events": [], "feedback": [],
              "raw_scores_are_probabilities": False, "reason_codes": [reason] if reason else [],
              "warning": "Synthetic-only weights on real P2 landmarks; path and logits are engineering diagnostics, not patient feedback."}
    out.mkdir(parents=True)
    _write(out / "pair.json", pair.to_dict())
    _write(out / "alignment.json", alignment.to_dict())
    _write(out / "comparison.json", output)
    _write(out / "raw-learned-scores.json", scores)
    _write(out / "timing.json", timing)
    _write(out / "trace.json", {"method": "learned-dtw", "matches": [asdict(item) for item in trace.matches],
                                "cost_matrix": trace.cost_matrix, "total_cost": trace.total_cost}
           if trace else None)
    _write(out / "metadata.json", {"model_sha256": card["weights_sha256"],
                                    "reference_pose_sha256": ref_sha, "execution_pose_sha256": exe_sha,
                                    "observation_run_ids": [ref_run.run_id, exe_run.run_id],
                                    "reference_video_sha256": ref_video_sha,
                                    "execution_video_sha256": exe_video_sha,
                                    "source_group_id": pair_config["source_group_id"],
                                    "coordinate_units": r.units, "timestamps": "original_source_seconds",
                                    "train_real_pairs": card["real_training_pairs"],
                                    "training_role": card["role"]})
    with (out / "frame-pairs.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("reference_source_frame_index", "execution_source_frame_index",
                         "reference_time_s", "execution_time_s"))
        for match in trace.matches if trace else ():
            writer.writerow((match.reference_source_index, match.execution_source_indices[0],
                             match.reference_time_s, match.execution_time_s))
    manifest = make_run_manifest(
        repo=Path.cwd(), config={"pair": pair_config, "training": load_config(training_config)},
        data_manifest=training_config, split_manifest=training_config,
        seed=int(load_config(training_config)["seed"]),
        input_artifacts=({"artifact_id": ref.sequence_id, "artifact_type": "pose_sequence"},
                         {"artifact_id": exe.sequence_id, "artifact_type": "pose_sequence"}),
        output_ids=(alignment.alignment_id,) if status == "ok" else (),
        semantic_output={"alignment": alignment.to_dict(), "comparison": output,
                         "scores": scores, "timing": timing}, status=status,
        reason_codes=(reason,) if reason else (), model_file=Path(model_dir) / "weights.pt",
        provenance={"training_role": card["role"], "feedback_release": "blocked"})
    save_run_manifest(manifest, out / "run-manifest.json")
    if status == "ok":
        _write(out / "success.json", {"file_sha256": {
            name: sha256_file(out / name) for name in
            ("pair.json", "alignment.json", "comparison.json", "raw-learned-scores.json",
             "timing.json", "trace.json", "metadata.json", "frame-pairs.csv")}})
    return {"status": status, "out": str(out), "run_id": manifest.run_id,
            "path_cells": len(trace.matches) if trace else 0,
            "feedback_release_status": output["feedback_release_status"],
            "model_sha256": card["weights_sha256"]}
