"""Apply a verified observation correspondence to native-time parameter trajectories."""

import numpy as np

from .experiment_manifest import semantic_hash
from .s3_alignment import path_quality, time_map
from .s3_records import make_record, validate_record, verify_role


def _bracket(frames, times, target, *, exact_tolerance=1e-10):
    upper = min(int(np.searchsorted(times, target)), len(times) - 1)
    lower = max(0, upper - 1)
    if abs(times[upper] - target) <= exact_tolerance:
        lower = upper
    elif abs(times[lower] - target) <= exact_tolerance:
        upper = lower
    weight = 0. if lower == upper else (target - times[lower]) / (times[upper] - times[lower])
    return {"left": lower, "right": upper, "right_weight": float(weight),
            "left_frame": frames[lower], "right_frame": frames[upper]}


def _estimate(parameter, bracket):
    left, right = bracket["left"], bracket["right"]
    if bracket["right_frame"] - bracket["left_frame"] > 1:
        return None, "missing_frame_gap"
    if not parameter["valid"][left] or not parameter["valid"][right]:
        return None, "|".join(dict.fromkeys(parameter["reasons"][row] for row in (left, right)
                                           if parameter["reasons"][row]))
    weight = bracket["right_weight"]
    return (1 - weight) * parameter["values"][left] + weight * parameter["values"][right], ""


def pair_parameters(alignment, query, reference, protocol):
    protocol_hash = semantic_hash(protocol)
    validate_record(alignment, kind="alignment", protocol_sha256=protocol_hash)
    if alignment["status"] != "ok":
        raise ValueError("Unavailable alignment cannot reach parameter comparison")
    for role, record in (("query", query), ("reference", reference)):
        validate_record(record, kind="interpretation", protocol_sha256=protocol_hash)
        verify_role(alignment, role, record, "input")
    if query["identities"]["input"]["model"] != reference["identities"]["input"]["model"]:
        raise ValueError("Paired interpretation requires the same model family")
    path = alignment["payload"]["path"]
    samples, pairs = path["samples"], path["pairs"]
    path_quality(pairs, samples, alignment["payload"]["radius"])
    matches = [[] for _ in range(samples)]
    for i, j in pairs:
        matches[i].append(j)
    q_times = alignment["timing"]["query"]["timestamps_s"]
    q_frames = alignment["timing"]["query"]["frame_indices"]
    r_times = alignment["timing"]["reference"]["timestamps_s"]
    r_frames = alignment["timing"]["reference"]["frame_indices"]
    progress = (np.asarray(q_times) - q_times[0]) / (q_times[-1] - q_times[0]) * (samples - 1)
    medians = [float(np.median(group)) for group in matches]
    mapped = np.interp(progress, np.arange(samples), medians)
    ref_times = r_times[0] + mapped / (samples - 1) * (r_times[-1] - r_times[0])
    clock = alignment["payload"].get("time_map")
    if clock is not None:
        if clock != time_map(path):
            raise ValueError("Saved phase clock differs from the accepted DTW path")
        ref_times = np.interp(q_times, clock["query_s"], clock["reference_s"])
        mapped = (ref_times - r_times[0]) / (r_times[-1] - r_times[0]) * (samples - 1)
    mapping = []
    for row, (position, reference_position, time) in enumerate(zip(progress, mapped, ref_times)):
        lower, upper = int(np.floor(position)), int(np.ceil(position))
        mapping.append({
            "query_row": row, "query_frame": q_frames[row], "query_timestamp_s": q_times[row],
            "query_grid_position": float(position), "query_grid_bracket": [lower, upper],
            "reference_grid_matches": [matches[lower], matches[upper]],
            "reference_grid_position": float(reference_position), "reference_timestamp_s": float(time),
            "reference_bracket": _bracket(r_frames, r_times, time),
        })
    parameters = {}
    for name, q in query["payload"]["parameters"].items():
        r = reference["payload"]["parameters"].get(name)
        if r is None or q["unit"] != r["unit"]:
            raise ValueError(f"Semantic parameter absent or unit mismatch: {name}")
        rows = []
        previous_bracket = None
        for row, item in enumerate(mapping):
            bracket = item["reference_bracket"]
            fitted, reason = _estimate(r, bracket)
            if previous_bracket is not None:
                start, stop = previous_bracket["right"], bracket["left"]
                if stop > start and (not all(r["valid"][start:stop + 1])
                                     or np.any(np.diff(r_frames[start:stop + 1]) != 1)):
                    fitted, reason = None, "reference_gap_between_matches"
            previous_bracket = bracket
            query_value = q["values"][row] if q["valid"][row] else None
            reasons = [text for text in (f"query:{q['reasons'][row]}" if query_value is None else "",
                                        f"reference:{reason}" if fitted is None else "") if text]
            rows.append({"query": query_value, "reference": fitted,
                         "difference": None if reasons else query_value - fitted,
                         "valid": not reasons, "reasons": reasons})
        parameters[name] = {"unit": q["unit"], "rows": rows}
    return make_record("paired", protocol,
                       identities={role: record["identities"]["input"] for role, record in
                                   (("query", query), ("reference", reference))},
                       sources={"alignment": semantic_hash(alignment),
                                **alignment["sources"],
                                "query_interpretation": semantic_hash(query),
                                "reference_interpretation": semantic_hash(reference)},
                       timing=alignment["timing"], units={"angles": "deg", "time": "s"},
                       payload={"mapping": mapping, "parameters": parameters,
                                "policy": ("Interpolate the saved phase clock at original query times; "
                                           "reference interpolation requires consecutive supported frames." if clock else
                                           "Median full-grid matches then linear interpolation of medians at original query times; reference interpolation requires consecutive supported frames.")})
