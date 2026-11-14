"""Detect supported, contiguous reference-relative episodes on original frames."""

from itertools import groupby
from math import isfinite

import numpy as np

from .experiment_manifest import semantic_hash
from .s3_records import make_record, validate_record


def identify_deviations(paired: dict, protocol: dict) -> dict:
    validate_record(paired, kind="paired", protocol_sha256=semantic_hash(protocol))
    policy = protocol["criterion"]
    tolerance = policy["difference_tolerance_deg"]
    minimum_frames, minimum_duration = policy["minimum_episode_frames"], policy["minimum_episode_duration_s"]
    if (not isfinite(tolerance) or tolerance <= 0 or type(minimum_frames) is not int
            or minimum_frames < 2 or not isfinite(minimum_duration) or minimum_duration <= 0):
        raise ValueError("S3 deviations need positive duration and tolerance, and at least two frames")
    timing = paired["timing"]["query"]
    frames, times = timing["frame_indices"], timing["timestamps_s"]
    values = paired["payload"]["parameters"]
    candidate_knees = [v["rows"] for name, v in values.items() if name.endswith("_knee_flexion")]
    depth = []
    for row in range(len(frames)):
        observed = [knee[row]["query"] for knee in candidate_knees if knee[row]["query"] is not None]
        depth.append(float(np.mean(observed)) if observed else -np.inf)
    peak = int(np.argmax(depth)) if any(np.isfinite(depth)) else None
    episode_list, withheld, coverage = [], [], {}
    for parameter, trajectory in values.items():
        rows = trajectory["rows"]
        coverage[parameter] = sum(row["valid"] for row in rows)
        if trajectory["unit"] != "deg":
            continue
        run = 0
        keys = []
        for index, row in enumerate(rows):
            if index and frames[index] != frames[index - 1] + 1:
                run += 1
            delta = row["difference"]
            direction = int(np.sign(delta)) if row["valid"] and abs(delta) > tolerance else 0
            keys.append((run, direction))
        for (_, direction), group in groupby(range(len(rows)), key=keys.__getitem__):
            indices = list(group)
            if not direction:
                continue
            start, end = indices[0], indices[-1]
            episode_id = f"{parameter}:{frames[start]}:{frames[end]}"
            duration = times[end] - times[start]
            if len(indices) < minimum_frames or duration + 1e-12 < minimum_duration:
                withheld.append({"episode_id": episode_id, "reason": "below_minimum_duration_or_frames",
                                 "duration_s": duration, "frame_count": len(indices)})
                continue
            affected = slice(start, end + 1)
            evidence = rows[affected]
            phase = "unknown" if peak is None else "descent" if end < peak else "ascent" if start > peak else "bottom"
            monitored = {
                name: {"unit": "deg", "query_values": [row["query"] if row["valid"] else None for row in other["rows"][affected]],
                       "reference_values": [row["reference"] if row["valid"] else None for row in other["rows"][affected]]}
                for name, other in values.items() if name != parameter and other["unit"] == "deg"
            }
            episode_list.append({
                "episode_id": episode_id, "parameter": parameter, "unit": "deg",
                "frame_indices": frames[affected], "timestamps_s": times[affected],
                "query_values": [row["query"] for row in evidence],
                "reference_values": [row["reference"] for row in evidence],
                "difference_deg": [row["difference"] for row in evidence], "phase": phase,
                "duration_s": duration, "direction": direction, "monitored": monitored,
                "reference_matches": paired["payload"]["mapping"][affected],
            })
    reasons = [] if episode_list else ["no_supported_deviation_episode"]
    return make_record("deviations", protocol, identities=paired["identities"], timing=paired["timing"],
                       sources={"paired": semantic_hash(paired), "alignment": paired["sources"]["alignment"]},
                       units={"angles": "deg", "time": "s"}, status="withheld" if reasons else "ok",
                       reasons=reasons, payload={"episodes": episode_list, "withheld": withheld,
                                                  "valid_pairs_by_parameter": coverage,
                                                  "deepest_supported_query_row": peak,
                                                  "tolerance_deg": tolerance,
                                                  "minimum_episode_frames": minimum_frames,
                                                  "minimum_episode_duration_s": minimum_duration})
