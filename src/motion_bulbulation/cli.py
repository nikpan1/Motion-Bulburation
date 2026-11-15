"""Command-line entry point for the local experiment tools."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from . import __version__
from .config import ConfigurationError, load_config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="motion-bulbulation",
        description="Local movement-comparison experiment tools.",
        epilog="Additional commands: run-s3, build-coaching, build-demo. Use --help after any of them.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--config", type=Path, default=Path("configs/poc.toml"), help="TOML configuration file")
    parser.add_argument("--output-dir", type=Path, help="Override the output directory (relative to the working directory)")
    parser.add_argument("command", nargs="?", choices=["check-config", "pose-smoke", "p2-smoke", "estimate-p2", "compare-pose-routes", "compare-body-models", "run-matrix", "audit-data", "freeze-manifest", "inspect-repetition", "import-reference", "estimate-pose", "extract-features", "align-linear", "align-dtw", "model-smoke", "model-forward", "create-person-model", "fit-ik", "ik-recovery", "compare-variants", "generate-candidates", "validate-candidates", "render-feedback", "export-report", "run-batch", "summarize-results", "export-viewer", "serve-viewer"], default="check-config")
    parser.add_argument("--p2-python", type=Path, default=Path(".venv-p2/Scripts/python.exe"), help="Isolated P2 interpreter")
    parser.add_argument("--run-dir", type=Path, default=Path("data/poc/runs/s2-26"), help="Completed matrix to export")
    parser.add_argument("--coaching-dir", type=Path, help="Include verified bilingual S4 feedback from this directory")
    parser.add_argument("--viewer-dir", type=Path, help="Automatically export the completed matrix to this interactive viewer")
    parser.add_argument("--port", type=int, default=8765, help="Loopback viewer HTTP port")
    parser.add_argument("--batch-dir", type=Path, help="Completed development batch with preserved first-run summary")
    parser.add_argument("--partition", choices=["development", "held_out"], help="Explicit batch partition; development only until final evaluation")
    parser.add_argument("--pose-cache", type=Path, default=Path("data/poc/pose"))
    parser.add_argument("--fit-cache", type=Path, default=Path("data/poc/fits"))
    parser.add_argument("--report-descriptor", type=Path, help="Local case report JSON with per-variant evidence paths")
    parser.add_argument("--variant", choices=["B0", "B1", "B2"], default="B0", help="Feedback representation and validation status")
    parser.add_argument("--validation", type=Path, help="B2 validation record matching the candidate collection")
    parser.add_argument("--candidates", type=Path, help="Unchanged B1 candidate collection for model validation")
    parser.add_argument("--alignment", type=Path, help="Stored alignment with verified feature-source hashes")
    parser.add_argument("--tolerance", type=float, help="Candidate tolerance from the frozen sensitivity choices")
    parser.add_argument("--comparison-config", type=Path, default=Path("configs/comparison.json"), help="Frozen controlled-comparison protocol")
    parser.add_argument("--query-movement", type=Path, help="Query B0 movement record")
    parser.add_argument("--reference-movement", type=Path, help="Reference B0 movement record")
    parser.add_argument("--query-reconstruction", type=Path, help="Query B1 movement record")
    parser.add_argument("--reference-reconstruction", type=Path, help="Reference B1 movement record")
    parser.add_argument("--query-person-model", type=Path, help="Query frozen R1, overriding --person-model")
    parser.add_argument("--reference-person-model", type=Path, help="Reference frozen R1, overriding --person-model")
    parser.add_argument("--comparison-variants", nargs="+", choices=["B0", "B1"], default=["B0", "B1"])
    parser.add_argument("--comparison-alignments", nargs="+", choices=["linear", "dtw"], default=["linear", "dtw"])
    parser.add_argument("--person-id", type=int, help="Participant identifier for input-only calibration")
    parser.add_argument("--person-model", type=Path, help="Frozen R1 directory for native IK")
    parser.add_argument("--body-model", type=Path, help="Pinned OpenSim asset; defaults to the selected model's filename")
    parser.add_argument("--body-model-id", choices=["K1", "K2"], default="K1", help="Existing asset for forward evaluation or person calibration; fitting reads the frozen person model")
    parser.add_argument("--coordinates", type=Path, help="JSON list of native OpenSim coordinate configurations")
    parser.add_argument("--radius", type=int, default=10, help="DTW Sakoe-Chiba radius in progress-grid samples")
    parser.add_argument("--query-features", type=Path, help="Query feature record for alignment")
    parser.add_argument("--reference-features", type=Path, help="Reference feature record for alignment")
    parser.add_argument("--samples", type=int, default=101, help="Normalized-progress alignment grid size")
    parser.add_argument("--movement", type=Path, help="Serialized 3D movement record for feature extraction")
    parser.add_argument("--manifest", type=Path, default=Path("data/poc/manifest.json"), help="Frozen experiment manifest")
    parser.add_argument("--case", help="Explicit manifest case ID")
    parser.add_argument("--allow-excluded", action="store_true", help="Decode an excluded case for diagnostics only")
    parser.add_argument("--allow-held-out", action="store_true", help="Explicitly enable held-out decoding for final evaluation")
    parser.add_argument("--audit", type=Path, default=Path("data/poc/audit.json"), help="Verified sample audit JSON")
    parser.add_argument("--video", type=Path, help="Input video for pose-smoke")
    parser.add_argument("--model", type=Path, default=Path("data/poc/models/pose_landmarker_full.task"), help="Pinned MediaPipe Full model path")
    parser.add_argument("--start-frame", type=int, default=130, help="Zero-based decoded video start frame")
    parser.add_argument("--frame-count", type=int, default=10, help="Number of consecutive smoke-test frames")
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "run-s3":
        from .s3_pipeline import main as run_s3
        return run_s3(argv[1:])
    if argv and argv[0] == "build-coaching":
        from .coaching import main as build_coaching
        return build_coaching(argv[1:])
    if argv and argv[0] == "build-demo":
        from .s5_demo import main as build_demo
        return build_demo(argv[1:])
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "serve-viewer":
            from .viewer_server import serve_viewer
            serve_viewer(args.output_dir or Path("data/poc/viewer"), args.port)
            return 0
        from .opensim_model import MODEL_FILES
        if args.body_model_id != "K1" and args.command not in ("model-smoke", "model-forward", "create-person-model"):
            raise ValueError("K2 selection supports model-smoke, model-forward and create-person-model; fitting uses the frozen --person-model")
        args.body_model = args.body_model or Path("data/poc/models") / MODEL_FILES[args.body_model_id]
        config = load_config(args.config, args.output_dir)
        if args.command == "export-viewer":
            from .viewer import export_viewer
            print(json.dumps(export_viewer(config.dataset_root, args.manifest, args.run_dir,
                args.output_dir or Path("data/poc/viewer"), case_ids=[args.case] if args.case else None,
                coaching_directory=args.coaching_dir)))
            return 0
        if args.command == "run-matrix":
            from .matrix import run_matrix
            result = run_matrix(config.dataset_root,args.manifest,args.comparison_config,config.output_root)
            if args.viewer_dir:
                from .viewer import export_viewer
                export_viewer(config.dataset_root, args.manifest, config.output_root, args.viewer_dir)
            print(json.dumps({"summary":str(config.output_root / "summary.json"),"status":result["status"],"primary_cells":result["primary_cell_count"],"diagnostic_cells":result["normalized_diagnostic_cell_count"]}))
            return 0
        if args.command == "compare-body-models":
            from .model_comparison import run_model_comparison
            if args.batch_dir is None or args.person_model is None:
                raise ValueError("compare-body-models requires --batch-dir K1 baseline and --person-model K2 output")
            result = run_model_comparison(args.batch_dir, args.person_model, config.output_root)
            print(json.dumps({"summary": str(config.output_root / "summary.json"), "totals": result["totals"]}))
            return 0
        if args.command == "compare-pose-routes":
            from .pose_comparison import run_pose_comparison
            result = run_pose_comparison(config.dataset_root,args.manifest,args.audit,config.output_root,
                                        p1_cache=args.pose_cache,p2_python=args.p2_python)
            print(json.dumps({"summary":str(config.output_root / "summary.json"),"role_counts":result["role_counts"],"runtime":result["runtime"]}))
            return 0
        if args.command == "estimate-p2":
            from .p2_adapter import export_p2
            if not args.case:
                raise ValueError("estimate-p2 requires --case")
            print(json.dumps(export_p2(config.dataset_root, args.manifest, args.case, config.output_root, python=args.p2_python)))
            return 0
        if args.command == "p2-smoke":
            from .p2_smoke import run_p2_smoke
            if not args.case:
                raise ValueError("p2-smoke requires --case")
            result = run_p2_smoke(config.dataset_root, args.manifest, args.case, config.output_root, args.p2_python)
            print(json.dumps(result))
            return 0
        if args.command == "summarize-results":
            from .results import summarize_batch
            if args.batch_dir is None:
                raise ValueError("summarize-results requires --batch-dir")
            result = summarize_batch(args.batch_dir, config.output_root)
            print(json.dumps({"artifact": str(config.output_root / "results.json"), "queries": result["scored_queries"]}))
            return 0
        if args.command == "run-batch":
            from .batch import run_batch
            if args.partition is None or args.person_model is None:
                raise ValueError("run-batch requires --partition and --person-model")
            result = run_batch(config.dataset_root, args.manifest, args.comparison_config, args.person_model,
                config.output_root, partition=args.partition, model=args.model, pose_cache=args.pose_cache,
                fit_cache=args.fit_cache, audit_path=args.audit)
            print(json.dumps({"summary": str(config.output_root / "summary.json"), "counts": result["counts"],
                              "elapsed_seconds": result["elapsed_seconds"], "finished": result["finished"]}))
            return 0
        if args.command == "export-report":
            from .report import export_report
            if args.report_descriptor is None:
                raise ValueError("export-report requires --report-descriptor")
            print(json.dumps(export_report(config.dataset_root, args.manifest, args.report_descriptor,
                config.output_root, allow_held_out=args.allow_held_out)))
            return 0
        if args.command == "render-feedback":
            from .feedback import export_feedback
            if args.candidates is None:
                raise ValueError("render-feedback requires --candidates")
            print(json.dumps(export_feedback(args.candidates, config.output_root, args.variant, args.validation)))
            return 0
        if args.command == "validate-candidates":
            from .validation import export_validation
            if any(value is None for value in (args.candidates, args.query_movement, args.query_reconstruction, args.reference_features, args.alignment, args.person_model)):
                raise ValueError("validate-candidates requires --candidates, --query-movement, --query-reconstruction, --reference-features, --alignment and --person-model")
            print(json.dumps(export_validation(args.candidates, args.query_movement, args.query_reconstruction,
                args.reference_features, args.alignment, args.comparison_config, args.person_model,
                config.output_root / "validation.json")))
            return 0
        if args.command == "generate-candidates":
            from .corrections import export_candidates
            if args.query_features is None or args.reference_features is None or args.alignment is None:
                raise ValueError("generate-candidates requires --query-features, --reference-features and --alignment")
            result = export_candidates(args.query_features, args.reference_features, args.alignment,
                args.comparison_config, config.output_root / "candidates.json", tolerance_deg=args.tolerance)
            print(json.dumps(result))
            return 0
        if args.command == "compare-variants":
            from .comparison import export_comparison
            if args.query_movement is None or args.reference_movement is None:
                raise ValueError("compare-variants requires --query-movement and --reference-movement")
            result = export_comparison(args.query_movement, args.reference_movement, args.comparison_config, config.output_root,
                query_reconstruction_path=args.query_reconstruction, reference_reconstruction_path=args.reference_reconstruction,
                query_person_directory=args.query_person_model or args.person_model,
                reference_person_directory=args.reference_person_model or args.person_model,
                variants=tuple(args.comparison_variants), alignments=tuple(args.comparison_alignments))
            print(json.dumps(result))
            return 0 if result["status"] == "complete" else 1
        if args.command == "create-person-model":
            from .opensim_ik import create_person_model
            from .movement import MovementRecord
            if args.movement is None or args.person_id is None:
                raise ValueError("create-person-model requires --movement and --person-id")
            result = create_person_model(MovementRecord.load(args.movement), args.body_model,
                                         config.output_root, args.person_id, model_id=args.body_model_id)
            print(json.dumps({"person_model": str(config.output_root), "uniform_scale": result["descriptor"]["uniform_scale"],
                              "model_sha256": result["model_sha256"], "semantic_sha256": result["semantic_sha256"]}))
            return 0
        if args.command == "fit-ik":
            from .opensim_ik import export_fit
            if args.movement is None or args.person_model is None:
                raise ValueError("fit-ik requires --movement and --person-model")
            result = export_fit(args.movement, args.person_model, config.output_root)
            print(json.dumps(result))
            return 0 if result["accepted_frames"] else 1
        if args.command == "ik-recovery":
            from .opensim_ik import synthetic_recovery
            result = synthetic_recovery(args.body_model, config.output_root / "synthetic-recovery.json")
            print(json.dumps(result))
            return 0 if result["passes"] else 1
        if args.command == "model-smoke":
            from .opensim_model import export_model_smoke
            print(json.dumps(export_model_smoke(args.body_model, config.output_root, model_id=args.body_model_id)))
            return 0
        if args.command == "model-forward":
            from .opensim_model import export_forward
            if args.coordinates is None:
                raise ValueError("model-forward requires --coordinates in native radians/meters")
            print(json.dumps(export_forward(args.body_model, args.coordinates, config.output_root / "forward.json", model_id=args.body_model_id)))
            return 0
        if args.command == "align-dtw":
            from .dtw import export_dtw
            if args.query_features is None or args.reference_features is None:
                raise ValueError("align-dtw requires --query-features and --reference-features")
            result = export_dtw(args.query_features, args.reference_features,
                                config.output_root / "alignment.json", args.samples, args.radius)
            print(json.dumps(result))
            return 0 if result["status"] == "ok" else 1
        if args.command == "align-linear":
            from .alignment import export_linear
            if args.query_features is None or args.reference_features is None:
                raise ValueError("align-linear requires --query-features and --reference-features")
            print(json.dumps(export_linear(args.query_features, args.reference_features,
                                           config.output_root / "alignment.json", args.samples)))
            return 0
        if args.command == "extract-features":
            from .features import export_features
            if args.movement is None:
                raise ValueError("extract-features requires --movement")
            print(json.dumps(export_features(args.movement, config.output_root / "features.json")))
            return 0
        if args.command == "estimate-pose":
            from .pose_adapter import export_pose
            if not args.case:
                raise ValueError("estimate-pose requires --case")
            result = export_pose(config.dataset_root, args.manifest, args.case, args.model,
                                 config.output_root, allow_excluded=args.allow_excluded,
                                 allow_held_out=args.allow_held_out)
            print(json.dumps(result))
            return 0
        if args.command == "import-reference":
            from .reference_adapter import export_reference
            if not args.case:
                raise ValueError("import-reference requires --case")
            result = export_reference(config.dataset_root, args.manifest, args.audit, args.case,
                                      config.output_root, allow_excluded=args.allow_excluded,
                                      allow_held_out=args.allow_held_out)
            print(json.dumps(result))
            return 0
        if args.command == "inspect-repetition":
            from .video_reader import inspect_repetition
            if not args.case:
                raise ValueError("inspect-repetition requires --case with an explicit manifest case ID")
            result = inspect_repetition(config.dataset_root, args.manifest, args.case, config.output_root,
                                        allow_excluded=args.allow_excluded, allow_held_out=args.allow_held_out)
            print(json.dumps({"case_id": result["case_id"], "frame_count": result["frame_count"],
                              "first_frame": result["indices"][0], "last_frame": result["indices"][-1],
                              "repeated_read_indices_identical": result["repeated_read_indices_identical"],
                              "artifact": str(config.output_root / "repetition.json")}))
            return 0
        if args.command == "freeze-manifest":
            from .experiment_manifest import freeze_manifest
            artifact = config.output_root / "manifest.json"
            result = freeze_manifest(config.dataset_root, args.audit, artifact,
                                     config.development_participant, config.held_out_participant)
            print(json.dumps({"summary": result["summary"], "semantic_sha256": result["semantic_sha256"],
                              "artifact": str(artifact)}))
            return 0
        if args.command == "audit-data":
            from .data_audit import audit_dataset
            artifact = config.output_root / "audit.json"
            result = audit_dataset(config.dataset_root, artifact)
            print(json.dumps({"status": result["status"], "summary": result["summary"],
                              "errors": result["errors"], "warnings": result["warnings"],
                              "artifact": str(artifact)}))
            return 1 if result["errors"] else 0
        if args.command == "pose-smoke":
            from .pose_smoke import run_pose_smoke
            video = args.video or config.dataset_root / "videos/Ex6/PM_038-Camera17-30fps.mp4"
            result = run_pose_smoke(video, args.model, config.output_root, args.start_frame, args.frame_count)
            print(json.dumps(result))
            return 0 if result["detected_frames"] else 1
        payload = {
            "status": "configuration_valid",
            "package_version": __version__,
            "config_sha256": hashlib.sha256(config.config_path.read_bytes()).hexdigest(),
            "configuration": config.to_dict(),
            "note": "Configuration only; no dataset audit or movement inference has run.",
        }
        config.output_root.mkdir(parents=True, exist_ok=True)
        artifact = config.output_root / "configuration.json"
        artifact.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({**payload, "artifact": str(artifact)}, ensure_ascii=False))
        return 0
    except (ConfigurationError, OSError, ValueError) as exc:
        print(f"{parser.prog}: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
