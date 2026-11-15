"""Build bilingual S4 feedback from the saved model results and time map."""

import argparse
import json
import math
from collections import Counter
from pathlib import Path

from .data_audit import digest
from .experiment_manifest import semantic_hash
from .explanation_evidence import matched_angles, native_effect, pointer_value, same_number
from .s3_alignment import METHODS
from .s3_protocol import read_json, write_json
from .s3_records import validate_record

REVISION = "coaching-s4-2"
LANGUAGES = ("pl", "en")
SOURCE_CHAIN = {
    "paired": {"alignment": "alignment", "query_interpretation": "interpretation-query",
               "reference_interpretation": "interpretation-reference"},
    "deviations": {"paired": "paired", "alignment": "alignment"},
    "criteria": {"deviations": "deviations", "interpretation": "interpretation-query",
                 "paired": "paired", "alignment": "alignment"},
    "proposals": {"criteria": "criteria", "interpretation": "interpretation-query",
                  "paired": "paired", "deviations": "deviations", "alignment": "alignment"},
}
NO_CUE = {
    "alignment_unavailable": (
        "Nie udało się dopasować tych samych fragmentów ruchu w obu nagraniach na tyle dobrze, by podać wskazówkę.",
        "The comparison could not match the same parts of the movement closely enough to offer a cue."),
    "no_qualifying_interval": (
        "Porównanie nie wykazało różnicy w pracy kolana wystarczająco dużej i trwałej, by zaproponować zmianę.",
        "The comparison found no difference in knee bend large and sustained enough to suggest a change."),
    "insufficient_improvement": (
        "Sprawdzone zmiany nie poprawiły porównania ze wzorcem na tyle, by podać wskazówkę.",
        "The tested adjustments did not improve the comparison enough to offer a cue."),
    "model_checks": (
        "Sprawdzone zmiany nie przeszły kontroli zakresu lub płynności ruchu w modelu.",
        "The tested changes failed the model's movement range or continuity checks."),
    "insufficient_support": (
        "Z nagrań nie udało się uzyskać wystarczająco pewnego pomiaru pracy kolan lub sąsiednich klatek.",
        "The recordings did not provide enough usable estimates of knee bend or nearby frames."),
    "unverified_evidence": (
        "Nie udało się zweryfikować zapisanych danych potrzebnych do podania wskazówki.",
        "The saved evidence required for a cue could not be verified."),
    "search_incomplete": (
        "Analiza zakończyła sprawdzanie zmian przed uzyskaniem wyniku.",
        "The analysis reached its search limit before it could establish a result."),
    "processing_error": (
        "Analizę tego wariantu przerwał błąd przetwarzania.",
        "A processing error interrupted analysis for this variant."),
}
SCOPE = (
    "Wskazówka dotyczy tego fragmentu i wzorca. Kontrole modelu oceniają symulowany ruch w granicach modelu. Z samego porównania nie da się ocenić poprawności techniki.",
    "The cue applies to this interval and reference. The checks assess simulated motion within the model. The comparison alone cannot establish correct technique.",
)
PHASES = {
    "bottom": ("W pobliżu najniższej pozycji w przysiadzie", "Near the bottom of the squat"),
    "descent": ("Podczas opuszczania się do przysiadu", "As you lower into the squat"),
    "ascent": ("Podczas wstawania z przysiadu", "As you rise from the squat"),
    "early_ascent": ("Na początku wstawania z przysiadu", "Early in the rise from the squat"),
    "late_ascent": ("W drugiej połowie wstawania z przysiadu", "In the second half of the rise"),
}
REVIEW_ERRORS = (KeyError, IndexError, TypeError, ValueError, ArithmeticError)


def localized(values):
    return dict(zip(LANGUAGES, values, strict=True))


def selected_interval(episode, records, hashes):
    """Derive what to say and where to show it from the same selected proposal."""
    criterion = episode["criterion"]
    source = {**records, "interpretation": records["interpretation-query"],
              "reference_interpretation": records["interpretation-reference"]}
    frames, times, parameter, observed, reference = matched_angles(episode, source)
    peaks, predicted, score_before, score_after = native_effect(episode, frames, times, parameter)
    side, measure = parameter.split("_", 1)
    if side not in ("left", "right") or measure not in ("knee_flexion", "knee_shape_angle"):
        raise ValueError("unsupported coaching parameter")
    coordinate = "knee_angle_" + side[0]
    if set(peaks) != {coordinate}:
        raise ValueError("no independently attributable knee change")
    policy = records["criteria"]["payload"]["policy"]
    eligible = records["criteria"]["payload"]["eligible"]
    proposals = records["proposals"]["payload"]["episodes"]
    alternatives = episode["alternatives"]
    alternative_id = episode["selected_alternative_id"]
    chosen_index, = [i for i, a in enumerate(alternatives) if a["alternative_id"] == alternative_id]
    baseline_index, = [i for i, a in enumerate(alternatives)
                       if not a["amplitudes_deg"] and a["status"] == "evaluated"]
    chosen = alternatives[chosen_index]
    rank = episode["rank"]
    if (type(rank) is not int or rank < 1 or any(
            other is not episode and other["status"] == "selected" and other["rank"] == rank
            for other in proposals)
            or episode["combination_status"] != "evaluated_independently" or not episode["rank_reason"]
            or not same_number(score_before - score_after, episode["improvement"])
            or score_before - score_after <= policy["improvement_margin"]):
        raise ValueError("unverified selection")
    if (not math.isfinite(predicted) or abs(predicted - observed) <= 1e-8
            or (peaks[coordinate] > 0) != (predicted > observed)
            or not all(row["constraints"]["passes"] for row in chosen["frames"])):
        raise ValueError("model motion does not support the stated direction")
    affected = [row for row in chosen["frames"] if not row["context"]]
    if not all(same_number(row["semantic_before"][parameter], angle)
               for row, angle in zip(affected, criterion["query_deg"], strict=True)):
        raise ValueError("model baseline differs from observed angles")
    criterion_index, = [i for i, candidate in enumerate(eligible) if candidate == criterion]
    deviations = records["deviations"]["payload"]
    deviation_index, = [i for i, item in enumerate(deviations["episodes"])
                        if item["episode_id"] == episode["episode_id"]]
    deviation = deviations["episodes"][deviation_index]
    paired = records["paired"]
    timing = paired["timing"]
    first_row = timing["query"]["frame_indices"].index(frames[0])
    mapping = paired["payload"]["mapping"][first_row:first_row + len(frames)]
    reference_times = [row["reference_timestamp_s"] for row in mapping]
    for row, reference_time in zip(mapping, reference_times, strict=True):
        bracket = row["reference_bracket"]
        start, end = (timing["reference"]["timestamps_s"][bracket[key]] for key in ("left", "right"))
        weight = bracket["right_weight"]
        if not 0 <= weight <= 1 or not same_number(reference_time, start + (end - start) * weight):
            raise ValueError("reference time differs from the compared video frames")
    if (deviation["reference_matches"] != mapping or deviation["frame_indices"] != frames
            or [row["query_frame"] for row in mapping] != frames
            or [row["query_timestamp_s"] for row in mapping] != times):
        raise ValueError("saved replay differs from the assessed interval")
    deepest = deviations.get("deepest_supported_query_row")
    end_row = first_row + len(frames) - 1
    implied = ("descent" if end_row < deepest else "ascent" if first_row > deepest else "bottom"
               ) if type(deepest) is int and 0 <= deepest < len(timing["query"]["frame_indices"]) else None
    phase = implied if implied == criterion.get("phase") == deviation.get("phase") else None
    anchor = deepest - first_row if phase == "bottom" else len(frames) // 2
    query_times = timing["query"]["timestamps_s"]
    phase_detail = phase
    if phase == "ascent":
        halfway = (query_times[deepest] + query_times[-1]) / 2
        if times[0] >= halfway:
            phase_detail = "late_ascent"
        elif times[-1] <= halfway:
            phase_detail = "early_ascent"
    elapsed = [time - timing["query"]["timestamps_s"][0] for time in (times[0], times[-1])]
    closer = abs(predicted - reference) < abs(observed - reference) - 1e-9
    episode_path = f"/payload/episodes/{proposals.index(episode)}"
    selected_path = f"{episode_path}/alternatives/{chosen_index}"
    pointers = [
        ("alignment", "/payload/path"), ("paired", f"/payload/mapping/{first_row}"),
        ("deviations", f"/payload/episodes/{deviation_index}"),
        ("criteria", f"/payload/eligible/{criterion_index}"),
        ("interpretation-query", "/payload/parameters/" + parameter),
        ("interpretation-reference", "/payload/parameters/" + parameter),
        ("proposals", selected_path + "/frames"),
        ("proposals", selected_path + "/continuity"),
        ("proposals", selected_path + "/objective"),
        ("proposals", f"{episode_path}/alternatives/{baseline_index}/objective"),
        ("proposals", episode_path + "/rank_reason"),
    ]
    evidence = [{"source": name, "pointer": pointer, "semantic_sha256": hashes[name]}
                for name, pointer in pointers]
    if any(pointer_value(records, pointer) is None for pointer in evidence):
        raise ValueError("evidence reference points to an unavailable value")
    direction = "more" if predicted > observed else "less"
    result = {
        "episode_id": episode["episode_id"], "proposal_id": alternative_id, "rank": rank,
        "side": side, "direction": direction, "phase": phase, "phase_detail": phase_detail, "parameter": parameter,
        "interval": {"query_elapsed_s": elapsed, "anchor_query_s": times[anchor],
                     "anchor_reference_s": reference_times[anchor],
                     "query_s": times, "reference_s": reference_times, "frames": frames},
        "measurements": {"recording_deg": observed, "reference_deg": reference,
                         "simulated_deg": predicted, "native_peak_deg": peaks[coordinate],
                         "closer": closer, "objective_before": score_before,
                         "objective_after": score_after, "selection_reason": episode["rank_reason"]},
        "evidence": evidence,
    }
    result["text"] = cue_text(result)
    return result


def cue_lines(item):
    side, direction, phase = (item[key] for key in ("side", "direction", "phase"))
    polish = "lewe" if side == "left" else "prawe"
    pl_phase, en_phase = PHASES.get(item.get("phase_detail", phase), ("", ""))
    if phase == "ascent" and direction == "more":
        pl_action = f"spróbuj utrzymać {polish} kolano nieco bardziej zgięte"
        en_action = f"try keeping your {side} knee slightly more bent"
    else:
        amount = "mocniej" if direction == "more" else "mniej"
        pl_action = f"spróbuj zginać {polish} kolano trochę {amount}"
        en_action = f"try bending your {side} knee a little {direction}"
    return (f"{pl_phase} {pl_action}.".strip().capitalize(),
            (f"{en_phase}, {en_action}." if en_phase else f"{en_action}.").capitalize())


def cue_text(item):
    side = item["side"]
    polish = "lewe" if side == "left" else "prawe"
    pl_cue, en_cue = cue_lines(item)
    numbers = item["measurements"]
    comparison = numbers["recording_deg"] - numbers["reference_deg"]
    pl_compare = "bardziej zgięte" if comparison > 0 else "mniej zgięte"
    en_compare = "more bent" if comparison > 0 else "less bent"
    if abs(comparison) <= 1e-9:
        reason = ("Średnie zgięcie w obu nagraniach było podobne.",
                  "The estimated average bend was similar in both recordings.")
    else:
        reason = (f"W tym fragmencie model oszacował, że {polish} kolano było {pl_compare} niż we wzorcu.",
                  f"In this interval, the model estimated your {side} knee was {en_compare} than in the reference.")
    comparison_reason = (
        ("Po symulowanej zmianie średnie zgięcie jest bliższe wzorcowi.",
         "The simulated change brought the average bend closer to the reference.") if numbers["closer"] else
        ("Symulacja poprawiła łączny wynik modelu, który uwzględnia kilka kryteriów.",
         "The simulation improved the overall model score, which combines several criteria.")
    )
    return localized((
        {"cue": pl_cue, "reason": f"{reason[0]} {comparison_reason[0]}"},
        {"cue": en_cue, "reason": f"{reason[1]} {comparison_reason[1]}"},
    ))


def no_cue_status(outcome, records, reasons):
    if outcome["status"] == "failed":
        return "processing_error"
    alignment = records.get("alignment")
    if alignment and alignment["status"] != "ok":
        return "alignment_unavailable"
    if not alignment and any(reason.startswith("unverified:") for reason in reasons):
        return "unverified_evidence"
    if not alignment and outcome["status"] in ("withheld", "unavailable"):
        return "alignment_unavailable"
    if any(records.get(f"interpretation-{role}", {}).get("status") not in (None, "ok")
           for role in ("query", "reference")):
        return "insufficient_support"
    if any(reason.startswith("unverified:") for reason in reasons):
        return "unverified_evidence"
    proposals = records.get("proposals")
    if not proposals:
        return "unverified_evidence"
    dispositions = {e["reason"] for e in proposals["payload"]["episodes"]}
    if "native_evaluation_budget_exhausted" in dispositions:
        return "search_incomplete"
    if "no_change_or_improvement_below_margin" in dispositions:
        return "insufficient_improvement"
    if "all_nonzero_changes_rejected" in dispositions:
        return "model_checks"
    coverage = records["deviations"]["payload"]["valid_pairs_by_parameter"]
    if dispositions or not any(count for name, count in coverage.items() if "_knee_" in name):
        return "insufficient_support"
    if records["criteria"]["payload"]["excluded"]:
        return "unverified_evidence"
    return "no_qualifying_interval"


def build_coaching(outcome, records, protocol_sha256):
    hashes = {name: semantic_hash(value) for name, value in records.items()}
    reasons = list(outcome["reasons"])
    items = []
    if outcome["status"] == "ok":
        if "alignment" in records and records["alignment"]["status"] != "ok":
            return coaching_result(outcome, protocol_sha256, hashes, reasons, [], records)
        for dependent, sources in SOURCE_CHAIN.items():
            record = records.get(dependent)
            if not record or any(source not in hashes or record["sources"].get(key) != hashes[source]
                                 for key, source in sources.items()):
                reasons.append(f"unverified:source_chain:{dependent}")
        if not reasons and records["alignment"]["status"] == "ok":
            proposals = records["proposals"]["payload"]["episodes"]
            for episode in proposals:
                if episode["status"] != "selected":
                    continue
                try:
                    items.append(selected_interval(episode, records, hashes))
                except REVIEW_ERRORS as exc:
                    reasons.append(f"unverified:{episode['episode_id']}:{exc}")
            items.sort(key=lambda item: item["rank"])
    return coaching_result(outcome, protocol_sha256, hashes, reasons, items, records)


def coaching_result(outcome, protocol_sha256, hashes, reasons, items, records):
    status = "selected" if items else no_cue_status(outcome, records, reasons)
    counts = Counter(e["reason"] for e in records.get("proposals", {}).get("payload", {}).get("episodes", [])
                     if e["status"] != "selected")
    return {
        "schema_version": 1, "revision": REVISION, "protocol_sha256": protocol_sha256,
        "case_id": outcome["case_id"], "reference_case_id": outcome["reference_case_id"],
        "variant": {key: outcome[key] for key in ("route", "model", "method")},
        "status": status, "text": None if items else localized(NO_CUE[status]), "scope": localized(SCOPE),
        "primary_episode_id": items[0]["episode_id"] if items else None,
        "episodes": items, "diagnostics": {"reasons": reasons, "other_episodes": dict(counts)},
        "sources": hashes,
    }


def feedback_path(directory, outcome):
    import re

    case = outcome["case_id"]
    route, model, method = (outcome[key] for key in ("route", "model", "method"))
    if (not re.fullmatch(r"[A-Za-z0-9_-]+", case) or route not in ("P1", "P2")
            or model not in ("K1", "K2") or method not in METHODS):
        raise ValueError("Invalid feedback case or variant")
    return Path(directory) / case / f"{route}-{model}-{method}.json"


def save_feedback(run_directory, output, case_ids=None):
    from .viewer import S3_RECORDS, safe_path

    run, output = Path(run_directory).resolve(), Path(output).resolve()
    if "papers" in (part.lower() for part in output.parts) or output.is_relative_to(run):
        raise ValueError("Feedback output must be separate from its source run")
    roots = (run,)
    summary, protocol = (read_json(safe_path(run / name, roots))
                         for name in ("summary.json", "protocol.json"))
    protocol_hash = semantic_hash(protocol)
    if summary.get("kind") != "s3-run" or summary.get("protocol_sha256") != protocol_hash:
        raise ValueError("A matching S3 run and protocol are required")
    statuses = Counter()
    outcomes = [c for c in summary["cases"] if not case_ids or c["case_id"] in case_ids]
    if not outcomes or (case_ids and {c["case_id"] for c in outcomes} != set(case_ids)):
        raise ValueError("No S3 outcomes for one or more requested feedback cases")
    for outcome in outcomes:
        records, errors = {}, []
        for key, path in outcome["artifacts"].items():
            try:
                source = safe_path(path, roots)
                if digest(source) != outcome["checksums"].get(path):
                    raise ValueError("record checksum differs")
                records[key] = validate_record(read_json(source), kind=S3_RECORDS[key],
                                               protocol_sha256=protocol_hash)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(f"unverified:{key}:{exc}")
        record = build_coaching({**outcome, "reasons": [*outcome["reasons"], *errors]},
                                records, protocol_hash)
        path = feedback_path(output, outcome)
        if not path.resolve().is_relative_to(output) or "papers" in (part.lower() for part in path.resolve().parts):
            raise ValueError("Reserved feedback path")
        write_json(path, record)
        statuses[record["status"]] += 1
    return dict(statuses)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="motion-bulbulation build-coaching", description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/poc/runs/s4"))
    parser.add_argument("--case", action="append")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(save_feedback(args.run_dir, args.output_dir, args.case)))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    return 0
