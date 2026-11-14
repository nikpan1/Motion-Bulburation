from functools import partial
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import threading

import numpy as np
import pytest

from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.viewer import Evidence, digest, display_geometry, export_viewer, write_json
from motion_bulbulation.viewer_server import ViewerHandler, byte_range


@pytest.mark.parametrize('header,expected', [(None,(0,9,False)),('bytes=2-5',(2,5,True)),
    ('bytes=8-',(8,9,True)),('bytes=-3',(7,9,True)),('bytes=7-99',(7,9,True))])
def test_video_ranges(header,expected):
    assert byte_range(header,10)==expected


@pytest.mark.parametrize('header',['bytes=10-','bytes=5-3','bytes=-0','bytes=0-1,3-4','items=0-2','bytes=-'])
def test_invalid_video_ranges(header):
    with pytest.raises(ValueError):
        byte_range(header,10)


def test_http_seeking_head_and_path_boundary(tmp_path):
    root=tmp_path/'viewer'; (root/'media').mkdir(parents=True)
    (root/'media'/'clip.mp4').write_bytes(b'0123456789')
    (tmp_path/'secret.json').write_text('private')
    (root/'private.json').write_text('private')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(ViewerHandler,directory=root))
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        client=HTTPConnection('127.0.0.1',server.server_port,timeout=5)
        for method,url,headers,status,expected in [
            ('GET','/media/clip.mp4',{},200,b'0123456789'),
            ('GET','/media/clip.mp4',{'Range':'bytes=2-5'},206,b'2345'),
            ('HEAD','/media/clip.mp4',{'Range':'bytes=2-5'},206,b''),
            ('GET','/media/clip.mp4',{'Range':'bytes=99-'},416,b''),
            ('GET','/media/%2e%2e/%2e%2e/secret.json',{},404,None),
            ('GET','/media/%2e%2e/private.json',{},404,None),
            ('GET','/private.json',{},404,None),
            ('GET','/media/',{},404,None)]:
            client.request(method,url,headers=headers); response=client.getresponse()
            body=response.read(); assert response.status==status
            if expected is not None: assert body==expected
            if status==206: assert response.getheader('Content-Range')=='bytes 2-5/10'
        client.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5)


@pytest.mark.parametrize('normalized',[False,True])
def test_observations_and_fit_share_the_same_display_frame(normalized):
    raw=np.array([[[2.,4.,6.],[4.,6.,8.]]])
    basis=[[0,1,0],[-1,0,0],[0,0,1]]
    transform={'input_to_model_rotation':basis,'input_hip_centers':[[1,2,3]],
        'model_hip_center_normalized_units' if normalized else 'model_hip_center_m':[0,1,0]}
    expected=(raw/(2 if normalized else 1)-np.array([[[1,2,3]]]))@np.array(basis)+[0,1,0]
    observation={'positions':raw.tolist(),'joint_names':['left_hip','right_hip'],'valid':[[True,True]]}
    reconstruction={**observation,'positions':raw.tolist() if normalized else expected.tolist(),
        'frame_indices':[5],'units':'model_normalized' if normalized else 'm',
        'metadata':{'transform':transform,'input_calibration_thigh_length':2}}
    result=display_geometry(observation,reconstruction)
    np.testing.assert_allclose(result['before'],expected)
    np.testing.assert_allclose(result['after'],expected)
    assert result['up_axis_verified'] is False
    assert ('not_meter' in result['units']) is normalized


def test_evidence_refuses_changed_source_and_repairs_export_copy(tmp_path):
    source=tmp_path/'source.json';write_json(source,{'value':3})
    evidence=Evidence((tmp_path,),tmp_path/'output')
    with pytest.raises(ValueError,match='Changed experiment artifact'):
        evidence.read(source,'bad-checksum')
    assert not (tmp_path/'output').exists()
    data,link=evidence.read(source,digest(source))
    target=tmp_path/'output'/link['url'];target.write_text('broken')
    restored=Evidence((tmp_path,),tmp_path/'output');restored.read(source,digest(source))
    assert json.loads(target.read_text())==data
    with pytest.raises(ValueError,match='outside'):
        evidence.read(tmp_path.parent/'outside.json')


@pytest.fixture
def experiment(tmp_path):
    dataset=tmp_path/'dataset';dataset.mkdir();video=dataset/'input.mp4';video.write_bytes(b'fake-video')
    root=tmp_path/'experiment';run=root/'run';run.mkdir(parents=True)
    cases=[{'case_id':name,'reference_case_id':'reference','person_id':5 if name=='query' else 4,
        'partition':'held_out','video_path':'input.mp4','video_sha256':digest(video),
        'first_frame':10,'last_frame':19,'fps':30,'camera':17} for name in ['query','reference']]
    manifest={'schema_version':1,'cases':cases,'selection_policy':{'reader':{'index_base':0,'end_inclusive':True}}}
    manifest['semantic_sha256']=semantic_hash(manifest);write_json(root/'manifest.json',manifest)
    protocol={'manifest_sha256':manifest['semantic_sha256']};protocol['semantic_sha256']=semantic_hash(protocol)
    write_json(run/'protocol.json',protocol)
    summary={'finished':True,'status':'partial','protocol_sha256':protocol['semantic_sha256'],'pose_outcomes':{},
        'cases':[{'case_id':'query','partition':'held_out','cells':{'P1-B0':{'status':'failed','failure':{'message':'Pose unavailable'}}}}]}
    write_json(run/'summary.json',summary)
    return dataset,root/'manifest.json',run,tmp_path/'viewer'


def test_failed_runs_are_replayable_and_new_snapshots_preserve_old_ones(experiment):
    first=export_viewer(*experiment);root=experiment[-1]
    catalog=json.loads((root/'catalog.json').read_text());case_path=root/catalog['runs'][0]['cases'][0]['url']
    before=case_path.read_bytes();case=json.loads(before)
    assert case['cells']['P1-B0']['failure']['message']=='Pose unavailable'
    assert case['routes']['P1']['pose']['query']['status']=='unavailable'
    assert catalog['runs'][0]['cases'][0]['failed_cells']==1
    summary_path=experiment[2]/'summary.json';summary=json.loads(summary_path.read_text())
    summary['cases'][0]['cells']['P1-B0']['failure']['message']='Different failure';write_json(summary_path,summary)
    second=export_viewer(*experiment)
    assert first['run_id']!=second['run_id'] and second['runs']==2
    assert case_path.read_bytes()==before
    assert (root/'app.js').is_file() and (root/'index.html').is_file()


def test_bad_export_does_not_replace_a_published_catalog(experiment):
    export_viewer(*experiment);catalog=experiment[-1]/'catalog.json';before=catalog.read_bytes()
    (experiment[0]/'input.mp4').write_bytes(b'tampered')
    with pytest.raises(ValueError,match='video checksum'):
        export_viewer(*experiment)
    assert catalog.read_bytes()==before


def test_unfinished_or_wrong_manifest_cannot_be_published(experiment):
    path=experiment[2]/'summary.json';summary=json.loads(path.read_text());summary['finished']=False;write_json(path,summary)
    with pytest.raises(ValueError,match='finished matrix'):
        export_viewer(*experiment)
    assert not (experiment[-1]/'catalog.json').exists()


def test_cli_exposes_replay_and_optional_matrix_export():
    from motion_bulbulation.cli import build_parser
    parser=build_parser()
    assert parser.parse_args(['serve-viewer','--port','9876']).port==9876
    assert parser.parse_args(['export-viewer','--case','query']).case=='query'
    assert parser.parse_args(['run-matrix','--viewer-dir','viewer']).viewer_dir==Path('viewer')
