"""Describe only the claims supported by recorded S3 proposal evidence."""

import math
import statistics

from .experiment_manifest import semantic_hash
from .s3_records import make_record, validate_record

LANGUAGES = ("en", "pl")
RENDERING_REVISION = "video-coaching-2"
KNEE_SIDES = {
    "knee_angle_l": ("left", "lewego"),
    "knee_angle_r": ("right", "prawego"),
}
SCOPE_NOTE = {
    "en": "Angles and effects are model estimates. Each suggestion is evaluated separately against this reference recording.",
    "pl": "Kąty i efekty są szacunkami z modelu. Każdą wskazówkę oceniono osobno względem tego nagrania wzorcowego.",
}
NO_EPISODES = {
    "en": "No adjustment to suggest. The analyzed frames did not yield an eligible interval for correction.",
    "pl": "Brak wskazówki do korekty. W analizowanych klatkach nie znaleziono przedziału spełniającego kryteria.",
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
        "No suggestion. There are too few usable frames to check how the change would start and end.",
        "Brak wskazówki. Za mało klatek, by sprawdzić początek i koniec planowanej zmiany.",
    ),
    "target_support_or_boundary_context_missing": (
        "No suggestion. The angle could not be estimated reliably throughout the interval and its neighboring frames.",
        "Brak wskazówki. Kąta nie dało się wiarygodnie oszacować w całym przedziale i w sąsiednich klatkach.",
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
        "The same adjustment is covered by a higher-ranked suggestion.",
        "Tę samą zmianę opisuje wskazówka wyświetlona wyżej.",
    ),
    "overlapping_interval": (
        "A higher-ranked suggestion covers this part of the movement.",
        "Ten fragment ruchu obejmuje wskazówka wyświetlona wyżej.",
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
        "observation_sha256": identity["observation_sha256"], "time_basis": "repetition_elapsed",
        "elapsed_s": [time - timing["timestamps_s"][0] for time in times],
        "phase": criterion.get("phase"),
    }, _pointer("proposals", f"/identities/{role}"),
        _pointer("proposals", f"/timing/{role}"),
        _pointer("proposals", path + "/criterion/frame_indices"),
        _pointer("proposals", path + "/criterion/timestamps_s"))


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
    if (any(type(value) not in (int, float) or not math.isfinite(value) for value in effect)
            or len(effect) != len(criterion.get("reference_deg", []))):
        return []
    if not selected.get("amplitudes_deg"):
        return []
    peak_changes = {}
    for name in selected["amplitudes_deg"]:
        values = [row.get("delta_rad", {}).get(name, 0.0) for row in frames]
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in values):
            return []
        peak_changes[name] = math.degrees(max(values, key=abs))
        if (not peak_changes[name]
                or math.copysign(1, peak_changes[name]) != math.copysign(1, selected["amplitudes_deg"][name])):
            return []
    claims = [
        _claim("proposed_change", {"peak_native_changes_deg": peak_changes, "parameter": parameter},
               _pointer("proposals", location + "/frames"),
               _pointer("proposals", path + "/selected_alternative_id")),
        _claim("predicted_effect", {"parameter": parameter, "after_mean_deg": statistics.mean(effect),
                                    "reference_mean_deg": statistics.mean(criterion["reference_deg"])},
               _pointer("proposals", location + "/frames"),
               _pointer("proposals", location + "/continuity"),
               _pointer("proposals", path + "/criterion/reference_deg")),
    ]
    baselines = [(i, item) for i, item in enumerate(alternatives)
                 if item.get("status") == "evaluated" and item.get("amplitudes_deg") == {}]
    if (len(baselines) == 1 and selected.get("objective") and baselines[0][1].get("objective")
            and type(episode.get("rank")) is int and episode.get("improvement") is not None
            and episode.get("rank_reason") and episode.get("combination_status") == "evaluated_independently"):
        baseline_index, baseline = baselines[0]
        before, after = baseline["objective"]["total"], selected["objective"]["total"]
        if not all(math.isfinite(value) for value in (before, after, episode["improvement"])) or (
            not math.isclose(before - after, episode["improvement"], abs_tol=1e-9) or before <= after
        ):
            return []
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
    sides = {"left": "lewego", "right": "prawego"}
    side = name.split("_")[0]
    if side in sides and name.endswith(("_knee_shape_angle", "_knee_flexion")):
        return f"{side}-knee bend" if language == "en" else f"zgięcie {sides[side]} kolana"
    return name.replace("_", " ")


def _number(value: float, language: str, digits: int = 1) -> str:
    result = f"{value:.{digits}f}"
    return result if language == "en" else result.replace(".", ",")


def _action(coordinate: str, peak: float, language: str) -> str:
    side = KNEE_SIDES.get(coordinate)
    if side is None:
        return ""
    amount = _number(abs(peak), language)
    if language == "en":
        direction = "increasing" if peak > 0 else "reducing"
        return f"Try {direction} {side[0]}-knee bend gradually by up to {amount}°."
    direction = "zwiększać" if peak > 0 else "zmniejszać"
    return f"Spróbuj stopniowo {direction} zgięcie {side[1]} kolana, maksymalnie o {amount}°."


def render_explanation(episode: dict, language: str) -> str:
    if language not in LANGUAGES:
        raise ValueError("S3 feedback supports Polish and English")
    claims = {claim["kind"]: claim["values"] for claim in episode["claims"]}
    english = language == "en"
    parts = []
    if observation := claims.get("observation"):
        start, end = (observation["elapsed_s"][i] for i in (0, -1))
        start, end = _number(start, language, 2), _number(end, language, 2)
        phrase = {
            "descent": ("as you lower", "podczas schodzenia w dół"),
            "ascent": ("as you rise", "podczas wstawania"),
        }.get(observation.get("phase"))
        time = (f"From {start} to {end} s into the repetition" if english
                else f"Od {start} do {end} s od początku powtórzenia")
        parts.append(f"{time}, {phrase[LANGUAGES.index(language)]}." if phrase else f"{time}.")
    if interpretation := claims.get("interpretation"):
        parameter = _parameter_name(interpretation["parameter"], language)
        query = _number(interpretation["query_mean_deg"], language)
        reference = _number(interpretation["reference_mean_deg"], language)
        parts.append(f"The model estimated an average {parameter} of {query}°, compared with {reference}° in the reference."
                     if english else f"Średnie {parameter} według modelu to {query}°, a we wzorcu {reference}°.")
    if episode["status"] == "selected" and {"proposed_change", "predicted_effect", "selection"}.issubset(claims):
        effect = claims["predicted_effect"]
        for coordinate, peak in claims["proposed_change"]["peak_native_changes_deg"].items():
            if action := _action(coordinate, peak, language):
                parts.append(action)
        predicted = _number(effect["after_mean_deg"], language)
        reference, before = effect.get("reference_mean_deg"), claims.get("interpretation", {}).get("query_mean_deg")
        closer = (reference is not None and before is not None
                  and abs(effect["after_mean_deg"] - reference) < abs(before - reference) - 1e-9)
        if closer:
            parts.append(f"With this adjustment, the model predicts an average of {predicted}°, closer to the reference."
                         if english else f"Po tej zmianie model przewiduje średnio {predicted}°, czyli bliżej wzorca.")
        else:
            parts.append(f"The predicted average is {predicted}°. The model gave this change a better overall score."
                         if english else f"Przewidywana średnia to {predicted}°. Model lepiej ocenił ten ruch w porównaniu ze wzorcem.")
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
            if (len(selected) == 3
                    and set(selected[0]["values"]["peak_native_changes_deg"]).issubset(KNEE_SIDES)):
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
        text = dict(NO_EPISODES)
    return make_record(
        "explanation", protocol, identities=proposals["identities"], timing=proposals["timing"],
        sources={**proposals["sources"], "proposals": semantic_hash(proposals)},
        units={"angles": "deg", "time": "s", "score": "dimensionless"},
        payload={"episodes": explained, "text": text, "scope_note": SCOPE_NOTE,
                 "rendering_revision": RENDERING_REVISION, "criterion_exclusions": proposals["payload"].get(
            "criteria", {}).get("payload", {}).get("excluded", [])},
        status="ok" if explained else "withheld", reasons=[] if explained else ["no_explained_episodes"],
    )
