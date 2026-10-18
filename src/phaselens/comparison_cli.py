"""Offline comparator runner: verified P2 bundles in, auditable P3 bundle out."""

from __future__ import annotations

import csv
import json
import shutil
import time
from dataclasses import replace
from pathlib import Path

from phaselens.alignment import AlignmentConfig
from phaselens.comparison import ComparisonConfig, compare_features
from phaselens.comparison_features import extract_features
from phaselens.comparison_visualization import write_comparison_svg
from phaselens.config import load_config
from phaselens.contracts import ContractError, PairSpec, PoseSequence, RunManifest
from phaselens.reproducibility import make_run_manifest, save_run_manifest, sha256_file, sha256_json


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _input_run(path: str | Path) -> tuple[PoseSequence, RunManifest, str, str, list[dict]]:
    root = Path(path)
    success = _json(root / "success.json")
    expected = success["file_sha256"]
    if not {"pose.json", "frame-mapping.json", "metadata.json"} <= set(expected):
        raise ValueError("input run lacks signed pose, metadata or frame mapping")
    if not all(sha256_file(root / name) == digest for name, digest in expected.items()):
        raise ValueError("input run artifact hash mismatch")
    pose = PoseSequence.from_dict(_json(root / "pose.json"))
    metadata = _json(root / "metadata.json")
    video_sha = metadata["input_sha256"]
    if pose.provenance.get("video_sha256") != video_sha:
        raise ValueError("input pose and metadata source video hashes differ")
    manifest = RunManifest.from_dict(_json(root / "run-manifest.json"))
    if manifest.status != "ok":
        raise ValueError("input observation run is not ok")
    mapping = _json(root / "frame-mapping.json")
    if len(mapping) != len(pose.timestamps_s) or any(
        mapping[i]["source_timestamp_s"] != t or mapping[i]["sample_index"] != i
        for i, t in enumerate(pose.timestamps_s)
    ):
        raise ValueError("input frame mapping does not match canonical pose")
    frame_ids = [row["source_frame_index"] for row in mapping]
    if any(not isinstance(index, int) or index < 0 for index in frame_ids) or any(
        b <= a for a, b in zip(frame_ids, frame_ids[1:])
    ):
        raise ValueError("input source frame indices must increase strictly")
    return pose, manifest, expected["pose.json"], video_sha, mapping


def _comparison_config(config: dict) -> ComparisonConfig:
    if config.get("schema_version") != "phaselens.comparison-baselines.v1":
        raise ValueError("unsupported comparison configuration version")
    return ComparisonConfig(
        alignment=AlignmentConfig(**config["alignment"]),
        movement_threshold=config["movement_threshold"],
        min_region_coverage=config["min_region_coverage"],
        min_event_samples=config["min_event_samples"],
        hold_speed_limit=config["hold_speed_limit"],
        min_hold_s=config["min_hold_s"],
        duration_ratio_notice=config["duration_ratio_notice"],
        seed=config["seed"], threshold_origin=config["threshold_origin"],
    )


def compare_to_directory(pair_path: str | Path, config_path: str | Path,
                         method: str, output_dir: str | Path) -> dict:
    out = Path(output_dir)
    if out.exists():
        raise FileExistsError(f"output path exists: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    began = time.perf_counter()
    config = load_config(config_path)
    pair_config = load_config(pair_path)
    try:
        if pair_config.get("schema_version") != "phaselens.compare-pair.v1":
            raise ValueError("unsupported pair configuration version")
        if method not in config["method_ids"]:
            raise ValueError("unknown comparator method")
        algorithm = _comparison_config(config)
        ref, ref_manifest, ref_sha, ref_video_sha, ref_mapping = _input_run(pair_config["reference_run"])
        exe, exe_manifest, exe_sha, exe_video_sha, exe_mapping = _input_run(pair_config["execution_run"])
        if (ref_video_sha != pair_config["expected_reference_video_sha256"] or
                exe_video_sha != pair_config["expected_execution_video_sha256"]):
            raise ValueError("input video hash differs from the pinned pair configuration")
        original_asset_ids = [ref.video_asset_id, exe.video_asset_id]
        # Distinct clips from one recording are distinct engineering assets,
        # while provenance retains the original source video identity.
        ref = replace(ref, video_asset_id=pair_config["reference_asset_alias"])
        exe = replace(exe, video_asset_id=pair_config["execution_asset_alias"])
        pair = PairSpec(pair_id=pair_config["pair_id"], task_id=pair_config["task_id"],
                        reference_asset_id=ref.video_asset_id, execution_asset_id=exe.video_asset_id,
                        reference_sequence_id=ref.sequence_id, execution_sequence_id=exe.sequence_id,
                        reference_interval_s=pair_config["reference_interval_s"],
                        execution_interval_s=pair_config["execution_interval_s"],
                        provenance={"data_role": pair_config["data_role"],
                                    "source_group_id": pair_config["source_group_id"],
                                    "completion_basis": pair_config["completion_basis"]})
        pair.validate_sequences(ref, exe)
        features_ref = extract_features(ref, interval_s=pair.reference_interval_s)
        features_exe = extract_features(exe, interval_s=pair.execution_interval_s)
        # Feature extraction indexes the sampled pose array. The public trace
        # names original video frames, which may be sparse after P2 sampling.
        features_ref = replace(features_ref, indices=tuple(
            ref_mapping[index]["source_frame_index"] for index in features_ref.indices))
        features_exe = replace(features_exe, indices=tuple(
            exe_mapping[index]["source_frame_index"] for index in features_exe.indices))
        output = compare_features(features_ref, features_exe, pair_id=pair.pair_id,
                                  method=method, config=algorithm,
                                  completion_review=pair_config["completion_review"])
        output["feature_units"] = features_ref.units
        metadata = {
            "method_id": method, "config_sha256": sha256_json(config),
            "pair_config_sha256": sha256_json(pair_config),
            "reference_pose_sha256": ref_sha, "execution_pose_sha256": exe_sha,
            "reference_video_sha256": ref_video_sha, "execution_video_sha256": exe_video_sha,
            "original_video_asset_ids": original_asset_ids,
            "effective_clip_asset_ids": [ref.video_asset_id, exe.video_asset_id],
            "source_group_id": pair_config["source_group_id"],
            "data_role": pair_config["data_role"], "completion_review": pair_config["completion_review"],
            "observation_run_ids": [ref_manifest.run_id, exe_manifest.run_id],
            "observation_model_sha256": [ref_manifest.model_sha256, exe_manifest.model_sha256],
            "coordinate_units": features_ref.units, "timestamps": "original_source_seconds",
            "research_emission_calibrated": config["research_emission_calibrated"],
            "locked_research_test_eligible": config["locked_research_test_eligible"],
            "processing_wall_seconds": time.perf_counter() - began,
        }
        out.mkdir()
        _write(out / "pair.json", pair.to_dict())
        _write(out / "alignment.json", output["alignment"])
        _write(out / "movement-events.json", output["events"])
        _write(out / "residual-map.json", output["residual_map"])
        _write(out / "timing.json", output["timing"])
        _write(out / "ambiguity.json", output["ambiguity"])
        _write(out / "trace.json", output["trace"])
        _write(out / "metadata.json", metadata)
        _write(out / "comparison.json", {"status": output["status"],
                                          "reason_codes": output["reason_codes"],
                                          "pair_id": pair.pair_id, "method_id": method,
                                          "alignment_id": output["alignment"]["alignment_id"],
                                          "movement_event_count": len(output["events"]),
                                          "timing_event_count": len(output["timing"]["events"])
                                          if output["timing"] else 0,
                                          "data_role": pair_config["data_role"],
                                          "research_emission_calibrated": False})
        with (out / "frame-pairs.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("reference_source_frame_index", "execution_source_frame_indices",
                             "reference_time_s", "execution_time_s", "joint_coverage", "cost"))
            for match in (output["trace"]["matches"] if output["trace"] else []):
                writer.writerow((match["reference_source_index"],
                                 ",".join(str(i) for i in match["execution_source_indices"]),
                                 match["reference_time_s"], match["execution_time_s"],
                                 match["joint_coverage"], match["cost"]))
        write_comparison_svg(output, out / "diagnostic.svg", title=f"{pair.pair_id} · {method}")
        semantic = {"pair": pair.to_dict(), "alignment": output["alignment"],
                    "events": output["events"], "timing": output["timing"],
                    "ambiguity": output["ambiguity"], "metadata": metadata}
        manifest = make_run_manifest(
            repo=Path.cwd(), config={"pair": pair_config, "comparison": config, "method": method},
            data_manifest=config["data_manifest"], split_manifest=config["split_manifest"],
            seed=algorithm.seed,
            input_artifacts=({"artifact_id": ref.sequence_id, "artifact_type": "pose_sequence"},
                             {"artifact_id": exe.sequence_id, "artifact_type": "pose_sequence"}),
            output_ids=(output["alignment"]["alignment_id"],) if output["status"] == "ok" else (),
            semantic_output=semantic, status=output["status"],
            reason_codes=tuple(output["reason_codes"]),
            provenance={"data_role": pair_config["data_role"],
                        "reference_pose_sha256": ref_sha, "execution_pose_sha256": exe_sha,
                        "source_group_id": pair_config["source_group_id"],
                        "coordinate_units": features_ref.units,
                        "observation_model_sha256": str(ref_manifest.model_sha256)},
        )
        save_run_manifest(manifest, out / "run-manifest.json")
        if output["status"] == "ok":
            names = ("pair.json", "alignment.json", "movement-events.json", "residual-map.json",
                     "timing.json", "ambiguity.json", "trace.json", "metadata.json", "comparison.json",
                     "frame-pairs.csv", "diagnostic.svg")
            _write(out / "success.json", {"file_sha256": {name: sha256_file(out / name) for name in names}})
        return {"status": output["status"], "reason_codes": output["reason_codes"],
                "run_id": manifest.run_id, "out": str(out),
                "movement_events": len(output["events"]),
                "timing_events": len(output["timing"]["events"]) if output["timing"] else 0,
                "wall_seconds": time.perf_counter() - began}
    except Exception as exc:
        status = "unsupported_input" if isinstance(exc, (ValueError, ContractError, KeyError, FileNotFoundError,
                                                            json.JSONDecodeError)) else "technical_failure"
        if out.exists():
            shutil.rmtree(out)
        out.mkdir()
        diagnosis = {"status": status, "reason_code": type(exc).__name__,
                     "detail": str(exc)[:500], "valid_comparison_released": False}
        _write(out / "diagnostic.json", diagnosis)
        try:
            manifest = make_run_manifest(
                repo=Path.cwd(), config={"pair": pair_config, "comparison": config, "method": method},
                data_manifest=config["data_manifest"], split_manifest=config["split_manifest"],
                seed=int(config.get("seed", 0)), input_artifacts=(), output_ids=(),
                semantic_output=diagnosis, status=status,
                reason_codes=(type(exc).__name__,),
                provenance={"input_type": "pose_sequence"},
            )
            save_run_manifest(manifest, out / "run-manifest.json")
        except Exception:
            pass
        return {"status": status, "reason_codes": [type(exc).__name__],
                "out": str(out), "wall_seconds": time.perf_counter() - began}
