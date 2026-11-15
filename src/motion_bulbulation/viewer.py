"""Export immutable experiment snapshots for the local interactive debugger."""
from datetime import datetime, timezone
from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path
import re
import shutil

import numpy as np

from .experiment_manifest import semantic_hash
from .features import FeatureRecord, extract_features
from .matrix import verify_cell
from .movement import MovementRecord
from .video_reader import load_manifest

SCHEMA = 1
S3_SCHEMA = 2
ASSETS = ('index.html', 'app.js', 's3_replay.js', 's3_spatial.js', 'coaching.js',
          'pose_replay.js', 'demo.js', 'style.css')
S3_STAGES = ('video', 'image_pose', 'spatial_pose', 'alignment', 'interpretation',
             'deviations', 'proposals', 'explanation')
S3_RECORDS = {'observations-query': 'observations', 'observations-reference': 'observations',
              'alignment': 'alignment', 'interpretation-query': 'interpretation',
              'interpretation-reference': 'interpretation', 'paired': 'paired',
              'deviations': 'deviations', 'criteria': 'criteria', 'proposals': 'proposals',
              'explanation': 'explanation'}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':')), encoding='utf-8')
    temporary.replace(path)


def digest(path):
    from hashlib import file_digest
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def safe_path(value, roots):
    path = Path(value).resolve()
    if 'papers' in (part.lower() for part in path.parts) or not any(path.is_relative_to(root) for root in roots):
        raise ValueError('Artifact is outside the authorized experiment roots')
    if not path.is_file():
        raise ValueError(f'Missing experiment artifact: {path}')
    return path


class Evidence:
    def __init__(self, roots, output):
        self.roots, self.output, self.cache = roots, output, {}

    def read(self, value, expected=None):
        path = safe_path(value, self.roots)
        if path not in self.cache:
            raw = path.read_bytes()
            checksum = sha256(raw).hexdigest()
            if expected is not None and checksum != expected:
                raise ValueError(f'Changed experiment artifact: {path}')
            target = self.output / 'evidence' / (checksum + '.json')
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists() or digest(target) != checksum:
                temporary = target.with_suffix('.tmp')
                temporary.write_bytes(raw)
                temporary.replace(target)
            self.cache[path] = (json.loads(raw), checksum, target.relative_to(self.output).as_posix())
        data, checksum, target = self.cache[path]
        if expected is not None and checksum != expected:
            raise ValueError(f'Changed experiment artifact: {path}')
        return data, {'url': target, 'sha256': checksum, 'source_path': str(path)}


def compact_movement(value):
    MovementRecord.from_dict(value)
    return {key: value[key] for key in ('positions', 'joint_names', 'frame_indices', 'timestamps_s',
            'valid', 'units', 'coordinate_frame', 'confidence', 'confidence_meaning', 'metadata', 'extras')}


def compact_features(value):
    FeatureRecord.from_dict(value)
    return {key: value[key] for key in ('feature_names', 'frame_indices', 'timestamps_s', 'values', 'valid', 'reasons', 'units')}


def display_geometry(observation, reconstruction):
    """Put observations and reconstruction in ONE declared body-model frame.

    P1 reconstructions already use the OpenSim frame. P2 reconstructions were
    returned to MotionBERT coordinates and must receive the identical transform.
    This is never a camera projection or an independently calibrated world frame.
    """
    names = reconstruction['joint_names']
    indices = [observation['joint_names'].index(name) for name in names]
    raw = np.array(observation['positions'], dtype=float)[:, indices]
    fitted = np.array(reconstruction['positions'], dtype=float)
    transform = reconstruction['metadata'].get('transform', {})
    if 'input_to_model_rotation' not in transform:
        return None
    basis = np.array(transform['input_to_model_rotation'])
    centers = np.array(transform['input_hip_centers'], dtype=float)
    normalized = reconstruction['units'] == 'model_normalized'
    center = np.array(transform['model_hip_center_normalized_units' if normalized else 'model_hip_center_m'])
    length = reconstruction['metadata']['input_calibration_thigh_length'] if normalized else 1.0
    before = (raw / length - centers[:, None, :]) @ basis + center
    after = (fitted / length - centers[:, None, :]) @ basis + center if normalized else fitted
    def nullable(array):
        result = array.astype(object)
        result[~np.isfinite(array)] = None
        return result.tolist()
    return {'joint_names': names, 'before': nullable(before), 'after': nullable(after),
            'before_valid': np.array(observation['valid'])[:, indices].tolist(),
            'after_valid': reconstruction['valid'], 'frame_indices': reconstruction['frame_indices'],
            'units': 'calibration_thigh_unit_not_meter' if normalized else 'unvalidated_native_meter',
            'frame': 'input_derived_body_model_frame', 'up_axis_verified': False}


def viewer_paths(dataset_root, manifest_path, run_directory, output):
    dataset_root, manifest_path, run_directory, output = [Path(p).resolve() for p in (dataset_root, manifest_path, run_directory, output)]
    if any('papers' in (part.lower() for part in path.parts) for path in (dataset_root, manifest_path, run_directory, output)):
        raise ValueError('Reserved viewer path')
    for source in (dataset_root, run_directory, manifest_path.parent):
        if output == source or source.is_relative_to(output) or output.is_relative_to(dataset_root) or output.is_relative_to(run_directory):
            raise ValueError('Viewer output must be separate from input data and experiment directories')
    return dataset_root, manifest_path, run_directory, output


def viewer_catalog(output):
    catalog_path = output / 'catalog.json'
    catalog = json.loads(catalog_path.read_text(encoding='utf-8')) if catalog_path.exists() else {'schema_version': SCHEMA, 'runs': []}
    if catalog.get('schema_version') != SCHEMA:
        raise ValueError('Unsupported existing viewer catalog')
    return catalog


def publish_viewer(output, catalog, run):
    catalog['runs'] = [r for r in catalog['runs'] if r['id'] != run['id']] + [run]
    catalog['active_run'] = run['id']
    for name in ASSETS:
        (output / name).write_bytes(files('motion_bulbulation').joinpath('viewer_assets', name).read_bytes())
    write_json(output / 'catalog.json', catalog)
    return {'directory': str(output), 'run_id': run['id'], 'cases': len(run['cases']),
            'runs': len(catalog['runs']), 'entrypoint': str(output / 'index.html'),
            'serve': 'serve-viewer --output-dir ' + str(output)}


def export_video(case, dataset_root, output, media):
    path = safe_path(dataset_root / case['video_path'], (dataset_root,))
    checksum = case['video_sha256']
    if path not in media:
        if digest(path) != checksum:
            raise ValueError('Source video checksum mismatch')
        target = output / 'media' / (checksum + path.suffix.lower())
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or digest(target) != checksum:
            shutil.copyfile(path, target)
        media[path] = target.relative_to(output).as_posix()
    return {'url': media[path], 'sha256': checksum, 'first_frame': case['first_frame'],
            'last_frame': case['last_frame'], 'fps': case['fps'], 'case_id': case['case_id']}


def export_viewer(dataset_root, manifest_path, run_directory, output, *, case_ids=None, coaching_directory=None):
    dataset_root, manifest_path, run_directory, output = viewer_paths(
        dataset_root, manifest_path, run_directory, output)
    catalog = viewer_catalog(output)
    manifest = load_manifest(manifest_path)
    roots = (manifest_path.parent, run_directory)
    summary_path = safe_path(run_directory / 'summary.json', roots)
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    if summary.get('kind') == 's3-run':
        return export_s3_viewer(dataset_root, manifest_path, run_directory, output, case_ids=case_ids,
                                coaching_directory=coaching_directory)
    if coaching_directory is not None:
        raise ValueError('Coaching requires a saved S3 run')
    protocol = json.loads(safe_path(run_directory / 'protocol.json', roots).read_text(encoding='utf-8'))
    if not summary.get('finished') or summary.get('protocol_sha256') != protocol.get('semantic_sha256'):
        raise ValueError('Export requires a finished matrix with its frozen protocol')
    if protocol['manifest_sha256'] != manifest['semantic_sha256'] or protocol['semantic_sha256'] != semantic_hash({k: v for k, v in protocol.items() if k != 'semantic_sha256'}):
        raise ValueError('Viewer manifest/protocol identity mismatch')
    cases = {c['case_id']: c for c in manifest['cases']}
    if any(not re.fullmatch(r'[A-Za-z0-9_-]+', case_id) for case_id in cases):
        raise ValueError('Invalid case identifier for viewer export')
    outcomes = summary['cases']
    if case_ids:
        unknown = set(case_ids) - {c['case_id'] for c in outcomes}
        if unknown:
            raise ValueError(f'Unknown requested cases: {sorted(unknown)}')
        outcomes = [c for c in outcomes if c['case_id'] in case_ids]
    if not outcomes:
        raise ValueError('Matrix has no cases to export')
    identity = {'schema': SCHEMA, 'source_run': str(run_directory), 'protocol': summary['protocol_sha256'], 'summary': semantic_hash(summary),
                'outcomes': [{'case': c['case_id'], 'cells': c['cells']} for c in outcomes]}
    run_id = semantic_hash(identity)[:20]
    destination = output / 'runs' / run_id
    evidence = Evidence(roots, output)
    media, pose_cache, catalog_cases = {}, {}, []
    def pose(route, case):
        key = route, case['case_id']
        if key in pose_cache:
            return pose_cache[key]
        outcome = summary['pose_outcomes'].get(route, {}).get(case['case_id'], {'status': 'unavailable'})
        result = {'status': outcome['status'], 'failure': outcome.get('failure')}
        if outcome['status'] == 'complete':
            stage = outcome['stage']
            world, world_link = evidence.read(stage['world_record'], outcome['file_sha256'])
            cache, _ = evidence.read(Path(stage['world_record']).parent / 'cache.json')
            image, image_link = evidence.read(stage['image_record'], cache['checksums'][Path(stage['image_record']).name])
            if semantic_hash(world) != outcome['observation_sha256'] or world['source']['id'] != case['case_id']:
                raise ValueError('Pose identity mismatch')
            if world['frame_indices'] != image['frame_indices'] or world['timestamps_s'] != image['timestamps_s'] or image['source']['id'] != case['case_id']:
                raise ValueError('Image/3D pose timing mismatch')
            result.update(world=compact_movement(world), image=compact_movement(image),
                          evidence={'world': world_link, 'image': image_link}, observation_sha256=semantic_hash(world))
        pose_cache[key] = result
        return result
    for index, outcome in enumerate(outcomes):
        case = cases[outcome['case_id']]
        reference = cases[case['reference_case_id']]
        if outcome['partition'] != case['partition']:
            raise ValueError('Case partition mismatch')
        payload = {'schema_version': SCHEMA, 'case': case, 'reference': reference,
                   'videos': {role: export_video(c, dataset_root, output, media)
                              for role, c in (('query', case), ('reference', reference))},
                   'routes': {}, 'cells': {}}
        for route in ('P1', 'P2'):
            entry = {'pose': {role: pose(route, c) for role, c in (('query', case), ('reference', reference))}, 'models': {}}
            for model in ('K1', 'K2'):
                fits = {}
                for role, c in (('query', case), ('reference', reference)):
                    fit = outcome.get('fits', {}).get(f'{route}-{model}-{role}')
                    if not fit:
                        fits[role] = {'status': 'unavailable'}
                        continue
                    original = entry['pose'][role]
                    reconstruction, link = evidence.read(fit['movement_record'])
                    diagnostics, diag_link = evidence.read(fit['diagnostics'])
                    person, person_link = evidence.read(Path(fit['person_directory']) / 'person.json')
                    if (reconstruction['source']['id'] != c['case_id'] or person['descriptor']['person_id'] != c['person_id']
                        or reconstruction['source']['provenance']['observation_sha256'] != original['observation_sha256']
                        or reconstruction['source']['provenance']['person_model_sha256'] != person['semantic_sha256']):
                        raise ValueError('Reconstruction/person provenance mismatch')
                    fitted = compact_movement(reconstruction)
                    fits[role] = {'status': 'complete', 'movement': fitted, 'diagnostics': diagnostics,
                                  'geometry': display_geometry(original['world'], fitted),
                                  'person': person['descriptor'], 'evidence': {'movement': link, 'diagnostics': diag_link, 'person': person_link}}
                entry['models'][model] = fits
            payload['routes'][route] = entry
        for name, cell in outcome['cells'].items():
            result = {k: v for k, v in cell.items() if k not in ('checksums', 'artifacts')}
            if cell['status'] == 'complete':
                for path, checksum in cell['checksums'].items():
                    safe_path(path, roots)
                    if Path(path).suffix == '.json':
                        evidence.read(path, checksum)
                    elif digest(Path(path)) != checksum:
                        raise ValueError('Model artifact changed')
                for path in cell['artifacts'].values():
                    safe_path(path, roots)
                verify_cell(cell)
                data, links = {}, {}
                for key, path in cell['artifacts'].items():
                    data[key], links[key] = evidence.read(path, cell['checksums'][path])
                route = name.split('-')[0]
                for role in ('query', 'reference'):
                    # Reattach the complete source from the immutable evidence for feature verification.
                    source_link = payload['routes'][route]['pose'][role]['evidence']['world'] if cell['variant'] == 'B0' else payload['routes'][route]['models'][name.split('-')[1]][role]['evidence']['movement']
                    source_record, _ = evidence.read(source_link['source_path'], source_link['sha256'])
                    if extract_features(MovementRecord.from_dict(source_record)).to_dict() != data[role + '_features']:
                        raise ValueError('Features differ from their movement source')
                data['query_features'] = compact_features(data['query_features'])
                data['reference_features'] = compact_features(data['reference_features'])
                result.update(data=data, evidence=links)
            payload['cells'][name] = result
        path = destination / 'cases' / (case['case_id'] + '.json')
        write_json(path, payload)
        catalog_cases.append({'id': case['case_id'], 'partition': case['partition'], 'person_id': case['person_id'],
            'camera': case['camera'], 'reference': reference['case_id'], 'url': path.relative_to(output).as_posix(),
            'failed_cells': sum(c['status'] == 'failed' for c in outcome['cells'].values())})
        if (index + 1) % 10 == 0 or index + 1 == len(outcomes):
            print(f'Viewer: {index + 1}/{len(outcomes)} verified cases', flush=True)
    run = {'id': run_id, 'label': run_directory.name, 'source_directory': str(run_directory),
           'protocol_sha256': summary['protocol_sha256'], 'cases': catalog_cases,
           'exported_at': datetime.now(timezone.utc).isoformat(), 'acceptance': summary['status']}
    return publish_viewer(output, catalog, run)


def s3_variant(outcome, protocol_hash, evidence, cases):
    from .s3_records import validate_hash, validate_record
    from .s3_scene import export_scene, geometry_manifest

    checksums = outcome['checksums']
    for source, checksum in checksums.items():
        validate_hash(checksum)
        path = safe_path(source, evidence.roots)
        if path.suffix == '.json':
            evidence.read(path, checksum)
        elif digest(path) != checksum:
            raise ValueError(f'Changed experiment artifact: {path}')

    def source_json(path):
        if str(path) not in checksums:
            raise ValueError(f'S3 source lacks a declared checksum: {path}')
        return evidence.read(path, checksums[str(path)])

    records, links = {}, {}
    for key, path in outcome['artifacts'].items():
        if key not in S3_RECORDS:
            raise ValueError(f'Unsupported S3 replay record: {key}')
        record, links[key] = source_json(path)
        records[key] = validate_record(record, kind=S3_RECORDS[key], protocol_sha256=protocol_hash)
    pose, scenes = {}, {}
    for role, case in cases.items():
        item = outcome['inputs'].get(role, {})
        pose[role] = {'status': 'unavailable'}
        paths = {name: item.get(name) for name in ('world', 'image', 'raw_world', 'raw_image')}
        for name, path in paths.items():
            if path is None:
                continue
            record, links[f'{name}-{role}'] = source_json(path)
            if record['source']['id'] != case['case_id']:
                raise ValueError('S3 replay pose belongs to a different case')
            pose[role][name] = compact_movement(record)
            if name == 'world':
                pose[role]['status'] = 'complete'
                pose[role]['observation_sha256'] = semantic_hash(record)
        world, image = pose[role].get('world'), pose[role].get('image')
        if world and image and any(world[k] != image[k] for k in ('frame_indices', 'timestamps_s')):
            raise ValueError('S3 image and world pose timing differs')
        for name in ('world', 'image'):
            raw = pose[role].get(f'raw_{name}')
            stable = pose[role].get(name)
            if raw and (not stable or any(raw[k] != stable[k] for k in ('frame_indices', 'timestamps_s', 'joint_names'))):
                raise ValueError('Stabilization changed original observation timing or joints')
        observations = records.get(f'observations-{role}')
        if observations and observations['sources'].get('image'):
            raw_image, _ = source_json(item['image'])
            if semantic_hash(raw_image) != observations['sources']['image']:
                raise ValueError('Phase image differs from the observation provenance')
        for key, entry in records.items():
            source_role = role if role in entry['identities'] else 'input' if key.endswith('-' + role) else None
            if source_role not in entry['identities']:
                continue
            source = entry['identities'][source_role]
            if (source['case_id'], source['person_id'], source['route']) != (
                    case['case_id'], case['person_id'], outcome['route']):
                raise ValueError('S3 replay record identifies a different case, person or pose route')
            if world and source['observation_sha256'] != pose[role]['observation_sha256']:
                raise ValueError('S3 replay observation hash differs')
            if source['model'] and source['model'] != outcome['model']:
                raise ValueError('S3 replay record identifies a different model')
        interpretation = records.get(f'interpretation-{role}')
        if interpretation and interpretation['status'] == 'ok':
            location = Path(item['person_model'])
            person_directory = location.parent if location.name == 'person.json' else location
            person_path, model_path = (person_directory / name for name in ('person.json', 'scaled.osim'))
            if any(str(path) not in checksums for path in (person_path, model_path)):
                raise ValueError('S3 scene model lacks declared checksums')
            _, links[f'person-{role}'] = source_json(person_path)
            scenes[role] = export_scene(interpretation, person_directory, geometry_manifest(),
                                        proposals=records.get('proposals') if role == 'query' else None)
    if outcome['status'] not in ('ok', 'failed', 'unavailable', 'withheld'):
        raise ValueError('Unsupported S3 replay outcome')
    return {'status': outcome['status'], 'reasons': outcome['reasons'], 'route': outcome['route'],
            'model': outcome['model'], 'method': outcome['method'],
            'pose': pose, 'records': records, 'evidence': links, 'scenes': scenes}


def read_s3_run(run_directory):
    from .s3_records import validate_hash

    roots = (run_directory,)
    summary = json.loads(safe_path(run_directory / 'summary.json', roots).read_text(encoding='utf-8'))
    if summary.get('schema_version') != 1 or summary.get('kind') != 's3-run':
        raise ValueError('Unsupported S3 run schema')
    protocol_hash = summary['protocol_sha256']
    validate_hash(protocol_hash)
    path = safe_path(run_directory / 'protocol.json', roots)
    protocol = json.loads(path.read_text(encoding='utf-8'))
    if protocol_hash != semantic_hash(protocol):
        raise ValueError('S3 run protocol identity mismatch')
    return summary, path


def export_s3_viewer(dataset_root, manifest_path, run_directory, output, *, case_ids=None,
                     coaching_directory=None, demo=None):
    from .coaching import build_coaching, feedback_path
    from .s3_alignment import METHODS
    from .s3_scene import SCENE_REVISION, geometry_manifest

    dataset_root, manifest_path, run_directory, output = viewer_paths(
        dataset_root, manifest_path, run_directory, output)
    roots = (manifest_path.parent, run_directory)
    summary, protocol_path = read_s3_run(run_directory)
    protocol_hash = summary['protocol_sha256']
    manifest = load_manifest(manifest_path)
    cases = {c['case_id']: c for c in manifest['cases']}
    if demo is None:
        outcomes = [c for c in summary['cases'] if not case_ids or c['case_id'] in case_ids]
    else:
        from .s5_demo import collect_demo_outcomes, prepare_demo_variant, prepare_diffusion_replay
        outcomes, sources = collect_demo_outcomes(demo, protocol_hash)
        for case_id, clip in demo['clips'].items():
            if any(cases[case_id][key] != value for key, value in clip.items()):
                raise ValueError(f'Frozen demo clip changed: {case_id}')
        roots += tuple(sources)
    names = {c['case_id'] for c in outcomes}
    if not outcomes or (case_ids and names != set(case_ids)):
        raise ValueError('No S3 outcomes for one or more requested cases')
    stable_outcomes = [{key: outcome[key] for key in (
        'case_id', 'reference_case_id', 'route', 'model', 'method', 'status',
        'reasons', 'artifacts', 'checksums', 'inputs')} for outcome in outcomes]
    run_id = semantic_hash({'schema': S3_SCHEMA, 'source': str(run_directory),
                            'manifest': manifest['semantic_sha256'], 'protocol': protocol_hash,
                            'outcomes': stable_outcomes, 'status': summary.get('status'),
                            'scene_revision': SCENE_REVISION, 'geometry': geometry_manifest()['asset_sha256'],
                            'cases': sorted(names)})[:20]
    if coaching_directory is not None:
        coaching_directory = Path(coaching_directory).resolve()
        if coaching_directory == output or coaching_directory.is_relative_to(output):
            raise ValueError('Saved feedback must be outside the viewer export')
        roots += (coaching_directory,)
    if demo is not None:
        results_directory = Path(demo['results_directory'])
        if (results_directory == output or results_directory.is_relative_to(output)
                or any(results_directory.is_relative_to(source) for source in sources)
                or 'papers' in (part.lower() for part in results_directory.parts)):
            raise ValueError('Descriptive results must be separate from source and viewer directories')
        roots += (results_directory,)
    evidence = Evidence(roots, output)
    protocol, protocol_link = evidence.read(protocol_path)
    if semantic_hash(protocol) != protocol_hash:
        raise ValueError('S3 run protocol changed during export')
    stages = list(S3_STAGES)
    if 'stabilization' in protocol:
        stages.insert(stages.index('alignment'), 'pose_stabilization')
        run_id = semantic_hash({'base': run_id, 'stages': stages})[:20]
    if demo:
        stages.append('result')
        diffusion = prepare_diffusion_replay(demo, output)
    payloads, media = {}, {}
    for outcome in outcomes:
        case_id = outcome['case_id']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', case_id) or case_id not in cases:
            raise ValueError('Unknown or invalid S3 replay case ID')
        case = cases[case_id]
        reference = cases.get(outcome['reference_case_id'])
        if not reference or case['reference_case_id'] != reference['case_id']:
            raise ValueError('S3 replay reference differs from manifest')
        pair = {'query': case, 'reference': reference}
        if case_id not in payloads:
            payloads[case_id] = {
                'schema_version': S3_SCHEMA, 'case': case, 'reference': reference,
                'stages': stages,
                'evidence': {'protocol': protocol_link},
                'videos': {role: export_video(c, dataset_root, output, media) for role, c in pair.items()},
                'variants': {},
            }
        key = '-'.join(outcome[name] for name in ('route', 'model', 'method'))
        variants = payloads[case_id]['variants']
        if (outcome['route'] not in ('P1', 'P2') or outcome['model'] not in ('K1', 'K2')
                or outcome['method'] not in METHODS or key in variants):
            raise ValueError(f'Unknown or duplicate S3 replay variant: {key}')
        variant = s3_variant(outcome, protocol_hash, evidence, pair)
        if coaching_directory is not None:
            saved, link = evidence.read(feedback_path(coaching_directory, outcome))
            if saved != build_coaching(outcome, variant['records'], protocol_hash):
                raise ValueError(f'Saved coaching differs from verified records for {case_id}/{key}')
            variant['coaching'] = saved
            variant['evidence']['coaching'] = link
        if demo is not None:
            prepare_demo_variant(demo, variant, outcome, evidence)
        variants[key] = variant

    if coaching_directory is not None:
        run_id = semantic_hash({'base': run_id, 'coaching': {
            case_id: {key: v['evidence']['coaching']['sha256'] for key, v in payload['variants'].items()}
            for case_id, payload in payloads.items()}})[:20]
    if demo is not None:
        run_id = semantic_hash({'base': run_id, 'demo': demo})[:20]
    catalog_cases = []
    for case_id, payload in payloads.items():
        if demo is not None:
            payload['demo'] = demo['cases'][case_id]
            if diffusion:
                payload['diffusion'] = diffusion
        path = output / 'runs' / run_id / 'cases' / (case_id + '.json')
        write_json(path, payload)
        case = payload['case']
        catalog_cases.append({'id': case_id, 'partition': case['partition'], 'person_id': case['person_id'],
                              'camera': case['camera'], 'reference': payload['reference']['case_id'],
                              'url': path.relative_to(output).as_posix(), 'sha256': digest(path),
                              'failed_cells': sum(v['status'] != 'ok' for v in payload['variants'].values()),
                              **({'title': demo['cases'][case_id]['title']} if demo else {})})
    run = {'id': run_id, 'label': run_directory.name + (' · S4' if coaching_directory else ''),
           'replay_schema': S3_SCHEMA,
           'source_directory': str(run_directory), 'protocol_sha256': protocol_hash, 'cases': catalog_cases,
           'exported_at': datetime.now(timezone.utc).isoformat(),
           'acceptance': summary.get('status', 'recorded')}
    if demo is not None:
        run.update({'label': demo['title'], 'demo': True})
    return publish_viewer(output, viewer_catalog(output), run)
