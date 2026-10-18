"""Reproducible extraction bundle, content-addressed cache, and diagnostics."""

from __future__ import annotations

import hashlib
import json
import os
import resource
import shutil
import time
from pathlib import Path
from typing import Any

from phaselens.config import load_config
from phaselens.ingestion import VideoDecodeError, choose_frames, probe_video
from phaselens.observation import ObservationError, observe_video
from phaselens.observation_backend import BackendError, YoloPoseBackend
from phaselens.reproducibility import make_run_manifest, save_run_manifest, sha256_file, sha256_json
from phaselens.skeleton import SKELETON_ID
from phaselens.visualization import write_contact_sheet


PIPELINE_VERSION = "phaselens-observation-v1"
SEMANTIC_FILES = ("pose.json", "raw-detections.json", "frame-mapping.json",
                  "quality.json", "normalization.json", "biomechanics.json",
                  "correction.json", "interpolation.json", "metadata.json", "overlay-contact-sheet.png")


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _code_digest() -> str:
    base = Path(__file__).parent
    names = ("ingestion.py", "observation_backend.py", "skeleton.py", "coordinates.py",
             "quality.py", "biomechanics.py", "observation.py", "visualization.py", "extraction.py")
    return sha256_json({name: sha256_file(base / name) for name in names})


def _verify_model(path: Path, expected_sha256: str) -> None:
    if not path.is_file():
        raise BackendError(f"missing local model file: {path}")
    actual = sha256_file(path)
    if actual != expected_sha256:
        raise BackendError(f"model SHA-256 mismatch: expected {expected_sha256}, got {actual}")


def _manifest(config: dict, video_id: str, semantic_output: Any, *, status: str,
              reason_codes: tuple[str, ...], model_path: Path, provenance: dict[str, str]):
    return make_run_manifest(
        repo=Path.cwd(), config=config,
        data_manifest=config["data_manifest"], split_manifest=config["split_manifest"],
        seed=0, input_artifacts=({"artifact_id": video_id, "artifact_type": "rgb_video"},),
        output_ids=(f"pose-{video_id}",) if status == "ok" else (),
        semantic_output=semantic_output, status=status, reason_codes=reason_codes,
        model_file=model_path if model_path.is_file() else None,
        provenance=provenance,
    )


def _cache_valid(entry: Path) -> bool:
    record = entry / "success.json"
    if not record.is_file():
        return False
    try:
        expected = json.loads(record.read_text(encoding="utf-8"))["file_sha256"]
        return set(expected) == set(SEMANTIC_FILES) and all(
            (entry / name).is_file() and sha256_file(entry / name) == digest
            for name, digest in expected.items())
    except (OSError, ValueError, KeyError, TypeError):
        return False


def extract_to_directory(video: str | Path, config_path: str | Path, output_dir: str | Path,
                         *, start_s: float = 0.0, end_s: float | None = None) -> dict:
    out = Path(output_dir)
    if out.exists():
        raise FileExistsError(f"output path already exists: {out}; choose a new run directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    config = load_config(config_path)
    if config.get("schema_version") != "phaselens.observation.v1" or config.get("skeleton_id") != SKELETON_ID:
        raise ValueError("unsupported observation configuration or skeleton version")
    if config.get("backend") != "ultralytics-yolo11n-pose":
        raise ValueError("no silently substituted observation backend is allowed")
    import ultralytics

    if ultralytics.__version__ != config["backend_package_version"]:
        raise BackendError("installed Ultralytics version differs from pinned configuration")
    model_path = Path(config["model_path"])
    began = time.perf_counter()
    probe = None
    cache_key = None
    try:
        probe = probe_video(video)
        actual_end = probe.duration_s if end_s is None else end_s
        selected = choose_frames(probe, start_s=start_s, end_s=actual_end,
                                 sample_fps=float(config["sample_fps"]))
        _verify_model(model_path, config["model_sha256"])
        code_digest = _code_digest()
        cache_key = sha256_json({"video_sha256": probe.sha256, "crop_s": [start_s, actual_end],
                                 "sampled_source_indices": [frame.index for frame in selected],
                                 "configuration": config, "code_sha256": code_digest,
                                 "model_sha256": config["model_sha256"],
                                 "pipeline_version": PIPELINE_VERSION})
        cache = Path(config["cache_dir"]) / cache_key
        if _cache_valid(cache):
            shutil.copytree(cache, out)
            pose = json.loads((out / "pose.json").read_text(encoding="utf-8"))
            manifest = _manifest(config, f"video-{probe.sha256[:16]}", pose, status="ok",
                                 reason_codes=(), model_path=model_path,
                                 provenance={"input_type": "real_rgb", "cache_hit": "true",
                                             "cache_key": cache_key, "coordinate_convention": "normalized_image_x_right_y_down"})
            save_run_manifest(manifest, out / "run-manifest.json")
            return {"status": "ok", "cache_hit": True, "cache_key": cache_key,
                    "run_id": manifest.run_id, "output_dir": str(out), "wall_seconds": time.perf_counter() - began}
        backend = YoloPoseBackend(model_path, config["model_sha256"],
                                  device=config["device"], imgsz=int(config["image_size"]),
                                  detection_confidence=float(config["detection_confidence"]))
        bundle = observe_video(
            probe, backend, start_s=start_s, end_s=actual_end,
            sample_fps=float(config["sample_fps"]),
            min_joint_score=float(config["min_joint_score"]),
            max_missing_s=float(config["max_missing_s"]),
            max_center_jump_fraction=float(config["max_center_jump_fraction"]),
            interpolation_max_gap_s=float(config["interpolation_max_gap_s"]),
            correction_enabled=bool(config["correction_enabled"]),
            preview_every_s=float(config["preview_every_s"]),
        )
        out.mkdir()
        _write_json(out / "pose.json", bundle.pose.to_dict())
        _write_json(out / "raw-detections.json", bundle.raw_detections)
        _write_json(out / "frame-mapping.json", bundle.frame_mapping)
        _write_json(out / "quality.json", bundle.quality)
        _write_json(out / "normalization.json", bundle.normalization)
        _write_json(out / "biomechanics.json", bundle.biomechanics)
        _write_json(out / "correction.json", bundle.correction)
        _write_json(out / "interpolation.json", bundle.interpolation)
        _write_json(out / "metadata.json", {
            "pipeline_version": PIPELINE_VERSION, "input_sha256": probe.sha256,
            "encoded_dimensions": [probe.encoded_width, probe.encoded_height],
            "display_dimensions": [probe.display_width, probe.display_height],
            "rotation_degrees": probe.rotation_degrees, "source_duration_s": probe.duration_s,
            "crop_s": [start_s, actual_end], "sample_fps_requested": config["sample_fps"],
            "sample_count": len(bundle.frame_mapping), "model_sha256": backend.model_sha256,
            "backend_package_version": config["backend_package_version"], "device": config["device"],
            "coordinate_frame": "normalized_image", "units": "unit_interval",
            "sampling_policy": "first_source_pts_at_or_after_crop_grid",
            "processing_seconds": bundle.processing_seconds,
            "peak_process_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
            "cache_key": cache_key,
        })
        write_contact_sheet(bundle.previews, out / "overlay-contact-sheet.png")
        manifest = _manifest(config, bundle.pose.video_asset_id, bundle.pose.to_dict(), status="ok",
                             reason_codes=(), model_path=model_path,
                             provenance={"input_type": "real_rgb", "cache_hit": "false",
                                         "cache_key": cache_key,
                                         "coordinate_convention": "normalized_image_x_right_y_down"})
        save_run_manifest(manifest, out / "run-manifest.json")
        _write_json(out / "success.json", {"file_sha256": {name: sha256_file(out / name)
                                                            for name in SEMANTIC_FILES}})
        cache.parent.mkdir(parents=True, exist_ok=True)
        if not cache.exists():
            shutil.copytree(out, cache)
        return {"status": "ok", "cache_hit": False, "cache_key": cache_key,
                "run_id": manifest.run_id, "output_dir": str(out), "wall_seconds": time.perf_counter() - began}
    except Exception as exc:
        if isinstance(exc, ObservationError):
            status, reason = exc.status, exc.reason_code
            processed = exc.processed_frames
        elif isinstance(exc, (VideoDecodeError, BackendError)):
            status, reason, processed = "unsupported_input", type(exc).__name__, 0
        else:
            status, reason, processed = "technical_failure", type(exc).__name__, 0
        # Remove any partial seemingly valid artifacts; retain diagnosis only.
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        diagnosis = {"status": status, "reason_code": reason, "detail": str(exc)[:500],
                     "processed_frames": processed, "cache_key": cache_key,
                     "partial_pose_released": False}
        _write_json(out / "diagnostic.json", diagnosis)
        video_id = f"video-{probe.sha256[:16]}" if probe is not None else Path(video).name
        try:
            manifest = _manifest(config, video_id, diagnosis, status=status,
                                 reason_codes=(reason,), model_path=model_path,
                                 provenance={"input_type": "real_rgb", "cache_hit": "false"})
            save_run_manifest(manifest, out / "run-manifest.json")
        except Exception:
            # Diagnostic remains even if provenance capture itself cannot run.
            pass
        return {"status": status, "reason_code": reason, "output_dir": str(out),
                "wall_seconds": time.perf_counter() - began}
