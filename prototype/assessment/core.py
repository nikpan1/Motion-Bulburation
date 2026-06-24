"""Data contract, phase alignment and a trainable temporal concept bottleneck.

No exercise-specific decision rules: concept semantics live in the package,
targets come from annotations, and decision thresholds come from DEV.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, nnls
from scipy.special import expit

from poseproto.data import load_sequence, knee_angles, root_relative, shank_scale


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate_package(package):
    for key in ("exercise", "variant", "standard_version", "coordinate_system"):
        if not isinstance(package.get(key), str) or not package[key]:
            raise ValueError(f"Missing package field: {key}")
    concepts = package.get("concepts", [])
    if not concepts or len({c['id'] for c in concepts}) != len(concepts):
        raise ValueError("Unique, nonempty concept definitions required")
    for concept in concepts:
        for key in ("id", "label", "description"):
            if not isinstance(concept.get(key), str) or not concept[key]:
                raise ValueError(f"Concept requires {key}")
    if not package.get("phases") or len(set(package["phases"])) != len(package["phases"]):
        raise ValueError("Unique phase names required")
    if package.get("up_axis") not in (0, 1, 2) or package.get("up_sign") not in (-1, 1):
        raise ValueError("Explicit up_axis and up_sign required")
    return package


def context_ok(sequence, package):
    return all(sequence.metadata.get(k) == package[k]
               for k in ("exercise", "variant", "coordinate_system")) and bool(sequence.metadata.get("synthetic", False)) == bool(package.get("synthetic", False))


def validate_phases(phases, n, package):
    bounds = np.asarray(phases)
    if bounds.shape != (len(package['phases'])+1,) or not np.issubdtype(bounds.dtype, np.integer):
        raise ValueError("phase_boundaries must be integer indices, one more than phase names")
    if bounds[0] != 0 or bounds[-1] != n or np.any(np.diff(bounds) < 2):
        raise ValueError("Phases must partition the full repetition with at least two frames each")
    return bounds


def features(sequence, package):
    """Generic measurements; no label/score/reference read on inference path."""
    p = sequence.positions
    if not np.isfinite(p).all():
        raise ValueError("Incomplete skeleton: assessment abstains; no silent gap filling")
    rel = root_relative(p)/shank_scale(p)
    trunk = rel[:, 8]
    length = np.linalg.norm(trunk, axis=1)
    if np.any(length < 1e-8):
        raise ValueError("Degenerate trunk")
    tilt = np.degrees(np.arccos(np.clip(package['up_sign']*trunk[:, package['up_axis']]/length, -1, 1)))
    knees = knee_angles(p)
    # Geometry only. Confidence controls abstention, never provides a shortcut to a label.
    value = np.column_stack([knees/180, tilt/180, rel.reshape(len(p), -1)])
    if not np.isfinite(value).all():
        raise ValueError("Undefined geometric measurement")
    return value


def align(values, timestamps, phases, package, samples=16):
    bounds = validate_phases(phases, len(values), package)
    blocks, indices, durations = [], [], []
    dt = float(np.median(np.diff(timestamps)))
    for start, stop in zip(bounds[:-1], bounds[1:]):
        grid = np.linspace(start, stop-1, samples)
        blocks.append(np.column_stack([np.interp(grid, np.arange(len(values)), values[:, j]) for j in range(values.shape[1])]))
        indices.extend(grid)
        durations.append((timestamps[stop-1]-timestamps[start])+dt)
    return np.concatenate(blocks), np.asarray(indices), np.asarray(durations)


def load_dataset(manifest_path, package):
    manifest_path = Path(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    result, ids, roles = [], set(), {}
    for row in manifest['records']:
        path = (manifest_path.parent/row['path']).resolve()
        seq = load_sequence(path)
        sid, subject = seq.metadata['sequence_id'], seq.metadata['subject_id']
        role = row['split']
        if role not in ('train', 'dev', 'calibration', 'test') or seq.metadata['split'] != role:
            raise ValueError("Invalid or inconsistent split")
        if sid in ids or (subject in roles and roles[subject] != role):
            raise ValueError("Duplicate sequence or participant leakage")
        ids.add(sid)
        roles[subject] = role
        if not context_ok(seq, package):
            raise ValueError("Dataset context does not match package")
        target = np.asarray(row['concept_targets'], dtype=float)
        if target.shape != (len(seq.positions), len(package['concepts'])) or not np.isfinite(target).all() or np.any((target < 0)|(target > 1)):
            raise ValueError("concept_targets must be finite (T,C) severities in [0,1]")
        score = float(row['score'])
        if not np.isfinite(score) or not 0 <= score <= 100:
            raise ValueError("Score must be in [0,100]")
        x, indices, duration = align(features(seq, package), seq.timestamps, row['phase_boundaries'], package)
        y, _, _ = align(target, seq.timestamps, row['phase_boundaries'], package)
        if not isinstance(row.get('accepted_reference'), bool):
            raise ValueError("Explicit accepted_reference bool required")
        if row['accepted_reference'] and np.any(target > 0):
            raise ValueError("Reference marked accepted but annotated with deviations")
        result.append(dict(row=row, sequence=seq, x=x, y=y, duration=duration,
                           indices=indices, path=str(path), sha256=digest(path)))
    if any(not any(r['row']['split'] == role for r in result) for role in ('train','dev','calibration')):
        raise ValueError("Need disjoint train, dev and calibration groups")
    return result


def representation(x, duration, bank):
    reference = np.asarray(bank['mean'])
    return np.column_stack([x, x-reference, np.tile(duration, (len(x), 1))])


def windows(x):
    """Shared noncausal width-three temporal convolution input."""
    padded = np.pad(x, ((0,0),(1,1),(0,0)), mode='edge')
    return np.concatenate([padded[:, i:i+x.shape[1]] for i in range(3)], axis=-1)


def train_tcn(x, y, seed=17, hidden=12, iterations=500):
    shape = (x.shape[-1], hidden, y.shape[-1])
    rng = np.random.default_rng(seed)
    d, h, c = shape
    initial = np.r_[rng.normal(0, .06, d*h), np.zeros(h), rng.normal(0, .06, h*c), np.full(c, -1.)]

    def unpack(w):
        a = d*h
        return w[:a].reshape(d,h), w[a:a+h], w[a+h:a+h+h*c].reshape(h,c), w[-c:]

    flat_x, flat_y = x.reshape(-1,d), y.reshape(-1,c)
    def objective(w):
        w1,b1,w2,b2 = unpack(w)
        z = np.tanh(flat_x@w1+b1)
        p = expit(z@w2+b2)
        error = p-flat_y
        loss = np.mean(error**2)+1e-5*(np.sum(w1**2)+np.sum(w2**2))
        out = 2*error*p*(1-p)/error.size
        mid = (out@w2.T)*(1-z*z)
        grad = np.r_[(flat_x.T@mid+2e-5*w1).ravel(), mid.sum(0),
                     (z.T@out+2e-5*w2).ravel(), out.sum(0)]
        return loss, grad
    fit = minimize(objective, initial, jac=True, method='L-BFGS-B', options={'maxiter':iterations, 'ftol':1e-7})
    if not np.isfinite(fit.fun) or fit.fun >= objective(initial)[0]:
        raise ValueError("Training failed to improve finite loss")
    w1,b1,w2,b2 = unpack(fit.x)
    return {k:v.tolist() for k,v in dict(w1=w1,b1=b1,w2=w2,b2=b2).items()} | {
        'training_loss':float(fit.fun), 'converged':bool(fit.success), 'iterations':int(fit.nit)}


def predict_concepts(encoded, model):
    x = windows(((encoded-np.asarray(model['center']))/np.asarray(model['scale']))[None])[0]
    net = model['network']
    return expit(np.tanh(x@np.asarray(net['w1'])+np.asarray(net['b1']))@np.asarray(net['w2'])+np.asarray(net['b2']))


def assess(concepts, model):
    """Strict bottleneck: final score has no access to pose or latent features."""
    contributions = np.mean(concepts, axis=0)*np.asarray(model['score_weights'])
    return float(np.clip(model['score_intercept']-contributions.sum(), 0, 100)), contributions


def threshold_f1(predicted, labels):
    best = (-1., 0.)
    for threshold in np.linspace(.02,.98,49):
        selected = predicted > threshold
        tp = np.sum(selected & labels)
        f1 = float(2*tp/max(1, np.sum(selected)+np.sum(labels)))
        best = max(best, (f1, float(threshold)))
    return best[1]


def fit(dataset, package):
    train = [r for r in dataset if r['row']['split']=='train']
    dev = [r for r in dataset if r['row']['split']=='dev']
    cal = [r for r in dataset if r['row']['split']=='calibration']
    refs = [r for r in train if r['row']['accepted_reference']]
    if not refs:
        raise ValueError("Training requires accepted reference examples")
    bank = {'ids':[r['sequence'].metadata['sequence_id'] for r in refs],
            'mean':np.mean([r['x'] for r in refs],axis=0).tolist()}
    xs = np.stack([representation(r['x'],r['duration'],bank) for r in train])
    ys = np.stack([r['y'] for r in train])
    for j in range(ys.shape[-1]):
        for group in (train,dev,cal):
            peaks = np.array([r['y'][:,j].max() for r in group])
            if not np.any(peaks > 0) or not np.any(peaks == 0):
                raise ValueError("Each concept needs positive and negative examples in train/dev/calibration")
    center, scale = xs.mean(axis=(0,1)), np.maximum(xs.std(axis=(0,1)), .02)
    model = {'schema_version':1, 'package':package, 'bank':bank,
             'center':center.tolist(), 'scale':scale.tolist(),
             'subjects':{role:sorted({r['sequence'].metadata['subject_id'] for r in dataset if r['row']['split']==role}) for role in ('train','dev','calibration')}}
    candidates = []
    for hidden in (6,12):
        network = train_tcn(windows((xs-center)/scale), ys, hidden=hidden)
        model['network'] = network
        loss = np.mean([np.mean((predict_concepts(representation(r['x'],r['duration'],bank),model)-r['y'])**2) for r in dev])
        candidates.append((float(loss),network))
    loss, model['network'] = min(candidates, key=lambda pair:pair[0])
    model['dev_mse'] = loss
    # Fit additive score to labelled concepts, not hidden encoder outputs.
    means = ys.mean(axis=1)
    scores = np.array([r['row']['score'] for r in train])
    weights, _ = nnls(np.column_stack([np.ones(len(means)),means]), 100-scores)
    model['score_intercept'] = float(100-weights[0])
    model['score_weights'] = weights[1:].tolist()
    dp = np.stack([predict_concepts(representation(r['x'],r['duration'],bank),model) for r in dev])
    dy = np.stack([r['y'] for r in dev])
    model['thresholds'] = [threshold_f1(dp[:,:,j].ravel(),dy[:,:,j].ravel()>0) for j in range(ys.shape[-1])]
    cp = np.stack([predict_concepts(representation(r['x'],r['duration'],bank),model) for r in cal])
    cy = np.stack([r['y'] for r in cal])
    # Sequence-level max residual; descriptive empirical radii, not a conformal claim.
    model['radii'] = np.quantile(np.max(abs(cp-cy),axis=1),.9,axis=0,method='higher').tolist()
    distances = [float(np.sqrt(np.mean(((representation(r['x'],r['duration'],bank)-center)/scale)**2))) for r in cal]
    model['domain_limit'] = float(np.quantile(distances,.95,method='higher'))
    model['confidence_floor'] = float(np.quantile([np.mean(r['sequence'].confidence) for r in cal],.05,method='lower'))
    # Label-free distance baseline fitted on train accepted examples, threshold selected on DEV.
    distances_dev = np.array([np.mean((r['x']-np.asarray(bank['mean']))**2) for r in dev])
    labels_dev = np.array([np.any(r['y']>0) for r in dev])
    cuts = np.unique(distances_dev)
    model['distance_threshold'] = float(max(cuts, key=lambda cut:2*np.sum((distances_dev>cut)&labels_dev)/max(1,np.sum(distances_dev>cut)+labels_dev.sum())))
    # Direct learned baseline deliberately bypasses concepts, for comparison only.
    flat = ((xs-center)/scale).reshape(len(xs),-1)
    dev_flat = np.stack([((representation(r['x'],r['duration'],bank)-center)/scale).ravel() for r in dev])
    target_score = scores/100
    base = float(target_score.mean())
    candidates = []
    for regularization in (1.,10.,100.):
        coef = flat.T@np.linalg.solve(flat@flat.T+regularization*np.eye(len(flat)),target_score-base)
        error = np.mean((np.clip(dev_flat@coef+base,0,1)-np.array([r['row']['score']/100 for r in dev]))**2)
        candidates.append((float(error),coef,regularization))
    _,coef,regularization = min(candidates,key=lambda item:item[0])
    model['direct_baseline'] = {'weights':coef.tolist(),'intercept':base,'ridge':regularization}
    model['training_inputs'] = [{'path':r['path'],'sha256':r['sha256'],'split':r['row']['split']} for r in train+dev+cal]
    return model


def infer(sequence, phase_boundaries, model):
    package = model['package']
    base = {'sequence_id':sequence.metadata['sequence_id'], 'exercise':package['exercise'],
            'standard_version':package['standard_version'], 'synthetic':package.get('synthetic',False)}
    if not context_ok(sequence,package):
        return base | {'status':'abstain','reason':'unknown_context','feedback':[]}
    try:
        x, indices, duration = align(features(sequence,package),sequence.timestamps,phase_boundaries,package)
    except ValueError as error:
        return base | {'status':'abstain','reason':str(error),'feedback':[]}
    encoded = representation(x,duration,model['bank'])
    distance = float(np.sqrt(np.mean(((encoded-model['center'])/model['scale'])**2)))
    if distance > model['domain_limit'] or float(np.mean(sequence.confidence)) < model['confidence_floor']:
        return base | {'status':'abstain','reason':'outside_calibrated_domain_or_observation_quality','feedback':[]}
    concepts = predict_concepts(encoded,model)
    score, contributions = assess(concepts,model)
    evidence = []
    for j, definition in enumerate(package['concepts']):
        lower = np.maximum(0,concepts[:,j]-model['radii'][j])
        active = lower > model['thresholds'][j]
        if not active.any():
            continue
        # Keep disjoint intervals disjoint; report coordinates on original time axis.
        edges = np.diff(np.r_[False,active,False].astype(int))
        segments = []
        for start,stop in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)):
            a,b = int(np.floor(indices[start])),int(np.ceil(indices[stop-1]))
            segments.append({'frames':[a,b+1],'seconds':[float(sequence.timestamps[a]),float(sequence.timestamps[b])]})
        neutral = concepts.copy()
        neutral[:,j] = 0
        counter_score,_ = assess(neutral,model)
        evidence.append({'concept_id':definition['id'],'label':definition['label'],
                         'description':definition['description'],'severity_peak':float(concepts[:,j].max()),
                         'empirical_radius':model['radii'][j], 'intervals':segments,
                         'score_contribution':float(contributions[j]),'score_without_concept':counter_score,
                         'score_change_without_concept':float(counter_score-score),
                         'reference_ids':model['bank']['ids'],
                         'supporting_measurements':{
                             'names':['right_knee_flexion_deg','left_knee_flexion_deg','trunk_tilt_deg'],
                             'mean_observed_in_active_frames':(x[active,:3].mean(0)*180).tolist(),
                             'mean_reference_in_active_frames':(np.asarray(model['bank']['mean'])[active,:3].mean(0)*180).tolist()},
                         'text':f"Wykryto odchylenie: {definition['label']}. {definition['description']} Wskazane fragmenty pokazują dowód czasowy; wkład w ocenę wynosi {contributions[j]:.1f} pkt."})
    evidence.sort(key=lambda item:item['score_contribution'],reverse=True)
    return base | {'status':'assessed','score':score,'feedback':evidence,
                   'message': 'Brak dostatecznie pewnych powodów; nie oznacza to potwierdzenia poprawności.' if not evidence else 'Ocena względem standardu pakietu.',
                   'concept_curves':concepts.tolist(), 'frame_indices':indices.tolist(),
                   'contributions':contributions.tolist(), 'domain_distance':distance,
                   'uncertainty_note':'Empiryczne promienie błędu z kalibracji; nie są prawdopodobieństwami ani gwarancją conformal.'}
