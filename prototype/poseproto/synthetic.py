"""Toy kinematic motion with known truth, explicitly not a human dataset."""
import numpy as np
from .data import Sequence, JOINTS


def squat(subject_id, split, seed, frames=180, missing=False):
    rng = np.random.default_rng(seed)
    fps = 30.0
    t = np.arange(frames)/fps
    phase = np.sin(np.pi*t/3)**2
    truth = np.zeros((frames, 17, 3))
    shank, thigh = rng.uniform(0.39, 0.46, size=2)
    width = rng.uniform(0.22, 0.29)
    for sign, indices, asymmetry in ((1, (1,2,3), 1), (-1, (4,5,6), 0.91)):
        hip, knee, ankle = indices
        a, b = 0.48*phase*asymmetry, 1.00*phase*asymmetry
        truth[:, ankle] = np.array([sign*width/2, 0, 0])
        truth[:, knee] = truth[:, ankle] + np.stack([np.zeros(frames), shank*np.cos(a), shank*np.sin(a)], axis=1)
        truth[:, hip] = truth[:, knee] + np.stack([np.zeros(frames), thigh*np.cos(b), -thigh*np.sin(b)], axis=1)
    truth[:, 0] = (truth[:, 1]+truth[:, 4])/2
    lean = 0.1 + 0.32*phase  # This actual movement must not be forced upright.
    up = np.stack([np.zeros(frames), np.cos(lean), np.sin(lean)], axis=1)
    truth[:, 7] = truth[:, 0]+0.21*up
    truth[:, 8] = truth[:, 7]+0.22*up
    truth[:, 9] = truth[:, 8]+0.10*up
    truth[:, 10] = truth[:, 9]+0.12*up
    for sign, shoulder, elbow, wrist in ((-1,11,12,13),(1,14,15,16)):
        truth[:, shoulder] = truth[:, 8]+np.array([sign*0.18,0,0])
        truth[:, elbow] = truth[:, shoulder]+np.array([sign*0.05,-0.24,0.1])
        truth[:, wrist] = truth[:, elbow]+np.array([0,-0.06,0.24])
    confidence = rng.uniform(0.60, 0.99, size=(frames,17))
    confidence[:, 0] = 1
    confidence[frames//3:frames//2, 2] = rng.uniform(0.04, 0.22, frames//2-frames//3)
    sigma = 0.002+0.052*(1-confidence)**2
    observed = truth + rng.normal(size=truth.shape)*sigma[...,None]
    observed[:, 0] = truth[:, 0]  # Known root only in the toy generator.
    if missing:
        observed[35:37, 3] = np.nan
        observed[100:109, 13] = np.nan
        confidence[35:37, 3] = 0
        confidence[100:109, 13] = 0
    metadata = {"subject_id": subject_id, "sequence_id": f"{subject_id}_squat",
                "split": split, "skeleton": "h36m17", "joint_names": list(JOINTS),
                "unit": "m", "coordinate_system": "synthetic_world_x_right_y_up_z_forward",
                "synthetic": True, "seed": seed, "exercise": "toy_squat",
                "repetitions": [[0, min(90,frames)], [90,frames]] if frames > 90 else [[0,frames]],
                "limitations": "Constructed skeleton and confidence-correlated noise; not RGB inference or anatomical ground truth."}
    return Sequence(observed, confidence, t, metadata, truth).validate()
