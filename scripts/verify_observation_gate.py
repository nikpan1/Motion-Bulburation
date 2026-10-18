"""Validate two local Plan 2 bundles against their source videos and contracts."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from phaselens.contracts import PoseSequence, RunManifest
from phaselens.ingestion import probe_video


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify(run: Path, video: Path) -> dict:
    pose = PoseSequence.from_dict(read_json(run / "pose.json"))
    manifest = RunManifest.from_dict(read_json(run / "run-manifest.json"))
    metadata = read_json(run / "metadata.json")
    mapping = read_json(run / "frame-mapping.json")
    raw = read_json(run / "raw-detections.json")
    quality = read_json(run / "quality.json")
    success = read_json(run / "success.json")
    source = probe_video(video)
    assert manifest.status == "ok"
    assert pose.representation_type == "normalized_2d"
    assert pose.coordinate_frame == "normalized_image" and pose.units == "unit_interval"
    assert metadata["input_sha256"] == source.sha256
    assert len(mapping) == len(raw) == len(pose.timestamps_s)
    assert all(
        source.frames[row["source_frame_index"]].timestamp_s
        == row["source_timestamp_s"] == pose.timestamps_s[index]
        and row["sample_index"] == index
        for index, row in enumerate(mapping)
    )
    assert sum(quality["joint_states"].values()) == len(pose.timestamps_s) * len(pose.joint_names)
    assert all(
        hashlib.sha256((run / name).read_bytes()).hexdigest() == digest
        for name, digest in success["file_sha256"].items()
    )
    return {
        "run": str(run), "status": manifest.status, "frames": len(pose.timestamps_s),
        "first_pts_s": pose.timestamps_s[0], "last_pts_s": pose.timestamps_s[-1],
        "observed_joint_fraction": quality["observed_fraction"],
        "video_sha256": source.sha256,
        "pose_sha256": hashlib.sha256((run / "pose.json").read_bytes()).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="append", required=True, type=Path,
                        help="one run directory per --video, in matching order")
    parser.add_argument("--video", action="append", required=True, type=Path)
    args = parser.parse_args()
    if len(args.run) != len(args.video):
        parser.error("--run and --video counts must match")
    print(json.dumps([verify(run, video) for run, video in zip(args.run, args.video)], indent=2))


if __name__ == "__main__":
    main()
