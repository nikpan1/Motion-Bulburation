"""Browser display primitives driven by the original OpenSim model transforms."""

from pathlib import Path

import numpy as np

from .experiment_manifest import semantic_hash
from .interpretation import load_interpretation_model
from .s3_protocol import CONFIG_ROOT, FULL_BODY_FIT, read_json
from .validation import POLICY, replay_coordinates

SCENE_REVISION = "native-model-scene-1"
ATTACHMENT_TOLERANCE = 1e-7
REPLAY_TOLERANCE = 1e-5


def affine(transform) -> np.ndarray:
    rotation, translation = transform.R(), transform.p()
    return np.array([[rotation.get(i, j) for j in range(3)] + [translation.get(i)]
                     for i in range(3)])


def world_point(matrix: np.ndarray, point: np.ndarray) -> np.ndarray:
    return matrix[:, :3] @ point + matrix[:, 3]


def local_point(matrix: np.ndarray, point: np.ndarray) -> np.ndarray:
    return matrix[:, :3].T @ (point - matrix[:, 3])


def _geometry(adapter, manifest: dict):
    joints = adapter.model.getJointSet()
    bodies = adapter.model.getBodySet()
    neutral = adapter.initial_state
    adapter.model.realizePosition(neutral)
    landmarks = adapter.landmarks(neutral)
    names = list(adapter.frames)
    length = float(np.mean([
        np.linalg.norm(landmarks[names.index(side + '_hip')] - landmarks[names.index(side + '_knee')])
        for side in ('left', 'right')
    ]))
    if not np.isfinite(length) or length <= 0:
        raise ValueError("Cannot derive display proportions from neutral thigh length")

    def station(name):
        if name == 'shoulder_midpoint':
            return (landmarks[names.index('left_shoulder')] + landmarks[names.index('right_shoulder')]) / 2
        name, _, role = name.partition(':')
        joint = joints.get(name)
        frame = joint.getChildFrame() if role == 'child' else joint.getParentFrame()
        return affine(frame.getTransformInGround(neutral))[:, 3]

    segments = {}
    for definition in manifest["segments"]:
        body = definition["body"]
        matrix = affine(bodies.get(body).getTransformInGround(neutral))
        if 'center_joint' in definition:
            center = local_point(matrix, station(definition['center_joint']))
            center += np.asarray(definition['center_offset_thigh']) * length
            rotation = np.eye(3)
            diameters = np.asarray(definition['scale_thigh']) * length
        else:
            start, end = [local_point(matrix, station(definition[name])) for name in ('start', 'end')]
            center = (start + end) / 2
            direction = end - start
            distance = np.linalg.norm(direction)
            if not np.isfinite(distance) or distance <= 0:
                raise ValueError("Display segment has coincident attachments")
            up = direction / distance
            # Use a lateral vector unless it is parallel to the segment.
            normal = np.eye(3)[np.argmin(np.abs(up))]
            forward = np.cross(up, normal)
            forward /= np.linalg.norm(forward)
            rotation = np.column_stack((forward, up, np.cross(forward, up)))
            width, depth = definition['width_thigh']
            diameters = np.array([width*length, distance*1.12, depth*length])
        segments[definition['id']] = {
            'body': body, 'shape': definition['shape'], 'center': center.tolist(),
            'rotation': rotation.tolist(), 'radii': (diameters / 2).tolist(),
            'interpretation': definition['interpretation'],
        }

    return segments, length


def _frame(adapter, coordinates, expected_positions, frame_index, timestamp):
    requested, _ = replay_coordinates(adapter, coordinates)
    state = adapter.osim.State(adapter.initial_state)
    state.setTime(float(timestamp))
    for name, value in requested.items():
        adapter.coordinates[name].setValue(state, value, False)
    adapter.model.assemble(state)
    positions = adapter.landmarks(state)
    actual = adapter.coordinate_values(state)
    if (not adapter.constraint_report(state)['passes']
            or any(abs(actual[name]-value)>POLICY['native_boundary_tolerance'] for name, value in coordinates.items())):
        raise ValueError(f"Native scene replay changed coordinates or constraints at frame {frame_index}")
    body_matrices = {body.getName(): affine(body.getTransformInGround(state))
                     for body in adapter.model.getBodySet()}
    joints = {joint.getName(): {
        role: affine(frame.getTransformInGround(state)).tolist()
        for role, frame in (('parent', joint.getParentFrame()), ('child', joint.getChildFrame()))
    } for joint in adapter.model.getJointSet()}
    for index, frame in enumerate(adapter.frames.values()):
        local = affine(frame.findTransformInBaseFrame())[:, 3]
        reproduced = world_point(body_matrices[frame.findBaseFrame().getName()], local)
        if np.linalg.norm(reproduced - positions[index]) > ATTACHMENT_TOLERANCE:
            raise ValueError(f"Scene body attachment differs from model landmark at frame {frame_index}")
    expected_positions = np.asarray(expected_positions, dtype=float)
    if (expected_positions.shape != positions.shape or not np.isfinite(expected_positions).all()
            or np.max(np.linalg.norm(positions - expected_positions, axis=1)) > REPLAY_TOLERANCE):
        raise ValueError(f"Scene controls differ from saved model landmarks at frame {frame_index}")
    return {'frame_index': frame_index, 'timestamp_s': timestamp,
            'bodies': {name: value.tolist() for name, value in body_matrices.items()},
            'joint_frames': joints, 'landmarks': positions.tolist()}


def _corrections(proposals, adapter, frames, timing):
    corrections = {}
    if proposals is None:
        return corrections
    for episode in proposals['payload']['episodes']:
        if episode['status'] != 'selected':
            continue
        selected = episode['selected_alternative_id']
        alternative = next(a for a in episode['alternatives'] if a['alternative_id'] == selected)
        corrected = {}
        for item in alternative['frames']:
            if item.get('context'):
                continue
            number = item['frame_index']
            if str(number) not in frames:
                raise ValueError(f"Selected S3 correction has no native baseline at frame {number}")
            if abs(item['timestamp_s'] - timing[number]) > 1e-9:
                raise ValueError(f"Selected S3 correction changed timestamp at frame {number}")
            expected = item['landmarks_after']
            if isinstance(expected, dict):
                expected = [expected[name] for name in adapter.frames]
            corrected[str(number)] = _frame(adapter, item['native_after'], expected, number, timing[number])
        corrections.setdefault(episode['episode_id'], {})[selected] = corrected
    return corrections


def export_scene(interpretation: dict, person_directory: Path, definitions: dict, *, proposals=None) -> dict:
    """Reproduce each saved native frame, including evaluated correction frames."""
    payload = interpretation['payload']
    source = interpretation['identities']['input']
    full_body = payload.get('full_body_fit')
    if full_body is not None:
        from .full_body_ik import load_full_body_model
        if full_body['revision'] != FULL_BODY_FIT:
            raise ValueError("Unsupported full-body scene model revision")
        person, adapter = load_full_body_model(person_directory, source['route'])
    else:
        person, adapter = load_interpretation_model(person_directory, source['route'])
    if (person['semantic_sha256'] != source['model_sha256']
            or person['model_sha256'] != interpretation['sources']['scaled_model']
            or person['descriptor']['person_id'] != source['person_id']
            or definitions['sources'][source['model']]['model_sha256'] != person['descriptor']['base_asset']['sha256']):
        raise ValueError("Scene body model differs from the interpretation provenance")
    segments, length = _geometry(adapter, definitions)
    original = interpretation['timing']['input']
    timing = dict(zip(original['frame_indices'], original['timestamps_s'], strict=True))
    if full_body is not None:
        for name, segment in segments.items():
            supported = full_body['segment_support'][name]
            known_states = {'unavailable', 'assumed', 'observation_constrained', 'partially_constrained'}
            if len(supported) != len(timing) or any(value not in known_states for value in supported):
                raise ValueError(f"Invalid full-body support mask for {name}")
            segment['supported_frames'] = [index for index, state in zip(timing, supported)
                                           if state in {'observation_constrained', 'partially_constrained'}]
    frames = {}
    track = zip(timing.items(), payload['native_coordinates'], payload['positions'], strict=True)
    for (index, timestamp), coordinates, positions in track:
        if coordinates is not None and positions is not None:
            frames[str(index)] = _frame(adapter, coordinates, positions, index, timestamp)
    if not frames:
        return {'schema_version': 1, 'status': 'unavailable', 'reason': 'no_original_model_frames'}
    corrections = _corrections(proposals, adapter, frames, timing)
    return {
        'schema_version': 1, 'revision': SCENE_REVISION, 'status': 'ok',
        'geometry_sha256': definitions['asset_sha256'],
        'interpretation_sha256': semantic_hash(interpretation),
        'proposal_sha256': semantic_hash(proposals) if proposals is not None else None,
        'scaled_model_sha256': person['model_sha256'], 'person_model_sha256': source['model_sha256'],
        'person_scale': person['descriptor'].get('uniform_scale', person['descriptor'].get('numeric_model_scale')),
        'units': interpretation['units']['landmarks'], 'axes': definitions['axes'], 'gravity_verified': False,
        'timing': original, 'valid': [str(i) in frames for i in timing], 'segments': segments,
        'thigh_length': length, 'joint_radius': definitions['joint_radius_thigh'] * length,
        'native_replay_tolerance': REPLAY_TOLERANCE, 'attachment_tolerance': ATTACHMENT_TOLERANCE,
        'parameters': payload['parameters'],
        **({'full_body_fit': full_body} if full_body is not None else {}),
        'neutral': {'bodies': {b.getName(): affine(b.getTransformInGround(adapter.initial_state)).tolist()
                               for b in adapter.model.getBodySet()},
                    'landmarks': adapter.landmarks(adapter.initial_state).tolist()},
        'frames': frames, 'corrections': corrections,
    }


def geometry_manifest() -> dict:
    value = read_json(CONFIG_ROOT / "geometry.json")
    if (value['schema_version'] != 1
            or value['asset_sha256'] != semantic_hash({k:v for k,v in value.items() if k != 'asset_sha256'})):
        raise ValueError("Changed S3 primitive geometry identity")
    return value
