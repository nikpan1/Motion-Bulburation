from dataclasses import asdict, replace
import numpy as np
from .data import prepare, root_relative, shank_scale, JOINTS
from .correction import Config, smooth, correct
from .uncertainty import WeightCalibration, AngleCalibration
from .evidence import local_evidence

METHODS = ("raw", "smoothing", "fixed", "adaptive")


def process(sequence, config, weights):
    """Reference is intentionally never read on this path."""
    p, c, imputed = prepare(sequence, config.max_gap_seconds)
    shank_scale(p)  # Fail explicitly before producing a partial run.
    outputs = {"raw": p.copy()}
    accepted = {"raw": np.isfinite(p).all(axis=(1,2))}
    diagnostics = {"raw": {"description": "raw with shared short-gap preprocessing"}}
    outputs["smoothing"], diagnostics["smoothing"] = smooth(p, sequence.timestamps, config)
    accepted["smoothing"] = np.isfinite(outputs["smoothing"]).all(axis=(1,2))
    for method, calibration in (("fixed",None),("adaptive",weights)):
        outputs[method], accepted[method], diagnostics[method] = correct(p,c,sequence.timestamps,config,calibration)
    return {"prepared": p, "confidence": c, "imputed": imputed,
            "outputs": outputs, "accepted": accepted, "diagnostics": diagnostics}


def check_disjoint(groups):
    owner = {}
    for role, sequences in groups.items():
        for sequence in sequences:
            subject = sequence.metadata["subject_id"]
            if subject in owner and owner[subject] != role:
                raise ValueError(f"Participant leakage: {subject} in {owner[subject]} and {role}")
            owner[subject] = role


def fit_calibration(cal_weight, cal_output, config):
    if not cal_weight or not cal_output:
        raise ValueError("Both calibration groups must be nonempty")
    check_disjoint({"cal_weight":cal_weight, "cal_output":cal_output})
    for role, sequences in (("cal_weight",cal_weight),("cal_output",cal_output)):
        if any(s.metadata["split"] != role for s in sequences):
            raise ValueError(f"Expected metadata split={role}")
        if any(s.reference is None for s in sequences):
            raise ValueError("Calibration requires reference arrays")
    weights = WeightCalibration.fit(cal_weight)
    records = {m:[] for m in METHODS}
    for sequence in cal_output:
        result = process(sequence,config,weights)
        for m in METHODS:
            records[m].append((sequence,result["confidence"],result["outputs"][m],result["accepted"][m]))
    return {"schema_version":1, "config":asdict(config), "weights":asdict(weights),
            "angles":{m:asdict(AngleCalibration.fit(records[m])) for m in METHODS},
            "synthetic":all(s.metadata.get("synthetic",False) for s in cal_weight+cal_output),
            "limitations":"Confidence ranking is not a learned post-correction error model; intervals are empirical."}


def explain(sequence, result, config, weights):
    """Measured interventions; a half-weight rerun is a separate sensitivity check."""
    p, c = result["prepared"], result["confidence"]
    full = result["outputs"]["adaptive"]
    full_ok = result["accepted"]["adaptive"]
    scale = shank_scale(p)
    records, arrays = [], {}
    repeat, repeat_ok, repeat_status = correct(p,c,sequence.timestamps,config,weights)
    control_mask = full_ok & repeat_ok
    control_error = float(np.max(np.linalg.norm((full-repeat)[control_mask]/scale,axis=-1))) if control_mask.any() else None
    for term, field in (("bone_length","lambda_length"),("temporal","lambda_temporal")):
        off, off_ok, off_status = correct(p,c,sequence.timestamps,replace(config,**{field:0}),weights)
        half, half_ok, half_status = correct(p,c,sequence.timestamps,replace(config,**{field:getattr(config,field)/2}),weights)
        valid = full_ok & off_ok & half_ok & repeat_ok
        difference = (full-off)/scale
        half_difference = (full-half)/scale
        influence = np.linalg.norm(difference,axis=-1)
        influence[~valid] = np.nan
        arrays[f"{term}_influence"] = influence
        if valid.any():
            candidates = influence.copy()
            candidates[:,0] = np.nan
            frame,joint = np.unravel_index(np.nanargmax(candidates),candidates.shape)
            nonzero = valid[:,None] & (np.linalg.norm(difference,axis=-1)>1e-5) & (np.linalg.norm(half_difference,axis=-1)>1e-5)
            agreement = float(np.mean(np.sum(difference*half_difference,axis=-1)[nonzero]>0)) if nonzero.any() else None
            magnitude = float(influence[frame,joint])
            detail = {"frame":int(frame),"joint":JOINTS[joint],"influence_shank_units":magnitude,
                      "raw":p[frame,joint].tolist(),"corrected":full[frame,joint].tolist(),
                      "without_constraint":off[frame,joint].tolist(),
                      "message":f"Po usunięciu więzu {term} wynik dla {JOINTS[joint]} w klatce {frame} zmienił się o {magnitude:.4f} długości podudzia."}
        else:
            detail,agreement = None,None
        records.append({"constraint":term,"weight":getattr(config,field),"verified_frames":int(valid.sum()),
                        "local_evidence":local_evidence(sequence.timestamps,p,full,off,half,repeat,valid,scale,getattr(config,field)),
                        "half_weight_direction_agreement":agreement,"example":detail,
                        "without_status":off_status,"half_status":half_status,
                        "interpretation":"Measured solver sensitivity; does not prove physical accuracy or unique causality."})
    return {"constraints":records,"repeat_control_max_difference":control_error,
            "repeat_status":repeat_status,"scope":"Intervention record plus half-weight and repeat controls; not a complete XAI benchmark."},arrays
