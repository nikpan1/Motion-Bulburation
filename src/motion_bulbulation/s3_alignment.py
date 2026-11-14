"""Observation features and temporal correspondence for S3."""

from pathlib import Path

from .dtw import DEFAULT_COST_FEATURES
from .experiment_manifest import semantic_hash
from .features import FeatureRecord, extract_features
from .movement import MovementRecord
from .s3_protocol import checkpoint_key, output_directory
from .s3_records import identity, load_record, make_record, save_record

OBSERVATION_REVISION = "observation-knees-1"


def observation_identity(movement: MovementRecord) -> dict:
    source = movement.source
    if source["kind"] == "synthetic":
        return identity(source["id"], source["provenance"]["person_id"], "synthetic",
                        semantic_hash(movement.to_dict()))
    if source["kind"] not in ("video_estimate", "video_pose"):
        raise ValueError("Alignment requires original pose observations")
    case = source["provenance"]["case"]
    if case["case_id"] != source["id"]:
        raise ValueError("Observation case provenance differs from its source ID")
    route = {"mediapipe_world": "P1", "motionbert_native": "P2"}.get(movement.coordinate_frame["name"])
    return identity(source["id"], case["person_id"], route, semantic_hash(movement.to_dict()))


def observation_features(movement: MovementRecord, protocol: dict) -> dict:
    source = observation_identity(movement)
    raw = extract_features(movement)
    indices = [raw.feature_index(name) for name in DEFAULT_COST_FEATURES]
    features = FeatureRecord(raw.values[:, indices], raw.valid[:, indices], raw.reasons[:, indices],
                             DEFAULT_COST_FEATURES, raw.timestamps_s, raw.frame_indices, raw.source,
                             metadata={"extractor_revision": OBSERVATION_REVISION,
                                       "movement_record_sha256": source["observation_sha256"],
                                       "definitions": {name: raw.metadata["definitions"][name]
                                                       for name in DEFAULT_COST_FEATURES}})
    timing = {"frame_indices": raw.frame_indices.tolist(), "timestamps_s": raw.timestamps_s.tolist()}
    return make_record("observations", protocol, identities={"input": source},
                       sources={"movement": source["observation_sha256"]}, timing={"input": timing},
                       units={"angles": "deg"}, payload={"features": features.to_dict()})


def cached_observation_features(path: Path, protocol: dict, output: Path) -> tuple[Path, dict]:
    movement = MovementRecord.load(path)
    source = observation_identity(movement)
    # Geometry settings and models do not enter the extraction identity.
    extraction = {"revision": OBSERVATION_REVISION}
    key = checkpoint_key(extraction, OBSERVATION_REVISION, source)
    path = output_directory(output) / "observation-cache" / key / "features.json"
    if path.is_file():
        record = load_record(path, kind="observations", protocol_sha256=semantic_hash(extraction))
        features = FeatureRecord.from_dict(record["payload"]["features"])
        if (record["identities"] != {"input": source}
                or features.metadata.get("movement_record_sha256") != source["observation_sha256"]
                or semantic_hash(record) != path.with_suffix(".sha256").read_text(encoding="ascii").strip()):
            raise ValueError("Observation cache identity or checksum mismatch")
    else:
        record = observation_features(movement, extraction)
        # Content-addressed names are derived from inputs; callers also record the output hash.
        checksum = path.with_suffix(".sha256")
        path.parent.mkdir(parents=True, exist_ok=True)
        checksum.write_text(semantic_hash(record) + "\n", encoding="ascii")
        save_record(path, record)
    return path, {**record, "protocol_sha256": semantic_hash(protocol)}
