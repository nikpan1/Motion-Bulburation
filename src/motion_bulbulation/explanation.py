"""Describe only the claims supported by recorded S3 proposal evidence."""

import math
import statistics

from .experiment_manifest import semantic_hash
from .s3_records import make_record, validate_record


def _pointer(source: str, location: str) -> dict:
    return {"source": source, "pointer": location}


def _claim(kind: str, values: dict, *evidence: dict) -> dict:
    return {"kind": kind, "values": values, "evidence": list(evidence)}


def _observation_claim(proposals: dict, criterion: dict, path: str) -> dict | None:
    frames = criterion.get("frame_indices")
    times = criterion.get("timestamps_s")
    role = "query" if "query" in proposals["timing"] else "input"
    timing = proposals["timing"].get(role)
    identity = proposals["identities"].get(role)
    if not (frames and times and len(frames) == len(times) and timing and identity):
        return None
    source = dict(zip(timing["frame_indices"], timing["timestamps_s"]))
    if any(source.get(frame) != time for frame, time in zip(frames, times)):
        return None
    return _claim("observation", {
        "case_id": identity["case_id"], "frame_indices": frames, "timestamps_s": times,
        "observation_sha256": identity["observation_sha256"],
    }, _pointer("proposals", f"/identities/{role}"),
        _pointer("proposals", f"/timing/{role}"),
        _pointer("proposals", path + "/criterion/frame_indices"))


def _interpretation_claim(criterion: dict, path: str, sources: dict) -> dict | None:
    query, reference = criterion.get("query_deg"), criterion.get("reference_deg")
    if (not query or not reference or len(query) != len(reference)
            or criterion.get("parameter") is None or not {"interpretation", "criteria"}.issubset(sources)
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in query + reference)):
        return None
    return _claim("interpretation", {
        "parameter": criterion["parameter"], "query_mean_deg": statistics.mean(query),
        "reference_mean_deg": statistics.mean(reference),
    }, _pointer("proposals", path + "/criterion/query_deg"),
        _pointer("proposals", path + "/criterion/reference_deg"),
        _pointer("interpretation", "/payload/parameters/" + criterion["parameter"]))


def _selected_claims(episode: dict, criterion: dict, path: str) -> list:
    alternatives = episode.get("alternatives", [])
    chosen = [(i, item) for i, item in enumerate(alternatives)
              if item.get("alternative_id") == episode.get("selected_alternative_id")
              and item.get("status") == "evaluated"]
    if episode.get("status") != "selected" or len(chosen) != 1:
        return []
    index, selected = chosen[0]
    location = f"{path}/alternatives/{index}"
    frames = [frame for frame in selected.get("frames", []) if not frame.get("context")]
    parameter = criterion["parameter"]
    if (not selected.get("continuity", {}).get("passes") or not frames
            or [row.get("frame_index") for row in frames] != criterion["frame_indices"]
            or [row.get("timestamp_s") for row in frames] != criterion["timestamps_s"]
            or any(not row.get("constraints", {}).get("passes") for row in frames)):
        return []
    effect = [item.get("semantic_after", {}).get(parameter) for item in frames]
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in effect):
        return []
    if not selected.get("amplitudes_deg"):
        return []
    peak_changes = {}
    for name in selected["amplitudes_deg"]:
        values = [row.get("delta_rad", {}).get(name, 0.0) for row in frames]
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in values):
            return []
        peak_changes[name] = math.degrees(max(values, key=abs))
    claims = [
        _claim("proposed_change", {"peak_native_changes_deg": peak_changes, "parameter": parameter},
               _pointer("proposals", location + "/frames"),
               _pointer("proposals", path + "/selected_alternative_id")),
        _claim("predicted_effect", {"parameter": parameter, "after_mean_deg": statistics.mean(effect)},
               _pointer("proposals", location + "/frames"),
               _pointer("proposals", location + "/continuity")),
    ]
    baselines = [(i, item) for i, item in enumerate(alternatives)
                 if item.get("status") == "evaluated" and item.get("amplitudes_deg") == {}]
    if (len(baselines) == 1 and selected.get("objective") and baselines[0][1].get("objective")
            and type(episode.get("rank")) is int and episode.get("improvement") is not None
            and episode.get("rank_reason") and episode.get("combination_status") == "evaluated_independently"):
        baseline_index, baseline = baselines[0]
        claims.append(_claim("selection", {
            "rank": episode["rank"], "improvement": episode["improvement"],
            "before_total": baseline["objective"]["total"], "after_total": selected["objective"]["total"],
            "rank_reason": episode["rank_reason"], "status": "evaluated_independently",
        }, _pointer("proposals", location + "/objective"),
            _pointer("proposals", f"{path}/alternatives/{baseline_index}/objective"),
            _pointer("proposals", path + "/rank_reason"),
            _pointer("proposals", path + "/combination_status")))
    return claims


def build_explanations(proposals: dict, protocol: dict) -> dict:
    """Link claims to proposal and interpretation JSON paths."""
    validate_record(proposals, kind="proposals", protocol_sha256=semantic_hash(protocol))
    explained = []
    for index, episode in enumerate(proposals["payload"].get("episodes", [])):
        path = f"/payload/episodes/{index}"
        criterion = episode.get("criterion", {})
        observation = _observation_claim(proposals, criterion, path)
        interpretation = _interpretation_claim(criterion, path, proposals["sources"])
        claims = [claim for claim in (observation, interpretation) if claim is not None]
        status, reason = episode["status"], episode["reason"]
        if status == "selected":
            selected = _selected_claims(episode, criterion, path) if len(claims) == 2 else []
            if len(selected) == 3:
                claims.extend(selected)
            else:
                status, reason = "withheld", "incomplete_selected_evidence"
        if status != "selected" and reason != "incomplete_selected_evidence":
            claims.append(_claim("disposition", {"status": status, "reason": reason},
                                 _pointer("proposals", path + "/status"),
                                 _pointer("proposals", path + "/reason")))
        explained.append({"episode_id": episode["episode_id"], "status": status, "reason": reason,
                          "claims": claims, "uncertainty": [
                              "angles_inferred_from_video_and_model",
                              "consequences_predicted_with_the_model",
                              "actions_evaluated_individually",
                          ]})
    return make_record(
        "explanation", protocol, identities=proposals["identities"], timing=proposals["timing"],
        sources={**proposals["sources"], "proposals": semantic_hash(proposals)},
        units={"angles": "deg", "time": "s", "score": "dimensionless"},
        payload={"episodes": explained, "criterion_exclusions": proposals["payload"].get(
            "criteria", {}).get("payload", {}).get("excluded", [])},
        status="ok" if explained else "withheld", reasons=[] if explained else ["no_explained_episodes"],
    )
