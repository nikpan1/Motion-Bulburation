"""Input-only uniform person scaling and native OpenSim inverse kinematics."""

from copy import deepcopy
from importlib.metadata import version
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from .experiment_manifest import semantic_hash
from .features import extract_features
from .movement import MovementRecord
from .opensim_model import OBSERVATIONS, OpenSimModel, ensure_k1, ensure_model, sha256

REVISION = "native-ik-uniform-1"
FREE_COORDINATES = ("pelvis_tx", "pelvis_ty", "pelvis_tz", "pelvis_list", "pelvis_rotation",
                    "hip_flexion_l", "hip_flexion_r", "hip_adduction_l", "hip_adduction_r",
                    "knee_angle_l", "knee_angle_r", "lumbar_extension", "lumbar_bending", "lumbar_rotation")
SOLVER_OPTIONS = {"accuracy": 1e-6, "minimum_coverage": .8, "maximum_marker_rms_m": .10,
                  "orientation_window": 15, "marker_weight": 1.0,
                  "initialization": "fresh model default state and assemble for every valid frame"}


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _points(record: MovementRecord) -> tuple[np.ndarray, np.ndarray]:
    record.validate()
    if record.positions.shape[-1] != 3 or record.units != "m" or record.source["kind"] not in ("video_estimate", "video_pose"):
        raise ValueError("Primary IK requires a 3D video estimate in declared native meters; reference or unresolved-unit inputs are not calibration sources")
    indices = [record.joint_index(name) for name in OBSERVATIONS]
    return record.positions[:, indices], record.valid[:, indices].all(axis=1)


def _window(record: MovementRecord, valid: np.ndarray, size: int) -> np.ndarray:
    if type(size) is not int or size < 2:
        raise ValueError("Calibration window must contain at least two frames")
    for start in range(len(valid) - size + 1):
        rows = np.arange(start, start + size)
        if valid[rows].all() and np.all(np.diff(record.frame_indices[rows]) == 1):
            return rows
    raise ValueError("No consecutive fully valid input window is available")


def _prepare(adapter: OpenSimModel) -> None:
    """Install exactly the common observation markers and an explicit DOF policy."""
    o = adapter.osim
    for name, coordinate in adapter.coordinates.items():
        if name not in adapter.dependent:
            coordinate.setDefaultLocked(name not in FREE_COORDINATES)
            coordinate.setDefaultClamped(True)
    adapter.model.updMarkerSet().clearAndDestroy()
    for name, point in adapter.inventory()["observation_mapping"].items():
        adapter.model.addMarker(o.Marker(name, adapter.model.getBodySet().get(point["body"]),
                                        o.Vec3(*point["body_local_position_m"])))
    adapter.initial_state = adapter.model.initSystem()


def create_person_model(calibration: MovementRecord, model_path: Path, output: Path,
                        person_id: int, *, window: int = 15, model_id: str = "K1") -> dict:
    points, valid = _points(calibration)
    source_case = calibration.source["provenance"].get("case", {})
    if source_case.get("person_id") != person_id:
        raise ValueError("Calibration person differs from the declared person")
    rows = _window(calibration, valid, window)
    asset = ensure_model(model_path, model_id)
    adapter = OpenSimModel(model_path, expected_sha256=asset["sha256"], asset=asset)
    neutral = adapter.landmarks(adapter.initial_state)
    names = list(OBSERVATIONS)
    ratios = []
    for side in ("left", "right"):
        hip, knee = [names.index(side + "_" + joint) for joint in ("hip", "knee")]
        model_length = np.linalg.norm(neutral[hip] - neutral[knee])
        observed = np.linalg.norm(points[rows, hip] - points[rows, knee], axis=1)
        if model_length <= 0 or np.any(observed <= 0):
            raise ValueError("Degenerate segment prevents person scaling")
        ratios.extend((observed / model_length).tolist())
    scale = float(np.median(ratios))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Uniform scale must be finite and positive")
    original_mass = sum(b.getMass() for b in adapter.model.getBodySet())
    descriptor = {"revision": REVISION, "person_id": person_id, "base_asset": asset,
        "calibration_case_id": calibration.source["id"], "calibration_observation_sha256": semantic_hash(calibration.to_dict()),
        "calibration_frames": calibration.frame_indices[rows].tolist(),
        "calibration_policy": "First designated eligible video case; first consecutive valid window; median bilateral hip-to-knee length ratio; no reference trajectories",
        "uniform_scale": scale, "scale_ratios": ratios, "free_coordinates": list(FREE_COORDINATES),
        "solver_options": SOLVER_OPTIONS, "coordinate_policy": "Fixed input-derived orthonormal body orientation per repetition and per-frame hip centering; no gravity calibration",
        "limitations": ["Estimated monocular metric scale is unvalidated", "Generic proportions retained; scaled mass is unused and is not a measured person mass", "Pelvis tilt and hip axial rotations locked as sparse-observation assumptions", "No temporal regularization or dynamics"]}
    output = output.resolve()
    if output == model_path.resolve().parent:
        raise ValueError("Person output must not share the source asset directory")
    if (output / "person.json").exists():
        previous, _ = load_person_model(output)
        if previous["descriptor"] != descriptor:
            raise ValueError("A different frozen person model exists; use a new protocol/output directory")
        return previous
    scales = adapter.osim.ScaleSet()
    for body in adapter.model.getBodySet():
        item = adapter.osim.Scale()
        item.setSegmentName(body.getName()); item.setScaleFactors(adapter.osim.Vec3(scale)); item.setApply(True)
        scales.cloneAndAppend(item)
    if not adapter.model.scale(adapter.initial_state, scales, False):
        raise ValueError("OpenSim model scaling failed")
    adapter.initial_state = adapter.model.initSystem()
    _prepare(adapter)
    output.mkdir(parents=True, exist_ok=True)
    scaled_path = output / "scaled.osim"
    adapter.model.printToXML(str(scaled_path))
    model_hash = sha256(scaled_path)
    result = {"schema_version": 1, "descriptor": descriptor, "model_file": "scaled.osim", "model_sha256": model_hash,
              "body_local_geometry": adapter.inventory()["observation_mapping"],
              "mass_note": {"original_model_kg": original_mass, "scaled_model_kg": sum(b.getMass() for b in adapter.model.getBodySet()), "used_for_dynamics": False, "person_mass_measured": False},
              "weights": {name: 1.0 for name in OBSERVATIONS},
              "locks": {name: c.getDefaultLocked() for name, c in adapter.coordinates.items()},
              "asset": {"id": f"R1-person-{person_id}-{model_id}", "sha256": model_hash, "parent_asset": asset,
                        "uniform_scale": scale, "calibration_observation_sha256": descriptor["calibration_observation_sha256"]}}
    result["semantic_sha256"] = semantic_hash(result)
    _write(output / "person.json", result)
    return result


def load_person_model(directory: Path) -> tuple[dict, OpenSimModel]:
    person = json.loads((directory / "person.json").read_text(encoding="utf-8"))
    if person.get("semantic_sha256") != semantic_hash({k: v for k, v in person.items() if k != "semantic_sha256"}):
        raise ValueError("Person model metadata hash is invalid")
    if person.get("model_file") != "scaled.osim":
        raise ValueError("Unsupported person model file")
    if person["descriptor"]["solver_options"] != SOLVER_OPTIONS or person["descriptor"]["free_coordinates"] != list(FREE_COORDINATES):
        raise ValueError("Frozen person model uses a different solver policy")
    adapter = OpenSimModel(directory / "scaled.osim", expected_sha256=person["model_sha256"], asset=person["asset"])
    if adapter.inventory()["observation_mapping"] != person["body_local_geometry"]:
        raise ValueError("Person model body-local geometry changed")
    if {name: c.getDefaultLocked() for name, c in adapter.coordinates.items()} != person["locks"]:
        raise ValueError("Person model coordinate locks changed")
    return person, adapter


def orient_observations(record: MovementRecord, points: np.ndarray, valid: np.ndarray,
                        adapter: OpenSimModel, window: int) -> tuple[np.ndarray, dict]:
    rows = _window(record, valid, window)
    names = list(OBSERVATIONS)
    lh, rh, ls, rs = [names.index(n) for n in ("left_hip", "right_hip", "left_shoulder", "right_shoulder")]
    centers = (points[:, lh] + points[:, rh]) / 2
    right = np.median(points[rows, rh] - points[rows, lh], axis=0)
    up = np.median((points[rows, ls] + points[rows, rs]) / 2 - centers[rows], axis=0)
    if np.linalg.norm(right) < 1e-8:
        raise ValueError("Hip axis is degenerate")
    z = right / np.linalg.norm(right)
    y = up - np.dot(up, z) * z
    if np.linalg.norm(y) < 1e-8:
        raise ValueError("Torso axis is degenerate")
    y /= np.linalg.norm(y)
    x = np.cross(y, z)
    basis = np.column_stack((x, y, z))
    neutral = adapter.landmarks(adapter.initial_state)
    model_center = (neutral[lh] + neutral[rh]) / 2
    transformed = (points - centers[:, None, :]) @ basis + model_center
    return transformed, {"input_to_model_rotation": basis.tolist(),
        "orientation_frames": record.frame_indices[rows].tolist(),
        "input_hip_centers": [[None if not np.isfinite(v) else float(v) for v in row] for row in centers],
        "model_hip_center_m": model_center.tolist(), "scale_applied_to_observations": 1.0,
        "gravity_verified": False,
        "policy": "One orthonormal basis per repetition from median hip and torso directions; per-frame translation centers hips; no framewise axis redefinition"}


def solve_native(adapter: OpenSimModel, points: np.ndarray, timestamps: np.ndarray,
                 valid: np.ndarray, *, maximum_rms: float = .10,
                 initial_coordinates: dict[str, float] | None = None) -> dict:
    o = adapter.osim
    for name, value in (initial_coordinates or {}).items():
        if name not in adapter.coordinates or name in adapter.dependent:
            raise ValueError(f"IK initialization needs a known independent coordinate: {name}")
        coordinate = adapter.coordinates[name]
        if coordinate.getDefaultLocked() or not coordinate.getRangeMin() <= value <= coordinate.getRangeMax():
            raise ValueError(f"IK initialization is locked or outside the coordinate range: {name}")
    n, joints, _ = points.shape
    fitted = np.full_like(points, np.nan)
    accepted = np.zeros(n, dtype=bool)
    statuses = ["invalid_input_observations"] * n
    coordinates, constraints = [None] * n, [None] * n
    residuals = np.full((n, joints), np.nan)
    rows = np.flatnonzero(valid)
    started = perf_counter()
    if len(rows):
        table, labels = o.TimeSeriesTableVec3(), o.StdVectorString()
        for name in OBSERVATIONS:
            labels.append(name)
        table.setColumnLabels(labels); table.addTableMetaDataString("Units", "meters")
        for index in rows:
            row = o.RowVectorVec3(joints)
            for j, point in enumerate(points[index]):
                row[j] = o.Vec3(*point)
            table.appendRow(float(timestamps[index]), row)
        if len(rows) == 1:
            table.appendRow(float(timestamps[rows[0]]) + 1e-4, row)
        weights = o.SetMarkerWeights()
        for name in OBSERVATIONS:
            weights.cloneAndAppend(o.MarkerWeight(name, 1.0))
        reference = o.MarkersReference(table, weights)
        coordinate_references = o.SimTKArrayCoordinateReference()
        solver = o.InverseKinematicsSolver(adapter.model, reference, coordinate_references)
        solver.setAccuracy(SOLVER_OPTIONS["accuracy"]); solver.setConstraintWeight(float("inf"))
        for index in rows:
            state = o.State(adapter.initial_state); state.setTime(float(timestamps[index]))
            try:
                for name, value in (initial_coordinates or {}).items():
                    adapter.coordinates[name].setValue(state, value, False)
                solver.assemble(state)
                proposed = adapter.landmarks(state)
                coordinates[index] = adapter.coordinate_values(state)
                constraints[index] = adapter.constraint_report(state)
                residuals[index] = np.linalg.norm(proposed - points[index], axis=1)
                rms = float(np.sqrt(np.mean(residuals[index] ** 2)))
                if not np.isfinite(rms) or rms > maximum_rms:
                    statuses[index] = "residual_threshold_exceeded"
                elif not constraints[index]["passes"]:
                    statuses[index] = "model_constraint_failure"
                else:
                    fitted[index] = proposed; accepted[index] = True; statuses[index] = "fitted"
            except RuntimeError as exc:
                statuses[index] = "solver_failure:" + str(exc)[:300]
    return {"positions": fitted, "accepted": accepted, "statuses": statuses,
            "coordinates": coordinates, "constraints": constraints, "residuals": residuals,
            "solver_seconds": perf_counter() - started}


def _nullable(array: np.ndarray) -> list:
    result = array.astype(object); result[~np.isfinite(array)] = None
    return result.tolist()


def fit_record(record: MovementRecord, person_directory: Path) -> tuple[MovementRecord, dict]:
    points, valid = _points(record)
    person, adapter = load_person_model(person_directory)
    if record.source["provenance"].get("case", {}).get("person_id") != person["descriptor"]["person_id"]:
        raise ValueError("Observation person differs from the frozen person model")
    before = semantic_hash(adapter.inventory()["observation_mapping"])
    try:
        if float(valid.mean()) < SOLVER_OPTIONS["minimum_coverage"]:
            raise ValueError("Input coverage is below the declared minimum")
        transformed, transform = orient_observations(record, points, valid, adapter, SOLVER_OPTIONS["orientation_window"])
        solved = solve_native(adapter, transformed, record.timestamps_s, valid,
                              maximum_rms=SOLVER_OPTIONS["maximum_marker_rms_m"])
    except ValueError as exc:
        transformed = np.full_like(points, np.nan)
        transform = {"unavailable": str(exc), "gravity_verified": False}
        solved = solve_native(adapter, transformed, record.timestamps_s, np.zeros(len(valid), dtype=bool))
        solved["statuses"] = ["preparation_failure:" + str(exc)] * len(valid)
    after = semantic_hash(adapter.inventory()["observation_mapping"])
    if before != after:
        raise ValueError("Fitting changed body-local model geometry")
    fitted = MovementRecord(positions=solved["positions"], joint_names=tuple(OBSERVATIONS),
        timestamps_s=record.timestamps_s.copy(), frame_indices=record.frame_indices.copy(),
        valid=np.repeat(solved["accepted"][:, None], len(OBSERVATIONS), axis=1), units="m",
        source={"kind": "model_reconstruction", "id": record.source["id"],
            "provenance": {"observation_sha256": semantic_hash(record.to_dict()),
                "observation_source": deepcopy(record.source), "person_model_sha256": person["semantic_sha256"],
                "scaled_model_sha256": person["model_sha256"], "revision": REVISION, "opensim": version("opensim")}},
        coordinate_frame={"name": "opensim_ground", "axes": "Input-derived assumed body orientation in model axes; physical gravity unverified", "origin": "Hip-centered input translated to model neutral hip midpoint"},
        metadata={"metric_ready": False, "up_axis": {"verified": False}, "transform": transform,
            "uncertainty": "Monocular scale, body orientation and landmark-to-model anatomy are unvalidated",
            "body_local_geometry_unchanged": True, "solver_options": SOLVER_OPTIONS,
            "person_model_directory": str(person_directory.resolve())},
        extras={"fit_status": solved["statuses"], "native_coordinates": solved["coordinates"],
                "coordinate_units": {c["name"]: c["units"] for c in adapter.inventory()["coordinates"]}})
    center_distances = {}
    for side in ("left", "right"):
        hip, knee, ankle = [fitted.joint_index(side + "_" + joint) for joint in ("hip", "knee", "ankle")]
        for name, a, b in (("hip_knee", hip, knee), ("knee_ankle", knee, ankle)):
            lengths = np.linalg.norm(fitted.positions[solved["accepted"], a] - fitted.positions[solved["accepted"], b], axis=1)
            center_distances[side + "_" + name] = {"min_m": float(lengths.min()) if len(lengths) else None,
                                                   "max_m": float(lengths.max()) if len(lengths) else None}
    diagnostics = {"case_id": record.source["id"], "frames": len(valid), "accepted_frames": int(solved["accepted"].sum()),
        "input_coverage": float(valid.mean()), "statuses": solved["statuses"], "solver_seconds": solved["solver_seconds"],
        "residuals_m": _nullable(solved["residuals"]), "constraint_reports": solved["constraints"],
        "native_coordinates": solved["coordinates"], "scaled_model_sha256": person["model_sha256"],
        "person_model_sha256": person["semantic_sha256"], "body_local_geometry_sha256_before": before,
        "body_local_geometry_sha256_after": after, "joint_center_distances": center_distances,
        "transform": transform, "transformed_observations_m": _nullable(transformed),
        "limitations": person["descriptor"]["limitations"]}
    return fitted, diagnostics


def export_fit(movement_path: Path, person_directory: Path, output: Path) -> dict:
    record = MovementRecord.load(movement_path)
    person, _ = load_person_model(person_directory)
    descriptor = {"observation_sha256": semantic_hash(record.to_dict()), "person_model_sha256": person["semantic_sha256"],
                  "model_sha256": person["model_sha256"], "revision": REVISION, "solver_options": SOLVER_OPTIONS,
                  "software": {"opensim": version("opensim"), "numpy": version("numpy")}}
    key = semantic_hash(descriptor)
    directory = output.resolve() / key
    entry_path = directory / "cache.json"
    try:
        entry = json.loads(entry_path.read_text(encoding="utf-8"))
        expected = {"reconstruction.json", "features.json", "diagnostics.json"}
        if (entry["descriptor"] == descriptor and set(entry["checksums"]) == expected
                and entry["summary"]["cache_key"] == key
                and all(sha256(directory / name) == checksum for name, checksum in entry["checksums"].items())):
            return {**entry["summary"], "movement_record": str(directory / "reconstruction.json"),
                    "features": str(directory / "features.json"), "diagnostics": str(directory / "diagnostics.json"), "cache_hit": True}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass  # A malformed or incomplete cache is a miss, never an inference result.
    fitted, diagnostics = fit_record(record, person_directory)
    fitted.save(directory / "reconstruction.json")
    extract_features(fitted).save(directory / "features.json")
    _write(directory / "diagnostics.json", diagnostics)
    summary = {"case_id": record.source["id"], "frames": len(record.frame_indices),
        "accepted_frames": diagnostics["accepted_frames"], "solver_seconds": diagnostics["solver_seconds"],
        "person_model_sha256": person["semantic_sha256"], "scaled_model_sha256": person["model_sha256"],
        "movement_record": str(directory / "reconstruction.json"), "features": str(directory / "features.json"),
        "diagnostics": str(directory / "diagnostics.json"), "cache_key": key}
    _write(entry_path, {"descriptor": descriptor, "summary": summary,
                       "checksums": {name: sha256(directory / name) for name in ("reconstruction.json", "features.json", "diagnostics.json")}})
    return {**summary, "cache_hit": False}


def synthetic_recovery(model_path: Path, output: Path) -> dict:
    adapter = OpenSimModel(model_path, asset=ensure_k1(model_path)); _prepare(adapter)
    config = {"hip_flexion_r": .6, "hip_flexion_l": .5, "knee_angle_r": 1., "knee_angle_l": .9, "lumbar_extension": -.1}
    expected = adapter.evaluate(config)
    positions = np.array([expected["positions"], expected["positions"]])
    result = solve_native(adapter, positions, np.array([0., .1]), np.array([True, True]), maximum_rms=1e-4)
    errors = {name: abs(result["coordinates"][0][name] - expected["realized_coordinates"][name]) for name in FREE_COORDINATES}
    columns = []
    values = {name: expected["realized_coordinates"][name] for name in FREE_COORDINATES}
    for name in FREE_COORDINATES:
        plus, minus = dict(values), dict(values); plus[name] += 1e-5; minus[name] -= 1e-5
        columns.append((np.array(adapter.evaluate(plus)["positions"]).ravel() - np.array(adapter.evaluate(minus)["positions"]).ravel()) / 2e-5)
    singular = np.linalg.svd(np.array(columns).T, compute_uv=False)
    report = {"configuration": config, "native_coordinate_errors": errors, "native_tolerance_rad_or_m": 1e-3,
        "marker_rms_m": np.sqrt(np.mean(result["residuals"] ** 2, axis=1)).tolist(),
        "marker_tolerance_m": 1e-4, "passes": bool(result["accepted"].all() and max(errors.values()) < 1e-3),
        "jacobian_rank_at_tested_pose": int((singular > 1e-6).sum()), "free_coordinates": list(FREE_COORDINATES),
        "singular_values": singular.tolist(), "rank_tolerance": 1e-6,
        "limitation": "Local rank and recovery at this synthetic flexed pose do not prove global or every-frame identifiability"}
    _write(output, report)
    return report
