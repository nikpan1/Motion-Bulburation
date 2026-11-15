"""Produce cached stable observations from the verified pose records."""

import os
from pathlib import Path
import subprocess

from .data_audit import digest
from .movement import MovementRecord
from .pose_stabilization import REVISION, stabilize_pose
from .s3_protocol import REPOSITORY, checkpoint_key, read_json, write_json


def stable_observations(output, source, route, policy, *, p2_python=None):
    names = ("image", "world")
    raw = {name: Path(source[name]) for name in names if source.get(name)}
    if route == "P2" and "image" not in raw:
        raise ValueError("MotionBERT needs the verified 2D observations for stabilization")
    checksums = {name: digest(path) for name, path in raw.items()}
    revision = REVISION
    if route == "P2":
        files = (Path(__file__).with_name("p2_adapter_worker.py"), Path(__file__).with_name("p2_adapter.py"))
        revision += "-" + "-".join(digest(path) for path in files)
    identifier = checkpoint_key(policy, revision, checksums)
    directory = output / "stable-poses" / identifier
    checkpoint = directory / "cache.json"
    output_paths = {name: directory / f"{name}.json" for name in raw}
    if checkpoint.is_file():
        cache = read_json(checkpoint)
        if (cache["sources"] == checksums
                and all(path.is_file() and digest(path) == cache["outputs"].get(name)
                        for name, path in output_paths.items())):
            return {**source, **{f"raw_{name}": str(path) for name, path in raw.items()},
                    **{name: str(path) for name, path in output_paths.items()}}

    original_world = MovementRecord.load(raw["world"])
    if "image" in raw:
        image = stabilize_pose(MovementRecord.load(raw["image"]), policy)
        write_json(output_paths["image"], image.to_dict())
    world = original_world
    image_hash = None
    if route == "P2":
        python = Path(p2_python or REPOSITORY / ".venv-p2/Scripts/python.exe").resolve()
        if not python.is_file():
            raise ValueError("Missing isolated MotionBERT interpreter")
        write_json(directory / "lift-request.json", {
            "image": str(output_paths["image"]), "original_world": str(raw["world"]),
            "upstream_request": str(raw["world"].with_name("request.json")),
            "output": str(directory / "lifted.json"),
        })
        try:
            with (directory / "lift.log").open("w", encoding="utf-8") as stream:
                subprocess.run([str(python), "-m", "motion_bulbulation.p2_adapter_worker",
                                "--refine", str(directory / "lift-request.json")],
                               cwd=REPOSITORY, env={**os.environ, "PYTHONPATH": str(REPOSITORY / "src")},
                               stdout=stream, stderr=subprocess.STDOUT, timeout=180, check=True)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            raise ValueError(f"MotionBERT stabilization failed. See {directory / 'lift.log'}") from exc
        world = MovementRecord.load(directory / "lifted.json")
        image_hash = world.metadata["lifted_image_sha256"]
    stabilized = stabilize_pose(world, policy, upstream_sha256=image_hash)
    write_json(output_paths["world"], stabilized.to_dict())
    write_json(checkpoint, {"sources": checksums, "outputs": {name: digest(path) for name, path in output_paths.items()}})
    return {**source, **{f"raw_{name}": str(path) for name, path in raw.items()},
            **{name: str(path) for name, path in output_paths.items()}}
