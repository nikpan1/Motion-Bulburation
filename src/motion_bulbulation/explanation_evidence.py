"""Verify explanation evidence against the native-time S3 records."""

import math
from statistics import mean


def same_number(left, right) -> bool:
    return (type(left) in (int, float) and type(right) in (int, float)
            and math.isclose(left, right, rel_tol=0, abs_tol=1e-8))


def pointer_value(records, evidence):
    node = records[evidence["source"]]
    path = evidence["pointer"]
    if not path.startswith("/"):
        raise ValueError("JSON Pointer must start with a slash")
    for token in path.split("/")[1:]:
        token = token.replace("~1", "/").replace("~0", "~")
        node = node[int(token)] if isinstance(node, list) else node[token]
    return node


def matched_angles(proposal, records):
    criterion = proposal["criterion"]
    frames, times = criterion["frame_indices"], criterion["timestamps_s"]
    parameter = criterion["parameter"]
    paired, query, reference = (records[name] for name in ("paired", "interpretation", "reference_interpretation"))
    timing = paired["timing"]["query"]
    indices = [timing["frame_indices"].index(frame) for frame in frames]
    q = query["payload"]["parameters"][parameter]
    r = reference["payload"]["parameters"][parameter]
    p = paired["payload"]["parameters"][parameter]
    aligned = paired["payload"]["mapping"]
    if q["unit"] != r["unit"] or q["unit"] != p["unit"] or p["unit"] != "deg":
        raise ValueError("Matched explanation angles must retain degrees")
    if [timing["timestamps_s"][i] for i in indices] != times:
        raise ValueError("Criterion times differ from original query frame times")
    measured, standard = [], []
    for index in indices:
        left, right, weight = (aligned[index]["reference_bracket"][name]
                               for name in ("left", "right", "right_weight"))
        if not (q["valid"][index] and r["valid"][left] and r["valid"][right] and p["rows"][index]["valid"]):
            raise ValueError("Explanation depends on unsupported parameters")
        raw, target = q["values"][index], (1 - weight) * r["values"][left] + weight * r["values"][right]
        if not (same_number(raw, p["rows"][index]["query"]) and same_number(target, p["rows"][index]["reference"])):
            raise ValueError("Matched observation or reference interpolation differs")
        measured.append(raw)
        standard.append(target)
    if (len(criterion["query_deg"]) != len(measured) or len(criterion["reference_deg"]) != len(standard)
            or not all(same_number(a, b) for a, b in zip(criterion["query_deg"], measured))
            or not all(same_number(a, b) for a, b in zip(criterion["reference_deg"], standard))):
        raise ValueError("Criterion angle series differs from verified source angles")
    return frames, times, parameter, mean(measured), mean(standard)


def native_effect(proposal, frames, times, parameter):
    options = proposal["alternatives"]
    chosen, = [item for item in options if item["alternative_id"] == proposal["selected_alternative_id"]]
    baseline, = [item for item in options if not item["amplitudes_deg"] and item["status"] == "evaluated"]
    if chosen["status"] != "evaluated" or not chosen["continuity"]["passes"]:
        raise ValueError("Selected explanation refers to an unvalidated alternative")
    affected = [frame for frame in chosen["frames"] if not frame["context"]]
    if [frame["frame_index"] for frame in affected] != frames or [frame["timestamp_s"] for frame in affected] != times:
        raise ValueError("Evaluated native changes do not cover the original interval")
    expected = {}
    for coordinate in chosen["amplitudes_deg"]:
        differences = []
        for frame in affected:
            if not frame["constraints"]["passes"]:
                raise ValueError("Explained change violates model constraints")
            realized = frame["native_after"][coordinate] - frame["native_before"][coordinate]
            if not math.isclose(realized, frame["delta_rad"][coordinate], abs_tol=1e-5):
                raise ValueError("Native model delta differs from the requested change")
            differences.append(realized)
        expected[coordinate] = math.degrees(max(differences, key=abs))
    before, after = (item["objective"]["total"] for item in (baseline, chosen))
    return expected, mean(frame["semantic_after"][parameter] for frame in affected), before, after
