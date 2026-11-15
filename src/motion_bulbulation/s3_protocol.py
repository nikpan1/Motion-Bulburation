"""Version and isolate S3 protocols and generated artifacts."""

import json
from math import isfinite
from os.path import abspath
from pathlib import Path
from tempfile import NamedTemporaryFile

from .data_audit import digest
from .experiment_manifest import semantic_hash

REPOSITORY = Path(__file__).resolve().parents[2]
CONFIG_ROOT = REPOSITORY / "configs" / "s3"
RUN_ROOT = REPOSITORY / "data" / "poc" / "runs" / "s3"
REVISION = "model-guided-1"
SECTIONS = {"alignment", "parameters", "quality", "criterion", "search", "evaluation"}
ROUTES = {"P1/K1", "P1/K2", "P2/K1", "P2/K2"}
FULL_BODY_FIT = "s3-full-body-ik-1"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict) -> None:
    if Path(abspath(path)).is_relative_to(RUN_ROOT):
        path = output_directory(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                            delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(content)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def verify_baseline(directory: Path) -> dict:
    baseline = read_json(CONFIG_ROOT / "baseline.json")
    for name, expected in baseline["files"].items():
        if digest(directory / name) != expected:
            raise ValueError(f"S2.26 baseline checksum mismatch: {name}")
    protocol = read_json(directory / "protocol.json")
    checksum = protocol.pop("semantic_sha256")
    summary = read_json(directory / "summary.json")
    if (checksum != semantic_hash(protocol) or checksum != baseline["protocol_semantic_sha256"]
            or summary["protocol_sha256"] != checksum or summary["status"] != baseline["status"]):
        raise ValueError("S2.26 baseline protocol or acceptance status differs")
    return baseline


def _require_fields(value, fields, label: str) -> None:
    if not isinstance(value, dict) or value.keys() != set(fields):
        raise ValueError(f"S3 {label} needs exactly these fields: {', '.join(sorted(fields))}")


def _number(value, minimum: float = 0, maximum: float = float("inf"), *,
            allow_minimum: bool = False) -> bool:
    return (type(value) in (int, float) and value <= maximum and isfinite(value)
            and (value >= minimum if allow_minimum else value > minimum))


def _list_of(value, supported: set, label: str) -> None:
    if (not isinstance(value, list) or not value or any(
        not isinstance(item, str) or item not in supported for item in value
    ) or len(value) != len(set(value))):
        raise ValueError(f"S3 {label} requires a nonempty, unique list of supported names")


def _validate_alignment(policy: dict, *, frozen: bool) -> None:
    from .dtw import DEFAULT_COST_FEATURES

    _require_fields(policy, ("samples", "cost_features", "radii", "minimum_coverage",
                             "limits", "selected_radius"), "alignment")
    samples, radii, radius = policy["samples"], policy["radii"], policy["selected_radius"]
    if type(samples) is not int or samples < 2:
        raise ValueError("S3 alignment samples must be an integer of at least two")
    if (not isinstance(radii, list) or not radii
            or any(type(item) is not int or not 0 <= item < samples for item in radii)
            or sorted(set(radii)) != radii):
        raise ValueError("S3 alignment radii must be ascending unique integers below the sample count")
    if (radius is not None or frozen) and (type(radius) is not int or radius not in radii):
        raise ValueError("S3 alignment selected radius must be one of the declared radii")
    _list_of(policy["cost_features"], set(DEFAULT_COST_FEATURES), "alignment cost features")
    if not _number(policy["minimum_coverage"], maximum=1):
        raise ValueError("S3 alignment minimum coverage must be in (0, 1]")
    limits = policy["limits"]
    if limits is None and not frozen:
        return
    _require_fields(limits, ("boundary_fraction", "max_repeated_match", "max_local_stretch_deviation"),
                    "alignment quality limits")
    if (not _number(limits["boundary_fraction"], maximum=1, allow_minimum=True)
            or type(limits["max_repeated_match"]) is not int
            or not 1 <= limits["max_repeated_match"] <= samples
            or not _number(limits["max_local_stretch_deviation"], maximum=max(1, samples - 2),
                           allow_minimum=True)):
        raise ValueError("Invalid S3 alignment boundary, repeat or stretch limits")


def _validate_parameters(policy: dict) -> None:
    from .parameter_registry import REVISION as REGISTRY_REVISION

    fields = {"registry", "supported_routes"}
    if isinstance(policy, dict) and "full_body_fit" in policy:
        fields.add("full_body_fit")
        if policy["full_body_fit"] != FULL_BODY_FIT:
            raise ValueError("Unsupported S3 full-body fit revision")
    _require_fields(policy, fields, "parameter registry")
    if policy["registry"] != REGISTRY_REVISION:
        raise ValueError("Unsupported S3 parameter registry revision")
    _list_of(policy["supported_routes"], ROUTES, "parameter routes")


def _validate_phase_options(protocol):
    if "stabilization" in protocol:
        smoothing = protocol["stabilization"]
        _require_fields(smoothing, ("radius_2d_s", "radius_3d_s", "maximum_gap_frames",
                                    "maximum_gap_s", "segment_change"), "stabilization")
        if (not all(_number(smoothing[key], maximum=.5) for key in (
                "radius_2d_s", "radius_3d_s", "maximum_gap_s", "segment_change"))
                or type(smoothing["maximum_gap_frames"]) is not int
                or not 0 <= smoothing["maximum_gap_frames"] <= 4):
            raise ValueError("Invalid S3 stabilization limits")
        if protocol["parameters"].get("full_body_fit") != FULL_BODY_FIT:
            raise ValueError("Stabilized input requires refitting the full-body model")
    if "phase_matching" in protocol:
        phase = protocol["phase_matching"]
        fractions = ("bottom_depth_fraction", "maximum_bottom_error_fraction", "maximum_mean_cost")
        _require_fields(phase, (*fractions, "minimum_knee_excursion_deg", "pelvis_weight", "trend_weight",
                                "bottom_weight", "shape_window_samples", "radius"), "phase matching")
        if (not all(_number(phase[key], maximum=1) for key in fractions)
                or not _number(phase["minimum_knee_excursion_deg"], maximum=180)
                or not all(_number(phase[key], maximum=10) for key in ("pelvis_weight", "trend_weight", "bottom_weight"))
                or type(phase["shape_window_samples"]) is not int
                or not 1 <= phase["shape_window_samples"] < protocol["alignment"]["samples"] // 4
                or type(phase["radius"]) is not int
                or not 1 <= phase["radius"] < protocol["alignment"]["samples"]):
            raise ValueError("Invalid S3 phase matching limits")


def _validate_quality(policy: dict, routes: set) -> None:
    _require_fields(policy, ("replay_tolerance", "routes"), "quality")
    tolerances = policy["replay_tolerance"]
    _require_fields(tolerances, ("m", "model_normalized"), "quality replay tolerances")
    if any(not _number(value) for value in tolerances.values()):
        raise ValueError("S3 quality replay tolerances must be positive and finite")
    _require_fields(policy["routes"], routes, "quality routes")
    for route, settings in policy["routes"].items():
        _require_fields(settings, ("maximum_marker_rms", "perturbation", "initialization_deg",
                                   "maximum_parameter_delta_deg"), f"quality route {route}")
        if any(not _number(value, maximum=180 if key.endswith("_deg") else float("inf"))
               for key, value in settings.items()):
            raise ValueError(f"S3 quality limits must be positive and finite for {route}")


def _validate_evaluation(policy: dict, routes: set) -> None:
    required = ("revision", "selection", "partition", "alignments", "generators", "legacy",
                "compatibility", "p2_scope")
    _require_fields(policy, required, "evaluation")
    if (policy["revision"] != "p4-factorial-1" or policy["partition"] != "development"
            or policy["p2_scope"] != "normalized_diagnostic"
            or not isinstance(policy["selection"], str) or not policy["selection"].strip()):
        raise ValueError("Unsupported S3 evaluation scope or case selection")
    if policy["alignments"] != ["linear", "dtw"] or policy["generators"] != [
        "legacy_deepest_five", "model_guided"
    ]:
        raise ValueError("S3 evaluation requires the declared factorial alignment and generator conditions")
    _list_of(policy["compatibility"], ROUTES - {"P1/K1"}, "compatibility routes")
    if not {"P1/K1", *policy["compatibility"]}.issubset(routes):
        raise ValueError("S3 evaluation includes an undeclared pose or model route")
    _require_fields(policy["legacy"], ("deepest_frames", "difference_tolerance_deg"),
                    "evaluation legacy condition")
    if (type(policy["legacy"]["deepest_frames"]) is not int or policy["legacy"]["deepest_frames"] != 5
            or not _number(policy["legacy"]["difference_tolerance_deg"], maximum=180)):
        raise ValueError("S3 legacy comparison requires five frames and a finite angular tolerance")


def load_s3_protocol(path: Path, *, evaluation: bool = False) -> dict:
    from .criterion import validate_criterion
    from .model_proposals import validate_search

    protocol = read_json(path)
    fields = SECTIONS | {"schema_version", "revision", "status", "baseline_protocol_sha256"}
    optional = {"stabilization", "phase_matching"}
    if (not isinstance(protocol, dict) or not fields.issubset(protocol) or protocol.keys() - (fields | optional)
            or type(protocol["schema_version"]) is not int
            or protocol["schema_version"] != 1 or protocol["revision"] != REVISION
            or protocol["status"] not in ("draft", "frozen")):
        raise ValueError("Unsupported S3 protocol schema, revision or status")
    baseline = read_json(CONFIG_ROOT / "baseline.json")
    if protocol["baseline_protocol_sha256"] != baseline["protocol_semantic_sha256"]:
        raise ValueError("S3 protocol refers to a different S2 baseline")
    if any(value is not None and not isinstance(value, dict)
           for key, value in protocol.items() if key in SECTIONS):
        raise ValueError("S3 policy sections must be objects or explicitly pending")
    frozen = protocol["status"] == "frozen"
    if evaluation and not frozen:
        raise ValueError("S3 evaluation requires a frozen protocol")
    if frozen and any(protocol[key] is None for key in SECTIONS):
        raise ValueError("Frozen S3 protocol has incomplete policies")
    _validate_alignment(protocol["alignment"], frozen=frozen)
    _validate_parameters(protocol["parameters"])
    _validate_phase_options(protocol)
    routes = set(protocol["parameters"]["supported_routes"])
    if protocol["quality"] is not None:
        _validate_quality(protocol["quality"], routes)
    if protocol["criterion"] is not None:
        validate_criterion(protocol["criterion"])
    if protocol["search"] is not None:
        validate_search(protocol["search"])
    if protocol["evaluation"] is not None:
        if "full_body_fit" in protocol["parameters"]:
            raise ValueError("The frozen P4 factorial evaluation uses the original S3 fit")
        _validate_evaluation(protocol["evaluation"], routes)
    return protocol


def output_directory(path: Path) -> Path:
    path = path.resolve()
    # Keep the S3 directory name fixed even if it was replaced by a link.
    if not path.is_relative_to(RUN_ROOT):
        raise ValueError("S3 artifacts must stay under data/poc/runs/s3")
    return path


def checkpoint_key(protocol: dict, revision: str, sources: dict) -> str:
    return semantic_hash({"schema": REVISION, "protocol": semantic_hash(protocol),
                          "stage_revision": revision, "sources": sources})
