"""P2-only interpreter worker. Never import OpenSim or MediaPipe here."""

import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

import cv2
import numpy as np

from .p2_smoke import sha256
from .video_reader import get_case, iter_repetition, load_manifest


def synthetic_halpe_fixture(frames: int = 16) -> np.ndarray:
    """Local deterministic test input, not AlphaPose predictions or official data."""
    points = np.array([[256,100],[246,94],[266,94],[236,102],[276,102],
                       [210,160],[302,160],[185,220],[327,220],[180,280],[332,280],
                       [225,285],[287,285],[215,365],[297,365],[210,450],[302,450],
                       [256,78],[256,160],[256,285],[195,460],[317,460],
                       [200,460],[312,460],[215,450],[297,450]], dtype=float)
    result = np.ones((frames, 26, 3), dtype=np.float32)
    for index in range(frames):
        result[index, :, :2] = points
        result[index, :15, 1] += 20 * np.sin(index * np.pi / (frames - 1))
    return result


def provisional_halpe(coco: np.ndarray) -> np.ndarray:
    """Smoke-only bridge; head is an eye-midpoint proxy, not observed head top."""
    if coco.ndim != 3 or coco.shape[1:] != (17, 3) or not np.isfinite(coco).all():
        raise ValueError("Expected finite T x 17 x 3 COCO keypoints")
    halpe = np.zeros((len(coco), 26, 3), dtype=np.float32)
    halpe[:, :17] = coco
    for target, left, right in ((17, 1, 2), (18, 5, 6), (19, 11, 12)):
        halpe[:, target, :2] = (coco[:, left, :2] + coco[:, right, :2]) / 2
        halpe[:, target, 2] = np.minimum(coco[:, left, 2], coco[:, right, 2])
    return halpe


def select_smoke_person(keypoints: np.ndarray, image_size_hw=(512, 512), roi=(0, 0, 1, 1)) -> int:
    """Require a unique lower-body-complete detection for squat smoke only."""
    candidates = []
    height, width = image_size_hw
    for index, pose in enumerate(keypoints):
        x, y = pose[[11, 12], :2].mean(axis=0) / [width, height]
        if roi[0] <= x <= roi[2] and roi[1] <= y <= roi[3] and np.all(pose[11:17, 2] >= 0.5):
            candidates.append(index)
    if len(candidates) != 1:
        raise ValueError("Smoke requires one detection with all six lower-body confidences >= 0.5")
    return candidates[0]


def run(request: dict) -> dict:
    import torch
    from ultralytics import YOLO, settings
    settings.update({"sync": False})
    if not torch.cuda.is_available():
        raise ValueError("This verified official smoke runner requires CUDA (DataParallel checkpoint)")
    output = Path(request["output"])
    assets = request["assets"]
    for asset in assets.values():
        if sha256(Path(asset["path"])) != asset["sha256"]:
            raise ValueError("P2 asset changed before worker inference")
    case = get_case(load_manifest(Path(request["manifest"])), request["case_id"])
    model = YOLO(assets["yolo"]["path"], task="pose")
    records, elapsed, overlays = [], [], []
    real_writer = None
    torch.cuda.reset_peak_memory_stats()
    for frame in iter_repetition(Path(request["dataset_root"]), case):
        if real_writer is None:
            real_writer = cv2.VideoWriter(str(output / "yolo-input-repetition.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), case["fps"], (frame.bgr.shape[1], frame.bgr.shape[0]))
            if not real_writer.isOpened():
                raise ValueError("Cannot save real smoke input video")
        real_writer.write(frame.bgr)
        started = time.perf_counter()
        result = model.predict(frame.bgr, device=0, imgsz=640, conf=0.25, verbose=False)[0]
        torch.cuda.synchronize()
        elapsed.append(time.perf_counter() - started)
        keypoints = result.keypoints.data.cpu().numpy()
        if not np.isfinite(keypoints).all():
            raise ValueError("Nonfinite YOLO native observations")
        records.append({"frame_index": frame.index, "timestamp_s": frame.timestamp_s,
                        "image_size_hw": list(frame.bgr.shape[:2]),
                        "boxes_xyxy": result.boxes.xyxy.cpu().tolist(),
                        "box_confidence": result.boxes.conf.cpu().tolist(),
                        "keypoints_coco17_xy_confidence": keypoints.tolist()})
        if frame.index in {case["first_frame"], (case["first_frame"] + case["last_frame"]) // 2, case["last_frame"]}:
            target = output / f"yolo-frame-{frame.index}.jpg"
            if not cv2.imwrite(str(target), result.plot()):
                raise ValueError("Cannot save YOLO overlay")
            overlays.append(target.name)
    real_writer.release()
    (output / "yolo-native.json").write_text(json.dumps({"case_id": case["case_id"], "source": "YOLO26s Pose", "coordinates": "image pixels: x right, y down; confidence is not depth", "frames": records}, indent=2) + "\n", encoding="utf-8")
    detected = sum(bool(row["boxes_xyxy"]) for row in records)
    if not detected:
        raise ValueError("YOLO did not detect a person in any smoke frame")
    yolo_peak = torch.cuda.max_memory_allocated()
    del model
    torch.cuda.empty_cache()
    fixture = synthetic_halpe_fixture()
    fixture_path = output / "local-synthetic-halpe26.json"
    fixture_path.write_text(json.dumps([{"image_id": f"{i:06d}.jpg", "idx": 0, "keypoints": points.ravel().tolist()} for i, points in enumerate(fixture)]) + "\n", encoding="utf-8")
    video = output / "local-synthetic-halpe26.mp4"
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), 30, (512, 512))
    if not writer.isOpened():
        raise ValueError("Cannot create local fixture video")
    for points in fixture:
        image = np.full((512, 512, 3), 255, dtype=np.uint8)
        for x, y, _ in points:
            cv2.circle(image, (int(x), int(y)), 4, (20, 80, 180), -1)
        writer.write(image)
    writer.release()
    vendor = Path(request["vendor"])
    config = vendor / "configs/pose3d/MB_ft_h36m_global_lite.yaml"
    official_output = output / "official-motionbert"
    command = [sys.executable, str(vendor / "infer_wild.py"), "--config", str(config),
               "--evaluate", assets["checkpoint"]["path"], "--json_path", str(fixture_path),
               "--vid_path", str(video), "--out_path", str(official_output), "--focus", "0"]
    started = time.perf_counter()
    with (output / "official-motionbert.log").open("w", encoding="utf-8") as log:
        process = subprocess.run(command, cwd=vendor, stdout=log, stderr=subprocess.STDOUT, timeout=300)
    lifting_seconds = time.perf_counter() - started
    if process.returncode:
        raise ValueError(f"Official MotionBERT failed; see {output / 'official-motionbert.log'}")
    native = np.load(official_output / "X3D.npy", allow_pickle=False)
    if native.shape != (len(fixture), 17, 3) or not np.isfinite(native).all() or np.ptp(native) <= 0:
        raise ValueError("Invalid real MotionBERT output")
    capture = cv2.VideoCapture(str(official_output / "X3D.mp4"))
    ok, image = capture.read()
    capture.release()
    if not ok or not cv2.imwrite(str(output / "motionbert-first-frame.jpg"), image):
        raise ValueError("Official MotionBERT rendering is not decodable")
    # Independent official fixture above, then a provisional real 2D bridge below.
    # Refuse ambiguity rather than silently select the highest confidence person.
    if case["selection"]["method"] != "single_annotated_performer":
        raise ValueError("Unsupported smoke person selection")
    selected = [select_smoke_person(np.array(row["keypoints_coco17_xy_confidence"]), row["image_size_hw"], case["selection"]["roi_normalized_xyxy"]) for row in records]
    real_halpe = provisional_halpe(np.array([row["keypoints_coco17_xy_confidence"][index] for row, index in zip(records, selected)]))
    real_json = output / "yolo-derived-provisional-halpe26.json"
    real_json.write_text(json.dumps([{"image_id": f"{row['frame_index']:06d}.jpg", "idx": 0, "keypoints": points.ravel().tolist()} for row, points in zip(records, real_halpe)]) + "\n", encoding="utf-8")
    real_output = output / "real-motionbert"
    real_command = command.copy()
    for flag, value in (("--json_path", str(real_json)), ("--vid_path", str(output / "yolo-input-repetition.mp4")), ("--out_path", str(real_output))):
        real_command[real_command.index(flag) + 1] = value
    started = time.perf_counter()
    with (output / "real-motionbert.log").open("w", encoding="utf-8") as log:
        real_process = subprocess.run(real_command, cwd=vendor, stdout=log, stderr=subprocess.STDOUT, timeout=300)
    real_seconds = time.perf_counter() - started
    if real_process.returncode:
        raise ValueError(f"Real MotionBERT smoke failed; see {output / 'real-motionbert.log'}")
    real_native = np.load(real_output / "X3D.npy", allow_pickle=False)
    if real_native.shape != (len(records), 17, 3) or not np.isfinite(real_native).all() or np.ptp(real_native) <= 0:
        raise ValueError("Invalid real-video MotionBERT output")
    summary = {"status": "smoke_passed", "assets": assets, "patches": request["patches"],
               "environment": {"python": platform.python_version(), "device": torch.cuda.get_device_name(0),
                   "versions": {name: importlib.metadata.version(name) for name in ["torch", "torchvision", "ultralytics", "numpy", "opencv-python", "matplotlib"]}},
               "yolo": {"case_id": case["case_id"], "frames": len(records), "detected_frames": detected,
                   "original_indices": [row["frame_index"] for row in records], "native": "yolo-native.json", "overlays": overlays,
                   "predict_wall_seconds": sum(elapsed), "first_predict_seconds": elapsed[0], "peak_cuda_allocated_bytes": yolo_peak},
               "motionbert": {"checkpoint_name": "FT_MB_lite_MB_ft_h36m_global_lite", "config_sha256": sha256(config),
                   "input": fixture_path.name, "input_kind": "local synthetic Halpe26 fixture, not official data or AlphaPose inference",
                   "command": command, "wall_seconds_including_imports_and_render": lifting_seconds,
                   "shape": list(native.shape), "finite": True, "minimum": float(native.min()), "maximum": float(native.max()),
                   "units": "native normalized image-related coordinates, metric scale unverified",
                   "root_convention": "rootrel=False; official code zeros first-frame root z only",
                   "native": "official-motionbert/X3D.npy", "render": "official-motionbert/X3D.mp4"},
               "real_lifting": {"command": real_command, "input": real_json.name, "shape": list(real_native.shape),
                   "selection": "Hip midpoint inside manifest ROI plus confidence >= 0.5 for both hips, knees and ankles; require exactly one eligible detection; smoke-only rule",
                   "selected_detection_indices": selected,
                   "finite": True, "wall_seconds_including_imports_and_render": real_seconds,
                   "native": "real-motionbert/X3D.npy", "render": "real-motionbert/X3D.mp4",
                   "mapping": "COCO17 copied to Halpe0:17; head proxy=eye midpoint; neck=shoulder midpoint; pelvis=hip midpoint; derived confidence=min endpoints; unused feet=0; official halpe2h36m and crop_scale([1,1])",
                   "units": "native normalized image-related coordinates, not meters"},
               "limitations": ["Availability smoke with provisional real bridge, not a validated cached P2 adapter.",
                   "COCO-to-H36M mapping, missing joints, person selection and temporal-window validation belong to S2.22.",
                   "No motion-capture arrays or held-out participant used."]}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    run(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
