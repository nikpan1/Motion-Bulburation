"""Explicit nonmetric P2 diagnostic with fixed input-only person normalization."""
from copy import deepcopy
from pathlib import Path
import json
from importlib.metadata import version

import numpy as np

from .batch import read,write,digest
from .experiment_manifest import semantic_hash
from .features import extract_features
from .movement import MovementRecord
from .opensim_model import OpenSimModel, OBSERVATIONS, ensure_model
from .opensim_ik import _prepare, _window, orient_observations, solve_native, SOLVER_OPTIONS, FREE_COORDINATES, _nullable

SCOPE="normalized_p2_diagnostic"
RULES={"revision":"normalized-person-1","scope":SCOPE,"window":15,"maximum_marker_rms_normalized_units":.25,
       "normalization":"One fixed input calibration median bilateral thigh length; generic model neutral median thigh equals one; no physical meters",
       "solver_accuracy":SOLVER_OPTIONS["accuracy"],"minimum_coverage":.8,"orientation_window":15}


def normalized_labels(value):
    if isinstance(value,dict):
        return {(k[:-2]+'_normalized_units' if k.endswith('_m') else k[:-5]+'_normalized_units_s2' if k.endswith('_m_s2') else k):normalized_labels(v) for k,v in value.items()}
    if isinstance(value,list):
        return [normalized_labels(v) for v in value]
    return value


def points(record):
    record.validate()
    if record.units!='model_normalized' or record.coordinate_frame['name']!='motionbert_native' or record.metadata.get('angular_diagnostic_only') is not True or record.source['kind']!='video_estimate':
        raise ValueError('Normalized diagnostic requires original, explicitly nonmetric P2 visual observations')
    ids=[record.joint_index(n) for n in OBSERVATIONS]
    return record.positions[:,ids],record.valid[:,ids].all(axis=1)


def create_normalized_person(record, model_path:Path, output:Path, model_id:str):
    p,v=points(record);rows=_window(record,v,RULES['window'])
    names=list(OBSERVATIONS)
    lengths=np.concatenate([np.linalg.norm(p[rows,names.index(s+'_hip')]-p[rows,names.index(s+'_knee')],axis=1) for s in ('left','right')])
    length=float(np.median(lengths))
    if not np.isfinite(length) or length<=0:
        raise ValueError('Degenerate normalization length')
    asset=ensure_model(model_path,model_id);a=OpenSimModel(model_path,expected_sha256=asset['sha256'],asset=asset)
    neutral=a.landmarks(a.initial_state)
    scale=1/float(np.median([np.linalg.norm(neutral[names.index(s+'_hip')]-neutral[names.index(s+'_knee')]) for s in ('left','right')]))
    person_id=record.source['provenance']['case']['person_id']
    desc={'rules':RULES,'person_id':person_id,'base_asset':asset,'calibration_case_id':record.source['id'],
          'calibration_observation_sha256':semantic_hash(record.to_dict()),'calibration_frames':record.frame_indices[rows].tolist(),
          'input_calibration_thigh_length':length,'numeric_model_scale':scale,'free_coordinates':list(FREE_COORDINATES)}
    if (output/'person.json').exists():
        previous,_=load_normalized_person(output)
        if previous['descriptor']!=desc:
            raise ValueError('Different frozen normalized person model exists')
        return previous
    scales=a.osim.ScaleSet()
    for body in a.model.getBodySet():
        item=a.osim.Scale();item.setSegmentName(body.getName());item.setScaleFactors(a.osim.Vec3(scale));item.setApply(True);scales.cloneAndAppend(item)
    if not a.model.scale(a.initial_state,scales,False):
        raise ValueError('Normalized model scaling failed')
    a.initial_state=a.model.initSystem();_prepare(a)
    output.mkdir(parents=True,exist_ok=True);model=output/'scaled.osim';a.model.printToXML(str(model.resolve()))
    result={'descriptor':desc,'model_file':'scaled.osim','model_sha256':digest(model),
            'body_local_geometry':normalized_labels(a.inventory()['observation_mapping']),
            'locks':{n:c.getDefaultLocked() for n,c in a.coordinates.items()},
            'asset':{'id':f'normalized-person-{person_id}-{model_id}','sha256':digest(model),'parent_asset':asset,'analysis_scope':SCOPE},
            'analysis_scope':SCOPE,'length_unit':'calibration_thigh_unit_not_meter'}
    result['semantic_sha256']=semantic_hash(result);write(output/'person.json',result)
    return result


def load_normalized_person(directory):
    p=read(directory/'person.json')
    if p.get('analysis_scope')!=SCOPE or p.get('semantic_sha256')!=semantic_hash({k:v for k,v in p.items() if k!='semantic_sha256'}) or p['descriptor']['rules']!=RULES:
        raise ValueError('Normalized person identity or rules changed')
    a=OpenSimModel(directory/'scaled.osim',expected_sha256=p['model_sha256'],asset=p['asset'])
    if normalized_labels(a.inventory()['observation_mapping'])!=p['body_local_geometry'] or {n:c.getDefaultLocked() for n,c in a.coordinates.items()}!=p['locks']:
        raise ValueError('Normalized model geometry or locks changed')
    return p,a


def verify_normalized(observation,reconstruction,identity):
    points(observation);reconstruction.validate()
    p=reconstruction.source['provenance']
    if reconstruction.units!='model_normalized' or reconstruction.coordinate_frame['name']!='motionbert_native' or reconstruction.metadata.get('angular_diagnostic_only') is not True or p.get('analysis_scope')!=SCOPE:
        raise ValueError('Explicit normalized reconstruction scope required')
    if reconstruction.source['kind']!='model_reconstruction' or reconstruction.source['id']!=observation.source['id'] or p['observation_sha256']!=semantic_hash(observation.to_dict()) or p['observation_source']!=observation.source:
        raise ValueError('Normalized reconstruction observation mismatch')
    if any(p[k]!=identity[k] for k in ('person_model_sha256','scaled_model_sha256')) or observation.source['provenance']['case']['person_id']!=identity['person_id']:
        raise ValueError('Normalized person mismatch')
    if not np.array_equal(observation.frame_indices,reconstruction.frame_indices) or not np.array_equal(observation.timestamps_s,reconstruction.timestamps_s):
        raise ValueError('Normalized reconstruction timing changed')


def model_positions(record):
    t=record.metadata['transform'];length=record.metadata['input_calibration_thigh_length']
    centers=np.array(t['input_hip_centers'],dtype=float)
    basis=np.array(t['input_to_model_rotation']);modelcenter=np.array(t['model_hip_center_normalized_units'])
    return (record.positions/length-centers[:,None,:])@basis+modelcenter


def fit_normalized(record,directory):
    p,a=load_normalized_person(directory);original,valid=points(record)
    if record.source['provenance']['case']['person_id']!=p['descriptor']['person_id']:
        raise ValueError('Normalized observation person mismatch')
    length=p['descriptor']['input_calibration_thigh_length'];normalized=original/length
    before=semantic_hash(normalized_labels(a.inventory()['observation_mapping']))
    try:
        if valid.mean()<RULES['minimum_coverage']:
            raise ValueError('Input coverage is below the declared minimum')
        transformed,t=orient_observations(record,normalized,valid,a,RULES['orientation_window'])
        solved=solve_native(a,transformed,record.timestamps_s,valid,maximum_rms=RULES['maximum_marker_rms_normalized_units'])
        positions=(solved['positions']-np.array(t['model_hip_center_m']))@np.array(t['input_to_model_rotation']).T
        positions=(positions+np.array(t['input_hip_centers'],dtype=float)[:,None,:])*length
        t=normalized_labels(t)
    except ValueError as exc:
        solved=solve_native(a,np.full_like(normalized,np.nan),record.timestamps_s,np.zeros(len(valid),bool))
        solved['statuses']=['preparation_failure:'+str(exc)]*len(valid)
        positions=np.full_like(normalized,np.nan);t={'unavailable':str(exc),'gravity_verified':False}
    after=semantic_hash(normalized_labels(a.inventory()['observation_mapping']))
    if before!=after:
        raise ValueError('Normalized fit changed fixed geometry')
    result=MovementRecord(positions,tuple(OBSERVATIONS),record.timestamps_s.copy(),record.frame_indices.copy(),
        np.repeat(solved['accepted'][:,None],len(OBSERVATIONS),axis=1),
        {'kind':'model_reconstruction','id':record.source['id'],'provenance':{'observation_sha256':semantic_hash(record.to_dict()),
         'observation_source':deepcopy(record.source),'person_model_sha256':p['semantic_sha256'],'scaled_model_sha256':p['model_sha256'],'analysis_scope':SCOPE}},
        deepcopy(record.coordinate_frame),'model_normalized',metadata={'angular_diagnostic_only':True,'metric_ready':False,'up_axis':{'verified':False},
         'uncertainty':'Physical scale, gravity and visual-to-anatomical correspondence are uncalibrated; normalized diagnostic only',
         'transform':t,'input_calibration_thigh_length':length,'analysis_scope':SCOPE,'length_note':'Output returned to original MotionBERT native scale/frame; model residuals use fixed calibration-thigh units, never meters'},
        extras={'native_coordinates':solved['coordinates'],'coordinate_units':{n:'normalized_unit' if c.getMotionType()==2 else 'rad' for n,c in a.coordinates.items()},'fit_status':solved['statuses']})
    diagnostics={'case_id':record.source['id'],'analysis_scope':SCOPE,'length_unit':'calibration_thigh_unit_not_meter','frames':len(valid),
        'accepted_frames':int(solved['accepted'].sum()),'statuses':solved['statuses'],'residuals_normalized_units':_nullable(solved['residuals']),
        'constraint_reports':solved['constraints'],'solver_seconds':solved['solver_seconds'],'person_model_sha256':p['semantic_sha256'],
        'scaled_model_sha256':p['model_sha256'],'geometry_sha256_before':before,'geometry_sha256_after':after,'transform':t}
    return result,diagnostics


def export_normalized_fit(path,person,output):
    record=MovementRecord.load(path);p,_=load_normalized_person(person)
    descriptor={'observation_sha256':semantic_hash(record.to_dict()),'person_model_sha256':p['semantic_sha256'],'rules':RULES,
                'software':{name:version(name) for name in ('opensim','numpy')}}
    key=semantic_hash(descriptor);directory=output/key
    try:
        cache=read(directory/'cache.json')
        if cache['descriptor']==descriptor and set(cache['checksums'])=={'reconstruction.json','features.json','diagnostics.json'} and all(digest(directory/n)==h for n,h in cache['checksums'].items()):
            return {**cache['summary'],'cache_hit':True}
    except (OSError,ValueError,KeyError,TypeError):
        pass
    fitted,diagnostics=fit_normalized(record,person)
    fitted.save(directory/'reconstruction.json');extract_features(fitted).save(directory/'features.json');write(directory/'diagnostics.json',diagnostics)
    summary={'case_id':record.source['id'],'cache_key':key,'movement_record':str(directory/'reconstruction.json'),
             'features':str(directory/'features.json'),'diagnostics':str(directory/'diagnostics.json'),'accepted_frames':diagnostics['accepted_frames'],'frames':diagnostics['frames'],'analysis_scope':SCOPE}
    write(directory/'cache.json',{'descriptor':descriptor,'summary':summary,'checksums':{n:digest(directory/n) for n in ('reconstruction.json','features.json','diagnostics.json')}})
    return {**summary,'cache_hit':False}
