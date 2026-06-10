"""Empirical calibration, deliberately without conformal coverage claims."""
from dataclasses import dataclass
import numpy as np

from .data import knee_angles, knee_confidence, root_relative, shank_scale


def decreasing_pava(values, weights):
    blocks = []
    for i, (value, weight) in enumerate(zip(values, weights)):
        blocks.append([float(value), float(weight), [i]])
        while len(blocks) >= 2 and blocks[-2][0] < blocks[-1][0]:
            b, a = blocks.pop(), blocks.pop()
            total = a[1]+b[1]
            blocks.append([(a[0]*a[1]+b[0]*b[1])/total, total, a[2]+b[2]])
    out = np.zeros(len(values))
    for value, _, indices in blocks:
        out[indices] = value
    return out


@dataclass
class WeightCalibration:
    confidence: list
    squared_error: list
    subjects: list

    @classmethod
    def fit(cls, sequences):
        scores, errors = [], []
        for s in sequences:
            if s.reference is None:
                raise ValueError("Weight calibration requires references")
            p = root_relative(s.positions) / shank_scale(s.positions)
            r = root_relative(s.reference) / shank_scale(s.reference)
            e = np.sum((p[:, 1:]-r[:, 1:])**2, axis=-1)
            valid = np.isfinite(e)
            scores.extend(s.confidence[:, 1:][valid])
            errors.extend(e[valid])
        c, e = np.asarray(scores), np.asarray(errors)
        if len(e) < 30:
            raise ValueError("Insufficient valid calibration observations (need >=30)")
        x, y, counts = [], [], []
        for low, high in zip(np.linspace(0, 1, 9)[:-1], np.linspace(0, 1, 9)[1:]):
            mask = (c >= low) & (c < high if high < 1 else c <= high)
            if mask.any():
                x.append(float(c[mask].mean()))
                y.append(float(e[mask].mean()))
                counts.append(int(mask.sum()))
        return cls(x, np.maximum(decreasing_pava(y, counts), 1e-6).tolist(),
                   sorted({s.metadata["subject_id"] for s in sequences}))

    def weights(self, confidence):
        mse = np.interp(confidence, self.confidence, self.squared_error)
        return np.clip(1/(mse+1e-6), 1, 10000)


LEVELS = (0.50, 0.80, 0.90, 0.95)


@dataclass
class AngleCalibration:
    radii: list
    counts: list
    abstain_confidence: float
    subjects: list

    @classmethod
    def fit(cls, records):
        # records: (sequence, prepared confidence, method positions, accepted frames)
        cs, es, subjects = [], [], set()
        for sequence, confidence, positions, accepted in records:
            ref = knee_angles(sequence.reference)
            estimate = knee_angles(positions)
            c = knee_confidence(confidence)
            valid = np.isfinite(ref) & np.isfinite(estimate) & accepted[:, None]
            cs.extend(c[valid])
            es.extend(np.abs(estimate-ref)[valid])
            subjects.add(sequence.metadata["subject_id"])
        c, e = np.asarray(cs), np.asarray(es)
        if len(e) < 30:
            raise ValueError("Insufficient accepted angle calibration observations (need >=30)")
        radii, counts = [], []
        for i in range(4):
            mask = np.minimum((c*4).astype(int), 3) == i
            counts.append(int(mask.sum()))
            # Prespecified sparse-bin fallback; no test-set information.
            sample = e[mask] if mask.sum() >= 20 else e
            radii.append(np.quantile(sample, LEVELS, method="higher").tolist())
        return cls(radii, counts, float(np.quantile(c, 0.10)), sorted(subjects))

    def intervals(self, positions, confidence, accepted):
        angles = knee_angles(positions)
        c = knee_confidence(confidence)
        bins = np.minimum((c*4).astype(int), 3)
        radius = np.array(self.radii)[bins]
        low = np.maximum(0, angles[..., None]-radius)
        high = np.minimum(180, angles[..., None]+radius)
        low[~accepted] = np.nan
        high[~accepted] = np.nan
        retained = accepted[:, None] & np.isfinite(angles) & (c >= self.abstain_confidence)
        return low, high, retained
