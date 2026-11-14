"""Reference-relative criteria and dimensionless S3 proposal scores."""

import math

import numpy as np

from .experiment_manifest import semantic_hash
from .s3_records import make_record, validate_record, validate_timing, verify_role

CRITERION_REVISION = "reference-objective-1"
TERMS = ("reference", "change", "roughness", "collateral")


def validate_criterion(policy: dict) -> None:
    scales = ("target_scale_deg", "change_scale_deg", "roughness_scale_deg_s",
              "collateral_scale_deg")
    positive = (*scales, "difference_tolerance_deg", "minimum_episode_duration_s",
                "improvement_margin")
    if not isinstance(policy, dict) or policy.get("revision") != CRITERION_REVISION:
        raise ValueError("Unsupported S3 criterion policy")
    if policy.keys() != {*positive, "revision", "minimum_episode_frames", "weights"}:
        raise ValueError("Unexpected or incomplete S3 criterion fields")
    if any(type(policy.get(key)) not in (int, float) or not math.isfinite(policy[key])
           or policy[key] <= 0 for key in positive):
        raise ValueError("S3 criterion limits and scales must be finite and positive")
    if policy["difference_tolerance_deg"] > 180:
        raise ValueError("S3 criterion tolerance exceeds 180 degrees")
    if type(policy.get("minimum_episode_frames")) is not int or policy["minimum_episode_frames"] < 3:
        raise ValueError("S3 criteria need at least three original frames")
    weights = policy.get("weights")
    if not isinstance(weights, dict) or set(weights) != set(TERMS) or any(
        type(weight) not in (int, float) or not math.isfinite(weight) or weight < 0
        for weight in weights.values()
    ) or weights["reference"] <= 0:
        raise ValueError("S3 objective requires finite, nonnegative weights and positive reference weight")


def degrees(values, unit: str) -> np.ndarray:
    """Convert supported finite angular observations to the objective's base unit."""
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or not array.size or not np.isfinite(array).all():
        raise ValueError("Criterion inputs must be supported finite angular samples")
    if unit == "deg":
        return array
    if unit == "rad":
        return np.rad2deg(array)
    raise ValueError("Criterion inputs require angular units")


def _monitor_constraints(episode: dict, tolerance: float, frames: int) -> dict:
    monitors = {}
    for parameter, item in episode.get("monitored", {}).items():
        query, reference = item["query_values"], item["reference_values"]
        if len(query) != frames or len(reference) != frames:
            raise ValueError("Monitored values must correspond to original episode frames")
        supported = [i for i, (q, r) in enumerate(zip(query, reference)) if q is not None and r is not None]
        if not supported or parameter == episode["parameter"]:
            continue
        query_deg = degrees([query[i] for i in supported], item.get("unit", "deg"))
        reference_deg = degrees([reference[i] for i in supported], item.get("unit", "deg"))
        monitors[parameter] = {
            str(i): {"query_deg": float(q), "reference_deg": float(r)}
            for i, q, r in zip(supported, query_deg, reference_deg) if abs(q - r) <= tolerance
        }
    return {key: values for key, values in monitors.items() if values}


def episode_criterion(episode: dict, policy: dict) -> dict:
    """Require supported reference and query values at the same native frames."""
    validate_criterion(policy)
    frames, times = episode["frame_indices"], episode["timestamps_s"]
    validate_timing({"frame_indices": frames, "timestamps_s": times})
    unit = episode.get("unit", episode.get("units", "deg"))
    query = degrees(episode["query_values"], unit)
    reference = degrees(episode["reference_values"], unit)
    if not (len(frames) == len(query) == len(reference)):
        raise ValueError("Criterion samples and original frame counts differ")
    if any(right != left + 1 for left, right in zip(frames, frames[1:])):
        raise ValueError("Criterion crosses a missing original frame")
    support = episode.get("support", [True] * len(frames))
    if support != [True] * len(frames):
        raise ValueError("Criterion requires explicit supported samples throughout the episode")
    if len(frames) < policy["minimum_episode_frames"] or (
        times[-1] - times[0] < policy["minimum_episode_duration_s"] - 1e-10
    ):
        raise ValueError("Criterion episode is shorter than the declared minimum")
    target = {
        "episode_id": episode.get("episode_id") or semantic_hash(episode)[:24],
        "parameter": episode["parameter"], "frame_indices": frames, "timestamps_s": times,
        "query_deg": query.tolist(), "reference_deg": reference.tolist(),
        "monitored": _monitor_constraints(episode, policy["difference_tolerance_deg"], len(frames)),
        "phase": episode.get("phase"),
    }
    return {**target, "criterion_id": semantic_hash(target)[:24]}


def build_criteria(deviations: dict, interpretation: dict, protocol: dict) -> dict:
    """Link eligible targets and explicit exclusions to their source records."""
    checksum = semantic_hash(protocol)
    validate_record(deviations, kind="deviations", protocol_sha256=checksum)
    validate_record(interpretation, kind="interpretation", protocol_sha256=checksum)
    verify_role(deviations, "query", interpretation, "input")
    eligible, excluded = [], []
    for episode in deviations["payload"].get("episodes", []):
        try:
            eligible.append(episode_criterion(episode, protocol["criterion"]))
        except ValueError as exc:
            excluded.append({"episode_id": episode.get("episode_id"), "parameter": episode["parameter"],
                             "reason": "invalid_criterion", "detail": str(exc)})
    return make_record(
        "criteria", protocol, identities=deviations["identities"], timing=deviations["timing"],
        sources={**deviations["sources"], "deviations": semantic_hash(deviations),
                 "interpretation": semantic_hash(interpretation)},
        units={"angles": "deg", "time": "s", "score": "dimensionless"},
        payload={"eligible": eligible, "excluded": excluded, "policy": protocol["criterion"]},
        status="ok" if eligible else "withheld",
        reasons=[] if eligible else ["no_eligible_reference_criteria"],
    )


def objective(criterion: dict, achieved_deg: list[float], delta_rad: dict, times_s: list[float],
              monitored_after: dict, policy: dict) -> dict:
    """Score a native change profile and its forward-model effects."""
    achieved = degrees(achieved_deg, "deg")
    target_error = achieved - np.asarray(criterion["reference_deg"], dtype=float)
    if achieved.shape != (len(criterion["frame_indices"]),):
        raise ValueError("Predicted effects must correspond to all criterion frames")
    times = np.asarray(times_s, dtype=float)
    if times.ndim != 1 or len(times) < 2 or not np.isfinite(times).all() or (np.diff(times) <= 0).any():
        raise ValueError("Objective change trajectory requires increasing original times")
    change = roughness = 0.0
    if delta_rad:
        changes = np.stack([degrees(values, "rad") for values in delta_rad.values()])
        if changes.shape[1] != len(times):
            raise ValueError("Objective change values and original times differ")
        rates = np.diff(changes, axis=1) / np.diff(times)
        change = float(np.mean(np.sum((changes / policy["change_scale_deg"]) ** 2, axis=0)))
        roughness = float(np.mean(np.sum((rates / policy["roughness_scale_deg_s"]) ** 2, axis=0)))
    deterioration = []
    for parameter, samples in criterion["monitored"].items():
        for index, observed in samples.items():
            before, target = observed["query_deg"], observed["reference_deg"]
            after = monitored_after[parameter][int(index)]
            if not math.isfinite(after):
                raise ValueError("Missing an evaluated monitored parameter")
            deterioration.append(max(0.0, abs(after - target) - abs(before - target)))
    collateral = float(np.mean((np.asarray(deterioration) / policy["collateral_scale_deg"]) ** 2)) if deterioration else 0.0
    terms = {
        "reference": float(np.mean((target_error / policy["target_scale_deg"]) ** 2)),
        "change": change, "roughness": roughness, "collateral": collateral,
    }
    return {"terms": terms, "total": sum(terms[key] * policy["weights"][key] for key in TERMS)}
