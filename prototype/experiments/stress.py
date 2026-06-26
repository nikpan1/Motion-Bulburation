"""Prespecified synthetic failure probes; exploratory, never a held-out efficacy claim."""
from dataclasses import asdict, replace
from copy import deepcopy
import numpy as np
from poseproto.synthetic import squat
from poseproto.data import save_sequence
from poseproto.pipeline import fit_calibration
from poseproto.correction import Config
from poseproto.__main__ import fresh, write_json, run_batch
from .workflow import code_hashes, environment, sha256, read


def scenarios():
    base = squat('probe_person','test',20261003,frames=120)
    cases = {}
    cases['confidence_correlated_noise'] = deepcopy(base)
    clean = deepcopy(base)
    clean.positions = clean.reference.copy()
    clean.confidence[:] = .99
    cases['clean_genuine_motion'] = clean
    biased = deepcopy(base)
    biased.positions = biased.reference.copy()
    biased.positions[:,2,2] += .12
    biased.confidence[:] = .99
    cases['high_confidence_wrong_knee'] = biased
    missing = deepcopy(base)
    missing.positions[40:60,2] = np.nan
    missing.confidence[40:60,2] = 0
    cases['long_knee_occlusion'] = missing
    shuffled = deepcopy(base)
    shuffled.confidence = np.random.default_rng(73).permutation(shuffled.confidence,axis=0)
    cases['shuffled_confidence'] = shuffled
    for name,sequence in cases.items():
        sequence.metadata['sequence_id'] = name
        sequence.metadata['probe'] = name
        sequence.validate()
    return cases


def run(out):
    root = fresh(out)
    data = root/'data'
    data.mkdir()
    config = Config()
    calibration = [squat('probe_cal_w','cal_weight',810,frames=120),
                   squat('probe_cal_o','cal_output',811,frames=120)]
    for s in calibration:
        save_sequence(data/(s.metadata['sequence_id']+'.npz'),s)
    bundle = fit_calibration(calibration[:1],calibration[1:],config)
    paths = []
    for name,s in scenarios().items():
        path = data/(name+'.npz')
        save_sequence(path,s)
        paths.append(path)
    # Save the plan before looking at any result. These settings are not tuned on probes.
    plan = {'type':'exploratory_synthetic_failure_probes','config':asdict(config),
            'scenarios':[p.stem for p in paths],'code_sha256':code_hashes(),'environment':environment(),
            'inputs':{p.name:sha256(p) for p in data.glob('*.npz')},
            'limits':'Five perturbations of one synthetic person, not five independent subjects. No population inference.'}
    write_json(root/'plan.json',plan)
    run_batch(paths,bundle,root/'results',explanations=True)
    # Explicit inactive-constraint and solver-failure controls use the same noisy input.
    controls = {}
    from poseproto.pipeline import process, explain
    from poseproto.uncertainty import WeightCalibration
    weights = WeightCalibration(**bundle['weights'])
    base = scenarios()['confidence_correlated_noise']
    for name,cfg in [('inactive_constraints',replace(config,lambda_length=0,lambda_temporal=0)),
                     ('forced_solver_failure',replace(config,max_iterations=1))]:
        result = process(base,cfg,weights)
        records,_ = explain(base,result,cfg,weights)
        controls[name] = records
    write_json(root/'controls.json',controls)
    summary = {}
    lines = ['# M4 — kontrolowane przypadki błędów','','**Syntetyczny test mechanizmów, nie walidacja skuteczności na ludziach.**', '',
             '| Przypadek | Zmiana MAE kolana adaptive − raw [°] | Próbki pogorszone >1° | Próbki wyłączone |',
             '|---|---:|---:|---:|']
    for path in paths:
        name = path.stem
        audit = read(root/'results'/name/'correction_reference_audit.json')
        explanations = read(root/'results'/name/'explanations.json')
        summary[name] = {'reference_audit':audit,'evidence_counts':{r['constraint']:r['local_evidence']['counts_joint_frames'] for r in explanations['constraints']}}
        delta = audit['mean_error_delta_deg']
        lines.append(f"| [{name}](results/{name}/explanations.md) | {delta:.5f} | {audit['worsened_samples_over_1_deg']} | {audit['excluded_knee_samples']} |")
    lines += ['', 'Ujemna zmiana oznacza poprawę na wspólnych, zaakceptowanych próbkach. Odrzucenia są raportowane osobno. Próg 1° jest opisowy.', '',
              'Potwierdzony wpływ więzu nie oznacza poprawy dokładności: osobny audyt referencji może wykazać pogorszenie. Wysokie confidence nie wykrywa automatycznie systematycznego błędu.', '',
              '[Pełne metryki i wykresy](results/report.md) · [Kontrole](controls.json) · [Plan](plan.json) · [Wyniki](cases.json)']
    write_json(root/'cases.json',summary)
    (root/'report.md').write_text('\n'.join(lines),encoding='utf-8')
    if plan['code_sha256']!=code_hashes() or any(sha256(data/name)!=digest for name,digest in plan['inputs'].items()):
        raise ValueError('Probe code/data changed during execution')
    write_json(root/'completion.json',{'status':'complete','outputs':{str(p.relative_to(root)):sha256(p) for p in root.rglob('*') if p.is_file()}})
    return root/'report.md'
