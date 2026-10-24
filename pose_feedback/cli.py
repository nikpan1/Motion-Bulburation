"""Command line interface for paired pose sequence analysis."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .feedback import compare
from .schema import load_pose
from .visualize import render_svg


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pose-feedback", description="Compare a motion with a reference and explain one correction.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    command = subparsers.add_parser("compare", help="compare two JSON pose sequences")
    command.add_argument("reference", type=Path)
    command.add_argument("user", type=Path)
    command.add_argument("--output", type=Path)
    command.add_argument("--svg", type=Path, help="write a side-by-side skeleton preview")
    command.add_argument("--confidence-threshold", type=float, default=0.35)
    args = parser.parse_args(argv)

    if not 0 <= args.confidence_threshold <= 1:
        parser.error("--confidence-threshold must be between 0 and 1")
    report: dict[str, Any] = compare(load_pose(args.reference), load_pose(args.user), args.confidence_threshold)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.svg:
        args.svg.write_text(render_svg(load_pose(args.reference), load_pose(args.user), report), encoding="utf-8")
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
