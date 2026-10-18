import json
import math
import shutil

import pytest
import torch

from phaselens.config import load_config
from phaselens.interventions import _feature, intervention_diagnostic
from phaselens.learned_inference import align_learned, load_frozen_model
from phaselens.learning import DualHeadEncoder
from phaselens.learning_data import generate_pairs


def test_learned_alignment_preserves_source_indices_and_masks():
    config = load_config("configs/training/dual-head-synthetic.json")
    pair = generate_pairs(config)["validation"][0]
    torch.manual_seed(7)
    model = DualHeadEncoder(**{key: config["model"][key]
                               for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    reference = _feature(pair, "reference")
    execution = _feature(pair, "execution")
    trace, scores = align_learned(reference, execution, model)
    assert trace.matches[0].reference_source_index == reference.indices[0]
    assert trace.matches[-1].execution_source_indices == (execution.indices[-1],)
    assert len(scores) == len(trace.matches)
    assert all(math.isfinite(row["reference_time_s"]) for row in scores)
    assert all(not row["regions"][name]["support_count"] or
               row["regions"][name]["mean_raw_logit"] is not None
               for row in scores for name in row["regions"])


def test_intervention_unchanged_control_has_zero_effect():
    config = load_config("configs/training/dual-head-synthetic.json")
    pair = next(p for p in generate_pairs(config)["validation"] if p.local_deviation)
    torch.manual_seed(11)
    model = DualHeadEncoder(**{key: config["model"][key]
                               for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    result = intervention_diagnostic(model, pair)
    assert result["status"] == "synthetic_model_diagnostic_only"
    assert result["unchanged_control"]["fixed_path_target_raw_logit"] == result["baseline_target_raw_logit"]
    assert result["unchanged_control"]["path_cell_jaccard"] == 1
    assert result["raw_logits_are_probabilities"] is False


def test_frozen_model_rejects_tampered_weights(tmp_path):
    source = "configs/training/dual-head-synthetic.json"
    config = load_config(source)
    model = DualHeadEncoder(**{key: config["model"][key]
                               for key in ("joint_hidden", "temporal_hidden", "token_dim")})
    root = tmp_path / "model"
    root.mkdir()
    torch.save(model.state_dict(), root / "weights.pt")
    import phaselens.reproducibility as reproducibility
    shutil.copyfile(source, tmp_path / "config.json")
    card = {"role": "synthetic_generator_diagnostic_only", "real_training_pairs": 0,
            "weights_sha256": reproducibility.sha256_file(root / "weights.pt"),
            "config_sha256": reproducibility.sha256_file(tmp_path / "config.json")}
    (root / "model-card.json").write_text(json.dumps(card))
    load_frozen_model(root, tmp_path / "config.json")
    with (root / "weights.pt").open("ab") as stream:
        stream.write(b"tampered")
    with pytest.raises(ValueError, match="weight hash mismatch"):
        load_frozen_model(root, tmp_path / "config.json")
