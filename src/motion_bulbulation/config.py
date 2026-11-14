"""Configuration loading without reading or changing the source dataset."""

from dataclasses import asdict, dataclass
from pathlib import Path
import tomllib
from typing import Any


class ConfigurationError(ValueError):
    """A configuration cannot be used for a reproducible experiment."""


@dataclass(frozen=True)
class ExperimentConfig:
    name: str
    seed: int
    development_participant: int
    held_out_participant: int
    dataset_root: Path
    output_root: Path
    config_path: Path

    def to_dict(self) -> dict[str, Any]:
        return {
            key: str(value) if isinstance(value, Path) else value
            for key, value in asdict(self).items()
        }


def _integer(table: dict[str, Any], field: str, minimum: int) -> int:
    value = table.get(field)
    if type(value) is not int or value < minimum:
        raise ConfigurationError(f"experiment.{field} must be an integer >= {minimum}.")
    return value


def _path(table: dict[str, Any], field: str, base: Path) -> Path:
    value = table.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationError(f"paths.{field} must be a nonempty path string.")
    path = Path(value).expanduser()
    return (base / path).resolve() if not path.is_absolute() else path.resolve()


def load_config(path: Path | str, output_dir: Path | str | None = None) -> ExperimentConfig:
    config_path = Path(path).resolve()
    try:
        with config_path.open("rb") as stream:
            raw = tomllib.load(stream)
    except FileNotFoundError as exc:
        raise ConfigurationError(
            f"Configuration file not found: {config_path}. "
            "Pass --config with an existing TOML file, e.g. configs/poc.toml."
        ) from exc
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ConfigurationError(f"Cannot read TOML configuration {config_path}: {exc}") from exc

    experiment, paths = raw.get("experiment"), raw.get("paths")
    if not isinstance(experiment, dict) or not isinstance(paths, dict):
        raise ConfigurationError("Configuration must contain [experiment] and [paths] tables.")
    unknown = set(raw) - {"experiment", "paths"}
    if unknown:
        raise ConfigurationError(f"Unknown configuration tables: {', '.join(sorted(unknown))}.")
    for label, table, allowed in (
        ("experiment", experiment, {"name", "seed", "development_participant", "held_out_participant"}),
        ("paths", paths, {"dataset_root", "output_root"}),
    ):
        unknown = set(table) - allowed
        if unknown:
            raise ConfigurationError(f"Unknown {label} fields: {', '.join(sorted(unknown))}.")
    name = experiment.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ConfigurationError("experiment.name must be a nonempty string.")
    development = _integer(experiment, "development_participant", 1)
    held_out = _integer(experiment, "held_out_participant", 1)
    if development == held_out:
        raise ConfigurationError("Development and held-out participant IDs must be different.")
    configured_output = _path(paths, "output_root", config_path.parent)
    return ExperimentConfig(
        name=name,
        seed=_integer(experiment, "seed", 0),
        development_participant=development,
        held_out_participant=held_out,
        dataset_root=_path(paths, "dataset_root", config_path.parent),
        output_root=Path(output_dir).resolve() if output_dir is not None else configured_output,
        config_path=config_path,
    )
