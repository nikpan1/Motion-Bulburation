"""Soft bone-length and temporal constraints with an analytic gradient."""
from dataclasses import dataclass, asdict
from time import perf_counter

import numpy as np
from scipy.optimize import minimize
from scipy.signal import savgol_filter

from .data import EDGES, root_relative, runs, shank_scale


@dataclass(frozen=True)
class Config:
    lambda_length: float = 2.0
    lambda_temporal: float = 0.00002  # s^4, since acceleration uses timestamps
    smoothing_seconds: float = 0.20
    max_gap_seconds: float = 0.10
    max_iterations: int = 500
    ftol: float = 1e-10
    gtol: float = 1e-6

    def validate(self):
        if any(not np.isfinite(v) or v < 0 for v in (self.lambda_length, self.lambda_temporal,
                                                    self.max_gap_seconds)):
            raise ValueError("Regularization and gap settings must be finite and nonnegative")
        if self.smoothing_seconds <= 0 or not np.isfinite(self.smoothing_seconds):
            raise ValueError("smoothing_seconds must be positive")
        if self.max_iterations < 1 or self.ftol <= 0 or self.gtol <= 0:
            raise ValueError("Invalid solver tolerances or iteration limit")
        return self


def objective(flat, observed, weights, lengths, dt, config):
    """Root fixed at zero; loss means match M1 (vector squared norms)."""
    n = len(observed)
    z = np.zeros_like(observed)
    z[:, 1:] = flat.reshape(n, 16, 3)
    delta = z[:, 1:] - observed[:, 1:]
    obs = np.sum(weights[:, 1:, None] * delta**2) / (n * 16)
    gradient = np.zeros_like(z)
    gradient[:, 1:] = 2 * weights[:, 1:, None] * delta / (n * 16)
    a, b = EDGES.T
    vectors = z[:, a] - z[:, b]
    distance = np.sqrt(np.sum(vectors**2, axis=-1) + 1e-16)
    errors = distance - lengths[None]
    bone = config.lambda_length * np.mean(errors**2)
    edge_grad = (2 * config.lambda_length / errors.size) * errors[..., None] * vectors / distance[..., None]
    for e, (ja, jb) in enumerate(EDGES):
        gradient[:, ja] += edge_grad[:, e]
        gradient[:, jb] -= edge_grad[:, e]
    temporal = 0.0
    if n >= 3:
        accel = np.diff(z[:, 1:], n=2, axis=0) / dt**2
        temporal = config.lambda_temporal * np.sum(accel**2) / ((n-2)*16)
        g = 2 * config.lambda_temporal * accel / ((n-2)*16*dt**2)
        gradient[:-2, 1:] += g
        gradient[1:-1, 1:] -= 2*g
        gradient[2:, 1:] += g
    return float(obs + bone + temporal), gradient[:, 1:].ravel()


def smooth(p, timestamps, config):
    """Conservative full-frame segmentation; never filter through long gaps."""
    out = p.copy()
    valid = np.isfinite(p).all(axis=(1, 2))
    dt = np.median(np.diff(timestamps))
    target = config.smoothing_seconds / dt
    candidates = np.arange(3, max(5, int(target) + 4), 2)
    window = int(candidates[np.argmin(np.abs(candidates - target))])
    for start, stop in runs(valid):
        if stop-start >= window:
            out[start:stop] = savgol_filter(p[start:stop], window, 2, axis=0, mode="interp")
    return out, {"window_frames": window, "filtered_frames": int(sum(b-a for a,b in runs(valid) if b-a >= window)),
                 "fallback_frames": int(len(p)-sum(b-a for a,b in runs(valid) if b-a >= window))}


def correct(p, confidence, timestamps, config, calibrator=None):
    config.validate()
    started = perf_counter()
    scale = shank_scale(p)
    relative = root_relative(p) / scale
    valid = np.isfinite(relative).all(axis=(1, 2))
    bone_values = np.linalg.norm(relative[:, EDGES[:, 0]]-relative[:, EDGES[:, 1]], axis=-1)
    lengths = []
    for column in bone_values.T:
        finite = column[np.isfinite(column) & (column > 1e-10)]
        if not len(finite):
            raise ValueError("No valid observation for a skeleton segment")
        lengths.append(float(np.median(finite)))
    lengths = np.array(lengths)
    weights = np.ones_like(confidence)
    if calibrator is not None:
        weights = calibrator.weights(confidence)
        # Normalise only on observations actually entering optimization.
        if valid.any():
            weights /= np.mean(weights[valid, 1:])
    output = p.copy()
    accepted = np.zeros(len(p), dtype=bool)
    statuses = []
    dt = float(np.median(np.diff(timestamps)))
    for start, stop in runs(valid):
        if stop-start < 3:
            statuses.append({"start": int(start), "stop": int(stop), "success": False, "reason": "short_segment"})
            continue
        obs = relative[start:stop]
        x0 = obs[:, 1:].ravel().copy()
        args = (obs, weights[start:stop], lengths, dt, config)
        before = objective(x0, *args)[0]
        fit = minimize(objective, x0, args=args, jac=True, method="L-BFGS-B",
                       options={"maxiter": config.max_iterations, "ftol": config.ftol,
                                "gtol": config.gtol, "maxls": 40})
        success = bool(fit.success and np.isfinite(fit.x).all() and fit.fun <= before + 1e-10)
        if success:
            z = np.zeros_like(obs)
            z[:, 1:] = fit.x.reshape(-1, 16, 3)
            output[start:stop] = z * scale + p[start:stop, :1]
            accepted[start:stop] = True
        statuses.append({"start": int(start), "stop": int(stop), "success": success,
                         "reason": str(fit.message), "iterations": int(fit.nit),
                         "objective_before": before, "objective_after": float(fit.fun)})
    return output, accepted, {"segments": statuses, "scale": scale, "lengths": lengths.tolist(),
                              "elapsed_seconds": perf_counter()-started,
                              "fallback_frames": int((~accepted).sum()), "config": asdict(config)}
