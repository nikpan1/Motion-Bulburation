import json
from pathlib import Path

import numpy as np
import torch

from phaselens.learning import DualHeadEncoder, encode_pair, pair_losses
from phaselens.learning_data import audit_pairs, generate_pairs, pair_digest


CONFIG = json.loads((Path(__file__).resolve().parents[2] / "configs/training/dual-head-synthetic.json")
                    .read_text())


def test_procedural_pairs_are_source_disjoint_and_repeatable() -> None:
    first = generate_pairs(CONFIG)
    second = generate_pairs(CONFIG)
    report = audit_pairs(first)
    assert report["ok"]
    assert report["real_motion_pairs"] == report["expert_labels"] == 0
    assert report["source_groups"] == {"train": 12, "validation": 4}
    assert {p.source_group for p in first["train"]}.isdisjoint(
        {p.source_group for p in first["validation"]})
    assert pair_digest(first["train"][0]) == pair_digest(second["train"][0])
    assert any(np.any(p.movement_label) for p in first["validation"])


def test_phase_and_movement_loss_have_finite_gradients_with_missing_joint() -> None:
    pairs = generate_pairs(CONFIG)["train"]
    pair = next(p for p in pairs if np.any(p.execution_mask == 0))
    model = DualHeadEncoder()
    phase, movement, metrics = pair_losses(model, pair, temperature=.12, positive_weight=5)
    (phase + movement).backward()
    assert np.isfinite(metrics["phase_mae_s"])
    assert metrics["phase_token_std"] > 0
    assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)
    masked = encode_pair(pair, "execution")
    assert torch.all(masked[..., :2][masked[..., 2] == 0] == 0)
