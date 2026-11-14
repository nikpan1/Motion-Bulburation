"""Frozen final matrix with explicit unavailable metric P2 cells and separate diagnostics."""
from collections import Counter
from copy import deepcopy
from importlib.metadata import version
from pathlib import Path
import html
import json
import shutil
import subprocess
import sys
import time

import numpy as np

from .batch import read,write,digest,failure
from .comparison import load_protocol,person_model_identity,verify_reconstruction,verify_pair
from .experiment_manifest import semantic_hash
from .features import extract_features,FeatureRecord
from .movement import MovementRecord
from .normalized_ik import SCOPE,RULES as NORMALIZED_RULES
from .opensim_model import K1_SHA256,K2_SHA256,MODEL_FILES
from .opensim_ik import SOLVER_OPTIONS,FREE_COORDINATES
from .pose_comparison import RULES as POSE_RULES
from .validation import POLICY as VALIDATION_POLICY
from .video_reader import load_manifest,get_case

PRIMARY=['P1-B0','P2-B0']+[f'{p}-{k}-{b}' for p in ('P1','P2') for k in ('K1','K2') for b in ('B1','B2')]
DIAGNOSTIC=[f'P2-{k}-{b}-normalized' for k in ('K1','K2') for b in ('B1','B2')]
RULES={'revision':'final-matrix-1','primary':PRIMARY,'normalized_diagnostic':DIAGNOSTIC,
       'partitions':['development','held_out'],'normalized_rules':NORMALIZED_RULES,'native_solver':SOLVER_OPTIONS,
       'free_coordinates':list(FREE_COORDINATES),'validation_policy':VALIDATION_POLICY,
       'models':{'K1':K1_SHA256,'K2':K2_SHA256},'pose_routes':POSE_RULES['route_identity'],
       'calibration_order':'Per person and pose route: eligible visual case IDs in lexical order; first with 15 consecutive fully valid canonical observations and positive bilateral thigh lengths. No labels or MC targets. Reuse person/model thereafter.',
       'reference_policy':'Exact manifest reference; each role uses its actual person R1, including P5 query against P4 reference',
       'primary_p2_metric':'unavailable: independent physical scale calibration missing; normalized diagnostics do not complete these cells',
       'software':{name:version(name) for name in ('opensim','numpy','mediapipe')},
       'deadlines':{'pose_seconds':600,'case_seconds':600,'calibration_seconds':120,
          'derivation':'P2 owns its GPU deadline min(1800,max(120,60+2.5*frames)), from S2.21 80-frame smoke under10s with20x margin plusstartup. P1 uses E1 min(1920,max(240,180+2.5*frames)). Native case600s covers four model routes at five times S2.19 minimum120s; calibration120s.'},'disk_floor_bytes':10*1024**3,
       'evaluation':'Descriptive partitioned coverage, shared angular features, candidates and model-check reasons; no GT accuracy or expert quality claim; no threshold tuning after freeze'}


def freeze_matrix(manifest_path,comparison_path,output):
    manifest=load_manifest(manifest_path);comparison=load_protocol(comparison_path)
    value={'rules':deepcopy(RULES),'comparison':comparison,'manifest_sha256':manifest['semantic_sha256'],
           'cases':[{k:c[k] for k in ('case_id','person_id','partition','role','scored','reference_case_id','performance_id','exclusion_reasons')} for c in manifest['cases']]}
    value['semantic_sha256']=semantic_hash(value)
    path=output/'protocol.json'
    if path.exists() and read(path)!=value:
        raise ValueError('Frozen matrix protocol changed; declare a new experiment')
    if not path.exists():
        write(path,value)  # Preserve the original pre-inference freeze timestamp on verification.
    return value


def check_disk(output):
    if shutil.disk_usage(output.anchor).free<RULES['disk_floor_bytes']:
        raise ValueError('Matrix disk floor reached; no further heavy writes')


def run_worker(request,directory,timeout):
    directory.mkdir(parents=True,exist_ok=True);write(directory/'request.json',request)
    with (directory/'worker.log').open('w',encoding='utf-8') as log:
        result=subprocess.run([sys.executable,'-m','motion_bulbulation.matrix',str(directory/'request.json')],stdout=log,stderr=subprocess.STDOUT,timeout=timeout,check=False)
    if result.returncode:
        raise RuntimeError(f'Matrix worker exited {result.returncode}; see {directory / "worker.log"}')
    return read(directory/'worker-result.json')


def verify_files(checksums):
    for path,checksum in checksums.items():
        if digest(Path(path))!=checksum:
            raise ValueError('Matrix artifact changed: '+path)


def case_record(manifest,case_id):
    return get_case(manifest,case_id,allow_held_out=True)


def checked_pose(stage,case,manifest_hash):
    path=Path(stage['world_record']);record=MovementRecord.load(path)
    if record.source['id']!=case['case_id'] or record.source['provenance']['manifest_sha256']!=manifest_hash or record.source['provenance']['case']!=case:
        raise ValueError('Pose source differs from frozen matrix case')
    cache=read(path.parent/'cache.json')
    if any(digest(path.parent/n)!=h for n,h in cache['checksums'].items()):
        raise ValueError('Pose cache checksum mismatch')
    return record


def get_pose(route,case,context,output,legacy):
    destination=output/'poses'/route/case['case_id']; saved=destination/'outcome.json'
    if saved.exists():
        outcome=read(saved)
        if outcome['protocol_sha256']!=context['protocol_sha256']:
            raise ValueError('Pose outcome protocol mismatch')
        if outcome['status']=='complete':
            checked_pose(outcome['stage'],case,context['manifest_sha256'])
            outcome['reused_outcome']=True
        return outcome
    outcome={'protocol_sha256':context['protocol_sha256'],'case_id':case['case_id'],'route':route}
    try:
        check_disk(output)
        prior=legacy.get(case['case_id'],{}).get(route)
        if prior is not None:
            checked_pose(prior,case,context['manifest_sha256']);stage={**prior,'cache_hit':True}
        elif route=='P2':
            from .p2_adapter import export_p2
            stage=export_p2(Path(context['dataset_root']),Path(context['manifest']),case['case_id'],Path(context['p2_cache']),python=Path(context['p2_python']),allow_held_out=True)
        else:
            timeout=min(1920,max(240,int(180+2.5*case['frame_count'])))
            stage=run_worker({'task':'pose','context':context,'route':route,'case_id':case['case_id']},destination,timeout)
        record=checked_pose(stage,case,context['manifest_sha256'])
        outcome.update(status='complete',stage=stage,observation_sha256=semantic_hash(record.to_dict()),file_sha256=digest(Path(stage['world_record'])))
    except Exception as exc:
        outcome.update(status='failed',failure=failure(exc))
    write(saved,outcome)
    return outcome


def calibrate_person(person_id,route,cases,poses,context,output):
    from .opensim_ik import _window
    from .opensim_model import OBSERVATIONS
    selected=None; attempts=[]
    for case in sorted((c for c in cases if c['person_id']==person_id and (c['scored'] or c['role']=='reference') and not c['exclusion_reasons']),key=lambda c:c['case_id']):
        outcome=poses[route][case['case_id']]
        try:
            if outcome['status']!='complete':
                raise ValueError('Pose unavailable')
            record=MovementRecord.load(Path(outcome['stage']['world_record']))
            ids=[record.joint_index(n) for n in OBSERVATIONS];p=record.positions[:,ids];valid=record.valid[:,ids].all(axis=1)
            rows=_window(record,valid,15);names=list(OBSERVATIONS)
            lengths=np.concatenate([np.linalg.norm(p[rows,names.index(s+'_hip')]-p[rows,names.index(s+'_knee')],axis=1) for s in ('left','right')])
            if not np.isfinite(lengths).all() or np.any(lengths<=0):
                raise ValueError('Degenerate calibration')
            selected=outcome;attempts.append({'case_id':case['case_id'],'selected':True,'frames':record.frame_indices[rows].tolist()});break
        except Exception as exc:
            attempts.append({'case_id':case['case_id'],'selected':False,'failure':failure(exc)})
    models={}
    for model in ('K1','K2'):
        if selected is None:
            models[model]={'status':'unavailable','reason':'No eligible visual calibration window'};continue
        directory=Path(context['person_root'])/f'p{person_id}-{route.lower()}-{model.lower()}'
        if person_id==4 and route=='P1':
            directory=Path(f'data/poc/person-models/p4-{model.lower()}-native').resolve()
        try:
            result=run_worker({'task':'calibrate','context':context,'route':route,'model':model,'person_id':person_id,'observation':selected['stage']['world_record'],'person_directory':str(directory)},
                output/'calibration'/f'p{person_id}-{route}-{model}',RULES['deadlines']['calibration_seconds'])
            models[model]={'status':'complete','directory':str(directory),'identity':person_model_identity(directory),'result':result}
        except Exception as exc:
            models[model]={'status':'failed','failure':failure(exc)}
    return {'person_id':person_id,'route':route,'attempts':attempts,'selected_case_id':selected['case_id'] if selected else None,'models':models}


def feedback_summary(feedback):
    return {'suggestions':feedback['suggestion_count'],'statuses':dict(Counter(r['status'] for r in feedback['records'])),
            'reasons':dict(Counter(code for r in feedback['records'] for code in r.get('reason_codes',[])))}


def fit_metrics(stage,normalized):
    diagnostics=read(Path(stage['diagnostics']))
    residual_key='residuals_normalized_units' if normalized else 'residuals_m'
    distances=[v for row in diagnostics[residual_key] for v in row if v is not None]
    constraints=[c for c in diagnostics['constraint_reports'] if c is not None]
    return {'frames':diagnostics['frames'],'accepted_frames':diagnostics['accepted_frames'],
            'frame_statuses':dict(Counter(diagnostics['statuses'])),'marker_distance_count':len(distances),
            'marker_squared_distance_sum':float(np.sum(np.square(distances))),
            'residual_unit':'calibration_thigh_unit_not_meter' if normalized else 'unvalidated_native_meter',
            'constraint_frames_checked':len(constraints),'constraint_frames_failed':sum(not c['passes'] for c in constraints),
            'range_violations':sum(len(c['range_violations']) for c in constraints),'lock_violations':sum(len(c['lock_violations']) for c in constraints)}


def verify_cell(outcome):
    from .alignment import align_linear
    from .corrections import generate_candidates
    from .feedback import render_feedback
    if outcome['status']!='complete':
        return
    verify_files(outcome['checksums'])
    paths={k:Path(v) for k,v in outcome['artifacts'].items()}
    q,r=(FeatureRecord.load(paths[k]) for k in ('query_features','reference_features'))
    aligned=align_linear(q,r,101)
    if read(paths['alignment'])!=aligned:
        raise ValueError('Matrix alignment changed')
    candidates=generate_candidates(q,r,aligned,read(paths['protocol']))
    if read(paths['candidates'])!=candidates:
        raise ValueError('Matrix candidates changed')
    validation=read(paths['validation']) if 'validation' in paths else None
    feedback=render_feedback(candidates,outcome['variant'],validation,analysis_scope=outcome['analysis_scope'])
    if read(paths['feedback'])!=feedback:
        raise ValueError('Matrix feedback changed')
    if feedback_summary(feedback)!=outcome['feedback']:
        raise ValueError('Matrix feedback summary changed')


def case_pipeline(request):
    from .alignment import align_linear
    from .corrections import generate_candidates
    from .feedback import render_feedback
    from .opensim_ik import export_fit
    from .normalized_ik import export_normalized_fit,verify_normalized
    from .validation import validate_candidates
    case,reference,context=request['case'],request['reference'],request['context']
    directory=Path(request['directory']);protocol=read(Path(context['comparison']))
    cells={key:{'status':'unavailable','reason':'not_run'} for key in PRIMARY+DIAGNOSTIC}
    records={};pose_paths={};evidence={};fits={}
    for route in ('P1','P2'):
        try:
            records[route]={};pose_paths[route]={}
            for role,c in (('query',case),('reference',reference)):
                out=request['poses'][route][c['case_id']]
                if out['status']!='complete':
                    raise ValueError(f'{role} pose unavailable')
                path=Path(out['stage']['world_record']);record=checked_pose(out['stage'],c,context['manifest_sha256'])
                if digest(path)!=out['file_sha256'] or semantic_hash(record.to_dict())!=out['observation_sha256']:
                    raise ValueError('Matrix observation changed')
                records[route][role]=record;pose_paths[route][role]=path;evidence[str(path)]=digest(path)
            verify_pair(records[route]['query'],records[route]['reference'])
        except Exception as exc:
            records.pop(route,None)
            for key in cells:
                if key.startswith(route+'-'):
                    cells[key]={'status':'failed','stage':'pose','failure':failure(exc)}
    def generate(route,model=None):
        variant='B0' if model is None else 'B1'
        normalized=route=='P2' and model is not None
        scope=SCOPE if normalized else 'angular_diagnostic' if route=='P2' else 'primary'
        key=f'{route}-'+(f'{model}-' if model else '')+variant+('-normalized' if normalized else '')
        base=directory/key;artifacts={};checks=dict(evidence);movement={};identities={};person_dirs={}
        try:
            for role,c in (('query',case),('reference',reference)):
                if model is None:
                    movement[role]=records[route][role]
                else:
                    person=request['persons'][str(c['person_id'])][route]['models'][model]
                    if person['status']!='complete':
                        raise ValueError(f'{role} person calibration unavailable')
                    pdir=Path(person['directory']);person_dirs[role]=pdir
                    identities[role]=person_model_identity(pdir)
                    fit=(export_normalized_fit if normalized else export_fit)(pose_paths[route][role],pdir,Path(context['normalized_fit_cache'] if normalized else context['fit_cache']))
                    movement[role]=MovementRecord.load(Path(fit['movement_record']))
                    (verify_normalized if normalized else verify_reconstruction)(records[route][role],movement[role],identities[role])
                    fits[f'{route}-{model}-{role}']={**fit,'person_id':c['person_id'],'person_directory':str(pdir),'metrics':fit_metrics(fit,normalized)}
                    for name in ('movement_record','features','diagnostics'):
                        checks[fit[name]]=digest(Path(fit[name]))
                    for name in ('person.json','scaled.osim'):
                        checks[str(pdir/name)]=digest(pdir/name)
                features=extract_features(movement[role]);path=base/f'{role}-features.json';features.save(path);artifacts[role+'_features']=str(path)
            q,r=(FeatureRecord.load(Path(artifacts[role+'_features'])) for role in ('query','reference'))
            alignment=align_linear(q,r,101);bundle=generate_candidates(q,r,alignment,protocol)
            for name,data in (('alignment',alignment),('candidates',bundle),('protocol',protocol)):
                path=base/(name+'.json');write(path,data);artifacts[name]=str(path)
            feedback=render_feedback(bundle,variant,analysis_scope=scope)
            path=base/'feedback.json';write(path,feedback);artifacts['feedback']=str(path)
            checks.update({p:digest(Path(p)) for p in artifacts.values()})
            cells[key]={'status':'complete','variant':variant,'analysis_scope':scope,'artifacts':artifacts,'checksums':checks,
                        'candidate_count':len(bundle['candidates']),'source_status':bundle['status'],'feedback':feedback_summary(feedback),
                        'person_models':identities,'observation_hashes':{role:semantic_hash(rec.to_dict()) for role,rec in records[route].items()}}
            verify_cell(cells[key])
        except Exception as exc:
            cells[key]={'status':'failed','stage':'fit_or_comparison','failure':failure(exc)}
            if model:
                cells[key.replace('-B1','-B2')]={'status':'unavailable','reason':'B1 unavailable','upstream':cells[key]}
            return
        if model:
            b2key=key.replace('-B1','-B2')
            try:
                validation=validate_candidates(bundle,records[route]['query'],movement['query'],r,alignment,protocol,person_dirs['query'],analysis_scope=SCOPE if normalized else 'primary')
                b2base=directory/b2key;vpath=b2base/'validation.json';write(vpath,validation)
                feedback=render_feedback(bundle,'B2',validation,analysis_scope=scope);fpath=b2base/'feedback.json';write(fpath,feedback)
                b2art={**artifacts,'validation':str(vpath),'feedback':str(fpath)}
                b2checks={**checks,**{p:digest(Path(p)) for p in b2art.values()}}
                cells[b2key]={'status':'complete','variant':'B2','analysis_scope':scope,'artifacts':b2art,'checksums':b2checks,
                    'candidate_count':len(bundle['candidates']),'accepted_candidates':len(validation['candidates']),'source_status':bundle['status'],
                    'feedback':feedback_summary(feedback),'person_models':identities,'observation_hashes':cells[key]['observation_hashes'],
                    'validation_frame_reasons':dict(Counter(f['reason'] for v in validation['validation_results'] for f in v['frames']))}
                verify_cell(cells[b2key])
            except Exception as exc:
                cells[b2key]={'status':'failed','stage':'validation','failure':failure(exc)}
    for route in ('P1','P2'):
        if route in records:
            generate(route)
            for model in ('K1','K2'):
                generate(route,model)
    for key in PRIMARY:
        if key.startswith('P2-K'):
            cells[key]={'status':'unavailable','reason':'independent_metric_calibration_missing','analysis_scope':'primary',
                        'diagnostic_alternative':key+'-normalized','counts_as_primary_completion':False}
    return {'case_id':case['case_id'],'partition':case['partition'],'performance_id':case['performance_id'],
        'person_id':case['person_id'],'reference_case_id':reference['case_id'],'reference_person_id':reference['person_id'],
        'protocol_sha256':context['protocol_sha256'],'cells':cells,'fits':fits,'observation_checksums':evidence}


def worker(request):
    context=request['context'];task=request['task']
    if task=='pose':
        if request['route']=='P1':
            from .pose_adapter import export_pose
            return export_pose(Path(context['dataset_root']),Path(context['manifest']),request['case_id'],Path(context['p1_model']),Path(context['p1_cache']),allow_held_out=True)
        from .p2_adapter import export_p2
        return export_p2(Path(context['dataset_root']),Path(context['manifest']),request['case_id'],Path(context['p2_cache']),python=Path(context['p2_python']),allow_held_out=True)
    if task=='calibrate':
        from .opensim_ik import create_person_model
        from .normalized_ik import create_normalized_person
        record=MovementRecord.load(Path(request['observation']));model=Path(context['model_root'])/MODEL_FILES[request['model']];out=Path(request['person_directory'])
        if request['route']=='P1':
            result=create_person_model(record,model,out,request['person_id'],model_id=request['model'])
        else:
            result=create_normalized_person(record,model,out,request['model'])
        return {'person_model_sha256':result['semantic_sha256'],'scaled_model_sha256':result['model_sha256']}
    if task=='case':
        return case_pipeline(request)
    raise ValueError('Unknown matrix worker task')


def aggregate(cases):
    result={}
    for partition in RULES['partitions']:
        selected=[c for c in cases if c['partition']==partition]
        result[partition]={'views':len(selected),'performances':len({c['performance_id'] for c in selected}),'cells':{},'fits':{}}
        for key in PRIMARY+DIAGNOSTIC:
            cells=[c['cells'][key] for c in selected]
            result[partition]['cells'][key]={'outcomes':dict(Counter(c['status'] for c in cells)),
                'candidates':sum(c.get('candidate_count',0) for c in cells),'accepted_candidates':sum(c.get('accepted_candidates',0) for c in cells),
                'feedback_statuses':dict(sum((Counter(c.get('feedback',{}).get('statuses',{})) for c in cells),Counter())),
                'feedback_reasons':dict(sum((Counter(c.get('feedback',{}).get('reasons',{})) for c in cells),Counter())),
                'validation_frame_reasons':dict(sum((Counter(c.get('validation_frame_reasons',{})) for c in cells),Counter()))}
        for key in [f'{r}-{m}-{role}' for r in ('P1','P2') for m in ('K1','K2') for role in ('query','reference')]:
            unique={c['fits'][key]['case_id']:c['fits'][key] for c in selected if key in c.get('fits',{})}
            metrics=[v.get('metrics') or fit_metrics(v,key.startswith('P2')) for v in unique.values()]
            counts={k:sum(m[k] for m in metrics) for k in ('frames','accepted_frames','marker_distance_count','marker_squared_distance_sum','constraint_frames_checked','constraint_frames_failed','range_violations','lock_violations')}
            counts.update(recordings=len(unique),residual_unit='calibration_thigh_unit_not_meter' if key.startswith('P2') else 'unvalidated_native_meter',
                marker_rms=float(np.sqrt(counts['marker_squared_distance_sum']/counts['marker_distance_count'])) if counts['marker_distance_count'] else None,
                frame_statuses=dict(sum((Counter(m['frame_statuses']) for m in metrics),Counter())))
            result[partition]['fits'][key]=counts
    return result


def write_index(output,summary):
    for language in ('en','pl'):
        title='Final variant matrix' if language=='en' else 'Końcowa macierz wariantów'
        note="P1 distances use the estimator's unvalidated native meter scale. P2 primary metric model cells are unavailable. Normalized diagnostics are separate, nonmetric and do not complete them." if language=='en' else 'Odległości P1 używają niezweryfikowanej natywnej skali metrowej estymatora. Podstawowe metryczne warianty modeli P2 są niedostępne. Niemetryczna diagnostyka znormalizowana jest osobna i ich nie uzupełnia.'
        legend='Complete means the pipeline produced evidence, not full reconstruction coverage or correct exercise. Open a cell for its feedback, or a case for all evidence.' if language=='en' else 'Ukończono oznacza wykonanie analizy i zapis dowodów, nie pełne pokrycie rekonstrukcji ani poprawność ćwiczenia. Komórka prowadzi do komunikatu, a przypadek do wszystkich dowodów.'
        labels={'complete':'complete','failed':'failed','unavailable':'unavailable','development':'development','held_out':'held out'} if language=='en' else {'complete':'ukończono','failed':'błąd','unavailable':'niedostępny','development':'opracowanie metody','held_out':'odłożone dane'}
        rows=[]
        for c in summary['cases']:
            cells=''
            for key in PRIMARY+DIAGNOSTIC:
                cell=c['cells'][key];label=html.escape(labels[cell['status']])
                if cell['status']=='complete':
                    target=Path(cell['artifacts']['feedback']).relative_to(output).as_posix()
                    label=f'<a href="{html.escape(target)}">{label}</a>'
                cells+='<td>'+label+'</td>'
            link=f"cases/{c['case_id']}/outcome.json"
            rows.append(f'<tr><td><a href="{link}">{html.escape(c["case_id"])}</a></td><td>{labels[c["partition"]]}</td>{cells}</tr>')
        case_label,partition_label,protocol_label=('Case','Partition','Protocol') if language=='en' else ('Przypadek','Część danych','Protokół')
        page=f'<!doctype html><html lang="{language}"><meta charset="utf-8"><title>{title}</title><style>body{{font:14px system-ui;margin:20px}}table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:6px}}th{{writing-mode:vertical-rl}}</style><h1>{title}</h1><p>{note}</p><p>{legend}</p><p><a href="summary.json">JSON</a> | <a href="protocol.json">{protocol_label}</a></p><table><tr><th>{case_label}</th><th>{partition_label}</th>'+''.join('<th>'+key+'</th>' for key in PRIMARY+DIAGNOSTIC)+'</tr>'+''.join(rows)+'</table></html>'
        (output/f'index.{language}.html').write_text(page,encoding='utf-8')


def run_matrix(dataset_root,manifest_path,comparison_path,output):
    output=output.resolve();dataset_root=dataset_root.resolve()
    if output.is_relative_to(dataset_root) or 'papers' in [p.lower() for p in output.parts]:
        raise ValueError('Matrix output must be outside dataset and papers')
    frozen=freeze_matrix(manifest_path,comparison_path,output);manifest=load_manifest(manifest_path)
    check_disk(output)
    context={'dataset_root':str(dataset_root),'manifest':str(manifest_path.resolve()),'comparison':str(comparison_path.resolve()),
        'manifest_sha256':manifest['semantic_sha256'],'protocol_sha256':frozen['semantic_sha256']}
    for key,path in {'p1_model':'data/poc/models/pose_landmarker_full.task','model_root':'data/poc/models','p1_cache':'data/poc/pose',
          'p2_cache':'data/poc/pose-p2','p2_python':'.venv-p2/Scripts/python.exe','fit_cache':'data/poc/fits',
          'normalized_fit_cache':'data/poc/fits-normalized','person_root':'data/poc/person-models/matrix'}.items():
        context[key]=str(Path(path).resolve())
    legacy={}
    e1=Path('data/poc/runs/s2-24/summary.json')
    if e1.exists():
        for c in read(e1)['cases']:
            legacy[c['case_id']]={route:out['stage'] for route,out in c.get('routes',{}).items() if out['status']=='ok'}
    eligible=[c for c in manifest['cases'] if (c['scored'] or c['role']=='reference') and not c['exclusion_reasons']]
    poses={route:{} for route in ('P1','P2')};started=time.perf_counter()
    for i,case in enumerate(eligible):
        for route in ('P1','P2'):
            poses[route][case['case_id']]=get_pose(route,case,context,output,legacy)
        write(output/'progress.json',{'phase':'pose','completed':i+1,'total':len(eligible),'last_case':case['case_id']})
        print(f"Matrix poses {i+1}/{len(eligible)} {case['case_id']}",flush=True)
    persons={}
    for person_id in sorted({c['person_id'] for c in eligible}):
        persons[str(person_id)]={route:calibrate_person(person_id,route,eligible,poses,context,output) for route in ('P1','P2')}
    write(output/'calibration.json',persons)
    scored=[c for c in manifest['cases'] if c['scored']]
    summary={'protocol_sha256':frozen['semantic_sha256'],'status':'Partial','finished':False,'cases':[],
             'unscored_cases':[c for c in frozen['cases'] if not c['scored']], 'calibration':persons,'pose_outcomes':poses,
             'held_out_targets_used_for_calibration_or_tuning':False,'primary_metric_p2_completed':False}
    for i,case in enumerate(scored):
        directory=output/'cases'/case['case_id'];path=directory/'outcome.json'
        try:
            check_disk(output)
            if path.exists():
                outcome=read(path)
                if outcome['protocol_sha256']!=frozen['semantic_sha256'] or set(outcome['cells'])!=set(PRIMARY+DIAGNOSTIC):
                    raise ValueError('Cached matrix outcome differs from protocol')
                verify_files(outcome.get('observation_checksums',{}))
                for cell in outcome['cells'].values():
                    verify_cell(cell)
            else:
                request={'task':'case','context':context,'case':case,'reference':case_record(manifest,case['reference_case_id']),
                    'poses':{route:{cid:poses[route][cid] for cid in (case['case_id'],case['reference_case_id'])} for route in poses},
                    'persons':persons,'directory':str(directory)}
                outcome=run_worker(request,directory,RULES['deadlines']['case_seconds']);write(path,outcome)
        except Exception as exc:
            if path.exists():
                archive=directory/f'outcome-integrity-{len(list(directory.glob("outcome-integrity-*.json")))+1:03d}.json'
                shutil.copy2(path,archive)
            outcome={'case_id':case['case_id'],'partition':case['partition'],'performance_id':case['performance_id'],
                     'protocol_sha256':frozen['semantic_sha256'],'cells':{key:{'status':'failed','stage':'case_worker','failure':failure(exc)} for key in PRIMARY+DIAGNOSTIC}}
            write(path,outcome)
        summary['cases'].append(outcome);summary['aggregate']=aggregate(summary['cases']);summary['elapsed_seconds']=time.perf_counter()-started
        write(output/'summary.json',summary);write_index(output,summary)
        print(f"Matrix cases {i+1}/{len(scored)} {case['case_id']}: {dict(Counter(c['status'] for c in outcome['cells'].values()))}",flush=True)
    summary['finished']=True
    summary['primary_cell_count']=len(scored)*len(PRIMARY);summary['normalized_diagnostic_cell_count']=len(scored)*len(DIAGNOSTIC)
    write(output/'summary.json',summary);write_index(output,summary)
    if not (output/'first-run-summary.json').exists():
        write(output/'first-run-summary.json',summary)
    return summary


if __name__=='__main__':
    path=Path(sys.argv[1]);write(path.parent/'worker-result.json',worker(read(path)))
