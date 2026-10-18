"""Recompute concept-06 synthetic DTW metrics using the new auditable path."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", ".artifacts/phaselens/matplotlib")
Path(os.environ["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)

import numpy as np

from phaselens.alignment import AlignmentConfig, align_dtw, mean_mapping
from phaselens.comparison_features import FeatureFrame, FeatureSequence


def sequence(values: np.ndarray, name: str) -> FeatureSequence:
    count, channels = values.shape
    times = tuple(i / (count - 1) for i in range(count))
    names = tuple(f"abstract_channel_{j}" for j in range(channels))
    frames = tuple(FeatureFrame(tuple((float(value), 0.0) for value in row), (),
                                tuple(None for _ in names), tuple(1.0 for _ in names)) for row in values)
    return FeatureSequence(name, names, "arbitrary_normalized_units", "synthetic_fixture",
                           (0.0, 1.0), tuple(range(count)), times, frames, (),
                           {label: (index,) for index, label in enumerate(names)})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(".artifacts/phaselens/comparisons/p3-demo-reproduction.json"))
    args = parser.parse_args()
    demo_path = Path("docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/core.py")
    spec = importlib.util.spec_from_file_location("legacy_phase_demo_core", demo_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    original, data, figure = module.alignment(np.random.default_rng(20261018))
    module.plt.close(figure)
    reference, user, phases = data["reference"], data["user"], data["phase"]
    config = AlignmentConfig(min_joint_coverage=1.0, missing_coverage_penalty=0.0,
                             direction_weight=0.0, velocity_weight=0.0)
    trace = align_dtw(sequence(reference, "demo-reference"), sequence(user, "demo-user"), config)
    mapping = np.array([time * (len(user) - 1) for _, time in mean_mapping(trace)])
    t = np.linspace(0, 1, len(reference))
    u = np.linspace(0, 1, len(user))
    matched = np.stack([np.interp(mapping, np.arange(len(u)), user[:, channel])
                        for channel in range(user.shape[1])], axis=-1)
    linear = np.stack([np.interp(t, u, user[:, channel]) for channel in range(user.shape[1])], axis=-1)
    mse = (matched - reference) ** 2
    reproduced = {
        "same_time_rmse": float(np.sqrt(np.mean((linear - reference) ** 2))),
        "aligned_rmse": float(np.sqrt(np.mean(mse))),
        "phase_mae": float(np.mean(abs(t - np.interp(mapping, np.arange(len(u)), phases)))),
        "largest_residual_channel": int(np.argmax(mse.mean(0))),
        "time_ratio": float((len(user) - 1) / (len(reference) - 1)),
    }
    differences = {key: (abs(reproduced[key] - original[key]) if isinstance(reproduced[key], float)
                         else int(reproduced[key] != original[key])) for key in reproduced}
    output = {"source": str(demo_path), "seed": 20261018, "kind": "synthetic",
              "original": {key: original[key] for key in reproduced},
              "reproduced": reproduced, "absolute_differences": differences,
              "dtw_path_length": len(trace.matches),
              "method_note": "The new scorer uses the legacy four abstract channels and zero bone/velocity weights solely for this reproduction."}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
