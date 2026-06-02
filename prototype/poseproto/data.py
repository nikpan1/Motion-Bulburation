"""Explicit H36M17 input contract. No pickle or guessed skeleton conversion."""
from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np

JOINTS = ("pelvis", "right_hip", "right_knee", "right_ankle", "left_hip",
          "left_knee", "left_ankle", "spine", "thorax", "nose", "head",
          "left_shoulder", "left_elbow", "left_wrist", "right_shoulder",
          "right_elbow", "right_wrist")
EDGES = np.array([(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6),
                  (0, 7), (7, 8), (8, 9), (9, 10), (8, 11), (11, 12),
                  (12, 13), (8, 14), (14, 15), (15, 16)])
KNEES = ((1, 2, 3), (4, 5, 6))


@dataclass
class Sequence:
    positions: np.ndarray
    confidence: np.ndarray
    timestamps: np.ndarray
    metadata: dict
    reference: np.ndarray | None = None

    def validate(self):
        p, c, t = self.positions, self.confidence, self.timestamps
        if p.ndim != 3 or p.shape[1:] != (17, 3) or len(p) < 3:
            raise ValueError("positions must have shape (T>=3,17,3)")
        if c.shape != p.shape[:2] or t.shape != (len(p),):
            raise ValueError("confidence (T,17) and timestamps (T,) required")
        if not np.isfinite(t).all() or np.any(np.diff(t) <= 0):
            raise ValueError("timestamps must be finite and strictly increasing")
        if not np.allclose(np.diff(t), np.median(np.diff(t)), rtol=1e-4, atol=1e-7):
            raise ValueError("Uniform timestamps required; resample explicitly before import")
        if np.isinf(p).any() or not np.isfinite(c).all() or np.any((c < 0) | (c > 1)):
            raise ValueError("Use NaN for missing positions and finite confidence in [0,1]")
        if self.reference is not None and (self.reference.shape != p.shape or np.isinf(self.reference).any()):
            raise ValueError("reference must match positions; NaN allowed, infinity forbidden")
        for key in ("subject_id", "sequence_id", "split", "unit", "coordinate_system", "skeleton"):
            if not isinstance(self.metadata.get(key), str) or not self.metadata[key]:
                raise ValueError(f"Missing string metadata: {key}")
        if self.metadata["skeleton"] != "h36m17" or self.metadata.get("joint_names") != list(JOINTS):
            raise ValueError("Exact h36m17 joint_names order required; no automatic mapping")
        if self.metadata["unit"] not in ("m", "mm", "arbitrary"):
            raise ValueError("unit must be m, mm or arbitrary")
        return self


def save_sequence(path, sequence):
    sequence.validate()
    values = dict(positions=sequence.positions, confidence=sequence.confidence,
                  timestamps=sequence.timestamps,
                  metadata_json=np.array(json.dumps(sequence.metadata)))
    if sequence.reference is not None:
        values["reference"] = sequence.reference
    np.savez_compressed(path, **values)


def load_sequence(path):
    with np.load(Path(path), allow_pickle=False) as data:
        return Sequence(np.array(data["positions"], dtype=float),
                        np.array(data["confidence"], dtype=float),
                        np.array(data["timestamps"], dtype=float),
                        json.loads(str(data["metadata_json"].item())),
                        np.array(data["reference"], dtype=float) if "reference" in data else None).validate()


def runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return list(zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)))


def root_relative(p):
    return p - p[:, :1]


def shank_scale(p):
    lengths = np.stack([np.linalg.norm(p[:, a] - p[:, b], axis=-1)
                        for a, b in ((2, 3), (5, 6))], axis=1)
    valid = lengths[np.isfinite(lengths) & (lengths > 1e-10)]
    if not len(valid):
        raise ValueError("No finite nonzero shank length: sequence scale unavailable")
    return float(np.median(valid))


def knee_angles(p):
    result = []
    for hip, knee, ankle in KNEES:
        a, b = p[:, hip] - p[:, knee], p[:, ankle] - p[:, knee]
        norm = np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1)
        cosine = np.divide(np.sum(a * b, axis=-1), norm,
                           out=np.full(len(p), np.nan), where=norm > 1e-12)
        result.append(180 - np.degrees(np.arccos(np.clip(cosine, -1, 1))))
    return np.stack(result, axis=1)


def knee_confidence(c):
    return np.stack([np.min(c[:, list(k)], axis=1) for k in KNEES], axis=1)


def prepare(sequence, max_gap_seconds=0.10):
    """Fill only bounded short gaps. All methods receive identical preparation."""
    p, c = sequence.positions.copy(), sequence.confidence.copy()
    missing = ~np.isfinite(p).all(axis=-1)
    p[missing] = np.nan
    c[missing] = 0
    imputed = np.zeros(p.shape[:2], dtype=bool)
    dt = float(np.median(np.diff(sequence.timestamps)))
    for j in range(17):
        for start, stop in runs(missing[:, j]):
            if start == 0 or stop == len(p) or (stop - start) * dt > max_gap_seconds + 1e-9:
                continue
            alpha = np.arange(1, stop - start + 1) / (stop - start + 1)
            p[start:stop, j] = (1-alpha[:, None])*p[start-1, j] + alpha[:, None]*p[stop, j]
            # Imputation must never gain confidence from neighbouring detections.
            c[start:stop, j] = 0
            imputed[start:stop, j] = True
    return p, c, imputed
