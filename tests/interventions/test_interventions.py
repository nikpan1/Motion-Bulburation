import torch

from phaselens.config import load_config
from phaselens.interventions import intervention_diagnostic
from phaselens.learning import DualHeadEncoder
from phaselens.learning_data import generate_pairs


def test_unchanged_control_has_zero_effect_and_preserves_path():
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
    assert result["human_correction"] is False
