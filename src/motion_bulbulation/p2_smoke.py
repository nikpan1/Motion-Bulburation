"""Reproducible, process-isolated availability checks for the exact P2 assets."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import urllib.request
import zipfile

REVISION = "705d3a95354db8bdb696b3492e47a3b5537174ff"
ASSETS = {
    "yolo": ("models/yolo26s-pose.pt", "https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s-pose.pt", "a083adb42303728ae14c4bd6bd56d80da46f82fb2564dbd6f31dcc92ea321646"),
    "checkpoint": ("models/motionbert-lite/best_epoch.bin", "https://huggingface.co/walterzhu/MotionBERT/resolve/370a9196aa3c89198b134c82476143b01c0fb32c/checkpoint/pose3d/FT_MB_lite_MB_ft_h36m_global_lite/best_epoch.bin", "9811155371db4ca5d20f31a36a232d41012e12e1333882888a564d741861148f"),
    "source": ("assets/MotionBERT-705d3a9.zip", f"https://codeload.github.com/Walter0807/MotionBERT/zip/{REVISION}", "8976c56aecc45550aa0c6dfb0d13950cc660d224afd3b92f4d1bdd7248fee30d"),
}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def acquire_assets(root: Path) -> dict:
    """Download only missing pinned public assets; refuse corrupted existing files."""
    root.mkdir(parents=True, exist_ok=True)
    result = {}
    for name, (relative, url, expected) in ASSETS.items():
        path = root / relative
        if not path.exists():
            if shutil.disk_usage(root).free < 11 * 1024**3:
                raise ValueError("P2 acquisition requires at least 11 GiB free disk")
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(path.suffix + ".download")
            started = time.monotonic()
            try:
                with urllib.request.urlopen(url, timeout=60) as response, temporary.open("wb") as stream:
                    while chunk := response.read(1024 * 1024):
                        if time.monotonic() - started > 1740:
                            raise ValueError(f"P2 download exceeded its 30-minute budget: {name}")
                        stream.write(chunk)
            except Exception:
                temporary.unlink(missing_ok=True)
                raise
            if sha256(temporary) != expected:
                temporary.unlink()
                raise ValueError(f"Downloaded P2 asset checksum mismatch: {name}")
            temporary.replace(path)
        if sha256(path) != expected:
            raise ValueError(f"P2 asset checksum mismatch: {name}")
        result[name] = {"path": str(path.resolve()), "sha256": expected, "url": url}
    return result


def patch_official_source(text: str, kind: str) -> str:
    """Minimal explicit compatibility changes, failing on upstream source drift."""
    changes = {
        "inference": [("torch.load(opts.evaluate, map_location=", "torch.load(opts.evaluate, weights_only=False, map_location="),
                      ("'num_workers': 8", "'num_workers': 0"),
                      ("          'prefetch_factor': 4,\n", ""),
                      ("          'persistent_workers': True,\n", "")],
        # Skeleton rendering does not use the optional SMPL mesh helpers.
        "renderer": [("from lib.utils.utils_smpl import *", "# Optional SMPL mesh import omitted for skeleton-only smoke.")],
    }
    for before, after in changes[kind]:
        if text.count(before) != 1:
            raise ValueError(f"Official {kind} patch context mismatch: {before}")
        text = text.replace(before, after)
    return text


def extract_source(archive: Path, destination: Path) -> dict:
    """Materialize verified source and record exact compatibility patches."""
    if sha256(archive) != ASSETS["source"][2]:
        raise ValueError("Unverified MotionBERT source archive")
    destination = destination.resolve()
    patches = {}
    with zipfile.ZipFile(archive) as zipped:
        for member in zipped.infolist():
            parts = Path(member.filename).parts
            if not parts or parts[0] != f"MotionBERT-{REVISION}":
                raise ValueError("Unexpected MotionBERT archive root")
            target = destination.joinpath(*parts[1:]).resolve()
            if not target.is_relative_to(destination):
                raise ValueError("Archive member escapes destination")
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            content = zipped.read(member)
            relative = target.relative_to(destination).as_posix()
            kind = {"infer_wild.py": "inference", "lib/utils/vismo.py": "renderer"}.get(relative)
            if kind:
                original = hashlib.sha256(content).hexdigest()
                content = patch_official_source(content.decode().replace("\r\n", "\n"), kind).encode()
                patches[relative] = {"original_sha256": original, "patched_sha256": hashlib.sha256(content).hexdigest(), "patch_kind": kind}
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    return patches


def run_p2_smoke(dataset_root: Path, manifest: Path, case_id: str, output: Path,
                 python: Path = Path(".venv-p2/Scripts/python.exe"),
                 asset_root: Path = Path("data/poc")) -> dict:
    from .video_reader import get_case, load_manifest
    # Reject held-out/excluded input before launching inference or downloading.
    get_case(load_manifest(manifest), case_id)
    output, asset_root = output.resolve(), asset_root.resolve()
    if output.is_relative_to(dataset_root.resolve()):
        raise ValueError("P2 output must be outside the source dataset")
    python = python.resolve()
    if not python.is_file():
        raise ValueError("P2 Python environment is missing; see docs/en/p2-feasibility.md")
    assets = acquire_assets(asset_root)
    vendor = asset_root / "vendor" / f"MotionBERT-{REVISION}"
    patches = extract_source(Path(assets["source"]["path"]), vendor)
    output.mkdir(parents=True, exist_ok=True)
    request = {"dataset_root": str(dataset_root.resolve()), "manifest": str(manifest.resolve()),
               "case_id": case_id, "output": str(output), "assets": assets,
               "vendor": str(vendor), "patches": patches}
    request_path = output / "request.json"
    request_path.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
    for key, folder in (("YOLO_CONFIG_DIR", "yolo-config"), ("MPLCONFIGDIR", "mpl-config"), ("TORCH_HOME", "torch-cache")):
        location = asset_root / folder
        location.mkdir(exist_ok=True)
        env[key] = str(location)
    env.update({"MPLBACKEND": "Agg", "YOLO_OFFLINE": "true", "YOLO_AUTOINSTALL": "false"})
    command = [str(python), "-m", "motion_bulbulation.p2_worker", str(request_path)]
    with (output / "worker.log").open("w", encoding="utf-8") as log:
        process = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=600)
    if process.returncode:
        raise ValueError(f"P2 worker failed ({process.returncode}); see {output / 'worker.log'}")
    return json.loads((output / "summary.json").read_text(encoding="utf-8"))
