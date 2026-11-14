"""Versioned whole-body reconstruction against visible pose landmarks."""

from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from time import perf_counter

import numpy as np

from .experiment_manifest import semantic_hash
from .interpretation import (
    _alternate_initialization, _parameters, _quality_policy, forward_native,
    load_interpretation_model,
)
from .movement import MovementRecord
from .normalized_ik import RULES as NORMALIZED_RULES, SCOPE
from .opensim_ik import SOLVER_OPTIONS, orient_observations
from .opensim_model import OBSERVATIONS
from .parameter_registry import REVISION as REGISTRY_REVISION, semantic_values
from .s3_alignment import observation_identity
from .s3_records import identity, make_record

REVISION = "s3-full-body-ik-1"
SIDES = (("left", "l"), ("right", "r"))
CORE = ("left_hip", "right_hip", "left_shoulder", "right_shoulder")
FIT_POLICY = {
    "marker_weights": {"hand": 0.6, "heel": 0.75, "foot_index": 0.75},
    "joint_regularization_weight": 0.00025,
    "minimum_sine_for_limb_plane": 0.20,
    "minimum_station_length": 1e-5,
}
LANDMARK_SOURCES = {
    f"{side}_hand": (f"{side}_index", f"{side}_pinky") for side, _ in SIDES
}
FOOT_STATIONS = {
    "heel": {"l": (-0.025, 0.02, 0.005), "r": (-0.025, 0.02, -0.005)},
    "foot_index": {"l": (0.205, 0.02973, 0.029999),
                   "r": (0.205, 0.0297308, -0.03)},
}


def _landmark_frame(adapter, name, body_name, offset):
    body = adapter.model.getBodySet().get(body_name)
    frame = adapter.osim.PhysicalOffsetFrame(name, body, adapter.osim.Transform(adapter.osim.Vec3(*offset)))
    body.addComponent(frame)
    return frame


def _requirements(route):
    requirements = {name: CORE for name in ("pelvis_tx", "pelvis_ty", "pelvis_tz",
                                            "pelvis_list", "pelvis_rotation",
                                            "lumbar_extension", "lumbar_bending", "lumbar_rotation")}
    planes = {}
    for side, short in SIDES:
        hip, knee, ankle, shoulder, elbow, wrist, hand, heel, toe = (
            f"{side}_{point}" for point in ("hip", "knee", "ankle", "shoulder", "elbow",
                                            "wrist", "hand", "heel", "foot_index"))
        requirements.update({
            f"hip_flexion_{short}": (hip, knee),
            f"hip_adduction_{short}": (hip, knee),
            f"hip_rotation_{short}": (hip, knee, ankle),
            f"knee_angle_{short}": (hip, knee, ankle),
            f"arm_flex_{short}": (shoulder, elbow),
            f"arm_add_{short}": (shoulder, elbow),
            f"arm_rot_{short}": (shoulder, elbow, wrist),
            f"elbow_flex_{short}": (shoulder, elbow, wrist),
        })
        planes[f"arm_rot_{short}"] = (shoulder, elbow, wrist)
        planes[f"hip_rotation_{short}"] = (hip, knee, ankle)
        if route == "P1":
            requirements.update({
                f"ankle_angle_{short}": (knee, ankle, heel, toe),
                f"wrist_flex_{short}": (elbow, wrist, hand),
                f"wrist_dev_{short}": (elbow, wrist, hand),
            })
    return requirements, planes


def load_full_body_model(person_dir: Path, route: str):
    """Load the unchanged person calibration and apply the full-body station/DOF policy."""
    person, adapter = load_interpretation_model(person_dir, route)
    osim = adapter.osim
    model = adapter.model
    joints = model.getJointSet()
    scale = person["descriptor"].get("uniform_scale", person["descriptor"].get("numeric_model_scale"))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Invalid person model scale for whole-body stations")
    for side, short in SIDES:
        adapter.frames[f"{side}_elbow"] = joints.get(f"elbow_{short}").getParentFrame()
        adapter.frames[f"{side}_wrist"] = joints.get(f"radius_hand_{short}").getParentFrame()
        if route != "P1":
            continue
        # Approximate visual index/pinky centroid along the existing hand's long axis.
        adapter.frames[f"{side}_hand"] = _landmark_frame(
            adapter, f"{side}_hand", f"hand_{short}", (0, -0.11 * scale, 0))
        # Both pinned models use the same RCAL/LCAL and RTOE/LTOE attachments.
        for point, offsets in FOOT_STATIONS.items():
            local = tuple(scale * component for component in offsets[short])
            name = f"{side}_{point}"
            adapter.frames[name] = _landmark_frame(adapter, name, f"calcn_{short}", local)
    supported, _ = _requirements(route)
    for name, coordinate in adapter.coordinates.items():
        if name not in adapter.dependent:
            coordinate.setDefaultLocked(name not in supported)
            coordinate.setDefaultClamped(True)
    markers = model.updMarkerSet()
    markers.clearAndDestroy()
    model.finalizeConnections()
    for name, frame in adapter.frames.items():
        attachment = frame.findTransformInBaseFrame()
        body = model.getBodySet().get(frame.findBaseFrame().getName())
        model.addMarker(osim.Marker(name, body, attachment.p()))
    adapter.initial_state = model.initSystem()
    adapter.full_body_fit_revision = REVISION
    return person, adapter


def _observed_points(observation, names):
    points = np.full((len(observation.frame_indices), len(names), 3), np.nan)
    visible = np.zeros(points.shape[:2], dtype=bool)
    for column, name in enumerate(names):
        dependencies = LANDMARK_SOURCES.get(name, (name,))
        if not set(dependencies).issubset(observation.joint_names):
            continue
        source = [observation.joint_index(item) for item in dependencies]
        visible[:, column] = observation.valid[:, source].all(axis=1)
        points[visible[:, column], column] = observation.positions[visible[:, column]][:, source].mean(axis=1)
    return points, visible


def _frame_coordinate_masks(adapter, route, names, observed, points):
    columns = {name: column for column, name in enumerate(names)}
    rules, planes = _requirements(route)
    masks = {}
    reasons = {}
    for name, coordinate in adapter.coordinates.items():
        dependencies = rules.get(name)
        if name in adapter.dependent:
            masks[name] = np.zeros(len(observed), dtype=bool)
            reasons[name] = ["model_coordinate_coupled"] * len(observed)
            continue
        if coordinate.getDefaultLocked() or not dependencies:
            masks[name] = np.zeros(len(observed), dtype=bool)
            reasons[name] = ["insufficient_independent_landmarks_for_coordinate"] * len(observed)
            continue
        valid = observed[:, [columns[point] for point in dependencies]].all(axis=1)
        reason = np.where(valid, "", "required_landmark_missing")
        if name in planes:
            first, middle, last = (points[:, columns[point]] for point in planes[name])
            upper, lower = middle - first, last - middle
            scale = np.linalg.norm(upper, axis=1) * np.linalg.norm(lower, axis=1)
            well_conditioned = np.linalg.norm(np.cross(upper, lower), axis=1) >= (
                np.maximum(scale, FIT_POLICY["minimum_station_length"] ** 2)
                * FIT_POLICY["minimum_sine_for_limb_plane"])
            reason = np.where(valid & ~well_conditioned, "limb_plane_ambiguous", reason)
            valid &= well_conditioned
        elif name.startswith("ankle_angle_"):
            heel, toe = (points[:, columns[point]] for point in dependencies[-2:])
            axis = toe - heel
            # Coincident heel and forefoot cannot identify a foot orientation.
            nondegenerate = np.linalg.norm(axis, axis=1) >= FIT_POLICY["minimum_station_length"]
            reason = np.where(valid & ~nondegenerate, "foot_axis_degenerate", reason)
            valid &= nondegenerate
        masks[name] = valid
        reasons[name] = reason.tolist()
    return masks, reasons


def _inputs(observation, adapter, route, person):
    names = tuple(adapter.frames)
    points, visible = _observed_points(observation, names)
    core = visible[:, [names.index(name) for name in CORE]].all(axis=1)
    if route == "P2":
        points /= person["descriptor"]["input_calibration_thigh_length"]
    originals = [names.index(name) for name in OBSERVATIONS]
    _, transform = orient_observations(observation, points[:, originals], core, adapter,
                                       SOLVER_OPTIONS["orientation_window"])
    origins = np.asarray(transform["input_hip_centers"], dtype=float)
    rotation = np.asarray(transform["input_to_model_rotation"], dtype=float)
    center = np.asarray(transform.pop("model_hip_center_m"), dtype=float)
    transform["model_hip_center"] = center.tolist()
    transform["fit_length_unit"] = "model_normalized" if route == "P2" else "m"
    transform["input_length_divisor"] = person["descriptor"].get("input_calibration_thigh_length", 1.0)
    transformed = (points - origins[:, None, :]) @ rotation + center
    visible &= np.isfinite(transformed).all(axis=-1)
    return transformed, visible, core, transform


def _marker_solver(adapter, path_columns, names, times, points):
    osim = adapter.osim
    table, labels, weights = osim.TimeSeriesTableVec3(), osim.StdVectorString(), osim.SetMarkerWeights()
    for column in path_columns:
        name = names[column]
        labels.append(name)
        weight = FIT_POLICY["marker_weights"].get(name.split("_", 1)[1], 1.0)
        weights.cloneAndAppend(osim.MarkerWeight(name, weight))
    table.setColumnLabels(labels)
    # OpenSim treats marker input numerically. The exported physical scope is
    # recorded separately and remains nonmetric for calibration-thigh inputs.
    table.addTableMetaDataString("Units", "meters")
    for timestamp, positions in zip(times, points):
        row = osim.RowVectorVec3(len(path_columns))
        for index, position in enumerate(positions):
            row[index] = osim.Vec3(*position)
        table.appendRow(float(timestamp), row)
    if len(times) == 1:
        table.appendRow(float(times[0]) + 1e-4, row)
    return osim.MarkersReference(table, weights)


def _solve(adapter, points, visible, valid, timestamps, masks, maximum_rms, initialization=None):
    names = tuple(adapter.frames)
    osim = adapter.osim
    n = len(timestamps)
    result = {"positions": np.full_like(points, np.nan), "residuals": np.full(visible.shape, np.nan),
              "statuses": ["required_torso_landmark_missing"] * n, "coordinates": [None] * n,
              "constraint_reports": [None] * n, "accepted": np.zeros(n, dtype=bool)}
    groups = defaultdict(list)
    for row in np.flatnonzero(valid):
        observed = tuple(np.flatnonzero(visible[row]))
        unlocked = tuple(name for name, mask in masks.items() if mask[row])
        groups[(observed, unlocked)].append(row)
    for (observed, unlocked), rows in groups.items():
        markers = _marker_solver(adapter, observed, names, timestamps[rows], points[np.ix_(rows, observed)])
        references = osim.SimTKArrayCoordinateReference()
        for name in unlocked:
            if name.startswith(("pelvis_t", "knee_angle", "elbow_flex")):
                continue
            coordinate = adapter.coordinates[name]
            reference = osim.CoordinateReference(name, osim.Constant(coordinate.getDefaultValue()))
            reference.setWeight(FIT_POLICY["joint_regularization_weight"])
            references.push_back(reference)
        solver = osim.InverseKinematicsSolver(adapter.model, markers, references)
        solver.setAccuracy(SOLVER_OPTIONS["accuracy"])
        solver.setConstraintWeight(float("inf"))
        for row in rows:
            state = osim.State(adapter.initial_state)
            state.setTime(float(timestamps[row]))
            for name, coordinate in adapter.coordinates.items():
                if not coordinate.getDefaultLocked() and name not in adapter.dependent:
                    if name not in unlocked:
                        coordinate.setLocked(state, True)
                    elif initialization and name in initialization:
                        coordinate.setValue(state, initialization[name], False)
            try:
                solver.assemble(state)
                fitted = adapter.landmarks(state)
                residuals = np.linalg.norm(fitted[list(observed)] - points[row, list(observed)], axis=1)
                constraints = adapter.constraint_report(state)
                result["constraint_reports"][row] = constraints
                result["residuals"][row, list(observed)] = residuals
                if not np.isfinite(residuals).all() or np.sqrt(np.mean(residuals ** 2)) > maximum_rms:
                    result["statuses"][row] = "residual_threshold_exceeded"
                elif not constraints["passes"]:
                    result["statuses"][row] = "model_constraint_failure"
                else:
                    result["statuses"][row] = "fitted"
                    result["positions"][row] = fitted
                    result["coordinates"][row] = adapter.coordinate_values(state)
                    result["accepted"][row] = True
            except RuntimeError:
                result["statuses"][row] = "native_solver_failure"
    return result


def _trials(adapter, points, visible, timestamps, solved, masks, quality, model_id):
    if quality is None or not solved["accepted"].any():
        return {}, {}, {}, {}
    fits = {}
    pattern = np.where((np.arange(len(adapter.frames))[:, None] + np.arange(3)) % 2, 1.0, -1.0)
    pattern *= np.array([1., 2., 1.])
    offsets = quality["perturbation"] * pattern / np.linalg.norm(pattern, axis=1, keepdims=True)
    initialization = _alternate_initialization(adapter, quality["initialization_deg"])
    for _, side in SIDES:
        coordinate = adapter.coordinates[f"elbow_flex_{side}"]
        target = coordinate.getDefaultValue() + np.radians(quality["initialization_deg"])
        if coordinate.getRangeMin() <= target <= coordinate.getRangeMax():
            initialization[f"elbow_flex_{side}"] = float(target)
    specs = (("positive_observation_offset", points + offsets, None),
             ("negative_observation_offset", points - offsets, None),
             ("alternate_initialization", points, initialization))
    for name, trial, start in specs:
        results = _solve(adapter, trial, visible, solved["accepted"], timestamps, masks,
                         quality["maximum_marker_rms"], initialization=start)
        fits[name] = results
    values = {
        name: [semantic_values(model_id, native, position, adapter.frames) if native is not None else {}
               for native, position in zip(fit["coordinates"], fit["positions"])]
        for name, fit in fits.items()
    }
    return (values, initialization, {name: fit["statuses"] for name, fit in fits.items()},
            {name: fit["coordinates"] for name, fit in fits.items()})


def _nullable(array):
    return np.where(np.isfinite(array), array, None).tolist()


def _coordinate_support(adapter, route, solved, names, masks, reasons, maximum_rms, units,
                        trial_coordinates, quality):
    output = {}
    requirements, _ = _requirements(route)
    for name, mask in masks.items():
        dependencies = [names.index(item) for item in requirements.get(name, ())]
        values, support, detail, stability_change = [], [], [], []
        for row, native in enumerate(solved["coordinates"]):
            reason = reasons[name][row]
            change = None
            if native is None:
                reason = solved["statuses"][row]
            elif mask[row] and any(solved["residuals"][row, column] > maximum_rms for column in dependencies):
                reason = "landmark_residual_exceeds_support_limit"
            elif mask[row] and trial_coordinates:
                trial_values = [trial[row][name] for trial in trial_coordinates.values() if trial[row] is not None]
                if len(trial_values) == len(trial_coordinates):
                    change = max(abs(value - native[name]) for value in trial_values)
                if adapter.coordinates[name].getMotionType() != 2:
                    if change is None:
                        reason = "coordinate_stability_trial_unavailable"
                    elif np.degrees(change) > quality["maximum_parameter_delta_deg"]:
                        reason = "coordinate_unstable_under_declared_trials"
            # Native values remain inspectable even when the mode is an assumption.
            values.append(native[name] if native is not None else None)
            support.append(not reason)
            detail.append(reason)
            stability_change.append(change)
        output[name] = {"values": values, "support": support, "reasons": detail,
                        "maximum_trial_change": stability_change,
                        "unit": units if adapter.coordinates[name].getMotionType() == 2 else "rad"}
    return output


def _segment_support(coordinates, accepted):
    output = {}
    groups = {"pelvis": ("pelvis_list", "pelvis_rotation"),
              "trunk": ("lumbar_extension", "lumbar_bending", "lumbar_rotation"), "head": ()}
    partial = {"pelvis", "head"}
    for side, short in SIDES:
        groups.update({
            f"{side}_thigh": (f"hip_flexion_{short}", f"hip_adduction_{short}", f"hip_rotation_{short}"),
            f"{side}_shank": (f"knee_angle_{short}",),
            f"{side}_foot": (f"ankle_angle_{short}",),
            f"{side}_upper_arm": (f"arm_flex_{short}", f"arm_add_{short}", f"arm_rot_{short}"),
            f"{side}_forearm": (f"elbow_flex_{short}", f"pro_sup_{short}"),
            f"{side}_hand": (f"wrist_flex_{short}", f"wrist_dev_{short}"),
        })
        partial.update((f"{side}_foot", f"{side}_hand"))
    for segment, required in groups.items():
        values = []
        for row, usable in enumerate(accepted):
            supported = sum(coordinates[name]["support"][row] for name in required)
            if not usable:
                value = "unavailable"
            elif not supported:
                value = "assumed"
            elif supported == len(required) and segment not in partial:
                value = "observation_constrained"
            else:
                value = "partially_constrained"
            values.append(value)
        output[segment] = values
    return output


def fit_full_body(observation: MovementRecord, person_dir: Path, protocol: dict) -> tuple[MovementRecord, dict]:
    """Fit each original frame and retain explicit visibility and coordinate support."""
    if protocol.get("parameters", {}).get("full_body_fit") != REVISION:
        raise ValueError("Protocol does not enable this whole-body fit revision")
    source = observation_identity(observation)
    route = source["route"]
    person, adapter = load_full_body_model(person_dir, route)
    if person["descriptor"]["person_id"] != source["person_id"]:
        raise ValueError("Whole-body observations differ from the calibrated person")
    expected_units = "model_normalized" if route == "P2" else "m"
    if observation.units != expected_units:
        raise ValueError("Whole-body observation units differ from the pose route policy")
    model = person["descriptor"]["base_asset"]["id"]
    units = expected_units
    maximum = NORMALIZED_RULES["maximum_marker_rms_normalized_units"] if route == "P2" else SOLVER_OPTIONS["maximum_marker_rms_m"]
    quality = _quality_policy(protocol, route, model)
    if quality is not None:
        maximum = quality["maximum_marker_rms"]
    started = perf_counter()
    names = tuple(adapter.frames)
    points, visible = _observed_points(observation, names)
    valid = np.zeros(len(observation.frame_indices), dtype=bool)
    transform = {}
    preparation_error = None
    try:
        points, visible, valid, transform = _inputs(observation, adapter, route, person)
    except ValueError as exc:
        preparation_error = str(exc)
    masks, reasons = _frame_coordinate_masks(adapter, route, names, visible, points)
    solved = _solve(adapter, points, visible, valid, observation.timestamps_s, masks, maximum)
    if preparation_error:
        solved["statuses"] = ["whole_body_preparation_failure:" + preparation_error] * len(valid)
    trials, initialization, trial_status, trial_coordinates = _trials(
        adapter, points, visible, observation.timestamps_s, solved, masks, quality, model)
    coordinates = _coordinate_support(adapter, route, solved, names, masks, reasons, maximum, units,
                                      trial_coordinates, quality)
    segments = _segment_support(coordinates, solved["accepted"])
    positions = solved["positions"]
    reconstruction_frame = {"name": "opensim_ground",
                            "axes": "Model x forward, y up and z right; physical gravity unverified",
                            "origin": "Hip-centered native model axes"}
    if route == "P2":
        # The diagnostic movement record keeps the original route's explicit scope;
        # the interpretation below exports the exact OpenSim model-frame positions.
        frame = observation.coordinate_frame
        if transform:
            rotation = np.asarray(transform["input_to_model_rotation"])
            origins = np.asarray(transform["input_hip_centers"], dtype=float)
            center = np.asarray(transform["model_hip_center"])
            positions = ((positions - center) @ rotation.T + origins[:, None, :]) * transform["input_length_divisor"]
    else:
        frame = reconstruction_frame
    fit = MovementRecord(
        positions, names, observation.timestamps_s.copy(), observation.frame_indices.copy(),
        np.repeat(solved["accepted"][:, None], len(names), axis=1),
        {"kind": "model_reconstruction", "id": source["case_id"], "provenance": {
            "observation_sha256": source["observation_sha256"], "observation_source": deepcopy(observation.source),
            "person_model_sha256": person["semantic_sha256"], "scaled_model_sha256": person["model_sha256"],
            "revision": REVISION}}, frame, units,
        metadata={"metric_ready": False, "angular_diagnostic_only": route == "P2",
                  "uncertainty": "Joint motion is inferred; physical floor, gravity and absolute root translation are uncalibrated",
                  "transform": transform},
        extras={"native_coordinates": solved["coordinates"], "fit_status": solved["statuses"]},
    )
    diagnostics = {
        "revision": REVISION, "case_id": source["case_id"], "model": model, "units": units,
        "position_axes": reconstruction_frame, "observed_landmark_mask": visible.tolist(),
        "fit_positions": _nullable(solved["positions"]), "residuals": _nullable(solved["residuals"]),
        "statuses": solved["statuses"], "native_coordinates": solved["coordinates"],
        "constraint_reports": solved["constraint_reports"], "coordinates": coordinates, "segment_support": segments,
        "trials": trials, "trial_statuses": trial_status, "initial_coordinates_rad": initialization,
        "observation_sha256": source["observation_sha256"], "person_model_sha256": person["semantic_sha256"],
        "scaled_model_sha256": person["model_sha256"], "solver_seconds": perf_counter() - started,
    }
    return fit, diagnostics


def interpret_full_body(observation, reconstruction, diagnostics, person_dir, protocol):
    """Replicate native frames, attach evidence masks and retain gated knee feedback."""
    source = observation_identity(observation)
    route = source["route"]
    person, adapter = load_full_body_model(person_dir, route)
    model = person["descriptor"]["base_asset"]["id"]
    provenance = reconstruction.source["provenance"]
    if (protocol.get("parameters", {}).get("full_body_fit") != REVISION
            or diagnostics["revision"] != REVISION or provenance.get("revision") != REVISION
            or not np.array_equal(observation.frame_indices, reconstruction.frame_indices)
            or not np.array_equal(observation.timestamps_s, reconstruction.timestamps_s)
            or reconstruction.joint_names != tuple(adapter.frames)
            or diagnostics["native_coordinates"] != reconstruction.extras["native_coordinates"]
            or diagnostics["statuses"] != reconstruction.extras["fit_status"]
            or reconstruction.source["id"] != source["case_id"]
            or reconstruction.units != diagnostics["units"]):
        raise ValueError("Whole-body fit timing, mapping or revision differs")
    checks = {"observation_sha256": source["observation_sha256"],
              "person_model_sha256": person["semantic_sha256"], "scaled_model_sha256": person["model_sha256"]}
    if any(diagnostics.get(key) != value or provenance.get(key) != value for key, value in checks.items()):
        raise ValueError("Whole-body fit observation or person-model provenance differs")
    units = diagnostics["units"]
    tolerance = protocol["quality"]["replay_tolerance"][units] if protocol.get("quality") else 1e-5
    expected_positions = reconstruction.positions
    if route == "P2" and reconstruction.valid.any():
        transform = reconstruction.metadata["transform"]
        origins = np.asarray(transform["input_hip_centers"], dtype=float)
        rotation = np.asarray(transform["input_to_model_rotation"])
        center = np.asarray(transform["model_hip_center"])
        expected_positions = ((expected_positions / transform["input_length_divisor"] - origins[:, None, :])
                              @ rotation + center)
    positions, replay_errors, values, rms = [], [], [], []
    reasons = []
    for row, native in enumerate(diagnostics["native_coordinates"]):
        if native is None:
            if reconstruction.valid[row].any():
                raise ValueError("Whole-body fit lacks coordinates for a valid frame")
            positions.append(None)
            replay_errors.append(None)
            values.append({})
            reasons.append(diagnostics["statuses"][row])
            rms.append(None)
            continue
        replay = forward_native(adapter, native)
        actual = np.asarray(replay["positions"])
        diagnostic_positions = np.asarray(diagnostics["fit_positions"][row], dtype=float)
        error = float(max(np.linalg.norm(actual - expected_positions[row], axis=1).max(),
                          np.linalg.norm(actual - diagnostic_positions, axis=1).max()))
        if not reconstruction.valid[row].all() or not np.isfinite(error) or error > tolerance:
            raise ValueError("Whole-body landmark replay differs from the original fit")
        positions.append(replay["positions"])
        replay_errors.append(error)
        values.append(semantic_values(model, replay["realized_coordinates"], replay["positions"], adapter.frames))
        reasons.append("")
        residuals = [value for value in diagnostics["residuals"][row] if value is not None]
        rms.append(float(np.sqrt(np.mean(np.square(residuals)))))
    quality = _quality_policy(protocol, route, model)
    locks = {name: c.getDefaultLocked() for name, c in adapter.coordinates.items()}
    parameters, max_deltas = _parameters(model, {"locks": locks}, adapter, values, reasons, rms, diagnostics["trials"], quality)
    for parameter in parameters.values():
        native = parameter["native_coordinate"]
        if not native or native not in diagnostics["coordinates"]:
            continue
        support = diagnostics["coordinates"][native]
        for row in range(len(positions)):
            if parameter["valid"][row] and not support["support"][row]:
                parameter["valid"][row] = False
                parameter["values"][row] = None
                parameter["reasons"][row] = support["reasons"][row]
    source = identity(source["case_id"], source["person_id"], route, source["observation_sha256"],
                      model=model, model_sha256=person["semantic_sha256"])
    timing = {"frame_indices": observation.frame_indices.tolist(), "timestamps_s": observation.timestamps_s.tolist()}
    valid = any(position is not None for position in positions)
    return make_record(
        "interpretation", protocol, identities={"input": source}, timing={"input": timing},
        sources={"observation": source["observation_sha256"], "reconstruction": semantic_hash(reconstruction.to_dict()),
                 "fit_diagnostics": semantic_hash({k: v for k, v in diagnostics.items() if k != "solver_seconds"}),
                 "scaled_model": person["model_sha256"]},
        units={"angles": "deg", "landmarks": units}, status="ok" if valid else "unavailable",
        reasons=[] if valid else ["no_reproducible_model_frames"],
        payload={
            "registry_revision": REGISTRY_REVISION, "parameters": parameters, "joint_names": list(adapter.frames),
            "coordinate_units": {name: data["unit"] for name, data in diagnostics["coordinates"].items()},
            "native_coordinates": diagnostics["native_coordinates"], "positions": positions,
            "person_model": {"directory": str(person_dir.resolve()), "model_id": model,
                             "person_model_sha256": person["semantic_sha256"],
                             "scaled_model_sha256": person["model_sha256"],
                             "scope": SCOPE if route == "P2" else "native_fit_unvalidated_metric_scale",
                             "locks": locks, "dependent_coordinates": sorted(adapter.dependent)},
            "fit_diagnostics": {"frame_reasons": reasons, "residual_unit": units,
                                "residuals": diagnostics["residuals"], "residual_rms": rms,
                                "replay_error": replay_errors, "replay_tolerance": tolerance,
                                "constraints": diagnostics["constraint_reports"]},
            "stability": {"policy": quality, "parameter_max_delta_deg": max_deltas,
                          "initial_coordinates_rad": diagnostics["initial_coordinates_rad"],
                          "trial_statuses": diagnostics["trial_statuses"],
                          "perturbation_frame": "fixed model fit axes",
                          "perturbation_rule": "Equal-length signed offset per observed station"},
            "full_body_fit": {"revision": REVISION, "coordinates": diagnostics["coordinates"],
                              "segment_support": diagnostics["segment_support"],
                              "observed_landmark_mask": diagnostics["observed_landmark_mask"],
                              "landmark_sources": {name: list(LANDMARK_SOURCES.get(name, (name,)))
                                                   for name in adapter.frames},
                              "policy": FIT_POLICY},
            "axes": diagnostics["position_axes"]["axes"],
        },
    )
