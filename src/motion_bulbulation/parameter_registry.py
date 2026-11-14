"""Named biomechanical quantities and their conventions for the supported models."""

from dataclasses import dataclass
from math import degrees

import numpy as np

from .features import _angle_degrees

REVISION = "semantic-joints-1"
MODEL_IDS = ("K1", "K2")


@dataclass(frozen=True)
class Parameter:
    unit: str
    status: str
    definition: str
    definition_pl: str
    reference_frame: str
    observation_joints: tuple[str, ...] = ()
    coordinate: str | None = None
    unavailable_reason: str | None = None


def _leg_parameters(side: str, short: str) -> dict[str, Parameter]:
    landmarks = tuple(f"{side}_{joint}" for joint in ("hip", "knee", "ankle"))
    polish_side = {"left": "lewego", "right": "prawego"}[side]
    return {
        f"{side}_knee_flexion": Parameter(
            "deg", "inferred",
            f"Positive flexion of the {side} native knee hinge, relative to its neutral coordinate",
            f"Dodatnie zgięcie {polish_side} kolana względem położenia zerowego współrzędnej modelu",
            "native femur-to-tibia joint coordinate", landmarks, f"knee_angle_{short}",
        ),
        f"{side}_knee_shape_angle": Parameter(
            "deg", "inferred",
            f"180 degrees minus the angle at the {side} knee between modeled hip and ankle centers",
            f"180 stopni minus kąt w środku {polish_side} kolana między środkami biodra i kostki modelu",
            "model joint centers in ground axes", landmarks, f"knee_angle_{short}",
        ),
        f"{side}_hip_flexion": Parameter(
            "deg", "inferred",
            f"Positive flexion of the {side} thigh relative to the modeled pelvis",
            f"Dodatnie zgięcie {polish_side} uda względem miednicy modelu",
            "native pelvis-to-femur joint coordinate", landmarks, f"hip_flexion_{short}",
            "pelvis_and_thigh_orientation_not_independently_observed",
        ),
        f"{side}_ankle_dorsiflexion": Parameter(
            "deg", "locked",
            f"Dorsiflexion of the {side} ankle in the native model",
            f"Zgięcie grzbietowe {polish_side} stawu skokowego w modelu",
            "native tibia-to-talus joint coordinate", coordinate=f"ankle_angle_{short}",
            unavailable_reason="ankle_coordinate_locked_during_fit",
        ),
        f"{side}_hip_rotation": Parameter(
            "deg", "locked",
            f"Axial rotation of the {side} thigh relative to the modeled pelvis",
            f"Rotacja osiowa {polish_side} uda względem miednicy modelu",
            "native pelvis-to-femur joint coordinate", coordinate=f"hip_rotation_{short}",
            unavailable_reason="hip_rotation_locked_during_fit",
        ),
    }


PARAMETERS = {
    **_leg_parameters("left", "l"),
    **_leg_parameters("right", "r"),
    "trunk_to_thigh_angle": Parameter(
        "deg", "unsupported", "Angular relationship of the trunk and thigh segments",
        "Wzajemne nachylenie segmentów tułowia i uda",
        "relative segment axes", unavailable_reason="segment_axes_not_independently_verified",
    ),
    "trunk_inclination": Parameter(
        "deg", "unsupported", "Inclination of the trunk relative to physical gravity",
        "Pochylenie tułowia względem kierunku grawitacji",
        "gravity frame", unavailable_reason="physical_gravity_axis_not_verified",
    ),
    "pelvis_height": Parameter(
        "m", "unsupported", "Height of the pelvis above the physical floor",
        "Wysokość miednicy nad podłożem",
        "calibrated floor frame", unavailable_reason="physical_floor_and_scale_not_calibrated",
    ),
}


def coordinate_name(model_id: str, parameter_id: str) -> str | None:
    if model_id not in MODEL_IDS:
        raise ValueError("S3 parameter registry does not define this model family")
    # Both pinned model families expose these names with the same conventions.
    return PARAMETERS[parameter_id].coordinate


def semantic_values(model_id: str, coordinates: dict, positions=None,
                    joint_names=None) -> dict[str, float]:
    """Compute modeled values; eligibility is assessed separately per frame."""
    result = {}
    for parameter_id, spec in PARAMETERS.items():
        coordinate = coordinate_name(model_id, parameter_id)
        if spec.status != "inferred" or coordinate not in coordinates:
            continue
        if parameter_id.endswith("_knee_shape_angle"):
            if positions is None or joint_names is None:
                continue
            names = list(joint_names)
            hip, knee, ankle = np.asarray(positions)[[names.index(name) for name in spec.observation_joints]]
            angle = _angle_degrees(hip - knee, ankle - knee)
            if angle is not None:
                result[parameter_id] = 180.0 - angle
        else:
            result[parameter_id] = degrees(coordinates[coordinate])
    return result


def proposal_groups(model_id: str, supported) -> tuple[tuple[str, ...], ...]:
    eligible = [coordinate_name(model_id, f"{side}_knee_flexion") for side in ("left", "right")
                if any(f"{side}_{parameter}" in supported for parameter in ("knee_flexion", "knee_shape_angle"))]
    singles = tuple((coordinate,) for coordinate in eligible)
    return singles + (tuple(eligible),) if len(eligible) == 2 else singles
