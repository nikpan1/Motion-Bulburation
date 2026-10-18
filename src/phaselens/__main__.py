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
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
