"""Capture an auditable synthetic replay in ignored local artifact storage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from phaselens.fixtures import SPECS_BY_ID, generate_fixture
from phaselens.reproducibility import make_run_manifest, save_run_manifest


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", choices=sorted(SPECS_BY_ID), default="local_deviation")
    parser.add_argument("--seed", type=int, default=20261018)
    parser.add_argument("--out", type=Path, default=ROOT / ".artifacts/phaselens/runs")
    args = parser.parse_args()

    fixture = generate_fixture(args.fixture, seed=args.seed)
    manifest = make_run_manifest(
        repo=ROOT,
        config={"fixture_id": args.fixture, "seed": args.seed},
        data_manifest=ROOT / "configs/fixtures/manifest.json",
        split_manifest=ROOT / "configs/reproducibility/synthetic-replay-split.json",
        seed=args.seed,
        input_artifacts=({"artifact_id": args.fixture, "artifact_type": "synthetic_fixture"},),
        output_ids=(f"{args.fixture}-result",),
        semantic_output=fixture,
        provenance={"input_type": "synthetic", "coordinate_convention": "synthetic_unit_square"},
    )
    run_dir = args.out / manifest.run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    (run_dir / "result.json").write_text(json.dumps(fixture, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    save_run_manifest(manifest, run_dir / "manifest.json")
    print(json.dumps({"run_id": manifest.run_id,
                      "semantic_output_sha256": manifest.semantic_output_sha256,
                      "config_sha256": manifest.config_sha256,
                      "data_manifest_sha256": manifest.data_manifest_sha256,
                      "split_manifest_sha256": manifest.split_manifest_sha256,
                      "artifact_dir": str(run_dir)}, sort_keys=True))


if __name__ == "__main__":
    main()
