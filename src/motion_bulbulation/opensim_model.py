"""Pinned existing OpenSim model, explicit observation stations and forward kinematics."""

import hashlib
from importlib.metadata import version
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np

from .movement import MovementRecord

K1_REVISION = "d9b05d470b1a481c222372c85b75772faf8f7792"
K1_SHA256 = "3f5c5f23e486073f2ad2aa4a4967ffe2fcdd582b1e355512bc54f70c36376bf4"
K1_URL = f"https://raw.githubusercontent.com/opensim-org/opensim-models/{K1_REVISION}/Models/Rajagopal/Rajagopal2016.osim"
K2_SHA256 = "8f30d0b64750b87eb7f705907862590535212b4afd7e919faa3fd7d1683d22ec"
K2_URL = f"https://raw.githubusercontent.com/opensim-org/opensim-models/{K1_REVISION}/Models/Rajagopal/RajagopalLaiUhlrich2023.osim"
MODEL_FILES = {"K1": "Rajagopal2016.osim", "K2": "RajagopalLaiUhlrich2023.osim"}
MAPPING_REVISION = "rajagopal-joint-parent-stations-1"
OBSERVATIONS = {f"{side}_{landmark}": {"joint": prefix + suffix, "frame": "parent"}
                for side, suffix in (("left", "l"), ("right", "r"))
                for landmark, prefix in (("hip", "hip_"), ("knee", "walker_knee_"),
                                         ("ankle", "ankle_"), ("shoulder", "acromial_"))}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def ensure_k1(path: Path) -> dict:
    return ensure_model(path, "K1")


def ensure_model(path: Path, model_id: str = "K1") -> dict:
    """Acquire one explicitly selected pinned asset; never repair a corrupt cache silently."""
    if model_id not in MODEL_FILES:
        raise ValueError(f"Unknown OpenSim model ID: {model_id}")
    expected, url = (K1_SHA256, K1_URL) if model_id == "K1" else (K2_SHA256, K2_URL)
    if not path.exists():
        with urlopen(url, timeout=60) as response:
            payload = response.read(2 * 1024 * 1024 + 1)
        if len(payload) > 2 * 1024 * 1024 or hashlib.sha256(payload).hexdigest() != expected:
            raise ValueError(f"Downloaded {model_id} model failed its pinned size/hash check")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    if sha256(path) != expected:
        raise ValueError(f"{model_id} model differs from its pinned asset hash")
    asset = {"id": model_id, "path": str(path.resolve()), "sha256": expected,
            "url": url, "repository_revision": K1_REVISION,
            "license_status": "No explicit license found in the pinned model package or repository root; original SimTK project was inaccessible. Local asset is not redistributed.",
            "publication_doi": "10.1109/TBME.2016.2586891"}
    if model_id == "K2":
        asset["publication_scope"] = "DOI identifies the base Rajagopal model, not a separate validation of this modified asset"
    return asset


def _vec(vector) -> list[float]:
    return [float(vector.get(i)) for i in range(3)]


class OpenSimModel:
    """Native model wrapper; direct assignment of locked/dependent coordinates is guarded."""

    def __init__(self, path: Path, *, expected_sha256: str = K1_SHA256, asset: dict | None = None):
        import opensim as osim
        self.osim = osim
        if sha256(path) != expected_sha256:
            raise ValueError("OpenSim model hash does not match its declared provenance")
        if expected_sha256 != K1_SHA256 and asset is None:
            raise ValueError("A modified model requires explicit asset provenance")
        self.asset = asset or {"id": "K1", "path": str(path.resolve()), "sha256": expected_sha256,
                               "url": K1_URL, "repository_revision": K1_REVISION}
        if self.asset.get("sha256") != expected_sha256:
            raise ValueError("Asset provenance hash disagrees with the loaded model")
        osim.Logger.setLevelString("error")
        self.model = osim.Model(str(path.resolve()))
        self.model.setUseVisualizer(False)
        self.initial_state = self.model.initSystem()
        self.coordinates = {c.getName(): c for c in self.model.getCoordinateSet()}
        self.couplings = []
        for constraint in self.model.getConstraintSet():
            coupled = osim.CoordinateCouplerConstraint.safeDownCast(constraint)
            if coupled is None:
                raise ValueError(f"Unsupported constraint class: {constraint.getConcreteClassName()}")
            independent = coupled.getIndependentCoordinateNames()
            function = osim.LinearFunction.safeDownCast(coupled.getFunction())
            if independent.getSize() != 1 or function is None:
                raise ValueError("Only inventoried single-input linear coordinate couplings are supported")
            self.couplings.append({"name": coupled.getName(), "class": coupled.getConcreteClassName(),
                "independent": independent.get(0), "dependent": coupled.getDependentCoordinateName(),
                "slope": function.getSlope(), "intercept": function.getIntercept(),
                "enforced": bool(coupled.isEnforced(self.initial_state))})
        self.dependent = {c["dependent"] for c in self.couplings}
        self.frames = {name: self.model.getJointSet().get(spec["joint"]).getParentFrame()
                       for name, spec in OBSERVATIONS.items()}

    def coordinate_values(self, state) -> dict:
        return {name: float(c.getValue(state)) for name, c in self.coordinates.items()}

    def landmarks(self, state) -> np.ndarray:
        self.model.realizePosition(state)
        return np.array([_vec(frame.getPositionInGround(state)) for frame in self.frames.values()])

    def inventory(self) -> dict:
        stations = {}
        for name, frame in self.frames.items():
            transform = frame.findTransformInBaseFrame()  # Retain SWIG owner while reading its Vec3.
            stations[name] = {**OBSERVATIONS.get(name, {}), "frame_path": frame.getAbsolutePathString(),
                              "body": frame.findBaseFrame().getName(),
                              "body_local_position_m": _vec(transform.p())}
        coords = []
        for name, coordinate in self.coordinates.items():
            unit = "m" if coordinate.getMotionType() == 2 else "rad"
            coords.append({"name": name, "motion_type": int(coordinate.getMotionType()), "units": unit,
                "range": [coordinate.getRangeMin(), coordinate.getRangeMax()],
                "default": coordinate.getDefaultValue(), "locked": coordinate.getDefaultLocked(),
                "clamped": coordinate.getDefaultClamped(), "dependent": name in self.dependent})
        return {"schema_version": 1, "model_name": self.model.getName(), "asset": self.asset,
            "software": {"opensim": version("opensim"), "build": self.osim.GetVersionAndDate()},
            "bodies": [{"name": b.getName(), "mass_kg": b.getMass()} for b in self.model.getBodySet()],
            "coordinates": coords, "constraints": self.couplings,
            "observation_mapping": stations, "mapping_revision": getattr(self, "full_body_fit_revision", MAPPING_REVISION),
            "gravity_m_s2": _vec(self.model.getGravity()),
            "geometry_dependencies": "External display meshes are not required for headless position evaluation; visualization is disabled.",
            "mapping_limitations": "Parent joint-frame origins approximate visual joint centers, not skin markers. Native knee translations can change knee-to-ankle center distance while attached body stations remain rigid.",
            "unsupported": ["Direct dependent-coordinate assignment", "Changing locked coordinates", "Ground contact and dynamics", "Anatomical identity between visual landmarks and model stations"]}

    def constraint_report(self, state) -> dict:
        values = self.coordinate_values(state)
        ranges = {name: values[name] < c.getRangeMin() - 1e-5 or values[name] > c.getRangeMax() + 1e-5
                  for name, c in self.coordinates.items() if name not in self.dependent}
        locks = {name: abs(values[name] - c.getDefaultValue()) > 1e-7
                 for name, c in self.coordinates.items() if c.getLocked(state)}
        residuals = {c["name"]: values[c["dependent"]] - c["slope"] * values[c["independent"]] - c["intercept"]
                     for c in self.couplings if c["enforced"]}
        return {"range_violations": [name for name, bad in ranges.items() if bad],
                "range_checks_omitted": {name: "Dependent patellar coordinate has a placeholder range; its linear coupling is checked instead" for name in sorted(self.dependent)},
                "lock_violations": [name for name, bad in locks.items() if bad],
                "coupling_residuals_rad": residuals,
                "passes": not any(ranges.values()) and not any(locks.values()) and all(abs(v) <= 1e-7 for v in residuals.values())}

    def evaluate(self, coordinates: dict | None = None) -> dict:
        requested = dict(coordinates or {})
        state = self.osim.State(self.initial_state)
        for name, value in requested.items():
            if name not in self.coordinates or name in self.dependent:
                raise ValueError(f"Unknown or dependent coordinate cannot be assigned: {name}")
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value):
                raise ValueError(f"Coordinate {name} must be finite")
            coordinate = self.coordinates[name]
            if coordinate.getLocked(state) and abs(value - coordinate.getValue(state)) > 1e-10:
                raise ValueError(f"Coordinate {name} is locked")
            if not coordinate.getRangeMin() <= value <= coordinate.getRangeMax():
                raise ValueError(f"Coordinate {name} exceeds its model range; no silent clipping")
            coordinate.setValue(state, value, False)
        self.model.assemble(state)
        return {"requested_coordinates": requested, "realized_coordinates": self.coordinate_values(state),
                "positions": self.landmarks(state).tolist(), "constraints": self.constraint_report(state)}

    def forward_record(self, configurations: list[dict], *, source_id: str | None = None) -> MovementRecord:
        if not configurations:
            raise ValueError("Forward evaluation requires at least one configuration")
        results = [self.evaluate(values) for values in configurations]
        positions = np.asarray([r["positions"] for r in results])
        return MovementRecord(positions=positions, joint_names=tuple(self.frames),
            timestamps_s=np.arange(len(results)) / 30, frame_indices=np.arange(len(results)),
            valid=np.ones(positions.shape[:2], dtype=bool), units="m",
            source={"kind": "synthetic", "id": source_id or f"{self.asset['id']}-forward",
                    "provenance": {"asset": self.asset, "mapping_revision": MAPPING_REVISION,
                                   "opensim": version("opensim"), "configurations": configurations}},
            coordinate_frame={"name": "opensim_ground", "axes": "Model x forward, y up, z right; not a calibrated video frame", "origin": "OpenSim ground origin"},
            metadata={"metric_ready": True, "synthetic_model_only": True,
                      "up_axis": {"verified": True, "vector": [0, 1, 0], "source": "Native model gravity; this does not establish video gravity"},
                      "observation_mapping_revision": MAPPING_REVISION},
            extras={"native_coordinates": [r["realized_coordinates"] for r in results],
                    "coordinate_units": {c["name"]: c["units"] for c in self.inventory()["coordinates"]},
                    "constraint_reports": [r["constraints"] for r in results]})


def probe_constraints(adapter: OpenSimModel) -> dict:
    """Measure the native API rather than infer enforcement from stored ranges."""
    coordinate = adapter.coordinates["knee_angle_r"]
    requested = coordinate.getRangeMax() + .2
    range_cases = []
    for clamped, enforce in ((True, False), (True, True), (False, True)):
        state = adapter.osim.State(adapter.initial_state)
        coordinate.setClamped(state, clamped)
        coordinate.setValue(state, requested, enforce)
        range_cases.append({"clamped": clamped, "enforce_constraints": enforce,
                            "requested_rad": requested, "realized_rad": coordinate.getValue(state)})
    state = adapter.osim.State(adapter.initial_state)
    locked = adapter.coordinates["subtalar_angle_r"]
    locked.setValue(state, .2, False)
    lock_case = {"coordinate": locked.getName(), "requested_rad": .2, "realized_rad": locked.getValue(state)}
    state = adapter.osim.State(adapter.initial_state)
    coordinate.setValue(state, 1.0, False)
    beta = adapter.coordinates["knee_angle_r_beta"]
    before = beta.getValue(state)
    adapter.model.assemble(state)
    return {"range_cases": range_cases, "locked_case": lock_case,
            "coupling_case": {"independent_rad": coordinate.getValue(state), "dependent_before_assembly_rad": before,
                              "dependent_after_assembly_rad": beta.getValue(state)},
            "conclusion": "Ranges alone do not constrain unchecked setters. Clamping needs constraint enforcement; locks reject changes; assembly realizes patellar coupling. Adapter rejects invalid requests before assembly."}


def export_model_smoke(model_path: Path, output: Path, *, model_id: str = "K1") -> dict:
    from .features import extract_features
    asset = ensure_model(model_path, model_id)
    adapter = OpenSimModel(model_path, expected_sha256=asset["sha256"], asset=asset)
    output.mkdir(parents=True, exist_ok=True)
    inventory = adapter.inventory()
    (output / "inventory.json").write_text(json.dumps(inventory, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    configurations = [{}, {"hip_flexion_r": .5, "hip_flexion_l": .5, "knee_angle_r": 1.0, "knee_angle_l": 1.0}]
    movement = adapter.forward_record(configurations)
    movement.save(output / "forward.json")
    features = extract_features(movement)
    features.save(output / "features.json")
    probes = probe_constraints(adapter)
    (output / "constraints.json").write_text(json.dumps(probes, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    summary = {"asset_sha256": asset["sha256"], "bodies": len(inventory["bodies"]),
               "coordinates": len(inventory["coordinates"]), "constraints": len(inventory["constraints"]),
               "geometric_features_deg": features.to_dict()["values"],
               "native_knee_flexion_rad": [0.0, 1.0],
               "artifacts": [str(output / name) for name in ("inventory.json", "forward.json", "features.json", "constraints.json")]}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def export_forward(model_path: Path, configurations_path: Path, output: Path, *, model_id: str = "K1") -> dict:
    if output.resolve() in (model_path.resolve(), configurations_path.resolve()):
        raise ValueError("Forward output must not overwrite its model or configurations")
    asset = ensure_model(model_path, model_id)
    configurations = json.loads(configurations_path.read_text(encoding="utf-8"))
    if not isinstance(configurations, list) or any(not isinstance(item, dict) for item in configurations):
        raise ValueError("Coordinates file must contain a list of coordinate dictionaries in native units")
    record = OpenSimModel(model_path, expected_sha256=asset["sha256"], asset=asset).forward_record(configurations)
    record.save(output)
    return {"artifact": str(output), "frames": len(record.frame_indices), "model_sha256": asset["sha256"]}


def compare_inventories(first: dict, second: dict) -> dict:
    """Report exact differences in the adapter's inventoried quantities, not all model physics."""
    differences = {}
    for section in ("bodies", "coordinates", "constraints", "observation_mapping"):
        a, b = first[section], second[section]
        if isinstance(a, list):
            a, b = {v["name"]: v for v in a}, {v["name"]: v for v in b}
        changes = {}
        for name in sorted(a.keys() | b.keys()):
            if a.get(name) != b.get(name):
                changes[name] = {field: {"first": a.get(name, {}).get(field), "second": b.get(name, {}).get(field)}
                    for field in sorted(a.get(name, {}).keys() | b.get(name, {}).keys())
                    if a.get(name, {}).get(field) != b.get(name, {}).get(field)}
        differences[section] = {"first_count": len(a), "second_count": len(b), "changes": changes}
    return {"first_asset": first["asset"], "second_asset": second["asset"], "differences": differences,
            "scope": "Body names/masses, coordinate units/ranges/defaults/locks/clamps, linear couplings and observation attachments. This is not a comparison of muscle, force or inertia properties."}
