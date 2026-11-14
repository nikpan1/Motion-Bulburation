"""Measure temporal correspondence against known warps and development observations."""

import argparse
from pathlib import Path

import numpy as np

from .data_audit import digest
from .experiment_manifest import semantic_hash
from .movement import MovementRecord
from .s3_alignment import align_observations, observation_features
from .s3_protocol import CONFIG_ROOT, REPOSITORY, RUN_ROOT, load_s3_protocol, read_json, verify_baseline, write_json

REFERENCE_PEAK_PROGRESS = .5


def synthetic_observations(angles, *, case, duration=1., gap=None):
    radians = np.deg2rad(angles)
    points = np.zeros((len(radians), 6, 3))
    for first, angle in ((0, radians), (3, .85 * radians)):
        points[:, first, 1] = 1
        points[:, first + 2, 0] = np.sin(angle)
        points[:, first + 2, 1] = -np.cos(angle)
    valid = np.ones(points.shape[:2], dtype=bool)
    if gap is not None:
        valid[gap] = False
    return MovementRecord(
        points, tuple(f"{side}_{joint}" for side in ("left", "right")
                      for joint in ("hip", "knee", "ankle")),
        np.linspace(0, duration, len(angles)), np.arange(len(angles)), valid,
        {"kind": "synthetic", "id": case, "provenance": {"person_id": 1}},
        {"name": "synthetic", "axes": "xyz", "origin": "synthetic origin"}, "m",
    )


def temporal_error(pairs, expected):
    groups = [[] for _ in expected]
    for i, j in pairs:
        groups[i].append(j)
    errors = np.abs(np.asarray([np.median(group) for group in groups]) - expected)
    return {"mean_samples": float(errors.mean()), "p95_samples": float(np.percentile(errors, 95)),
            "max_samples": float(errors.max())}


def trial(query, reference, protocol, method, radius, expected=None):
    record = align_observations(query, reference, protocol, method=method, radius=radius)
    result = {"status": record["status"], "reasons": record["reasons"],
              "diagnostics": record["payload"].get("diagnostics")}
    path = record["payload"]["path"]
    if path is not None:
        result["remaining_peak_difference_deg"] = float(
            np.nanmax(np.abs(np.asarray(path["differences"]["values"], dtype=float)[:, 0])))
        if expected is not None:
            result["temporal_error"] = temporal_error(path["pairs"], expected)
    return result


def checked_observation(baseline, case_id, route):
    value = read_json(baseline / "poses" / route / case_id / "outcome.json")
    if value["status"] != "complete":
        raise ValueError(f"{route} observation unavailable for {case_id}")
    path = Path(value["stage"]["world_record"]).resolve()
    root = REPOSITORY / "data" / "poc" / ("pose" if route == "P1" else "pose-p2")
    if not path.is_relative_to(root.resolve()) or path.name != "world.json":
        raise ValueError("Observation path is outside the expected S2 pose cache")
    if digest(path) != value["file_sha256"]:
        raise ValueError("Frozen observation file checksum mismatch")
    movement = MovementRecord.load(path)
    if (movement.source["id"] != case_id
            or semantic_hash(movement.to_dict()) != value["observation_sha256"]):
        raise ValueError("Frozen observation semantic identity differs")
    return movement, value


def benchmark(protocol, baseline, policy):
    p = np.linspace(0, 1, protocol["alignment"]["samples"])
    ref_wave = lambda t: 12 + 86 * np.sin(np.pi * t) ** 2
    ref = observation_features(synthetic_observations(ref_wave(p), case="reference"), protocol)
    scenarios = {
        "uniform_speed": (p, ref_wave(p), 1.8, None),
        "different_descent_ascent": (np.interp(p, [0, .42, 1], [0, .5, 1]), None, 1.3, None),
        "pause": (np.interp(p, [0, .42, .58, 1], [0, .5, .5, 1]), None, 1., None),
        "missing_ascent": (None, ref_wave(p / 2), 1., None),
        "amplitude_only": (p, 12 + .65 * (ref_wave(p) - 12), 1., None),
        "observation_gap": (None, ref_wave(p), 1., len(p) // 2),
    }
    radii = protocol["alignment"]["radii"]
    results = {}
    for name, (warp, angles, duration, gap) in scenarios.items():
        angles = ref_wave(warp) if angles is None else angles
        query = observation_features(synthetic_observations(angles, case=name, duration=duration, gap=gap),
                                     protocol)
        expected = None if warp is None else warp * (len(p) - 1)
        results[name] = {str(radius): trial(query, ref, protocol, method, radius, expected)
                         for method, radius in [("linear", "linear"), *(("dtw", r) for r in radii)]}

    baseline_record = verify_baseline(baseline)
    development = {}
    for case in read_json(baseline / "summary.json")["cases"]:
        if case["partition"] != "development":
            continue
        case_id = case["case_id"]
        try:
            query, _ = checked_observation(baseline, case_id, "P1")
            reference, _ = checked_observation(baseline, case["reference_case_id"], "P1")
            query, reference = observation_features(query, protocol), observation_features(reference, protocol)
            development[case_id] = {str(radius): trial(query, reference, protocol, method, radius)
                                    for method, radius in [("linear", "linear"), *(("dtw", r) for r in radii)]}
        except (OSError, ValueError, KeyError) as exc:
            development[case_id] = {"unavailable": str(exc)}
    accepted_counts = {str(r): sum(case.get(str(r), {}).get("status") == "ok"
                                   for case in development.values()) for r in radii}
    eligible = []
    for radius in map(str, radii):
        def scene(name):
            return results[name][radius]
        recovered = all(scene(name)["status"] == "ok" and
                        scene(name)["temporal_error"]["p95_samples"] <= policy["p95_tolerance_samples"]
                        for name in policy["recovery_cases"])
        rejected = all(scene(name)["status"] != "ok" for name in policy["unavailable_cases"])
        amplitude = scene("amplitude_only")
        amplitude_guard = (amplitude["status"] != "ok"
                           or amplitude["remaining_peak_difference_deg"] >= policy["amplitude_guard_deg"])
        if recovered and rejected and amplitude_guard and accepted_counts[radius]:
            eligible.append(radius)
    selected = int(min(eligible, key=lambda r: (-accepted_counts[r], int(r)))) if eligible else None
    return {"schema_version": 1, "policy": policy, "protocol_sha256": semantic_hash(protocol),
            "baseline_protocol_sha256": baseline_record["protocol_semantic_sha256"],
            "synthetic": results, "development": development, "development_accepted": accepted_counts,
            "selected_radius": selected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=CONFIG_ROOT / "draft.json")
    args = parser.parse_args()
    protocol = load_s3_protocol(args.protocol)
    policy = read_json(CONFIG_ROOT / "alignment-benchmark.json")
    output = RUN_ROOT / "alignment-benchmark.json"
    result = benchmark(protocol, RUN_ROOT.parent / "s2-26", policy)
    write_json(output, result)
    print(output)
    print("Development accepted:", result["development_accepted"], "Selected:", result["selected_radius"])
    if result["selected_radius"] is None:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
