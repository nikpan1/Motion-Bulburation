"""Observation features and temporal correspondence for S3."""

from pathlib import Path

import numpy as np

from .alignment import align_linear
from .dtw import DEFAULT_COST_FEATURES, DtwFailure, align_dtw
from .experiment_manifest import semantic_hash
from .features import FeatureRecord, extract_features
from .movement import MovementRecord
from .s3_protocol import checkpoint_key, output_directory
from .s3_records import identity, load_record, make_record, save_record, validate_record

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


def path_quality(pairs: list, samples: int, radius: int) -> dict:
    if not pairs or pairs[0] != [0, 0] or pairs[-1] != [samples - 1, samples - 1]:
        raise ValueError("Correspondence must include both endpoints")
    stretch = []
    for axis in (0, 1):
        counts = np.bincount([pair[axis] for pair in pairs], minlength=samples)
        stretch.append(int(counts.max()))
    steps = np.diff(pairs, axis=0)
    if any(tuple(step) not in ((0, 1), (1, 0), (1, 1)) for step in steps):
        raise ValueError("Correspondence must use monotone unit steps")
    shifts = [abs(i - j) for i, j in pairs]
    if max(shifts) > radius:
        raise ValueError("Correspondence leaves its band")
    window = min(10, samples - 1)
    mapping = [float(np.median([j for i, j in pairs if i == k])) for k in range(samples)]
    strains = [abs((mapping[i + window] - mapping[i]) / window - 1)
               for i in range(samples - window)]
    return {"boundary_fraction": sum(shift == radius for shift in shifts) / len(shifts) if radius else 0,
            "max_repeated_match": max(stretch), "repeat_by_axis": stretch,
            "max_local_stretch_deviation": max(strains), "stretch_window_samples": window}


def align_observations(query: dict, reference: dict, protocol: dict, *,
                       method: str = "dtw", radius: int | None = None) -> dict:
    protocol_hash = semantic_hash(protocol)
    for record in (query, reference):
        validate_record(record, kind="observations", protocol_sha256=protocol_hash)
    identities = {role: record["identities"]["input"] for role, record in
                  (("query", query), ("reference", reference))}
    if identities["query"]["route"] != identities["reference"]["route"]:
        raise ValueError("S3 alignment requires the same pose route for both recordings")
    timing = {role: record["timing"]["input"] for role, record in
              (("query", query), ("reference", reference))}
    sources = {"query_features": semantic_hash(query), "reference_features": semantic_hash(reference)}
    q = FeatureRecord.from_dict(query["payload"]["features"])
    r = FeatureRecord.from_dict(reference["payload"]["features"])
    for role, features in (("query", q), ("reference", r)):
        if (features.frame_indices.tolist() != timing[role]["frame_indices"]
                or features.timestamps_s.tolist() != timing[role]["timestamps_s"]
                or features.metadata["movement_record_sha256"] != identities[role]["observation_sha256"]):
            raise ValueError(f"{role} alignment feature timing or provenance differs")
    policy = protocol["alignment"]
    samples = policy["samples"]
    radius = policy["selected_radius"] if radius is None else radius
    payload = {"method": method, "radius": radius if method == "dtw" else 0,
               "active_limits": policy["limits"], "path": None}
    reasons = []
    try:
        if min(len(q.frame_indices), len(r.frame_indices)) < 2:
            raise DtwFailure("insufficient_frames", "Need at least two original frames in both recordings", {})
        if method == "dtw":
            if radius not in policy["radii"] or not policy["limits"]:
                raise ValueError("DTW requires an explicit radius and path quality limits")
            path = align_dtw(q, r, samples, radius, cost_features=tuple(policy["cost_features"]),
                             min_coverage=policy["minimum_coverage"])
        elif method == "linear":
            path = align_linear(q, r, samples)
        else:
            raise ValueError(f"Unsupported alignment: {method}")
        payload["path"] = path
        metrics = path_quality(path["pairs"], samples, payload["radius"])
        payload["diagnostics"] = metrics
        if method == "dtw":
            reasons = [key for key, limit in policy["limits"].items() if metrics[key] > limit]
    except DtwFailure as exc:
        code = "missing_observations" if "native_gaps" in exc.details else exc.code
        payload["failure"] = {"code": code, "cause": exc.code, "details": exc.details,
                              "message": str(exc)}
        reasons = [code]
    except ValueError as exc:
        if method != "linear" or "no jointly valid" not in str(exc):
            raise
        reasons = ["insufficient_observations"]
        payload["failure"] = {"code": reasons[0], "message": str(exc)}
    return make_record("alignment", protocol, identities=identities, sources=sources, timing=timing,
                       units={"angles": "deg", "time": "s"}, payload=payload,
                       status="unavailable" if reasons else "ok", reasons=reasons)
