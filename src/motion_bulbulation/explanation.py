"""Describe only the claims supported by recorded S3 proposal evidence."""

import math
import statistics

from .experiment_manifest import semantic_hash
from .s3_records import make_record, validate_record

LANGUAGES = ("en", "pl")
PARAMETER_LABELS = {
    "left_knee_flexion": ("left knee flexion", "zgięcie lewego kolana"),
    "right_knee_flexion": ("right knee flexion", "zgięcie prawego kolana"),
    "left_knee_shape_angle": ("left knee bend estimated from model joint centers", "zgięcie lewego kolana oszacowane ze środków stawów modelu"),
    "right_knee_shape_angle": ("right knee bend estimated from model joint centers", "zgięcie prawego kolana oszacowane ze środków stawów modelu"),
    "knee_angle_l": ("left knee flexion in the model", "zgięcie lewego kolana w modelu"),
    "knee_angle_r": ("right knee flexion in the model", "zgięcie prawego kolana w modelu"),
}
DISPOSITIONS = {
    "no_change_or_improvement_below_margin": (
        "No tested change improved the score enough to suggest an adjustment.",
        "Żadna sprawdzona zmiana nie poprawiła wyniku na tyle, by zaproponować korektę.",
    ),
    "native_evaluation_budget_exhausted": (
        "No suggestion was selected because the search reached its evaluation limit.",
        "Nie wybrano korekty, ponieważ wyszukiwanie osiągnęło limit ocen.",
    ),
    "original_boundary_context_missing": (
        "The episode lacks neighboring original frames needed to check both transitions.",
        "Brakuje sąsiednich klatek źródłowych potrzebnych do sprawdzenia obu przejść.",
    ),
    "target_support_or_boundary_context_missing": (
        "The target parameter lacks sufficient support in the interval or its neighboring frames.",
        "Brakuje wystarczających danych dla parametru w przedziale lub sąsiednich klatkach.",
    ),
    "unsupported_episode_replay": (
        "The saved configurations or supported measurements could not be reproduced.",
        "Nie udało się odtworzyć zapisanych konfiguracji lub wartości parametrów.",
    ),
    "all_nonzero_changes_rejected": (
        "Every tested adjustment failed the model or continuity checks.",
        "Każda sprawdzona korekta nie przeszła kontroli modelu lub ciągłości.",
    ),
    "no_supported_coordinate_groups": (
        "No supported coordinate group could change this parameter.",
        "Brakuje obsługiwanej grupy współrzędnych wpływającej na ten parametr.",
    ),
    "invalid_no_change_baseline": (
        "The unchanged model configuration could not be verified.",
        "Nie udało się zweryfikować konfiguracji modelu bez zmian.",
    ),
    "duplicate_change": (
        "A higher-ranked suggestion already represents this adjustment.",
        "Tę samą korektę przedstawia propozycja sklasyfikowana wyżej.",
    ),
    "overlapping_interval": (
        "A higher-ranked suggestion covers the same part of the movement.",
        "Propozycja sklasyfikowana wyżej obejmuje tę samą część ruchu.",
    ),
    "incomplete_selected_evidence": (
        "The recorded evidence is incomplete for the proposed adjustment.",
        "Zapisane dane są niepełne dla proponowanej korekty.",
    ),
}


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


def _criterion_claim(proposals: dict, criterion: dict) -> dict | None:
    payload = proposals["payload"].get("criteria", {}).get("payload", {})
    criteria = payload.get("eligible", [])
    for index, target in enumerate(criteria):
        if target == criterion and "criteria" in proposals["sources"]:
            return _claim("target_criterion", {
                "criterion_id": target["criterion_id"], "parameter": target["parameter"],
                "improvement_margin": payload["policy"]["improvement_margin"],
                "purpose": "reduce_reference_discrepancy_under_the_experimental_objective",
            }, _pointer("criteria", f"/payload/eligible/{index}"),
                _pointer("criteria", "/payload/policy"))
    return None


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


def _parameter_name(name: str, language: str) -> str:
    return PARAMETER_LABELS.get(name, (name.replace("_", " "), name))[LANGUAGES.index(language)]


def _number(value: float, language: str, digits: int = 1) -> str:
    result = f"{value:.{digits}f}"
    return result if language == "en" else result.replace(".", ",")


def render_explanation(episode: dict, language: str) -> str:
    if language not in LANGUAGES:
        raise ValueError("S3 feedback supports Polish and English")
    claims = {claim["kind"]: claim["values"] for claim in episode["claims"]}
    english = language == "en"
    parts = []
    if observation := claims.get("observation"):
        start, end = (observation["timestamps_s"][i] for i in (0, -1))
        start, end = _number(start, language, 2), _number(end, language, 2)
        parts.append(f"From {start} to {end} s." if english else f"Od {start} do {end} s.")
    if interpretation := claims.get("interpretation"):
        parameter = _parameter_name(interpretation["parameter"], language)
        query = _number(interpretation["query_mean_deg"], language)
        reference = _number(interpretation["reference_mean_deg"], language)
        parts.append(f"The estimated mean for {parameter} was {query}° versus {reference}° in the matched reference."
                     if english else f"Dla parametru „{parameter}” średnia wyniosła {query}°, a w dopasowanym nagraniu wzorcowym {reference}°.")
    if episode["status"] == "selected" and {"proposed_change", "predicted_effect", "selection"}.issubset(claims):
        actions = []
        for coordinate, peak in claims["proposed_change"]["peak_native_changes_deg"].items():
            direction = ("Increase" if peak > 0 else "Decrease") if english else ("Zwiększ" if peak > 0 else "Zmniejsz")
            parameter = _parameter_name(coordinate, language)
            amount = _number(abs(peak), language)
            actions.append(f"{direction} {parameter} gradually by up to {amount}°."
                           if english else f"{direction} stopniowo {parameter} maksymalnie o {amount}°.")
        parts.extend(actions)
        effect = claims["predicted_effect"]
        after = _number(effect["after_mean_deg"], language)
        parameter = _parameter_name(effect["parameter"], language)
        improvement = _number(claims["selection"]["improvement"], language, 3)
        parts.append(
            f"For this adjustment alone, forward evaluation predicts a mean of {after}° for {parameter} and a reduction of {improvement} in the reference comparison score."
            if english else f"Dla tej korekty ocenianej osobno model przewiduje średnio {after}° dla parametru „{parameter}” i spadek wyniku porównania ze wzorcem o {improvement}."
        )
    else:
        fallback = ("No adjustment was selected.", "Nie wybrano korekty.")
        parts.append(DISPOSITIONS.get(episode["reason"], fallback)[LANGUAGES.index(language)])
    return " ".join(parts)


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
        if target := _criterion_claim(proposals, criterion):
            claims.append(target)
        if status == "selected":
            selected = _selected_claims(episode, criterion, path) if observation and interpretation else []
            if len(selected) == 3:
                claims.extend(selected)
            else:
                status, reason = "withheld", "incomplete_selected_evidence"
        if status != "selected" and reason != "incomplete_selected_evidence":
            claims.append(_claim("disposition", {"status": status, "reason": reason},
                                 _pointer("proposals", path + "/status"),
                                 _pointer("proposals", path + "/reason")))
        summary = {"episode_id": episode["episode_id"], "status": status, "reason": reason,
                   "claims": claims, "uncertainty": [
                       "angles_inferred_from_video_and_model",
                       "consequences_predicted_with_the_model",
                       "actions_evaluated_individually",
                   ]}
        summary["text"] = {lang: render_explanation(summary, lang) for lang in LANGUAGES}
        explained.append(summary)
    if explained:
        text = {lang: "\n\n".join(episode["text"][lang] for episode in explained) for lang in LANGUAGES}
    else:
        text = {"en": "No supported episode supplied an eligible correction target.",
                "pl": "Brakuje epizodu z wystarczającymi danymi do określenia celu korekty."}
    return make_record(
        "explanation", protocol, identities=proposals["identities"], timing=proposals["timing"],
        sources={**proposals["sources"], "proposals": semantic_hash(proposals)},
        units={"angles": "deg", "time": "s", "score": "dimensionless"},
        payload={"episodes": explained, "text": text, "criterion_exclusions": proposals["payload"].get(
            "criteria", {}).get("payload", {}).get("excluded", [])},
        status="ok" if explained else "withheld", reasons=[] if explained else ["no_explained_episodes"],
    )
