"""Interpret independent native fits at their original observation times."""

from importlib.metadata import version
from pathlib import Path

import numpy as np

from .comparison import person_model_identity, verify_reconstruction
from .data_audit import digest
from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .normalized_ik import RULES as NORMALIZED_RULES, SCOPE, load_normalized_person
from .normalized_ik import model_positions, verify_normalized
from .opensim_ik import REVISION as FIT_REVISION, SOLVER_OPTIONS, load_person_model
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

    parameters = {}
    for parameter_id, definition in PARAMETERS.items():
        coordinate = coordinate_name(model_id, parameter_id)
        unavailable_reason = definition.unavailable_reason
        if not unavailable_reason and (coordinate not in adapter.coordinates or person["locks"][coordinate]
                                       or coordinate in adapter.dependent):
            unavailable_reason = "native_coordinate_missing_locked_or_dependent"
        reasons = [unavailable_reason or reason or ("" if parameter_id in value else "undefined_model_parameter")
                   for value, reason in zip(values, frame_reasons)]
        parameters[parameter_id] = {
            "unit": definition.unit, "valid": [not reason for reason in reasons], "reasons": reasons,
            "values": [value[parameter_id] if not reason else None for value, reason in zip(values, reasons)],
            "classification": definition.status, "native_coordinate": coordinate,
        }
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
                                "residuals": diagnostics[residual_key], "replay_error": replay_errors,
                                "replay_tolerance": tolerance,
                                "constraints": diagnostics["constraint_reports"]},
            "axes": "OpenSim model X forward, Y up and Z right; physical gravity unverified",
        },
    )
