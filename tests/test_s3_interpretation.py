from math import degrees
from pathlib import Path

import pytest

from motion_bulbulation.opensim_model import MODEL_FILES, OpenSimModel, ensure_model
from motion_bulbulation.parameter_registry import PARAMETERS, proposal_groups, semantic_values


@pytest.fixture(params=["K1", "K2"])
def model(request):
    model_id = request.param
    path = Path("data/poc/models") / MODEL_FILES[model_id]
    if not path.is_file():
        pytest.skip(f"Pinned {model_id} model is not installed")
    asset = ensure_model(path, model_id)
    return model_id, OpenSimModel(path, expected_sha256=asset["sha256"], asset=asset)


def test_native_knee_flexion_is_distinct_from_joint_center_geometry(model):
    model_id, adapter = model
    realized = adapter.evaluate({"knee_angle_l": 1.0, "knee_angle_r": 0.5})
    semantic = semantic_values(model_id, realized["realized_coordinates"], realized["positions"], adapter.frames)
    assert semantic["left_knee_flexion"] == pytest.approx(degrees(1))
    assert semantic["right_knee_flexion"] == pytest.approx(degrees(0.5))
    assert 50 < semantic["left_knee_shape_angle"] < 60
    assert abs(semantic["left_knee_flexion"] - semantic["left_knee_shape_angle"]) > 0.1
    assert "left_ankle_dorsiflexion" not in semantic
    assert "trunk_inclination" not in semantic
    assert PARAMETERS["left_ankle_dorsiflexion"].status == "locked"
    assert PARAMETERS["trunk_inclination"].status == "unsupported"
    assert proposal_groups(model_id, {"left_knee_flexion", "right_knee_shape_angle"}) == (
        ("knee_angle_l",), ("knee_angle_r",), ("knee_angle_l", "knee_angle_r"),
    )
