"""Isolated CUDA execution for the P2 record adapter."""

from dataclasses import replace
import json
from pathlib import Path
import sys
from time import perf_counter

import cv2
import numpy as np

from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .p2_adapter import (COCO_NAMES, CONTRIBUTORS, H36M_NAMES, build_records, coco_to_h36m,
                         normalize_sequence, select_person, temporal_windows, write_json)
from .p2_smoke import sha256
from .pose_adapter import selection_roi
from .video_reader import iter_repetition


def lift(normalized: np.ndarray, windows: list, vendor: Path, config: Path, checkpoint: Path) -> tuple[np.ndarray, float]:
    """Exact official backbone, strict weights, flip averaging and root convention."""
    import torch
    sys.path.insert(0, str(vendor))
    from lib.utils.tools import get_config
    from lib.utils.learning import load_backbone
    from lib.utils.utils_data import flip_data
    args = get_config(str(config))
    model = torch.nn.DataParallel(load_backbone(args)).cuda()
    state = torch.load(checkpoint, weights_only=False, map_location="cpu")
    model.load_state_dict(state["model_pos"], strict=True)
    model.eval()
    result = np.full(normalized.shape, np.nan, dtype=np.float32)
    elapsed = 0.0
    with torch.no_grad():
        for first, end in windows:
            batch = torch.from_numpy(normalized[first:end][None]).cuda()
            torch.cuda.synchronize()
            started = perf_counter()
            predicted = (model(batch) + flip_data(model(flip_data(batch)))) / 2.0
            predicted[:, 0, 0, 2] = 0  # Exact official rootrel=False per-window behavior.
            result[first:end] = predicted[0].cpu().numpy()
            torch.cuda.synchronize()
            elapsed += perf_counter() - started
    if not np.isfinite(result[np.isfinite(normalized).all(axis=(1, 2))]).all():
        raise ValueError("MotionBERT produced nonfinite predictions")
    return result, elapsed


def refine_cached_pose(job):
    """Lift stabilized 2D points with the same pinned MotionBERT assets and pose selection."""
    from .s3_protocol import REPOSITORY

    def local_asset(path):
        path = Path(path).resolve()
        if not path.is_relative_to(REPOSITORY / "data" / "poc") or "papers" in map(str.lower, path.parts):
            raise ValueError("MotionBERT refinement requires local verified experiment paths")
        return path

    image = MovementRecord.load(local_asset(job["image"]))
    previous = MovementRecord.load(local_asset(job["original_world"]))
    request = json.loads(local_asset(job["upstream_request"]).read_text(encoding="utf-8"))
    descriptor = request["descriptor"]
    config, vendor = local_asset(request["config"]), local_asset(request["vendor"])
    checkpoint = local_asset(request["assets"]["checkpoint"]["path"])
    if (image.source != previous.source or image.source["provenance"] != descriptor
            or sha256(config) != descriptor["config_sha256"]
            or sha256(checkpoint) != descriptor["asset_sha256"]["checkpoint"]
            or tuple(image.joint_names) != tuple(COCO_NAMES)):
        raise ValueError("Stabilized P2 image and model provenance differ")
    left, right = image.joint_names.index("left_hip"), image.joint_names.index("right_hip")
    selected = image.valid[:, [left, right]].all(axis=1)
    centers = image.positions[selected][:, [left, right]].mean(axis=1)
    points = np.where(image.valid[selected, :, None], image.positions[selected], centers[:, None])
    confidence = np.where(image.valid[selected], np.clip(image.confidence[selected], 0, 1), 0)
    normalized = np.full(previous.positions.shape, np.nan, dtype=np.float32)
    support = np.full(previous.valid.shape, np.nan)
    transforms = {"available": False}
    if selected.any():
        coco = np.concatenate((points, confidence[..., None]), axis=2)
        mapped, support[selected] = coco_to_h36m(coco)
        normalized[selected], transforms = normalize_sequence(mapped)
    windows = temporal_windows(selected, image.frame_indices, descriptor["options"]["window_length"])
    native, seconds = lift(normalized, windows, vendor, config, checkpoint) if windows else (normalized, 0.)
    interpolated = np.asarray(image.extras["stabilization_interpolated"])
    contributors = np.column_stack([interpolated[:, indices].any(axis=1) for indices in CONTRIBUTORS])
    output = replace(previous, positions=native, valid=np.isfinite(native).all(axis=2) & (support > 0),
                     confidence=support, metadata={**previous.metadata, "lifted_image_sha256": semantic_hash(image.to_dict()),
                        "validity_rule": "Finite MotionBERT output with supported contributing stable 2D joints",
                        "transforms": {**previous.metadata["transforms"], "normalization": transforms,
                                       "windows": [{"first_row": first, "end_row_exclusive": end} for first, end in windows]}},
                     extras={**previous.extras, "interpolated_2d_contributors": contributors.tolist()})
    write_json(local_asset(job["output"]), output.to_dict())
    print(f"MotionBERT refinement used {int(selected.sum())} frames in {seconds:.3f} s")


def run(request: dict) -> None:
    import torch
    from ultralytics import YOLO, settings
    settings.update({"sync": False})
    started = perf_counter()
    if not torch.cuda.is_available():
        raise ValueError("P2 verified execution requires CUDA")
    directory = Path(request["directory"])
    descriptor, assets = request["descriptor"], request["assets"]
    for name, asset in assets.items():
        if sha256(Path(asset["path"])) != descriptor["asset_sha256"][name]:
            raise ValueError("P2 asset changed before worker inference")
    if sha256(Path(request["config"])) != descriptor["config_sha256"]:
        raise ValueError("P2 config changed before worker inference")
    case, options = descriptor["case"], descriptor["options"]
    roi = selection_roi(case)
    count = case["frame_count"]
    indices = np.arange(case["first_frame"], case["last_frame"] + 1)
    coco = np.full((count, 17, 3), np.nan)
    statuses, detections, selected_rows = [], [], np.zeros(count, dtype=bool)
    model = YOLO(assets["yolo"]["path"], task="pose")
    elapsed = 0.0
    overlay_saved = False
    first_image = None
    for row, frame in enumerate(iter_repetition(Path(request["dataset_root"]), case)):
        torch.cuda.synchronize()
        before = perf_counter()
        result = model.predict(frame.bgr, device=0, imgsz=options["image_size"], conf=options["box_threshold"], verbose=False)[0]
        torch.cuda.synchronize()
        elapsed += perf_counter() - before
        points = result.keypoints.data.cpu().numpy()
        selected, status, reasons = select_person(points, frame.bgr.shape[:2], roi, options["selection_threshold"])
        statuses.append(status)
        detections.append({"frame_index": frame.index, "timestamp_s": frame.timestamp_s,
                           "image_size_hw": list(frame.bgr.shape[:2]), "boxes_xyxy": result.boxes.xyxy.cpu().tolist(),
                           "box_confidence": result.boxes.conf.cpu().tolist(), "keypoints_coco17_xy_confidence": points.tolist(),
                           "selected_index": selected, "selection_status": status, "candidate_reasons": reasons})
        if first_image is None:
            first_image = frame.bgr.copy()
        if selected is not None:
            coco[row] = points[selected]
            selected_rows[row] = True
            if not overlay_saved:
                preview = frame.bgr.copy()
                height, width = preview.shape[:2]
                cv2.rectangle(preview, (round(roi[0] * width), round(roi[1] * height)), (round(roi[2] * width)-1, round(roi[3] * height)-1), (255, 200, 0), 2)
                links = ((5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16))
                for a, b in links:
                    if min(points[selected, [a, b], 2]) >= options["keypoint_threshold"]:
                        cv2.line(preview, tuple(np.rint(points[selected, a, :2]).astype(int)), tuple(np.rint(points[selected, b, :2]).astype(int)), (0, 255, 0), 3)
                cv2.putText(preview, f"{case['case_id']} frame {frame.index} selected {selected}", (15, 35), cv2.FONT_HERSHEY_SIMPLEX, .75, (255, 255, 255), 2)
                if not cv2.imwrite(str(directory / "overlay.jpg"), preview):
                    raise ValueError("Cannot save selected P2 overlay")
                overlay_saved = True
    if len(detections) != count:
        raise ValueError("P2 frame count differs from manifest")
    if not overlay_saved:
        cv2.putText(first_image, "No eligible P2 detection", (15, 35), cv2.FONT_HERSHEY_SIMPLEX, .75, (0, 0, 255), 2)
        if not cv2.imwrite(str(directory / "overlay.jpg"), first_image):
            raise ValueError("Cannot save missing-detection diagnostic")
    del model
    torch.cuda.empty_cache()
    normalized = np.full((count, 17, 3), np.nan, dtype=np.float32)
    support = np.full((count, 17), np.nan)
    transform = {"available": False, "reason": "no_selected_frames"}
    if selected_rows.any():
        mapped, support[selected_rows] = coco_to_h36m(coco[selected_rows])
        try:
            normalized[selected_rows], transform = normalize_sequence(mapped)
            transform["available"] = True
        except ValueError as exc:
            transform = {"available": False, "reason": str(exc)}
    usable = selected_rows & np.isfinite(normalized).all(axis=(1, 2))
    windows = temporal_windows(usable, indices, options["window_length"])
    native, lifting_seconds = (lift(normalized, windows, Path(request["vendor"]), Path(request["config"]), Path(assets["checkpoint"]["path"]))
                               if windows else (np.full(normalized.shape, np.nan, dtype=np.float32), 0.0))
    key = semantic_hash(descriptor)
    mapping = [{"joint": name, "input_coco_joints": [COCO_NAMES[j] for j in parents],
                "derived": len(parents) > 1, "semantics": "eye midpoint proxy, not observed head top" if name == "head" else "mean of named input locations" if len(parents) > 1 else "observed image landmark"}
               for name, parents in zip(H36M_NAMES, CONTRIBUTORS)]
    window_info = [{"first_row": first, "end_row_exclusive": end, "first_frame": int(indices[first]), "last_frame": int(indices[end-1]),
                    "length": end-first, "root_z_zeroed_at_frame": int(indices[first])} for first, end in windows]
    transforms = {"mapping": mapping, "normalization": transform, "windows": window_info,
                  "temporal_policy": "nonoverlapping <=243; final short window unchanged; split at missing/ambiguous/nonconsecutive frames; no padding/interpolation",
                  "root_policy": "rootrel=False; zero root z at first row of each window only; no per-frame centering",
                  "flip_policy": "official left/right permutation and horizontal x negation; average original and unflipped predictions"}
    world, image = build_records(coco, native, support, descriptor, statuses, transforms)
    world.save(directory / "world.json")
    image.save(directory / "image.json")
    np.save(directory / "native3d.npy", native, allow_pickle=False)
    np.save(directory / "normalized-input.npy", normalized, allow_pickle=False)
    write_json(directory / "native-detections.json", detections)
    write_json(directory / "transforms.json", transforms)
    write_json(directory / "inference.json", {"descriptor_sha256": key, "yolo_seconds": elapsed,
               "lifting_seconds": lifting_seconds, "worker_seconds": perf_counter() - started,
               "timeout_seconds": request["timeout_seconds"], "device": torch.cuda.get_device_name(0),
               "note": "Compute timings synchronize CUDA; worker includes initialization, decoding and serialization"})


if __name__ == "__main__":
    if sys.argv[1] == "--refine":
        refine_cached_pose(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    else:
        run(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
