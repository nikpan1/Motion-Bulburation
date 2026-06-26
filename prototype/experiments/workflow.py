from dataclasses import asdict, replace
from pathlib import Path
import hashlib
import json
import platform
import numpy as np
import scipy

from poseproto.data import load_sequence, prepare, knee_angles, shank_scale
from poseproto.correction import Config, smooth
from poseproto.pipeline import process, fit_calibration
from poseproto.uncertainty import WeightCalibration
from poseproto.evaluation import evaluate
from poseproto.__main__ import sha256, write_json, fresh, run_batch

ROOT = Path(__file__).resolve().parents[1]
ROLES = ('dev','cal_weight','cal_output','test')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()


def code_hashes():
    return {str(p.relative_to(ROOT)):sha256(p) for folder in ('poseproto','experiments')
            for p in sorted((ROOT/folder).glob('*.py'))}


def environment():
    return {'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__}


def inventory(path):
    """Read declared identities only; never read TEST arrays during tuning."""
    path = Path(path).resolve()
    manifest = read(path)
    if manifest.get('schema_version')!=1 or not manifest.get('dataset_release'):
        raise ValueError('Manifest requires schema_version=1 and dataset_release')
    owners, ids, paths = {},set(),set()
    records = []
    for row in manifest['sequences']:
        if row['split'] not in ROLES:
            raise ValueError('Unknown split')
        subject,identifier = row['subject_id'],row['sequence_id']
        if not isinstance(subject,str) or not subject or not isinstance(identifier,str) or not identifier:
            raise ValueError('Nonempty subject_id and sequence_id required')
        if identifier in ids or (subject in owners and owners[subject]!=row['split']):
            raise ValueError('Duplicate sequence or participant leakage')
        source = (path.parent/row['path']).resolve()
        if str(source) in paths:
            raise ValueError('Duplicate input path')
        paths.add(str(source)); ids.add(identifier); owners[subject]=row['split']
        records.append(dict(row,path=str(source)))
    if any(not any(r['split']==role for r in records) for role in ROLES):
        raise ValueError('Every role dev/cal_weight/cal_output/test is required')
    return manifest,records


def load_record(row):
    sequence = load_sequence(row['path'])
    for key in ('subject_id','sequence_id','split'):
        if sequence.metadata[key]!=row[key]:
            raise ValueError(f'Manifest/NPZ identity mismatch: {key}')
    if sequence.reference is None:
        raise ValueError('Research experiment requires a reference for every sequence')
    return sequence


def audit(path):
    manifest,records = inventory(path)
    rows,errors,contexts,domains = [],[],set(),set()
    for row in records:
        try:
            sequence = load_record(row)
            context = (sequence.metadata['skeleton'],sequence.metadata['coordinate_system'],sequence.metadata['unit'])
            contexts.add(context)
            domains.add(bool(sequence.metadata.get('synthetic',False)))
            ref_angles = knee_angles(sequence.reference)
            if not np.isfinite(ref_angles).any():
                raise ValueError('No evaluable reference knee angles')
            prepared,_,imputed = prepare(sequence)
            shank_scale(prepared); shank_scale(sequence.reference)
            rows.append({**row,'sha256':sha256(row['path']),'frames':len(sequence.timestamps),
                'duration_s':float(sequence.timestamps[-1]-sequence.timestamps[0]),
                'fps':float(1/np.median(np.diff(sequence.timestamps))),
                'position_valid_fraction':float(np.isfinite(sequence.positions).all(-1).mean()),
                'reference_valid_fraction':float(np.isfinite(sequence.reference).all(-1).mean()),
                'reference_knee_samples':int(np.isfinite(ref_angles).sum()),
                'imputed_joint_frames':int(imputed.sum()),'context':list(context)})
        except (ValueError,OSError,KeyError) as error:
            errors.append({'sequence_id':row['sequence_id'],'error':str(error)})
    if len(contexts)>1:
        errors.append({'error':'Mixed skeleton/axes/units: explicit normalization required before experiment'})
    if len(domains)>1:
        errors.append({'error':'Synthetic and real data cannot share an experiment'})
    synthetic = domains=={True}
    review = manifest.get('review',{})
    pending = [k for k in ('mapping','units','axes','synchronization','reference_quality','permitted_use') if review.get(k) is not True]
    if not review.get('reviewer'):
        pending.append('reviewer')
    return {'manifest_sha256':sha256(path),'dataset_release':manifest['dataset_release'],
            'synthetic':synthetic,'technical_pass':not errors,'research_gate_pass':not errors and not pending and not synthetic,
            'pending_human_review':pending,'errors':errors,'sequences':rows,
            'limits':'Automatic checks do not verify synchronization, anatomy, permissions or true physical units.'}


def metric(sequence,prepared,predicted):
    result = evaluate(sequence,prepared,predicted)
    if result['knee_mae_deg'] is None or result['knee_prediction_coverage'] is None:
        raise ValueError('Candidate has no evaluable samples')
    return result


def tune(path):
    manifest,records = inventory(path)
    dev_rows = [r for r in records if r['split']=='dev']
    dev = [load_record(r) for r in dev_rows]
    subjects = sorted({s.metadata['subject_id'] for s in dev})
    if len(subjects)<3:
        raise ValueError('At least three DEV participants required for internal held-out selection')
    if len({(s.metadata['coordinate_system'],s.metadata['unit'],bool(s.metadata.get('synthetic',False))) for s in dev})!=1:
        raise ValueError('Mixed DEV domains or conventions')
    logs = []
    smoothing = []
    for seconds in (.1,.2,.3):
        people = []
        for subject in subjects:
            values = []
            for s in dev:
                if s.metadata['subject_id']==subject:
                    p,_,_ = prepare(s)
                    prediction,diagnostics = smooth(p,s.timestamps,replace(Config(),smoothing_seconds=seconds))
                    values.append(metric(s,p,prediction)['knee_mae_deg'])
            people.append(float(np.mean(values)))
        smoothing.append({'seconds':seconds,'participant_mean_knee_mae_deg':float(np.mean(people))})
    best_window = min(smoothing,key=lambda item:item['participant_mean_knee_mae_deg'])['seconds']
    candidates = [replace(Config(),smoothing_seconds=best_window,lambda_length=l,lambda_temporal=t)
                  for l in (1.,2.) for t in (1e-5,2e-5)]
    fold_weights = {subject:WeightCalibration.fit([s for s in dev if s.metadata['subject_id']!=subject]) for subject in subjects}
    for candidate,config in enumerate(candidates):
        people,failures = [],0
        for subject in subjects:
            values = []
            for s in dev:
                if s.metadata['subject_id']!=subject:
                    continue
                result = process(s,config,fold_weights[subject])
                for method in ('fixed','adaptive'):
                    values.append(metric(s,result['prepared'],result['outputs'][method])['knee_mae_deg'])
                    failures += result['diagnostics'][method]['fallback_frames']
            people.append(float(np.mean(values)))
        logs.append({'candidate':candidate,'config':asdict(config),'objective':float(np.mean(people)),
                     'participant_objectives':dict(zip(subjects,people)),'fallback_frames_fixed_plus_adaptive':failures})
    selected = min(logs,key=lambda row:(row['objective'],row['candidate']))
    return {'schema_version':1,'manifest_sha256':sha256(path),'config':selected['config'],
            'smoothing_search':smoothing,'correction_search':logs,
            'objective':'Mean per participant knee MAE, equally weighting fixed and adaptive; no TEST or final calibration arrays read.',
            'inner_validation':'Leave-one-DEV-participant-out; fit uncertainty weights on remaining DEV participants.',
            'budget':{'smoothing_candidates':3,'shared_correction_candidates':4},
            'dev_inputs':[{**r,'sha256':sha256(r['path'])} for r in dev_rows],
            'code_sha256':code_hashes(),'environment':environment()}


def freeze(manifest_path,selection_path,destination):
    if Path(destination).exists():
        raise ValueError('Frozen file already exists; choose a new path')
    selection = read(selection_path)
    if selection['manifest_sha256']!=sha256(manifest_path) or selection['code_sha256']!=code_hashes() or selection['environment']!=environment():
        raise ValueError('Selection manifest/code/environment changed; rerun DEV selection')
    for row in selection['dev_inputs']:
        if sha256(row['path'])!=row['sha256']:
            raise ValueError('DEV data changed after selection')
    review = audit(manifest_path)
    if not review['technical_pass']:
        raise ValueError('Audit failed: '+json.dumps(review['errors']))
    if not review['synthetic'] and not review['research_gate_pass']:
        raise ValueError('Real data require recorded human review: '+', '.join(review['pending_human_review']))
    _,records = inventory(manifest_path)
    bundle = fit_calibration([load_record(r) for r in records if r['split']=='cal_weight'],
                             [load_record(r) for r in records if r['split']=='cal_output'],Config(**selection['config']))
    payload = {'schema_version':1,'audit':review,'selection':selection,'calibration':bundle,
               'manifest_path':str(Path(manifest_path).resolve()),'code_sha256':code_hashes(),
               'environment':environment(),'bootstrap_seed':20261003,'bootstrap_replicates':2000}
    document = {'freeze_id':fingerprint(payload),'payload':payload}
    Path(destination).parent.mkdir(parents=True,exist_ok=True)
    write_json(destination,document)
    return document


def verify_frozen(path):
    document = read(path)
    payload = document['payload']
    if document['freeze_id']!=fingerprint(payload):
        raise ValueError('Frozen payload integrity failure')
    if payload['code_sha256']!=code_hashes() or payload['environment']!=environment():
        raise ValueError('Code or environment differs from freeze')
    if sha256(payload['manifest_path'])!=payload['audit']['manifest_sha256']:
        raise ValueError('Manifest changed after freeze')
    for row in payload['audit']['sequences']:
        if sha256(row['path'])!=row['sha256']:
            raise ValueError('Input changed after freeze: '+row['sequence_id'])
    return document


def paired_summary(summary,seed=20261003,replicates=2000):
    result = {}
    rng = np.random.default_rng(seed)
    people = summary['by_participant']
    for baseline in ('raw','smoothing','fixed'):
        for metric_name in ('knee_mae_deg','sn_mpjpe','rom_absolute_error_deg'):
            paired = {s:people['adaptive'][s][metric_name]-people[baseline][s][metric_name]
                      for s in people['adaptive'] if s in people[baseline] and people['adaptive'][s][metric_name] is not None and people[baseline][s][metric_name] is not None}
            values = np.asarray(list(paired.values()))
            ci = None
            if len(values)>=2:
                means = rng.choice(values,(replicates,len(values)),replace=True).mean(1)
                ci = np.quantile(means,[.025,.975]).tolist()
            result[f'adaptive_minus_{baseline}/{metric_name}'] = {'by_subject':paired,'n_subjects':len(values),
                'mean_delta':float(values.mean()) if len(values) else None,'bootstrap_95_percentile_interval':ci,
                'interpretation':'Negative means lower error; participant bootstrap is descriptive, fragile for small N, not evidence of population efficacy.'}
    return result


def run_frozen(path,out):
    frozen = verify_frozen(path)
    payload = frozen['payload']
    root = fresh(out)
    write_json(root/'frozen.json',frozen)
    tests = [r['path'] for r in payload['audit']['sequences'] if r['split']=='test']
    # One output folder per run; existing runs are never silently overwritten.
    run_batch(tests,payload['calibration'],root/'results',explanations=True)
    manifest = read(root/'results'/'manifest.json')
    manifest['selection'] = 'DEV-only selection; see frozen.json and selection.json'
    manifest['freeze_id'] = frozen['freeze_id']
    write_json(root/'results'/'manifest.json',manifest)
    summary = read(root/'results'/'summary.json')
    pairs = paired_summary(summary,payload['bootstrap_seed'],payload['bootstrap_replicates'])
    write_json(root/'paired_participant_results.json',pairs)
    write_json(root/'selection.json',payload['selection'])
    write_json(root/'audit.json',payload['audit'])
    rows = ['# Zamrożony eksperyment — M2/M3','','**Demonstracja syntetyczna; brak wniosków o dokładności na ludziach.**' if payload['audit']['synthetic'] else '**Dane rzeczywiste: interpretacja wymaga protokołu i przeglądu wyników.**','',
            f"Freeze ID: `{frozen['freeze_id']}`",'',f"Konfiguracja z DEV: `{json.dumps(payload['selection']['config'])}`",'',
            '| Metoda | MAE kolana [°] | SN-MPJPE | Błąd ROM [°] |','|---|---:|---:|---:|']
    def fmt(v):
        return 'brak' if v is None else f'{v:.5f}'
    for method,values in summary['aggregate'].items():
        rows.append('| '+method+' | '+' | '.join(fmt(values.get(k)) for k in ('knee_mae_deg','sn_mpjpe','rom_absolute_error_deg'))+' |')
    rows += ['','[Szczegóły i wykresy](results/report.md) · [Audyt](audit.json) · [Dobór DEV](selection.json) · [Różnice parami po osobach](paired_participant_results.json)','',
             'Średnie liczone najpierw po sekwencjach osoby, potem po osobach. Fallback i pokrycie znajdują się w results/metrics.csv; wyniki bootstrap przy małej liczbie osób są jedynie opisowe.',
             '', 'Zamrożenie jest kontrolą integralności, nie zabezpieczeniem przed celowym ponownym strojeniem. Każdy kolejny eksperyment po obejrzeniu TEST wymaga jawnego oznaczenia jako eksploracyjny.']
    (root/'report.md').write_text('\n'.join(rows),encoding='utf-8')
    # Verify that the data/code remained unchanged while the experiment ran.
    verify_frozen(path)
    write_json(root/'completion.json',{'freeze_id':frozen['freeze_id'],'status':'complete',
        'outputs':{str(p.relative_to(root)):sha256(p) for p in root.rglob('*') if p.is_file()}})
    return root/'report.md'
