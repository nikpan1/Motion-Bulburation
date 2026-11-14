"""Bounded S3 searches over native configurations of a frozen person model."""

import math

import numpy as np

from .validation import replay_coordinates


def _semantic_evaluator(adapter, semantic):
    if semantic is not None:
        return semantic
    from .parameter_registry import semantic_values

    def evaluate(coordinates, positions):
        return semantic_values(adapter.asset["id"], coordinates, positions, tuple(adapter.frames))

    return evaluate


def prepare_baseline(adapter, native: dict, *, saved_landmarks=None, semantic=None,
                     replay_tolerance: float = 1e-5) -> dict:
    """Replay the complete original configuration using the shared S2 baseline checks."""
    requested, normalization = replay_coordinates(adapter, native)
    forward = adapter.evaluate(requested)
    if not forward["constraints"]["passes"]:
        raise ValueError("Stored baseline fails its model constraints")
    positions = forward["positions"]
    if saved_landmarks is not None and not np.allclose(
        positions, saved_landmarks, atol=replay_tolerance, rtol=0
    ):
        raise ValueError("Baseline landmarks differ from the original reconstruction")
    coordinates = forward["realized_coordinates"]
    if any(abs(coordinates[name] - value) > replay_tolerance for name, value in requested.items()):
        raise ValueError("Baseline assembly altered an independent coordinate")
    return {
        "requested": requested, "native": coordinates, "landmarks": positions,
        "semantic": _semantic_evaluator(adapter, semantic)(coordinates, positions),
        "constraints": forward["constraints"], "normalization": normalization,
    }


def evaluate_change(adapter, native: dict, delta_rad: dict, *, semantic=None,
                    baseline=None, tolerance: float = 1e-5) -> dict:
    """Apply independent angular changes, checking native bounds, locks and couplings."""
    if baseline is None:
        try:
            baseline = prepare_baseline(adapter, native, semantic=semantic, replay_tolerance=tolerance)
        except (RuntimeError, ValueError) as exc:
            return {"status": "rejected", "reason": "baseline_replay_failed",
                    "detail": str(exc), "native_before": native, "delta_rad": delta_rad}
    evidence = {
        "native_before": baseline["native"], "landmarks_before": baseline["landmarks"],
        "semantic_before": baseline["semantic"], "constraints_before": baseline["constraints"],
        "baseline_normalization": baseline["normalization"], "delta_rad": delta_rad,
    }
    requested = dict(baseline["requested"])
    for name, delta in delta_rad.items():
        coordinate = adapter.coordinates.get(name)
        if coordinate is None or name in adapter.dependent or coordinate.getMotionType() == 2:
            return {**evidence, "status": "rejected", "reason": "unsupported_independent_coordinate",
                    "coordinate": name}
        if type(delta) not in (int, float) or not math.isfinite(delta):
            raise ValueError("Native correction requires finite angular changes in radians")
        if coordinate.getDefaultLocked():
            return {**evidence, "status": "rejected", "reason": "locked_coordinate", "coordinate": name}
        requested[name] += delta
        if not coordinate.getRangeMin() <= requested[name] <= coordinate.getRangeMax():
            return {**evidence, "status": "rejected", "reason": "coordinate_range_violation",
                    "coordinate": name, "requested": requested[name],
                    "range": [coordinate.getRangeMin(), coordinate.getRangeMax()]}
    if any(delta_rad.values()):
        try:
            forward = adapter.evaluate(requested)
        except (RuntimeError, ValueError) as exc:
            return {**evidence, "status": "rejected", "reason": "native_forward_failure", "detail": str(exc)}
        native_after, landmarks = forward["realized_coordinates"], forward["positions"]
        constraints = forward["constraints"]
        semantic_after = _semantic_evaluator(adapter, semantic)(native_after, landmarks)
    else:
        native_after, landmarks = baseline["native"], baseline["landmarks"]
        constraints, semantic_after = baseline["constraints"], baseline["semantic"]
    evidence.update(
        native_after=native_after, landmarks_after=landmarks, semantic_after=semantic_after,
        constraints=constraints,
        dependent_changes={name: native_after[name] - baseline["native"][name]
                           for name in sorted(adapter.dependent)},
    )
    if not constraints["passes"]:
        return {**evidence, "status": "rejected", "reason": "model_constraint_failure"}
    altered = [name for name, value in requested.items() if abs(native_after[name] - value) > tolerance]
    unintended = [name for name in altered if name not in delta_rad]
    if unintended:
        return {**evidence, "status": "rejected", "reason": "unrequested_independent_coordinate_change",
                "coordinates": unintended}
    if altered:
        return {**evidence, "status": "rejected", "reason": "requested_coordinate_not_realized",
                "coordinates": altered}
    return {**evidence, "status": "evaluated", "reason": "native_checks_passed"}
