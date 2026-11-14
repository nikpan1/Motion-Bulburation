"""Cached P2 records with explicit input support and unresolved native 3D scale."""

from collections import Counter
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess

import numpy as np

from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .p2_smoke import REVISION, acquire_assets, extract_source, sha256
from .pose_adapter import selection_roi
from .video_reader import get_case, load_manifest

ADAPTER_REVISION = "yolo26s-motionbert-lite-record-1"
COCO_NAMES = ("nose", "left_eye", "right_eye", "left_ear", "right_ear", "left_shoulder",
              "right_shoulder", "left_elbow", "right_elbow", "left_wrist", "right_wrist",
              "left_hip", "right_hip", "left_knee", "right_knee", "left_ankle", "right_ankle")
H36M_NAMES = ("pelvis", "right_hip", "right_knee", "right_ankle", "left_hip", "left_knee",
              "left_ankle", "spine", "neck", "nose", "head", "left_shoulder", "left_elbow",
              "left_wrist", "right_shoulder", "right_elbow", "right_wrist")
CONTRIBUTORS = ((11, 12), (12,), (14,), (16,), (11,), (13,), (15,), (5, 6, 11, 12),
                (5, 6), (0,), (1, 2), (5,), (7,), (9,), (6,), (8,), (10,))
DEFAULT_OPTIONS = {"image_size": 640, "box_threshold": .25, "keypoint_threshold": .5,
                   "selection_threshold": .5, "window_length": 243, "device": "cuda:0",
                   "normalization": "official_sequence_crop_scale_1", "flip": True,
                   "rootrel": False, "gap_policy": "split_contiguous_selected_frames"}
ARTIFACTS = {"world.json", "image.json", "overlay.jpg", "native-detections.json",
             "normalized-input.npy", "native3d.npy", "transforms.json", "inference.json"}
SOFTWARE = ("torch", "torchvision", "ultralytics", "numpy", "opencv-python", "easydict", "pyyaml")


def write_json(path: Path, value: dict | list) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def validate_options(options: dict) -> None:
    if set(options) != set(DEFAULT_OPTIONS):
        raise ValueError("Unknown or missing P2 options")
    for name in ("box_threshold", "keypoint_threshold", "selection_threshold"):
        if type(options[name]) not in (int, float) or not 0 < options[name] <= 1:
            raise ValueError(f"Invalid P2 {name}")
    for name in set(DEFAULT_OPTIONS) - {"box_threshold", "keypoint_threshold", "selection_threshold"}:
        if options[name] != DEFAULT_OPTIONS[name] or type(options[name]) is not type(DEFAULT_OPTIONS[name]):
            raise ValueError(f"P2 requires the verified {name} setting")


def select_person(points: np.ndarray, image_size_hw, roi, threshold: float) -> tuple[int | None, str, list[str]]:
    """Retain reasons for every candidate; never choose by detection score."""
    points = np.asarray(points, dtype=float)
    if points.size == 0:
        return None, "missing", []
    if points.ndim != 3 or points.shape[1:] != (17, 3) or not np.isfinite(points).all():
        raise ValueError("YOLO output must be finite detections x 17 x 3")
    height, width = image_size_hw
    reasons, eligible = [], []
    for i, pose in enumerate(points):
        x, y = pose[[11, 12], :2].mean(axis=0) / [width, height]
        reason = "eligible"
        if not np.all(pose[11:17, 2] >= threshold):
            reason = "incomplete_lower_body"
        elif not (roi[0] <= x <= roi[2] and roi[1] <= y <= roi[3]):
            reason = "outside_roi"
        if reason == "eligible":
            eligible.append(i)
        reasons.append(reason)
    if len(eligible) == 1:
        return eligible[0], "selected", reasons
    return None, "ambiguous" if eligible else "no_eligible_person", reasons


def coco_to_h36m(coco: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Match the smoke bridge and official Halpe conversion, preserve support."""
    coco = np.asarray(coco, dtype=float)
    if coco.ndim != 3 or coco.shape[1:] != (17, 3) or not np.isfinite(coco).all():
        raise ValueError("Mapping requires finite selected COCO17 observations")
    if np.any((coco[..., 2] < 0) | (coco[..., 2] > 1)):
        raise ValueError("COCO confidence must lie in [0,1]")
    # The smoke's intermediate Halpe array used float32 for all copied/derived points.
    halpe = np.zeros((len(coco), 26, 3), dtype=np.float32)
    halpe[:, :17] = coco
    for target, left, right in ((17, 1, 2), (18, 5, 6), (19, 11, 12)):
        halpe[:, target, :2] = (coco[:, left, :2] + coco[:, right, :2]) / 2
        halpe[:, target, 2] = np.minimum(coco[:, left, 2], coco[:, right, 2])
    halpe = halpe.astype(float)
    mapped = halpe[:, [19, 12, 14, 16, 11, 13, 15, 19, 18, 0, 17, 5, 7, 9, 6, 8, 10]].copy()
    mapped[:, 7] = (halpe[:, 18] + halpe[:, 19]) * .5
    support = np.stack([coco[:, indices, 2].min(axis=1) for indices in CONTRIBUTORS], axis=1)
    return mapped, support


def normalize_sequence(mapped: np.ndarray) -> tuple[np.ndarray, dict]:
    """Official crop_scale([1,1]), once over all selected frames of the repetition."""
    coords = mapped[mapped[..., 2] != 0][:, :2]
    if len(coords) < 4:
        raise ValueError("Insufficient supported coordinates for P2 normalization")
    low, high = coords.min(axis=0), coords.max(axis=0)
    scale = float(np.max(high - low))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Degenerate P2 normalization scale")
    origin = (low + high - scale) / 2
    result = mapped.copy()
    result[..., :2] = ((mapped[..., :2] - origin) / scale - .5) * 2
    result = np.clip(result, -1, 1).astype(np.float32)
    return result, {"xmin_ymin": low.tolist(), "xmax_ymax": high.tolist(), "square_origin_xy": origin.tolist(),
                    "scale_pixels": scale, "formula": "clip(2*((xy-square_origin)/scale-0.5), -1, 1)",
                    "bounds_support": "nonzero network input confidence across selected frames",
                    "scope": "whole repetition; unavailable frames excluded; no temporal interpolation",
                    "network_confidence": "unchanged except official clip; spine averages neck/pelvis confidence",
                    "output_dtype": "float32"}


def temporal_windows(selected: np.ndarray, frame_indices: np.ndarray, maximum: int = 243) -> list[tuple[int, int]]:
    """Half-open row intervals, with neither padding nor context across gaps."""
    selected, indices = np.asarray(selected), np.asarray(frame_indices)
    if selected.dtype.kind != "b" or selected.ndim != 1 or indices.shape != selected.shape or type(maximum) is not int or not 1 <= maximum <= 243:
        raise ValueError("Invalid P2 temporal-window arguments")
    windows, start = [], None
    for i in range(len(selected) + 1):
        boundary = i == len(selected) or not selected[i] or (i > 0 and indices[i] != indices[i - 1] + 1)
        if start is not None and (boundary or i - start == maximum):
            windows.append((start, i))
            start = None
        if i < len(selected) and selected[i] and start is None:
            start = i
    return windows


def build_records(coco: np.ndarray, native: np.ndarray, support: np.ndarray, descriptor: dict,
                  statuses: list[str], transforms: dict) -> tuple[MovementRecord, MovementRecord]:
    """Mask unsupported predictions while retaining their native values for audit."""
    case, options = descriptor["case"], descriptor["options"]
    indices = np.arange(case["first_frame"], case["last_frame"] + 1)
    source = {"kind": "video_estimate", "id": case["case_id"], "provenance": descriptor}
    metadata = {"cache_key": semantic_hash(descriptor), "metric_ready": False, "gravity_axis": None,
                "uncertainty": "Monocular native model scale, depth axis, gravity, joint correspondence and dataset synchronization are unverified",
                "person_selection": "one candidate inside manifest ROI with both hips/knees/ankles >= selection_threshold; reject ties",
                "selection_coverage_caution": "Lower-body completeness may reduce coverage relative to P1",
                "angular_diagnostic_only": True}
    selected = np.array([status == "selected" for status in statuses])[:, None]
    confidence_meaning = "Minimum contributing YOLO 2D keypoint confidence; input support only, not MotionBERT confidence or calibrated 3D uncertainty"
    world = MovementRecord(native, H36M_NAMES, indices / case["fps"], indices,
                           selected & np.isfinite(native).all(axis=2) & (support >= options["keypoint_threshold"]), source,
                           {"name": "motionbert_native", "axes": "Native learned image-related x/y/z; input x right and y down; physical depth sign and gravity unverified",
                            "origin": "Normalized input crop; root z zero only on first frame of each temporal window"}, "model_normalized",
                           confidence=support, confidence_meaning=confidence_meaning,
                           metadata={**metadata, "transforms": transforms,
                                     "validity_rule": "selected person AND finite model prediction AND every contributing observed 2D confidence >= keypoint_threshold"},
                           extras={"selection_status": statuses, "derived_joints": [len(v) > 1 for v in CONTRIBUTORS],
                                   "network_input_confidence_note": "Spine channel averages neck/pelvis confidence per official converter; validity uses minimum of all contributors"})
    image = MovementRecord(coco[..., :2], COCO_NAMES, indices / case["fps"], indices,
                           selected & np.isfinite(coco[..., :2]).all(axis=2) & (coco[..., 2] >= options["keypoint_threshold"]), source,
                           {"name": "image", "axes": "x right, y down in original image pixels", "origin": "top-left image corner"}, "px",
                           confidence=coco[..., 2], confidence_meaning="YOLO 2D keypoint confidence; not calibrated localization error",
                           metadata={**metadata, "validity_rule": "selected person AND finite pixels AND keypoint confidence >= threshold"},
                           extras={"selection_status": statuses, "derived_joints": [False] * 17})
    return world, image


def environment_identity(python: Path) -> dict:
    code = "import json,platform,importlib.metadata as m;print(json.dumps({'python':platform.python_version(), 'packages':{n:m.version(n) for n in " + repr(SOFTWARE) + "}}))"
    process = subprocess.run([str(python), "-c", code], capture_output=True, text=True, timeout=60)
    if process.returncode:
        raise ValueError(f"Cannot inspect P2 environment: {process.stderr}")
    return json.loads(process.stdout)


def descriptor_for(case: dict, manifest_hash: str, assets: dict, config_hash: str, software: dict, options: dict) -> dict:
    identity = {name: item["sha256"] for name, item in assets.items()}
    code = {name: sha256(Path(__file__).with_name(name)) for name in ("p2_adapter.py", "p2_adapter_worker.py", "p2_smoke.py", "video_reader.py")}
    return {"adapter_revision": ADAPTER_REVISION, "manifest_sha256": manifest_hash, "case": deepcopy(case),
            "model_sha256": semantic_hash(identity), "asset_sha256": identity, "config_sha256": config_hash,
            "software": software, "options": deepcopy(options), "implementation_sha256": code}


def read_cache(directory: Path, descriptor: dict) -> dict | None:
    try:
        entry = json.loads((directory / "cache.json").read_text(encoding="utf-8"))
        if entry["descriptor"] != descriptor or set(entry["checksums"]) != ARTIFACTS:
            return None
        if any(sha256(directory / name) != digest for name, digest in entry["checksums"].items()):
            return None
        case = descriptor["case"]
        key = semantic_hash(descriptor)
        indices = np.arange(case["first_frame"], case["last_frame"] + 1)
        records = {}
        for name, joints, units, frame in (("world", H36M_NAMES, "model_normalized", "motionbert_native"), ("image", COCO_NAMES, "px", "image")):
            record = MovementRecord.load(directory / f"{name}.json")
            if (record.source != {"kind": "video_estimate", "id": case["case_id"], "provenance": descriptor}
                    or record.metadata["cache_key"] != key or record.joint_names != joints or record.units != units
                    or record.coordinate_frame["name"] != frame or not np.array_equal(record.frame_indices, indices)
                    or not np.allclose(record.timestamps_s, indices / case["fps"], rtol=0, atol=1e-12)):
                return None
            records[name] = record
        timings = json.loads((directory / "inference.json").read_text(encoding="utf-8"))
        if timings["descriptor_sha256"] != key:
            return None
        for name in ("yolo_seconds", "lifting_seconds", "worker_seconds"):
            if type(timings[name]) not in (int, float) or not np.isfinite(timings[name]) or timings[name] < 0:
                return None
        native = np.load(directory / "native3d.npy", allow_pickle=False)
        if not np.array_equal(native, records["world"].positions, equal_nan=True):
            return None
        return {"case_id": case["case_id"], "cache_key": key, "frame_count": len(indices),
                "selection_counts": dict(Counter(records["world"].extras["selection_status"])),
                "inference_seconds": timings["yolo_seconds"] + timings["lifting_seconds"],
                "timing": timings, "world_record": str(directory / "world.json"),
                "image_record": str(directory / "image.json"), "overlay": str(directory / "overlay.jpg"),
                "native3d": str(directory / "native3d.npy"), "native_detections": str(directory / "native-detections.json")}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def export_p2(dataset_root: Path, manifest_path: Path, case_id: str, output: Path,
              *, python: Path = Path(".venv-p2/Scripts/python.exe"), asset_root: Path = Path("data/poc"),
              options: dict | None = None, allow_held_out: bool = False) -> dict:
    """Export or verify a cache hit; held-out inference requires explicit authorization."""
    options = {**DEFAULT_OPTIONS, **(options or {})}
    validate_options(options)
    manifest = load_manifest(manifest_path)
    case = get_case(manifest, case_id, allow_held_out=allow_held_out)
    selection_roi(case)
    root, output, python, asset_root = dataset_root.resolve(), output.resolve(), python.resolve(), asset_root.resolve()
    video = (root / case["video_path"]).resolve()
    if not video.is_relative_to(root) or output.is_relative_to(root) or asset_root.is_relative_to(root):
        raise ValueError("P2 source/output paths violate dataset boundaries")
    if sha256(video) != case["video_sha256"]:
        raise ValueError("Video checksum differs from the frozen manifest")
    if not python.is_file():
        raise ValueError("Missing isolated P2 interpreter")
    assets = acquire_assets(asset_root)
    vendor = asset_root / "vendor" / f"MotionBERT-{REVISION}"
    extract_source(Path(assets["source"]["path"]), vendor)
    config = vendor / "configs/pose3d/MB_ft_h36m_global_lite.yaml"
    descriptor = descriptor_for(case, manifest["semantic_sha256"], assets, sha256(config), environment_identity(python), options)
    directory = output / semantic_hash(descriptor)
    summary = read_cache(directory, descriptor)
    if summary is not None:
        return {**summary, "cache_hit": True}
    directory.mkdir(parents=True, exist_ok=True)
    # Baseline: S2.21 80 frames <10 s total compute/imports; 20x margin plus 60 s startup.
    timeout_seconds = min(1800, max(120, int(60 + case["frame_count"] * 2.5)))
    request = {"dataset_root": str(root), "directory": str(directory), "descriptor": descriptor,
               "assets": assets, "vendor": str(vendor), "config": str(config), "timeout_seconds": timeout_seconds}
    write_json(directory / "request.json", request)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
    for key, folder in (("YOLO_CONFIG_DIR", "yolo-config"), ("MPLCONFIGDIR", "mpl-config"), ("TORCH_HOME", "torch-cache")):
        (asset_root / folder).mkdir(exist_ok=True)
        env[key] = str(asset_root / folder)
    env.update({"MPLBACKEND": "Agg", "YOLO_OFFLINE": "true", "YOLO_AUTOINSTALL": "false"})
    try:
        with (directory / "worker.log").open("w", encoding="utf-8") as log:
            process = subprocess.run([str(python), "-m", "motion_bulbulation.p2_adapter_worker", str(directory / "request.json")],
                                     env=env, stdout=log, stderr=subprocess.STDOUT, timeout=timeout_seconds)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"P2 worker exceeded {timeout_seconds}s; see {directory / 'worker.log'}") from exc
    if process.returncode:
        raise ValueError(f"P2 adapter worker failed; see {directory / 'worker.log'}")
    write_json(directory / "cache.json", {"descriptor": descriptor, "checksums": {name: sha256(directory / name) for name in sorted(ARTIFACTS)}})
    summary = read_cache(directory, descriptor)
    if summary is None:
        raise ValueError("P2 worker artifacts failed cache verification")
    return {**summary, "cache_hit": False}
