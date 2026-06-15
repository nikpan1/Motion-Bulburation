"""Local intervention evidence. This path never accesses a reference pose."""
from dataclasses import dataclass, asdict
import numpy as np
from .data import JOINTS, runs


@dataclass(frozen=True)
class EvidencePolicy:
    numerical_floor: float = 1e-5

    def validate(self):
        if not np.isfinite(self.numerical_floor) or self.numerical_floor <= 0:
            raise ValueError('Evidence numerical floor must be finite and positive')
        return self


def local_evidence(timestamps, prepared, full, off, half, repeat, valid, scale, weight, policy=None):
    policy = (policy or EvidencePolicy()).validate()
    threshold = policy.numerical_floor
    delta, half_delta = (full-off)/scale, (full-half)/scale
    magnitude = np.linalg.norm(delta,axis=-1)
    half_magnitude = np.linalg.norm(half_delta,axis=-1)
    control = np.linalg.norm((full-repeat)/scale,axis=-1)
    correction = np.linalg.norm((full-prepared)/scale,axis=-1)
    usable = valid[:,None] & np.isfinite(magnitude) & np.isfinite(half_magnitude) & np.isfinite(control)
    stable = control <= threshold
    direction = np.sum(delta*half_delta,axis=-1) > 0
    states = np.full(magnitude.shape,'unverifiable',dtype='<U20')
    states[usable] = 'ambiguous'
    states[usable & stable & (magnitude<=threshold) & (half_magnitude<=threshold)] = 'no_effect'
    if weight > 0:
        states[usable & stable & (magnitude>threshold) & (half_magnitude>threshold) & direction] = 'supported'
    states[:,0] = 'fixed_root'
    events = []
    for joint in range(1,len(JOINTS)):
        for status in ('supported','ambiguous','unverifiable','no_effect'):
            for start,stop in runs(states[:,joint]==status):
                good = usable[start:stop,joint]
                values = magnitude[start:stop,joint]
                peak = int(start+np.argmax(np.where(good,values,-np.inf))) if good.any() else None
                event = {'joint':JOINTS[joint],'start_frame':int(start),'stop_frame_exclusive':int(stop),
                         'start_seconds':float(timestamps[start]),'last_sample_seconds':float(timestamps[stop-1]),
                         'status':status,'peak_frame':peak,
                         'peak_influence_shank':float(magnitude[peak,joint]) if peak is not None else None,
                         'peak_correction_shank':float(correction[peak,joint]) if peak is not None else None,
                         'repeat_max_shank':float(control[start:stop,joint][good].max()) if good.any() else None}
                text = {'supported':'Wpływ więzu zgodny z kontrolą połowy wagi i powtórzeniem solvera.',
                        'ambiguous':'Brak stabilnego potwierdzenia wpływu więzu w dodatkowych kontrolach.',
                        'unverifiable':'Nie można zweryfikować wpływu: brak danych lub niezaakceptowany przebieg solvera.',
                        'no_effect':'Wpływ obu interwencji poniżej ustalonego progu numerycznego.'}[status]
                event['message'] = f'{JOINTS[joint]}, klatki {start}–{stop-1}: {text}'
                events.append(event)
    return {'policy':asdict(policy),'counts_joint_frames':{s:int((states[:,1:]==s).sum()) for s in ('supported','ambiguous','unverifiable','no_effect')},
            'events':events,'limits':'Supported describes solver sensitivity, not correctness of motion, unique causality or clinical significance. Numerical floor is an engineering default, pending real DEV validation.'}


def reference_audit(sequence, result):
    """Offline-only countercheck, deliberately separate from inference explanations."""
    from .data import knee_angles
    if sequence.reference is None:
        return {'available':False}
    raw = knee_angles(result['prepared'])
    corrected = knee_angles(result['outputs']['adaptive'])
    ref = knee_angles(sequence.reference)
    valid = np.isfinite(raw) & np.isfinite(corrected) & np.isfinite(ref) & result['accepted']['adaptive'][:,None]
    delta = np.abs(corrected-ref)-np.abs(raw-ref)
    return {'available':True,'evaluable_knee_samples':int(valid.sum()),
            'mean_error_delta_deg':float(delta[valid].mean()) if valid.any() else None,
            'worsened_samples_over_1_deg':int((valid & (delta>1.)).sum()),
            'improved_samples_over_1_deg':int((valid & (delta< -1.)).sum()),
            'excluded_knee_samples':int((~valid).sum()),
            'limits':'Offline reference check only; 1 degree is a descriptive threshold, not clinical significance.'}
