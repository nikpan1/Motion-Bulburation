"""Small shared-joint dual-head model and synthetic-only diagnostic training."""

from __future__ import annotations

import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from phaselens.config import load_config
from phaselens.learning_data import LearningPair, audit_pairs, generate_pairs, pair_digest
from phaselens.reproducibility import make_run_manifest, save_run_manifest, sha256_file


class DualHeadEncoder(nn.Module):
    """Variable-joint input, phase-invariant target and local movement tokens."""

    def __init__(self, *, joint_hidden: int = 24, temporal_hidden: int = 32,
                 token_dim: int = 16):
        super().__init__()
        self.joint = nn.Sequential(nn.Linear(3, joint_hidden), nn.ReLU(),
                                   nn.Linear(joint_hidden, joint_hidden), nn.ReLU())
        self.temporal = nn.Sequential(nn.Conv1d(joint_hidden, temporal_hidden, 5, padding=2),
                                      nn.ReLU(), nn.Conv1d(temporal_hidden, temporal_hidden, 3,
                                                           padding=1), nn.ReLU())
        self.phase = nn.Linear(temporal_hidden, token_dim)
        self.movement = nn.Linear(joint_hidden, token_dim)
        self.scorer = nn.Sequential(nn.Linear(3 * token_dim, joint_hidden), nn.ReLU(),
                                    nn.Linear(joint_hidden, 1))

    def forward(self, poses: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        if poses.ndim != 4 or poses.shape[-1] != 3:
            raise ValueError("expected (batch,time,joints,3) positions plus observation mask")
        mask = poses[..., 2:3]
        joint = self.joint(torch.cat((poses[..., :2] * mask, mask), dim=-1)) * mask
        pooled = joint.sum(dim=2) / mask.sum(dim=2).clamp_min(1)
        temporal = self.temporal(pooled.transpose(1, 2)).transpose(1, 2)
        phase = F.normalize(self.phase(temporal), dim=-1)
        movement = self.movement(joint) * mask
        return phase, movement

    def movement_logits(self, reference: torch.Tensor, execution: torch.Tensor) -> torch.Tensor:
        if reference.shape != execution.shape:
            raise ValueError("aligned movement tokens must share shape")
        return self.scorer(torch.cat((reference, execution,
                                      torch.abs(reference - execution)), dim=-1)).squeeze(-1)


def encode_pair(pair: LearningPair, role: str) -> torch.Tensor:
    position = pair.reference if role == "reference" else pair.execution
    mask = pair.reference_mask if role == "reference" else pair.execution_mask
    values = np.concatenate((position * mask[..., None], mask[..., None]), axis=-1)
    return torch.from_numpy(values.astype("float32")).unsqueeze(0)


def _aligned_reference_tokens(tokens: torch.Tensor, phase: torch.Tensor) -> torch.Tensor:
    count = tokens.shape[1]
    where = phase.clamp(0, 1) * (count - 1)
    left = where.floor().long()
    right = (left + 1).clamp(max=count - 1)
    blend = (where - left).view(1, -1, 1, 1)
    return tokens[:, left] * (1 - blend) + tokens[:, right] * blend


def pair_losses(model: DualHeadEncoder, pair: LearningPair, *, temperature: float,
                positive_weight: float) -> tuple[torch.Tensor, torch.Tensor, dict]:
    r_phase, r_move = model(encode_pair(pair, "reference"))
    e_phase, e_move = model(encode_pair(pair, "execution"))
    similarities = r_phase[0] @ e_phase[0].T / temperature
    phase = torch.from_numpy(pair.execution_phase.astype("float32"))
    reference_grid = torch.linspace(0, 1, len(pair.reference_times_s))
    exec_targets = torch.argmin(torch.abs(reference_grid[:, None] - phase[None, :]), dim=0)
    ref_targets = torch.argmin(torch.abs(phase[:, None] - reference_grid[None, :]), dim=0)
    phase_loss = (F.cross_entropy(similarities, ref_targets) +
                  F.cross_entropy(similarities.T, exec_targets)) / 2
    reference_at_execution = _aligned_reference_tokens(r_move, phase)
    logits = model.movement_logits(reference_at_execution, e_move)[0]
    target = torch.from_numpy(pair.movement_label)
    support = torch.from_numpy(pair.execution_mask)
    bce = F.binary_cross_entropy_with_logits(
        logits, target, reduction="none", pos_weight=torch.tensor(positive_weight))
    movement_loss = (bce * support).sum() / support.sum().clamp_min(1)
    selected = torch.argmax(similarities.T, dim=1)
    predicted_seconds = torch.from_numpy(pair.reference_times_s).float()[selected]
    oracle_seconds = phase * float(pair.reference_times_s[-1])
    phase_mae = torch.mean(torch.abs(predicted_seconds - oracle_seconds))
    with torch.no_grad():
        present = support > 0
        positive = (target > 0) & present
        negative = (target == 0) & present
        mean_positive = torch.sigmoid(logits[positive]).mean().item() if positive.any() else None
        mean_negative = torch.sigmoid(logits[negative]).mean().item() if negative.any() else None
    return phase_loss, movement_loss, {"phase_mae_s": phase_mae.item(),
                                       "positive_score_mean": mean_positive,
                                       "negative_score_mean": mean_negative,
                                       "phase_token_std": r_phase[0].std(dim=0).mean().item()}


def evaluate_model(model: DualHeadEncoder, pairs: list[LearningPair], config: dict) -> dict:
    model.eval()
    observations = []
    with torch.no_grad():
        for pair in pairs:
            phase_loss, movement_loss, metric = pair_losses(
                model, pair, temperature=config["model"]["phase_temperature"],
                positive_weight=config["optimization"]["positive_weight"])
            observations.append({"phase_loss": phase_loss.item(),
                                 "movement_bce": movement_loss.item(), **metric})
    return {"pairs": len(pairs),
            "phase_mae_s": float(np.mean([row["phase_mae_s"] for row in observations])),
            "phase_loss": float(np.mean([row["phase_loss"] for row in observations])),
            "movement_bce": float(np.mean([row["movement_bce"] for row in observations])),
            "phase_token_std": float(np.mean([row["phase_token_std"] for row in observations])),
            "positive_score_mean": float(np.mean([row["positive_score_mean"] for row in observations
                                                    if row["positive_score_mean"] is not None])),
            "negative_score_mean": float(np.mean([row["negative_score_mean"] for row in observations
                                                    if row["negative_score_mean"] is not None]))}


def train_synthetic(config_path: str | Path, output_dir: str | Path,
                    *, model_seed: int | None = None) -> dict:
    config = load_config(config_path)
    if config.get("experiment_role") != "synthetic_generator_diagnostic_only":
        raise ValueError("real training is disabled until data rights and independent splits are documented")
    output = Path(output_dir)
    if output.exists():
        raise FileExistsError(f"training output already exists: {output}")
    output.mkdir(parents=True)
    torch.set_num_threads(min(2, torch.get_num_threads()))
    seed = int(config["seed"] if model_seed is None else model_seed)
    if seed < 0:
        raise ValueError("model seed must be nonnegative")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    groups = generate_pairs(config)
    audit = audit_pairs(groups)
    if not audit["ok"]:
        raise ValueError(f"procedural source split failed: {audit['issues']}")
    (output / "data-audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    digests = {split: {f"{pair.source_group}/{pair.pair_index}": pair_digest(pair)
                       for pair in pairs} for split, pairs in groups.items()}
    (output / "pair-digests.json").write_text(json.dumps(digests, indent=2, sort_keys=True) + "\n")
    model = DualHeadEncoder(**{key: config["model"][key]
                                for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    parameter_count = sum(item.numel() for item in model.parameters())
    if parameter_count > config["model"]["max_parameters"]:
        raise ValueError("model exceeds declared parameter budget")
    optimizer = torch.optim.Adam(model.parameters(), lr=config["optimization"]["learning_rate"])
    untrained = evaluate_model(model, groups["validation"], config)
    history = []
    best_key = (math.inf, math.inf)
    best_epoch = 0
    patience = 0
    for epoch in range(1, config["optimization"]["epochs"] + 1):
        model.train()
        indices = list(range(len(groups["train"])))
        random.shuffle(indices)
        training_losses = []
        for index in indices:
            pair = groups["train"][index]
            optimizer.zero_grad(set_to_none=True)
            phase_loss, movement_loss, _ = pair_losses(
                model, pair, temperature=config["model"]["phase_temperature"],
                positive_weight=config["optimization"]["positive_weight"])
            loss = (phase_loss * config["optimization"]["phase_loss_weight"] +
                    movement_loss * config["optimization"]["movement_loss_weight"])
            if not torch.isfinite(loss):
                raise FloatingPointError("non-finite training loss")
            loss.backward()
            gradient = torch.nn.utils.clip_grad_norm_(model.parameters(),
                                                     config["optimization"]["gradient_clip_norm"])
            if not torch.isfinite(gradient):
                raise FloatingPointError("non-finite gradient")
            optimizer.step()
            training_losses.append(loss.item())
        validation = evaluate_model(model, groups["validation"], config)
        history.append({"epoch": epoch, "train_loss": float(np.mean(training_losses)),
                        "validation": validation})
        key = (validation["phase_mae_s"], validation["movement_bce"])
        if key < best_key:
            best_key, best_epoch, patience = key, epoch, 0
            torch.save(model.state_dict(), output / "weights.pt")
        else:
            patience += 1
            if patience >= config["optimization"]["patience"]:
                break
    # Safely reload only state tensors, then measure the declared frozen slice.
    reloaded = DualHeadEncoder(**{key: config["model"][key]
                                  for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    reloaded.load_state_dict(torch.load(output / "weights.pt", map_location="cpu", weights_only=True))
    best_validation = evaluate_model(reloaded, groups["validation"], config)
    (output / "history.json").write_text(json.dumps(history, indent=2) + "\n")
    card = {"schema_version": "phaselens.synthetic-learning-card.v1",
            "role": "synthetic_generator_diagnostic_only", "research_test_eligible": False,
            "real_training_pairs": 0, "expert_labels": 0, "parameter_count": parameter_count,
            "torch_version": torch.__version__, "seed": seed,
            "data_seed": config["seed"],
            "source_audit": audit, "untrained_validation": untrained,
            "best_validation": best_validation, "best_epoch": best_epoch,
            "weights_sha256": sha256_file(output / "weights.pt"),
            "config_sha256": sha256_file(config_path),
            "warning": "The generator repeats a procedural family; validation is synthetic and not clinical or cross-exercise evidence."}
    (output / "model-card.json").write_text(json.dumps(card, indent=2, sort_keys=True) + "\n")
    manifest = make_run_manifest(
        repo=Path.cwd(), config=config, data_manifest=config_path, split_manifest=config_path,
        seed=seed, input_artifacts=({"artifact_id": "procedural-synthetic-sources",
                                     "artifact_type": "synthetic_generator"},),
        output_ids=("synthetic-dual-head-weights",), semantic_output=card,
        status="ok", model_file=output / "weights.pt",
        provenance={"experiment_role": "synthetic_generator_diagnostic_only",
                    "data_seed": str(config["seed"]), "model_seed": str(seed),
                    "real_training_pairs": "0", "research_test_eligible": "false"})
    save_run_manifest(manifest, output / "run-manifest.json")
    return {"out": str(output), "status": "ok", "best_epoch": best_epoch,
            "weights_sha256": card["weights_sha256"], "parameter_count": parameter_count,
            "untrained_phase_mae_s": untrained["phase_mae_s"],
            "validation_phase_mae_s": best_validation["phase_mae_s"],
            "validation_movement_bce": best_validation["movement_bce"],
            "research_test_eligible": False}
