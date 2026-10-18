"""Source-grouped procedural learning diagnostics; no third-party media."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class LearningPair:
    source_group: str
    split: str
    pair_index: int
    reference: np.ndarray  # (T, J, 2), arbitrary normalized units
    execution: np.ndarray
    reference_mask: np.ndarray  # (T, J), observed=1
    execution_mask: np.ndarray
    reference_times_s: np.ndarray
    execution_times_s: np.ndarray
    execution_phase: np.ndarray
    movement_label: np.ndarray  # (T, J), generator injection only
    local_deviation: bool
    tempo_exponent: float


def _source_curve(seed: int, source_index: int, phase: np.ndarray, joints: int) -> np.ndarray:
    rng = np.random.default_rng(seed + source_index * 101)
    base = np.stack((np.linspace(.18, .82, joints), np.linspace(.40, .72, joints)), axis=-1)
    base += rng.uniform(-.035, .035, size=(joints, 2))
    amplitudes = rng.uniform(.035, .16, size=(joints, 2)) * rng.choice((-1, 1), size=(joints, 2))
    second = rng.uniform(-.045, .045, size=(joints, 2))
    drift = rng.uniform(-.03, .03, size=(joints, 2))
    wave = np.sin(np.pi * phase[:, None, None])
    wave2 = np.sin(2 * np.pi * phase[:, None, None])
    return np.clip(base[None] + amplitudes[None] * wave + second[None] * wave2 +
                   drift[None] * phase[:, None, None], .02, .98).astype("float32")


def generate_pairs(config: dict) -> dict[str, list[LearningPair]]:
    if config.get("schema_version") != "phaselens.learning-config.v1":
        raise ValueError("unsupported learning configuration")
    if config.get("experiment_role") != "synthetic_generator_diagnostic_only":
        raise ValueError("current generator is only authorized for synthetic diagnostics")
    groups = config["source_groups"]
    if groups.get("locked_test") != 0 or groups["train"] < 1 or groups["validation"] < 1:
        raise ValueError("synthetic diagnostic needs train/validation source groups and no locked test")
    seed = int(config["seed"])
    count = int(config["samples_per_pair"])
    joints = int(config["joint_count"])
    if count < 9 or joints < 2:
        raise ValueError("diagnostic sequence or joint count too small")
    u = np.linspace(0, 1, count, dtype="float32")
    result: dict[str, list[LearningPair]] = {"train": [], "validation": []}
    for source_index in range(groups["train"] + groups["validation"]):
        split = "train" if source_index < groups["train"] else "validation"
        source_id = f"procedural-source-{source_index:04d}"
        for pair_index in range(config["pairs_per_source"]):
            rng = np.random.default_rng(seed * 1009 + source_index * 10007 + pair_index)
            exponent = float(rng.uniform(*config["augmentation"]["phase_exponent_range"]))
            duration = float(rng.uniform(*config["augmentation"]["duration_range_s"]))
            phase = np.power(u, exponent).astype("float32")
            reference = _source_curve(seed, source_index, u, joints)
            execution = _source_curve(seed, source_index, phase, joints)
            local = bool(rng.uniform() < config["augmentation"]["local_deviation_probability"])
            label = np.zeros((count, joints), dtype="float32")
            affected_joint = int(rng.integers(0, joints)) if local else -1
            if local:
                center = float(rng.uniform(.36, .68))
                width = float(rng.uniform(.09, .16))
                peak = float(rng.uniform(*config["augmentation"]["local_peak_displacement_range"]))
                strength = np.maximum(0.0, 1 - np.abs(phase - center) / width) ** 2
                execution[:, affected_joint, 0] += peak * strength
                label[:, affected_joint] = (strength >= .08).astype("float32")
            reference_mask = np.ones((count, joints), dtype="float32")
            execution_mask = np.ones((count, joints), dtype="float32")
            if rng.uniform() < config["augmentation"]["occlusion_probability"]:
                choices = [j for j in range(joints) if j != affected_joint]
                hidden_joint = int(rng.choice(choices))
                fraction = float(rng.uniform(config["augmentation"]["occlusion_min_fraction"],
                                             config["augmentation"]["occlusion_max_fraction"]))
                size = max(1, round(fraction * count))
                start = int(rng.integers(0, count - size + 1))
                execution_mask[start:start + size, hidden_joint] = 0
            execution = np.clip(execution, .0, 1.0)
            reference_times = u * 4.0
            execution_times = u * duration
            pair = LearningPair(source_id, split, pair_index, reference, execution,
                                reference_mask, execution_mask, reference_times, execution_times,
                                phase, label, local, exponent)
            result[split].append(pair)
    return result


def audit_pairs(groups: dict[str, list[LearningPair]]) -> dict:
    source_ids = {split: {pair.source_group for pair in pairs} for split, pairs in groups.items()}
    issues = []
    if source_ids.get("train", set()) & source_ids.get("validation", set()):
        issues.append("source_group_crosses_train_validation")
    for split, pairs in groups.items():
        for pair in pairs:
            if pair.split != split:
                issues.append(f"misfiled_pair:{pair.source_group}")
            if pair.local_deviation and not np.any(pair.movement_label * pair.execution_mask):
                issues.append(f"hidden_positive:{pair.source_group}:{pair.pair_index}")
            if not np.all(np.diff(pair.reference_times_s) > 0) or not np.all(
                np.diff(pair.execution_times_s) > 0
            ):
                issues.append(f"nonmonotone_time:{pair.source_group}:{pair.pair_index}")
    return {"ok": not issues, "issues": issues,
            "data_role": "procedural_synthetic_diagnostic_not_real_motion",
            "source_groups": {split: len(ids) for split, ids in source_ids.items()},
            "pairs": {split: len(pairs) for split, pairs in groups.items()},
            "local_positive_pairs": {split: sum(pair.local_deviation for pair in pairs)
                                     for split, pairs in groups.items()},
            "expert_labels": 0, "real_motion_pairs": 0,
            "locked_test_pairs": 0}


def pair_digest(pair: LearningPair) -> str:
    digest = hashlib.sha256()
    for item in (pair.reference, pair.execution, pair.reference_mask,
                 pair.execution_mask, pair.reference_times_s, pair.execution_times_s,
                 pair.execution_phase, pair.movement_label):
        digest.update(np.ascontiguousarray(item).tobytes())
    digest.update(json.dumps((pair.source_group, pair.split, pair.pair_index)).encode())
    return digest.hexdigest()
