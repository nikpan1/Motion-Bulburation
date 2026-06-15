"""Reference data enter only this module and explicitly called calibration."""
import numpy as np
from scipy.stats import spearmanr
from .data import knee_angles, knee_confidence, root_relative, shank_scale
from .uncertainty import LEVELS


def finite_mean(x):
    x = np.asarray(x)
    good = x[np.isfinite(x)]
    return float(good.mean()) if good.size else None


def evaluate(sequence, prepared, positions):
    if sequence.reference is None:
        return None
    reference = sequence.reference
    # The raw preparation scale is shared by all methods. Never fit scale per method.
    estimate = root_relative(positions)/shank_scale(prepared)
    target = root_relative(reference)/shank_scale(reference)
    position_error = np.linalg.norm(estimate[:,1:7]-target[:,1:7], axis=-1)
    pred, ref = knee_angles(positions), knee_angles(reference)
    valid = np.isfinite(pred) & np.isfinite(ref)
    errors = np.abs(pred-ref)
    e = errors[valid]
    rom_errors, peak_errors, timing_errors = [], [], []
    reps = sequence.metadata.get("repetitions", [[0,len(pred)]])
    for start, stop in reps:
        if not (0 <= start < stop <= len(pred)):
            raise ValueError("Invalid repetition range in metadata")
        for side in range(2):
            # Do not silently evaluate extrema on an incomplete repetition.
            if not valid[start:stop,side].all():
                continue
            p, r = pred[start:stop,side], ref[start:stop,side]
            rom_errors.append(float(np.ptp(p)-np.ptp(r)))
            peak_errors.append(float(p.max()-r.max()))
            timing_errors.append(float(sequence.timestamps[start+p.argmax()]-sequence.timestamps[start+r.argmax()]))
    asym = (pred[:,0]-pred[:,1])-(ref[:,0]-ref[:,1])
    ref_count = int(np.isfinite(ref).sum())
    return {"sn_mpjpe": finite_mean(position_error),
            "knee_mae_deg": finite_mean(e), "knee_rmse_deg": float(np.sqrt(np.mean(e**2))) if len(e) else None,
            "knee_p95_deg": float(np.quantile(e,0.95)) if len(e) else None,
            "error_over_10_deg_fraction": float(np.mean(e>10)) if len(e) else None,
            "rom_signed_error_deg": finite_mean(rom_errors),
            "rom_absolute_error_deg": finite_mean(np.abs(rom_errors)),
            "peak_absolute_error_deg": finite_mean(np.abs(peak_errors)),
            "peak_time_absolute_error_s": finite_mean(np.abs(timing_errors)),
            "asymmetry_mae_deg": finite_mean(np.abs(asym)),
            "valid_knee_samples": int(valid.sum()), "reference_knee_samples": ref_count,
            "knee_prediction_coverage": float(valid.sum()/ref_count) if ref_count else None,
            "evaluated_repetition_sides": len(rom_errors),
            "excluded_repetition_sides": 2*len(reps)-len(rom_errors)}


def evaluate_uncertainty(sequence, positions, confidence, accepted, calibration):
    if sequence.reference is None:
        return None
    pred, ref = knee_angles(positions), knee_angles(sequence.reference)
    low, high, retained = calibration.intervals(positions, confidence, accepted)
    valid = np.isfinite(ref) & np.isfinite(pred) & accepted[:,None]
    error = np.abs(pred-ref)
    reliability = []
    for i, level in enumerate(LEVELS):
        covered = (ref >= low[...,i]) & (ref <= high[...,i])
        reliability.append({"nominal": level, "coverage": float(covered[valid].mean()) if valid.any() else None,
                            "width_deg": finite_mean((high-low)[...,i][valid])})
    c = knee_confidence(confidence)
    risk = []
    count = int(valid.sum())
    rank = np.argsort(-c[valid], kind="stable")
    ranked_error = error[valid][rank]
    random_error = error[valid][np.random.default_rng(20261003).permutation(count)]
    for coverage in (1.0,0.9,0.75,0.5):
        k = max(1, int(np.ceil(coverage*count)))
        risk.append({"retention": coverage, "mae_deg": finite_mean(ranked_error[:k]),
                     "random_mae_deg": finite_mean(random_error[:k]), "retained_samples": min(k,count)})
    correlation = None
    if count > 2 and np.ptp(c[valid]) > 0 and np.ptp(error[valid]) > 0:
        correlation = float(spearmanr(-c[valid], error[valid]).statistic)
    retained &= np.isfinite(ref)
    ref_count = int(np.isfinite(ref).sum())
    return {"reliability": reliability, "risk_coverage": risk,
            "interval_sample_count": count,
            "interval_availability": count/ref_count if ref_count else None,
            "ranking": "uncalibrated knee confidence (same ranking baseline for every method)",
            "spearman_risk_error": correlation,
            "operational_retention": float(retained.sum()/ref_count) if ref_count else None,
            "operational_mae_deg": finite_mean(error[retained]),
            "warning": "Empirical intervals, not guaranteed confidence bounds; serially correlated samples."}
