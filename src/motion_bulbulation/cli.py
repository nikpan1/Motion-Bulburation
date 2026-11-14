"""Command-line entry point for the S2 experiment tools."""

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
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--config", type=Path, default=Path("configs/poc.toml"), help="TOML configuration file")
    parser.add_argument("--output-dir", type=Path, help="Override the output directory (relative to the working directory)")
    parser.add_argument("command", nargs="?", choices=["check-config"], default="check-config")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config, args.output_dir)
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
    except (ConfigurationError, OSError) as exc:
        print(f"{parser.prog}: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
