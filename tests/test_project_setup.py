"""Checks the installable entry point and constrained configuration formats."""

import json
import subprocess
import sys

import pytest

from phaselens.config import load_config


def test_module_help_exits_successfully() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "phaselens", "--help"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "data" in result.stdout


def test_json_compatible_yaml_and_toml_configuration(tmp_path) -> None:
    yaml_path = tmp_path / "one.yaml"
    yaml_path.write_text(json.dumps({"seed": 42}), encoding="utf-8")
    toml_path = tmp_path / "one.toml"
    toml_path.write_text("seed = 42\n", encoding="utf-8")
    assert load_config(yaml_path) == load_config(toml_path) == {"seed": 42}


def test_config_rejects_non_object_root(tmp_path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="root must be an object"):
        load_config(path)
