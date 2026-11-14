from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.batch import read
from motion_bulbulation.comparison import load_protocol,person_model_identity,verify_reconstruction
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.features import extract_features
from motion_bulbulation.feedback import render_feedback
from motion_bulbulation.movement import MovementRecord
from motion_bulbulation.normalized_ik import (SCOPE,load_normalized_person,model_positions,fit_normalized,verify_normalized,normalized_labels)
from motion_bulbulation.validation import validate_candidates


@pytest.fixture(scope='module')
def fixture():
    path=Path('data/poc/runs/s2-26/smoke/K1.json')
    if not path.exists():
        pytest.skip('Local normalized development smoke required')
    smoke=read(path);fits=smoke['fits']
    reconstructed={role:MovementRecord.load(Path(stage['movement_record'])) for role,stage in fits.items()}
    cases=read(Path('data/poc/runs/s2-24/summary.json'))['cases']
    original={role:MovementRecord.load(Path(next(c for c in cases if c['case_id']==rec.source['id'])['routes']['P2']['stage']['world_record'])) for role,rec in reconstructed.items()}
    person=Path('data/poc/person-models/matrix/p4-p2-k1')
    return original,reconstructed,person,smoke


def keys(value):
    if isinstance(value,dict):
        return set(value)|set().union(*(keys(v) for v in value.values()))
    if isinstance(value,list):
        return set().union(*(keys(v) for v in value))
    return set()


def test_normalized_scope_preserves_native_units_and_fixed_person(fixture):
    original,fitted,directory,smoke=fixture
    person,_=load_normalized_person(directory)
    identity=person_model_identity(directory)
    for role,record in fitted.items():
        verify_normalized(original[role],record,identity)
        assert record.units=='model_normalized' and record.coordinate_frame['name']=='motionbert_native'
        assert record.metadata['angular_diagnostic_only'] and not record.metadata['metric_ready']
        assert record.metadata['input_calibration_thigh_length']==person['descriptor']['input_calibration_thigh_length']
        with pytest.raises(ValueError,match='meter'):
            verify_reconstruction(original[role],record,identity)
        assert not any(k.endswith('_m') for k in keys(record.to_dict()))
        cache=read(Path(smoke['fits'][role]['movement_record']).parent/'cache.json')
        assert set(cache['descriptor']['software'])=={'opensim','numpy'}


def test_inverse_transform_and_uniform_scale_preserve_knee_geometry(fixture):
    _,fitted,_,_=fixture
    record=fitted['query'];a=extract_features(record)
    canonical=deepcopy(record);canonical.positions=model_positions(record)
    b=extract_features(canonical)
    np.testing.assert_allclose(a.values[:,:2],b.values[:,:2],atol=1e-9)
    canonical.positions*=3.2
    np.testing.assert_allclose(a.values[:,:2],extract_features(canonical).values[:,:2],atol=1e-9)


def test_normalized_validation_and_feedback_never_claim_meter(fixture):
    original,fitted,person,smoke=fixture
    from motion_bulbulation.alignment import align_linear
    from motion_bulbulation.corrections import generate_candidates
    q,r=(extract_features(fitted[role]) for role in ('query','reference'))
    alignment=align_linear(q,r,101);protocol=load_protocol(Path('configs/comparison.json'))
    bundle=generate_candidates(q,r,alignment,protocol)
    validation=smoke['validation']
    with pytest.raises(ValueError,match='scope'):
        render_feedback(bundle,'B2',validation)
    result=render_feedback(bundle,'B2',validation,analysis_scope=SCOPE)
    assert result['analysis_scope']==SCOPE
    assert not any(k.endswith('_m') for k in keys(validation)|keys(result))
    assert all(' m.' not in r['text']['en'] for r in result['records'])
    assert 'no physical calibration' in result['scope_note']['en']
    changed=deepcopy(original['query']);changed.positions*=1.01
    with pytest.raises(ValueError,match='observation mismatch'):
        validate_candidates(bundle,changed,fitted['query'],r,alignment,protocol,person,analysis_scope=SCOPE)


def test_normalized_preparation_failure_can_preserve_empty_withholding(fixture):
    original,_,person,_=fixture
    invalid=deepcopy(original['query']);invalid.valid[:]=False;invalid.positions[:]=np.nan
    fitted,diagnostics=fit_normalized(invalid,person)
    assert diagnostics['accepted_frames']==0 and not fitted.valid.any()
    q=extract_features(fitted);r=extract_features(original['reference']);protocol=load_protocol(Path('configs/comparison.json'));alignment={}
    bundle={'schema_version':1,'rule_id':'knee-deepest-reference-deviation-1','status':'withheld','candidates':[],
        'no_candidate_reasons':[{'side':'all','code':'insufficient_side_coverage'}],
        'source':{'query':q.source,'reference':{**r.source,'kind':'model_reconstruction'}},
        'query_feature_sha256':semantic_hash(q.to_dict()),'alignment_sha256':semantic_hash(alignment),'protocol_sha256':protocol['semantic_sha256']}
    r.source={**r.source,'kind':'model_reconstruction'};bundle['reference_feature_sha256']=semantic_hash(r.to_dict())
    result=validate_candidates(bundle,invalid,fitted,r,alignment,protocol,person,analysis_scope=SCOPE)
    assert result['status']=='withheld' and not result['candidates']


def test_unit_label_rewrite_only_changes_suffix():
    assert normalized_labels({'maximum_marker_rms_m':1,'model_hip_center_m':[1,2,3]})=={'maximum_marker_rms_normalized_units':1,'model_hip_center_normalized_units':[1,2,3]}


def test_wrong_person_is_rejected_without_native_assets():
    from motion_bulbulation.opensim_model import OBSERVATIONS
    observation=MovementRecord(np.ones((3,8,3)),tuple(OBSERVATIONS),np.arange(3)/30,np.arange(3),np.ones((3,8),bool),
        {'kind':'video_estimate','id':'p4-fixture','provenance':{'case':{'person_id':4}}},
        {'name':'motionbert_native','axes':'synthetic test axes','origin':'fixture'},'model_normalized',
        metadata={'metric_ready':False,'uncertainty':'synthetic unresolved scale','angular_diagnostic_only':True})
    fitted=deepcopy(observation)
    fitted.source={'kind':'model_reconstruction','id':'p4-fixture','provenance':{'analysis_scope':SCOPE,
        'observation_sha256':semantic_hash(observation.to_dict()),'observation_source':deepcopy(observation.source),
        'person_model_sha256':'person','scaled_model_sha256':'model'}}
    with pytest.raises(ValueError,match='person mismatch'):
        verify_normalized(observation,fitted,{'person_id':5,'person_model_sha256':'person','scaled_model_sha256':'model'})
