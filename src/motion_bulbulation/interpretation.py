"""Interpret independent native fits at their original observation times."""

from importlib.metadata import version
from pathlib import Path

import numpy as np

from .comparison import person_model_identity, verify_reconstruction
from .data_audit import digest
from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .normalized_ik import RULES as NORMALIZED_RULES, SCOPE, load_normalized_person
from .normalized_ik import model_positions, points as normalized_points, verify_normalized
from .opensim_ik import REVISION as FIT_REVISION, SOLVER_OPTIONS, _points, load_person_model, solve_native
from .parameter_registry import PARAMETERS, REVISION, coordinate_name, semantic_values
from .s3_alignment import observation_identity
from .s3_protocol import read_json
from .s3_records import identity, make_record
from .validation import POLICY as REPLAY_POLICY, replay_coordinates


def load_interpretation_model(person_dir: Path, route: str):
    if route == "P1":
        return load_person_model(person_dir)
    if route == "P2":
        return load_normalized_person(person_dir)
    raise ValueError(f"Unsupported S3 interpretation route: {route}")


def load_cached_fit(directory: Path, observation: MovementRecord, person_dir: Path) -> tuple[MovementRecord, dict]:
    """Read a cached fit only when its complete descriptor and file digests match."""
    source = observation_identity(observation)
    person = person_model_identity(person_dir)
    expected = {
        "observation_sha256": source["observation_sha256"],
        "person_model_sha256": person["person_model_sha256"],
        "software": {name: version(name) for name in ("opensim", "numpy")},
    }
    if source["route"] == "P2":
        expected["rules"] = NORMALIZED_RULES
    else:
        expected.update(model_sha256=person["scaled_model_sha256"], revision=FIT_REVISION,
                        solver_options=SOLVER_OPTIONS)
    cache = read_json(directory / "cache.json")
    names = {"reconstruction.json", "features.json", "diagnostics.json"}
    if (cache.get("descriptor") != expected or directory.name != semantic_hash(expected)
            or set(cache["checksums"]) != names
            or any(digest(directory / name) != cache["checksums"][name] for name in names)):
        raise ValueError("Cached native fit identity or checksum mismatch")
    reconstruction = MovementRecord.load(directory / "reconstruction.json")
    verify = verify_normalized if source["route"] == "P2" else verify_reconstruction
    verify(observation, reconstruction, person)
    return reconstruction, read_json(directory / "diagnostics.json")


def forward_native(adapter, native_coordinates: dict) -> dict:
    independent, normalization = replay_coordinates(adapter, native_coordinates)
    result = adapter.evaluate(independent)
    if (not result["constraints"]["passes"]
            or any(abs(result["realized_coordinates"][name] - value) > REPLAY_POLICY["native_boundary_tolerance"]
                   for name, value in native_coordinates.items())):
        raise ValueError("Native replay altered coordinates or violated constraints")
    return {**result, "baseline_normalizations": normalization}


def _validate_diagnostics(diagnostics: dict, reconstruction: MovementRecord, person: dict,
                          residual_key: str) -> np.ndarray:
    n = len(reconstruction.frame_indices)
    if (diagnostics.get("case_id") != reconstruction.source["id"] or diagnostics.get("frames") != n
            or diagnostics.get("accepted_frames") != int(reconstruction.valid.all(axis=1).sum())
            or diagnostics.get("person_model_sha256") != person["semantic_sha256"]
            or diagnostics.get("scaled_model_sha256") != person["model_sha256"]
            or diagnostics.get("statuses") != reconstruction.extras["fit_status"]
            or diagnostics.get("transform") != reconstruction.metadata.get("transform")
            or len(diagnostics.get("constraint_reports", [])) != n
            or diagnostics.get("native_coordinates", reconstruction.extras["native_coordinates"])
            != reconstruction.extras["native_coordinates"]):
        raise ValueError("Fit diagnostics differ from the saved native reconstruction")
    residuals = np.asarray(diagnostics[residual_key], dtype=float)
    if residuals.shape != reconstruction.valid.shape or np.any(residuals < 0) or np.isinf(residuals).any():
        raise ValueError("Fit diagnostics must identify nonnegative residuals for original landmarks")
    return residuals


def _quality_policy(protocol, route, model):
    policy = (protocol.get("quality") or {}).get("routes", {}).get(f"{route}/{model}")
    if policy is None:
        return None
    for field in ("maximum_marker_rms", "perturbation", "initialization_deg", "maximum_parameter_delta_deg"):
        value = policy.get(field)
        if type(value) not in (int, float) or not np.isfinite(value) or value <= 0:
            raise ValueError(f"Invalid S3 parameter quality limit: {field}")
    return policy


def _stability_inputs(observation, reconstruction, valid, route):
    transform = reconstruction.metadata["transform"]
    if route == "P2":
        points, fully_observed = normalized_points(observation)
        points = points / reconstruction.metadata["input_calibration_thigh_length"]
        center = transform["model_hip_center_normalized_units"]
    else:
        points, fully_observed = _points(observation)
        center = transform["model_hip_center_m"]
    rotation = np.asarray(transform["input_to_model_rotation"], dtype=float)
    origins = np.asarray(transform["input_hip_centers"], dtype=float)
    transformed = (points - origins[:, None, :]) @ rotation + np.asarray(center, dtype=float)
    if (not np.allclose(rotation.T @ rotation, np.eye(3), rtol=0, atol=1e-8)
            or np.linalg.det(rotation) <= 0 or not np.isfinite(transformed[valid]).all()
            or not fully_observed[valid].all()):
        raise ValueError("Saved fit transform or observation visibility is inconsistent with accepted frames")
    return transformed


def _alternate_initialization(adapter, degrees):
    result = {}
    for name in ("knee_angle_l", "knee_angle_r", "hip_flexion_l", "hip_flexion_r"):
        if name not in adapter.coordinates or name in adapter.dependent:
            continue
        coordinate = adapter.coordinates[name]
        if coordinate.getDefaultLocked():
            continue
        base = coordinate.getDefaultValue()
        for shift in (np.radians(degrees), -np.radians(degrees)):
            target = base + shift
            if coordinate.getRangeMin() <= target <= coordinate.getRangeMax():
                result[name] = float(target)
                break
    return result


def _stability_trials(observation, reconstruction, adapter, route, model_id, valid, policy, joint_names):
    if not valid.any() or policy is None:
        return {}, {}, {}
    transformed = _stability_inputs(observation, reconstruction, valid, route)
    # Each landmark receives a deterministic offset of exactly the declared length.
    marker = np.arange(len(joint_names))[:, None]
    axis = np.arange(3)
    pattern = np.where((marker + axis) % 2 == 0, 1.0, -1.0) * np.where(axis == 1, 2.0, 1.0)
    perturbation = policy["perturbation"] * pattern / np.linalg.norm(pattern, axis=1, keepdims=True)
    alternate = _alternate_initialization(adapter, policy["initialization_deg"])
    trials = {}
    specs = [("positive_observation_offset", transformed + perturbation, None),
             ("negative_observation_offset", transformed - perturbation, None)]
    if alternate:
        specs.append(("alternate_initialization", transformed, alternate))
    trial_status = {}
    for label, points, initial in specs:
        result = solve_native(adapter, points, observation.timestamps_s, valid,
                              maximum_rms=policy["maximum_marker_rms"], initial_coordinates=initial)
        trials[label] = [
            semantic_values(model_id, coords, pos, joint_names) if accepted else {}
            for coords, pos, accepted in zip(result["coordinates"], result["positions"], result["accepted"])
        ]
        trial_status[label] = result["statuses"]
    return trials, alternate, trial_status


def _stable_value(parameter_id, base, trial_values, maximum_delta):
    if any(parameter_id not in trial for trial in trial_values) or len(trial_values) != 3:
        return None, "stability_trial_unavailable"
    delta = max(abs(values[parameter_id] - base) for values in trial_values)
    return delta, "parameter_unstable_under_declared_trials" if delta > maximum_delta else ""


def _parameters(model_id, person, adapter, values, frame_reasons, residual_rms, trials, policy):
    parameters = {}
    max_deltas = {}
    for parameter_id, definition in PARAMETERS.items():
        coordinate = coordinate_name(model_id, parameter_id)
        unavailable = definition.unavailable_reason
        if not unavailable and (coordinate not in adapter.coordinates or person["locks"][coordinate]
                                or coordinate in adapter.dependent):
            unavailable = "native_coordinate_missing_locked_or_dependent"
        reasons, deltas, supported_values = [], [], []
        for row, (value, fit_reason, rms) in enumerate(zip(values, frame_reasons, residual_rms)):
            delta = None
            reason = unavailable or fit_reason
            base = value.get(parameter_id)
            if not reason:
                if base is None:
                    reason = "undefined_model_parameter"
                elif policy is None:
                    reason = "parameter_stability_policy_missing"
                elif rms is None or rms > policy["maximum_marker_rms"]:
                    reason = "fit_residual_threshold_exceeded"
                else:
                    delta, reason = _stable_value(
                        parameter_id, base, [trial[row] for trial in trials.values()],
                        policy["maximum_parameter_delta_deg"],
                    )
            reasons.append(reason)
            deltas.append(delta)
            supported_values.append(None if reason else base)
        parameters[parameter_id] = {
            "unit": definition.unit, "valid": [not reason for reason in reasons], "reasons": reasons,
            "values": supported_values, "classification": definition.status, "native_coordinate": coordinate,
        }
        max_deltas[parameter_id] = deltas
    return parameters, max_deltas


def interpret(observation: MovementRecord, reconstruction: MovementRecord, diagnostics: dict,
              person_dir: Path, protocol: dict) -> dict:
    source = observation_identity(observation)
    route = source["route"]
    person, adapter = load_interpretation_model(person_dir, route)
    model_id = person["descriptor"]["base_asset"]["id"]
    provenance = person_model_identity(person_dir)
    normalized = route == "P2"
    verify = verify_normalized if normalized else verify_reconstruction
    verify(observation, reconstruction, provenance)
    joint_names = list(adapter.frames)
    if tuple(joint_names) != reconstruction.joint_names:
        raise ValueError("Saved reconstruction landmark mapping differs from the native model")
    units = "model_normalized" if normalized else "m"
    residual_key = "residuals_normalized_units" if normalized else "residuals_m"
    residuals = _validate_diagnostics(diagnostics, reconstruction, person, residual_key)
    n = len(observation.frame_indices)
    native = reconstruction.extras["native_coordinates"]
    if len(native) != n:
        raise ValueError("Native coordinates must follow the original frame grid")
    positions = [None] * n
    values = [{} for _ in range(n)]
    replay_errors = [None] * n
    frame_reasons = list(reconstruction.extras["fit_status"])
    tolerance = (protocol.get("quality") or {}).get("replay_tolerance", {}).get(
        units, REPLAY_POLICY["position_replay_tolerance_m"])
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Native replay tolerance must be finite and positive")
    compared_positions = reconstruction.positions
    if normalized and reconstruction.valid.any():
        compared_positions = model_positions(reconstruction)
    coordinates = [None] * n
    for row in np.flatnonzero(reconstruction.valid.all(axis=1)):
        report = diagnostics["constraint_reports"][row]
        if not isinstance(report, dict) or report.get("passes") is not True or not np.isfinite(residuals[row]).all():
            raise ValueError("Accepted fit lacks original constraint or residual evidence")
        replay = forward_native(adapter, native[row])
        replay_errors[row] = float(np.linalg.norm(np.asarray(replay["positions"]) - compared_positions[row],
                                                 axis=1).max())
        if replay_errors[row] > tolerance:
            raise ValueError(f"Native replay landmark error exceeds tolerance at frame {observation.frame_indices[row]}")
        positions[row] = replay["positions"]
        coordinates[row] = native[row]
        values[row] = semantic_values(model_id, replay["realized_coordinates"], positions[row], joint_names)
        frame_reasons[row] = ""

    quality = _quality_policy(protocol, route, model_id)
    residual_rms = [float(np.sqrt(np.mean(row ** 2))) if np.isfinite(row).all() else None for row in residuals]
    eligible = reconstruction.valid.all(axis=1)
    trials, initialization, trial_status = _stability_trials(
        observation, reconstruction, adapter, route, model_id, eligible, quality, joint_names,
    )
    parameters, max_deltas = _parameters(model_id, person, adapter, values, frame_reasons, residual_rms, trials, quality)
    timing = {"frame_indices": observation.frame_indices.tolist(), "timestamps_s": observation.timestamps_s.tolist()}
    source = identity(source["case_id"], source["person_id"], route, source["observation_sha256"],
                      model=model_id, model_sha256=person["semantic_sha256"])
    coordinate_units = {name: units if coordinate.getMotionType() == 2 else "rad"
                        for name, coordinate in adapter.coordinates.items()}
    valid_fit = any(position is not None for position in positions)
    return make_record(
        "interpretation", protocol, identities={"input": source}, timing={"input": timing},
        sources={"observation": source["observation_sha256"], "reconstruction": semantic_hash(reconstruction.to_dict()),
                 "fit_diagnostics": semantic_hash(diagnostics), "scaled_model": person["model_sha256"]},
        units={"angles": "deg", "landmarks": units}, status="ok" if valid_fit else "unavailable",
        reasons=[] if valid_fit else ["no_reproducible_model_frames"],
        payload={
            "registry_revision": REVISION, "parameters": parameters, "joint_names": joint_names,
            "coordinate_units": coordinate_units, "native_coordinates": coordinates, "positions": positions,
            "person_model": {"directory": str(person_dir.resolve()), "model_id": model_id,
                             "person_model_sha256": person["semantic_sha256"],
                             "scaled_model_sha256": person["model_sha256"],
                             "scope": SCOPE if normalized else "native_fit_unvalidated_metric_scale",
                             "locks": person["locks"], "dependent_coordinates": sorted(adapter.dependent)},
            "fit_diagnostics": {"frame_reasons": frame_reasons, "residual_unit": units,
                                "residuals": diagnostics[residual_key], "residual_rms": residual_rms,
                                "replay_error": replay_errors,
                                "replay_tolerance": tolerance,
                                "constraints": diagnostics["constraint_reports"]},
            "stability": {"policy": quality, "parameter_max_delta_deg": max_deltas,
                          "initial_coordinates_rad": initialization, "trial_statuses": trial_status,
                          "perturbation_frame": "fixed model fit axes",
                          "perturbation_rule": "Equal-length signed offset per landmark, deterministic by landmark index"},
            "axes": "OpenSim model X forward, Y up and Z right; physical gravity unverified",
        },
    )
