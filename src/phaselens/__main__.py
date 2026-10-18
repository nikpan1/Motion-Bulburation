"""Command-line entry point for foundation checks and later pipeline stages."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from phaselens import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="phaselens",
        description="PhaseLens research and exercise-comparison tooling",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")
    data = commands.add_parser("data", help="Inspect dataset manifests")
    data_commands = data.add_subparsers(dest="data_command")
    audit = data_commands.add_parser("audit", help="Check split leakage and provenance")
    audit.add_argument("--manifest", required=True, help="JSON-compatible YAML manifest")
    extract = commands.add_parser("extract", help="Extract auditable 2D pose observations from a local RGB video")
    extract.add_argument("--video", required=True)
    extract.add_argument("--config", default="configs/observation.yaml")
    extract.add_argument("--out", required=True)
    extract.add_argument("--start", type=float, default=0.0, help="source-time crop start in seconds")
    extract.add_argument("--end", type=float, default=None, help="source-time crop end in seconds")
    compare = commands.add_parser("compare", help="Compare verified pose run bundles offline")
    compare.add_argument("--pair", required=True, help="versioned pair and completion-review configuration")
    compare.add_argument("--config", default="configs/comparison-baselines.json")
    compare.add_argument("--method", required=True, choices=("resample", "dtw", "constrained-dtw", "learned"))
    compare.add_argument("--model", help="frozen synthetic diagnostic directory, required for learned")
    compare.add_argument("--training-config", default="configs/training/dual-head-synthetic.json")
    compare.add_argument("--out", required=True)
    evaluate = commands.add_parser("evaluate", help="Run the synthetic development baseline matrix")
    evaluate.add_argument("--protocol", default="configs/evaluation/plan3-development.json")
    evaluate.add_argument("--config", default="configs/comparison-baselines.json")
    evaluate.add_argument("--methods", nargs="+", choices=("resample", "dtw", "constrained-dtw"),
                          default=("resample", "dtw", "constrained-dtw"))
    evaluate.add_argument("--out", required=True)
    train = commands.add_parser("train", help="Train a clearly labeled synthetic-only dual-head diagnostic")
    train.add_argument("--config", default="configs/training/dual-head-synthetic.json")
    train.add_argument("--model-seed", type=int, help="vary only model initialization/order; hold synthetic pairs fixed")
    train.add_argument("--out", required=True)
    explain = commands.add_parser("explain-check", help="Run synthetic-only reference-derived intervention controls")
    explain.add_argument("--model", required=True)
    explain.add_argument("--config", default="configs/training/dual-head-synthetic.json")
    explain.add_argument("--out", required=True)
    evidence = commands.add_parser("render-evidence", help="Render hash-checked observational comparison records")
    evidence.add_argument("--run", required=True)
    evidence.add_argument("--out", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "data" and args.data_command == "audit":
        from phaselens.data_audit import audit_manifest

        report = audit_manifest(args.manifest)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["ok"] else 1
    if args.command == "data":
        parser.print_help()
        return 0
    if args.command == "extract":
        from phaselens.extraction import extract_to_directory

        result = extract_to_directory(args.video, args.config, args.out,
                                      start_s=args.start, end_s=args.end)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["status"] == "ok" else 1
    if args.command == "compare":
        if args.method == "learned":
            if not args.model:
                parser.error("--model is required for --method learned")
            from phaselens.learned_inference import compare_learned_to_directory

            result = compare_learned_to_directory(args.pair, args.model, args.training_config, args.out)
        else:
            from phaselens.comparison_cli import compare_to_directory

            result = compare_to_directory(args.pair, args.config, args.method, args.out)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["status"] == "ok" else 1
    if args.command == "evaluate":
        from phaselens.baseline_evaluation import evaluate_development

        result = evaluate_development(args.protocol, args.config, tuple(args.methods), args.out)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    if args.command == "train":
        from phaselens.learning import train_synthetic

        result = train_synthetic(args.config, args.out, model_seed=args.model_seed)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    if args.command == "explain-check":
        from phaselens.interventions import run_interventions

        result = run_interventions(args.model, args.config, args.out)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    if args.command == "render-evidence":
        from phaselens.evidence import render_comparison_to_directory

        result = render_comparison_to_directory(args.run, args.out)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
