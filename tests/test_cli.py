import json
from pathlib import Path
import subprocess
import sys

import pytest

from motion_bulbulation.config import ConfigurationError, load_config


def make_config(path: Path, held_out: int = 5) -> Path:
    path.write_text(
        '[experiment]\nname = "test"\nseed = 42\ndevelopment_participant = 4\n'
        f'held_out_participant = {held_out}\n'
        '[paths]\ndataset_root = "dataset"\noutput_root = "output"\n',
        encoding="utf-8",
    )
    return path


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "motion_bulbulation", *args],
        capture_output=True, text=True, check=False,
    )


def test_cli_help_does_not_require_config(tmp_path):
    result = run_cli("--config", str(tmp_path / "missing.toml"), "--help")
    assert result.returncode == 0
    assert "--output-dir" in result.stdout


def test_missing_config_is_actionable_and_does_not_write(tmp_path):
    output = tmp_path / "must-not-exist"
    result = run_cli("--config", str(tmp_path / "missing.toml"), "--output-dir", str(output))
    assert result.returncode == 2
    assert "Configuration file not found" in result.stderr
    assert "Pass --config" in result.stderr
    assert "Traceback" not in result.stderr
    assert not output.exists()


def test_paths_are_relative_to_config_and_override_is_respected(tmp_path):
    path = make_config(tmp_path / "experiment.toml")
    output = tmp_path / "explicit-output"
    result = run_cli("--config", str(path), "--output-dir", str(output), "check-config")
    assert result.returncode == 0, result.stderr
    artifact = json.loads((output / "configuration.json").read_text(encoding="utf-8"))
    assert artifact["configuration"]["dataset_root"] == str(tmp_path / "dataset")
    assert artifact["configuration"]["output_root"] == str(output)
    assert artifact["status"] == "configuration_valid"
    assert len(artifact["config_sha256"]) == 64


def test_split_cannot_overlap(tmp_path):
    with pytest.raises(ConfigurationError, match="must be different"):
        load_config(make_config(tmp_path / "bad.toml", held_out=4))


def test_malformed_toml_is_reported_without_traceback(tmp_path):
    path = tmp_path / "malformed.toml"
    path.write_text("[experiment", encoding="utf-8")
    result = run_cli("--config", str(path))
    assert result.returncode == 2
    assert "Cannot read TOML" in result.stderr
    assert "Traceback" not in result.stderr
