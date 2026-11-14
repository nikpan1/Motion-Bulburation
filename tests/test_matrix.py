from pathlib import Path
import pytest

from motion_bulbulation.batch import read
from motion_bulbulation.matrix import PRIMARY,DIAGNOSTIC,freeze_matrix,case_pipeline,aggregate
from motion_bulbulation.video_reader import load_manifest


def test_frozen_matrix_contains_all_cells_and_cross_person_references(tmp_path):
    manifest=Path('data/poc/manifest.json')
    if not manifest.exists():
        pytest.skip('Local frozen manifest required')
    p=freeze_matrix(manifest,Path('configs/comparison.json'),tmp_path)
    scored=[c for c in p['cases'] if c['scored']]
    assert len(scored)==67 and len(PRIMARY)==10 and len(DIAGNOSTIC)==4
    assert all(c['reference_case_id'].startswith('PM_038-') for c in scored if c['partition']=='held_out')
    assert p['rules']['normalized_rules']['maximum_marker_rms_normalized_units']==.25
    assert p['rules']['validation_policy']['native_boundary_tolerance']==1e-5
    assert freeze_matrix(manifest,Path('configs/comparison.json'),tmp_path)==p
    altered=read(tmp_path/'protocol.json');altered['rules']['calibration_order']='labels'
    from motion_bulbulation.batch import write
    write(tmp_path/'protocol.json',altered)
    with pytest.raises(ValueError,match='Frozen matrix'):
        freeze_matrix(manifest,Path('configs/comparison.json'),tmp_path)


def test_failed_pose_routes_still_yield_every_matrix_cell(tmp_path):
    query={'case_id':'p5-query','person_id':5,'partition':'held_out','performance_id':'p5-repetition'}
    reference={'case_id':'p4-reference','person_id':4}
    result=case_pipeline({'case':query,'reference':reference,'context':{'comparison':'configs/comparison.json','protocol_sha256':'test-protocol'},
        'directory':str(tmp_path),'poses':{route:{c['case_id']:{'status':'failed'} for c in (query,reference)} for route in ('P1','P2')},'persons':{}})
    assert set(result['cells'])==set(PRIMARY+DIAGNOSTIC)
    assert result['person_id']==5 and result['reference_person_id']==4
    assert all(result['cells'][key]['reason']=='independent_metric_calibration_missing' for key in PRIMARY if key.startswith('P2-K'))
    assert aggregate([result])['held_out']['cells']['P1-B0']['outcomes']=={'failed':1}


def test_protocol_rejection_precedes_any_inference_or_calibration(tmp_path,monkeypatch):
    from motion_bulbulation import matrix
    calls=[]
    def reject(*args):
        calls.append('protocol')
        raise ValueError('Frozen matrix protocol changed')
    monkeypatch.setattr(matrix,'freeze_matrix',reject)
    monkeypatch.setattr(matrix,'get_pose',lambda *args:pytest.fail('Inference before approved frozen protocol'))
    monkeypatch.setattr(matrix,'calibrate_person',lambda *args:pytest.fail('Calibration before frozen protocol'))
    with pytest.raises(ValueError,match='Frozen matrix'):
        matrix.run_matrix(tmp_path/'dataset',tmp_path/'manifest.json',Path('configs/comparison.json'),tmp_path/'output')
    assert calls==['protocol']
