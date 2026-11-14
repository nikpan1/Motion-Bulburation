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


def export_viewer(dataset_root, manifest_path, run_directory, output, *, case_ids=None):
    dataset_root, manifest_path, run_directory, output = [Path(p).resolve() for p in (dataset_root, manifest_path, run_directory, output)]
    if any('papers' in (part.lower() for part in path.parts) for path in (dataset_root, manifest_path, run_directory, output)):
        raise ValueError('Reserved viewer path')
    for source in (dataset_root, run_directory, manifest_path.parent):
        if output == source or source.is_relative_to(output) or output.is_relative_to(dataset_root) or output.is_relative_to(run_directory):
            raise ValueError('Viewer output must be separate from input data and experiment directories')
    if 'papers' in (part.lower() for part in output.parts):
        raise ValueError('Reserved viewer destination')
    catalog_path = output / 'catalog.json'
    catalog = json.loads(catalog_path.read_text(encoding='utf-8')) if catalog_path.exists() else {'schema_version': SCHEMA, 'runs': []}
    if catalog.get('schema_version') != SCHEMA:
        raise ValueError('Unsupported existing viewer catalog')
    manifest = load_manifest(manifest_path)
    roots = (manifest_path.parent, run_directory)
    summary_path = safe_path(run_directory / 'summary.json', roots)
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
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
    def video(case):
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
                   'videos': {'query': video(case), 'reference': video(reference)}, 'routes': {}, 'cells': {}}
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
    catalog['runs'] = [r for r in catalog['runs'] if r['id'] != run_id] + [run]
    catalog['active_run'] = run_id
    for name in ('index.html', 'app.js', 'style.css'):
        (output / name).write_bytes(files('motion_bulbulation').joinpath('viewer_assets', name).read_bytes())
    write_json(catalog_path, catalog)
    return {'directory': str(output), 'run_id': run_id, 'cases': len(outcomes), 'runs': len(catalog['runs']),
            'entrypoint': str(output / 'index.html'), 'serve': 'serve-viewer --output-dir ' + str(output)}
