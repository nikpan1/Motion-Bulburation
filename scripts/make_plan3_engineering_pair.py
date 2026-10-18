"""Create two independent *files* from one authorized source for pipeline checks."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


PARENT = Path(".artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/correct_results.mp4")
OUTPUT = Path(".artifacts/phaselens/media/plan3-derived-complete-cycles")
EXPECTED_PARENT_SHA256 = "6462bf4e22f81a481267c9329aa25ea6c7872c1a6ab9be7dc6a7e388ad001d7f"
CLIPS = (("reference_cycle.mp4", 0.0, 5.5), ("execution_cycle.mp4", 6.0, 11.5))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PARENT)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if not args.source.is_file() or sha256(args.source) != EXPECTED_PARENT_SHA256:
        parser.error("verified P1 engineering source video is unavailable or has a different hash")
    if args.out.exists():
        parser.error("output already exists; use a new directory to preserve provenance")
    args.out.mkdir(parents=True)
    manifest = {"schema_version": "phaselens.derived-engineering-pair.v1",
                "data_role": "internal_noncommercial_engineering_smoke_only",
                "parent_source_video_sha256": EXPECTED_PARENT_SHA256,
                "origin_recording_id": "rohan_bodyweight_squat_results_conservative_group",
                "source_rights": "See configs/data/development.yaml; derived clips are not redistributed in Git.",
                "independent_recordings": False, "expert_quality_labels": False,
                "clips": []}
    for name, start, end in CLIPS:
        path = args.out / name
        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(start),
                   "-i", str(args.source), "-t", str(end - start), "-map", "0:v:0", "-an",
                   "-vf", "setpts=PTS-STARTPTS", "-c:v", "libx264", "-preset", "fast",
                   "-crf", "18", "-pix_fmt", "yuv420p", str(path)]
        subprocess.run(command, check=True)
        manifest["clips"].append({"name": name, "parent_interval_s": [start, end],
                                   "sha256": sha256(path), "bytes": path.stat().st_size,
                                   "source_time_offset_s": start,
                                   "timestamp_note": "derived clip PTS resets to zero; add offset for parent source time"})
    (args.out / "derivation.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                               encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
