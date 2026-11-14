"""Checks for replay of S3 artifacts alongside the historical S2 schema."""

import json

import pytest

from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.s3_records import make_record
from motion_bulbulation.viewer import S3_STAGES, digest, export_viewer, write_json


@pytest.fixture
def viewer_runs(tmp_path):
    dataset = tmp_path / 'dataset'
    dataset.mkdir()
    video = dataset / 'input.mp4'
    video.write_bytes(b'fixture')
    root = tmp_path / 'experiment'
    cases = [{'case_id': case_id, 'reference_case_id': 'reference', 'person_id': 4,
              'partition': 'development', 'video_path': video.name, 'video_sha256': digest(video),
              'first_frame': 10, 'last_frame': 19, 'fps': 30, 'camera': 17}
             for case_id in ('query', 'reference')]
    manifest = {'schema_version': 1, 'cases': cases,
                'selection_policy': {'reader': {'index_base': 0, 'end_inclusive': True}}}
    manifest['semantic_sha256'] = semantic_hash(manifest)
    write_json(root / 'manifest.json', manifest)
    legacy = root / 's2'
    protocol = {'manifest_sha256': manifest['semantic_sha256']}
    protocol['semantic_sha256'] = semantic_hash(protocol)
    write_json(legacy / 'protocol.json', protocol)
    write_json(legacy / 'summary.json', {'finished': True, 'status': 'partial',
               'protocol_sha256': protocol['semantic_sha256'], 'pose_outcomes': {},
               'cases': [{'case_id': 'query', 'partition': 'development',
                          'cells': {'P1-B0': {'status': 'failed'}}}]})

    modern = root / 's3'
    protocol = {'revision': 'model-guided-1'}
    write_json(modern / 'protocol.json', protocol)
    alignment = make_record('alignment', protocol, identities={}, sources={}, timing={}, units={},
                            status='failed', reasons=['missing camera'], payload={})
    path = modern / 'alignment.json'
    write_json(path, alignment)
    outcome = {'case_id': 'query', 'reference_case_id': 'reference', 'route': 'P1', 'model': 'K1',
               'status': 'failed', 'reasons': ['missing camera'], 'checksums': {str(path): digest(path)},
               'inputs': {}, 'artifacts': {'alignment': str(path)}}
    write_json(modern / 'summary.json', {'schema_version': 1, 'kind': 's3-run',
               'protocol_sha256': semantic_hash(protocol),
               'cases': [{**outcome, 'method': method} for method in ('linear', 'dtw')]})
    return dataset, root / 'manifest.json', legacy, modern, tmp_path / 'view'


def test_replay_preserves_schema_and_stage_evidence(viewer_runs):
    dataset, manifest, legacy, modern, output = viewer_runs
    before = export_viewer(dataset, manifest, legacy, output)
    after = export_viewer(dataset, manifest, modern, output)
    catalog = json.loads((output / 'catalog.json').read_bytes())
    assert [r['id'] for r in catalog['runs']] == [before['run_id'], after['run_id']]
    case_path = output / catalog['runs'][1]['cases'][0]['url']
    case = json.loads(case_path.read_bytes())
    assert case['schema_version'] == 2
    assert tuple(case['stages']) == S3_STAGES
    assert set(case['variants']) == {'P1-K1-linear', 'P1-K1-dtw'}
    variant = case['variants']['P1-K1-dtw']
    assert variant['records']['alignment']['reasons'] == ['missing camera']
    assert digest(output / variant['evidence']['alignment']['url']) == variant['evidence']['alignment']['sha256']
    assert 'interpretation-query' not in variant['records']


def test_s3_tampering_cannot_replace_catalog(viewer_runs):
    dataset, manifest, legacy, modern, output = viewer_runs
    export_viewer(dataset, manifest, legacy, output)
    before = (output / 'catalog.json').read_bytes()
    (modern / 'alignment.json').write_text('{}', encoding='utf-8')
    with pytest.raises(ValueError, match='Changed experiment artifact'):
        export_viewer(dataset, manifest, modern, output)
    assert (output / 'catalog.json').read_bytes() == before
