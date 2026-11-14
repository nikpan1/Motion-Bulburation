"""Audit saved S3 feedback against matched observations and native-model effects."""

import argparse
from collections import Counter
import math
from pathlib import Path
import re
from statistics import mean

from .data_audit import digest
from .experiment_manifest import semantic_hash
from .s3_protocol import RUN_ROOT, load_s3_protocol, output_directory, read_json, write_json
from .s3_records import load_record

SOURCE_STAGES = {
    "proposals": "proposals", "criteria": "criteria", "interpretation": "interpretation-query",
    "reference_interpretation": "interpretation-reference", "paired": "paired",
    "alignment": "alignment", "deviations": "deviations",
}
LANGUAGES = ("en", "pl")
REGEX = {
    "en": {
        "time": r"From (\d+\.\d{2}) to (\d+\.\d{2}) s into the repetition",
        "action": r"Try (increasing|reducing) (left|right)-knee bend gradually by up to (\d+\.\d)°\.",
        "direction": {"increasing": 1, "reducing": -1}, "side": {"left": "l", "right": "r"},
        "closer": "closer to the reference", "predict": ("model predicts", "predicted average"),
        "limit": ("model estimates", "separately", "reference recording"),
        "phases": {"descent": "as you lower", "ascent": "as you rise"},
        "observed": "model estimated", "compared": "in the reference",
        "reason": {
            "overlapping_interval": "higher-ranked", "duplicate_change": "same adjustment",
            "target_support_or_boundary_context_missing": "estimated reliably",
            "original_boundary_context_missing": "too few usable frames",
            "no_change_or_improvement_below_margin": "improved the score enough",
            "native_evaluation_budget_exhausted": "evaluation limit",
            "unsupported_episode_replay": "could not be reproduced",
            "all_nonzero_changes_rejected": "model or continuity checks",
            "invalid_no_change_baseline": "could not be verified",
            "no_supported_coordinate_groups": "supported coordinate group",
            "incomplete_selected_evidence": "evidence is incomplete",
        },
        "empty": ("no adjustment", "eligible interval"),
    },
    "pl": {
        "time": r"Od (\d+,\d{2}) do (\d+,\d{2}) s od początku powtórzenia",
        "action": r"Spróbuj stopniowo (zwiększać|zmniejszać) zgięcie (lewego|prawego) kolana, maksymalnie o (\d+,\d)°\.",
        "direction": {"zwiększać": 1, "zmniejszać": -1}, "side": {"lewego": "l", "prawego": "r"},
        "closer": "bliżej wzorca", "predict": ("model przewiduje", "przewidywana średnia"),
        "limit": ("szacunkami z modelu", "osobno", "nagrania wzorcowego"),
        "phases": {"descent": "podczas schodzenia w dół", "ascent": "podczas wstawania"},
        "observed": "według modelu", "compared": "we wzorcu",
        "reason": {
            "overlapping_interval": "ten fragment ruchu", "duplicate_change": "tę samą zmianę",
            "target_support_or_boundary_context_missing": "wiarygodnie oszacować",
            "original_boundary_context_missing": "za mało klatek",
            "no_change_or_improvement_below_margin": "nie poprawiła wyniku",
            "native_evaluation_budget_exhausted": "limit ocen",
            "unsupported_episode_replay": "nie udało się odtworzyć",
            "all_nonzero_changes_rejected": "kontroli modelu lub ciągłości",
            "invalid_no_change_baseline": "nie udało się zweryfikować",
            "no_supported_coordinate_groups": "brakuje obsługiwanej grupy",
            "incomplete_selected_evidence": "dane są niepełne",
        },
        "empty": ("brak wskazówki", "przedziału spełniającego kryteria"),
    },
}
ANGLE = re.compile(r"(-?\d+[.,]\d)°")


def _same(left, right) -> bool:
    return (type(left) in (int, float) and type(right) in (int, float)
            and math.isclose(left, right, rel_tol=0, abs_tol=1e-8))


def _pointer_value(records, evidence):
    node = records[evidence["source"]]
    path = evidence["pointer"]
    if not path.startswith("/"):
        raise ValueError("JSON Pointer must start with a slash")
    for token in path.split("/")[1:]:
        token = token.replace("~1", "/").replace("~0", "~")
        node = node[int(token)] if isinstance(node, list) else node[token]
    return node


def _source_values(proposal, records):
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
        if not (_same(raw, p["rows"][index]["query"]) and _same(target, p["rows"][index]["reference"])):
            raise ValueError("Matched observation or reference interpolation differs")
        measured.append(raw)
        standard.append(target)
    if (len(criterion["query_deg"]) != len(measured) or len(criterion["reference_deg"]) != len(standard)
            or not all(_same(a, b) for a, b in zip(criterion["query_deg"], measured))
            or not all(_same(a, b) for a, b in zip(criterion["reference_deg"], standard))):
        raise ValueError("Criterion angle series differs from verified source angles")
    return frames, times, parameter, mean(measured), mean(standard)


def _native_effect(proposal, frames, times, parameter):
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


def _format_matches(found: str, expected: float, precision: int) -> bool:
    # Compare to source values at the display's declared precision.
    return abs(float(found.replace(",", ".")) - expected) <= 0.5 * 10 ** (-precision) + 1e-9


def _language_checks(text, scope, status, reason, phase, times, parameter, observed, reference,
                     peaks, predicted, language):
    rules = REGEX[language]
    lowered = text.lower()
    stamp = re.search(rules["time"], text)
    angles = ANGLE.findall(text)
    expected_angles = [observed, reference, *(abs(value) for value in peaks.values())]
    selected = status == "selected"
    if selected:
        expected_angles.append(predicted)
    actions = re.findall(rules["action"], text)
    directions = {"knee_angle_" + rules["side"][side]: rules["direction"][direction]
                  * float(amount.replace(",", ".")) for direction, side, amount in actions}
    moving_closer = selected and abs(predicted - reference) < abs(observed - reference) - 1e-9
    target_side = parameter.split("_")[0]
    side_word = target_side if language == "en" else {"left": "lewego", "right": "prawego"}.get(target_side)
    phase_words = rules["phases"]
    return {
        "video_interval": (bool(stamp) and _format_matches(stamp[1], times[0], 2)
                           and _format_matches(stamp[2], times[-1], 2)),
        "movement_phase": all((words in lowered) == (phase == name) for name, words in phase_words.items()),
        "observed_and_reference": (rules["observed"] in lowered and rules["compared"] in lowered
                                   and bool(side_word and side_word in lowered)),
        "angular_values": (len(angles) == len(expected_angles)
                           and all(_format_matches(a, b, 1) for a, b in zip(angles, expected_angles))),
        "action_direction_amount_side": (len(actions) == len(peaks) and directions.keys() == peaks.keys()
                                         and all(_format_matches(str(directions[k]), peaks[k], 1) for k in peaks)),
        "disposition_reason": selected or rules["reason"].get(reason, "\0") in lowered,
        "predicted_why": ((not selected or any(fragment in lowered for fragment in rules["predict"]))
                          and (rules["closer"] in lowered) == moving_closer),
        "scope": all(fragment in scope.lower() for fragment in rules["limit"]),
    }


def audit_explanation(explanation: dict, records: dict) -> dict:
    """Audit each claim and both texts directly from stored source artifacts."""
    checks, failures, statuses, reasons = Counter(), [], Counter(), Counter()
    episodes = []

    def check(name, valid, episode_id=None, language=None):
        checks[name] += 1
        if not valid:
            failures.append({"check": name, "episode_id": episode_id, "language": language})

    for name, record in records.items():
        if name != "reference_interpretation" or name in explanation["sources"]:
            check("source_hashes", explanation["sources"].get(name) == semantic_hash(record))
    check("reference_interpretation_chain", records["paired"]["sources"]["reference_interpretation"]
          == semantic_hash(records["reference_interpretation"]))
    payload = explanation["payload"]
    check("rendering_revision", payload.get("rendering_revision") == "video-coaching-2")
    scope = payload.get("scope_note", {})
    proposals = records["proposals"]["payload"]["episodes"]
    check("episode_count", len(payload["episodes"]) == len(proposals))
    for item, proposal in zip(payload["episodes"], proposals):
        episode_id, status, reason = item["episode_id"], item["status"], item["reason"]
        statuses[status] += 1
        reasons[reason] += 1
        check("episode_identity_and_status", (episode_id, status, reason)
              == (proposal["episode_id"], proposal["status"], proposal["reason"]), episode_id)
        claims = {claim["kind"]: claim["values"] for claim in item["claims"]}
        check("unique_claim_kinds", len(claims) == len(item["claims"]), episode_id)
        for claim in item["claims"]:
            check("claim_has_evidence", bool(claim["evidence"]), episode_id)
            for evidence in claim["evidence"]:
                try:
                    resolvable = _pointer_value(records, evidence) is not None
                except (KeyError, IndexError, ValueError, TypeError):
                    resolvable = False
                check("claim_pointer", resolvable, episode_id)
        try:
            frames, times, parameter, observed, reference = _source_values(proposal, records)
            peaks, predicted = {}, None
            motion = claims["observation"]
            match = claims["interpretation"]
            phase = proposal["criterion"]["phase"]
            start = records["paired"]["timing"]["query"]["timestamps_s"][0]
            elapsed = [time - start for time in times]
            check("original_interval", motion["frame_indices"] == frames and motion["timestamps_s"] == times
                  and motion["time_basis"] == "repetition_elapsed" and motion["phase"] == phase
                  and len(motion["elapsed_s"]) == len(elapsed)
                  and all(_same(a, b) for a, b in zip(motion["elapsed_s"], elapsed)), episode_id)
            check("matched_angles", match["parameter"] == parameter and _same(match["query_mean_deg"], observed)
                  and _same(match["reference_mean_deg"], reference), episode_id)
            target = claims["target_criterion"]
            criterion, policy = records["criteria"]["payload"]["eligible"], records["criteria"]["payload"]["policy"]
            check("target_criterion", target["parameter"] == parameter
                  and any(candidate == proposal["criterion"] for candidate in criterion)
                  and target["criterion_id"] == proposal["criterion"]["criterion_id"]
                  and _same(target["improvement_margin"], policy["improvement_margin"]), episode_id)
            if status == "selected":
                peaks, predicted, before, after = _native_effect(proposal, frames, times, parameter)
                actual_peaks = claims["proposed_change"]["peak_native_changes_deg"]
                effect = claims["predicted_effect"]
                coordinate_tolerance = math.degrees(records["proposals"]["payload"]["search_policy"]["coordinate_tolerance"])
                check("native_change", actual_peaks.keys() == peaks.keys()
                      and all(math.isclose(actual_peaks[k], value, rel_tol=0, abs_tol=coordinate_tolerance)
                              for k, value in peaks.items()), episode_id)
                check("model_effect", _same(effect["after_mean_deg"], predicted)
                      and _same(effect["reference_mean_deg"], reference), episode_id)
                selection = claims["selection"]
                check("selection_reason", _same(selection["before_total"], before)
                      and _same(selection["after_total"], after) and _same(selection["improvement"], before - after)
                      and before - after > policy["improvement_margin"]
                      and selection["rank"] == proposal["rank"]
                      and selection["status"] == "evaluated_independently", episode_id)
            else:
                check("no_unselected_action_claim", not {"proposed_change", "predicted_effect", "selection"}
                      .intersection(claims) and claims["disposition"] == {"status": status, "reason": reason}, episode_id)
            for language in LANGUAGES:
                parsed = _language_checks(item["text"][language], scope.get(language, ""), status,
                                          reason, phase, elapsed, parameter, observed, reference, peaks,
                                          predicted, language)
                for name, result in parsed.items():
                    check(name, result, episode_id, language)
            episodes.append({"episode_id": episode_id, "status": status, "reason": reason,
                             "parameter": parameter, "phase": phase, "text": item["text"],
                             "word_counts": {language: len(text.split()) for language, text in item["text"].items()}})
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            failures.append({"episode_id": episode_id, "check": "underlying_evidence", "detail": str(exc)})
    for language in LANGUAGES:
        summary = payload["text"].get(language, "")
        if payload["episodes"]:
            check("bundle_text", summary == "\n\n".join(item["text"][language] for item in payload["episodes"]),
                  language=language)
        else:
            check("empty_bundle", all(fragment in summary.lower() for fragment in REGEX[language]["empty"]),
                  language=language)
            check("scope", all(fragment in scope.get(language, "").lower()
                  for fragment in REGEX[language]["limit"]), language=language)
    return {"checks": dict(checks), "failures": failures, "dispositions": dict(statuses),
            "reasons": dict(reasons), "episodes": episodes}


def audit_run(directory: Path, *, rerender=False) -> dict:
    from .explanation import build_explanations

    directory = output_directory(directory)
    protocol = load_s3_protocol(directory / "protocol.json")
    summary = read_json(directory / "summary.json")
    protocol_hash = semantic_hash(protocol)
    if summary["protocol_sha256"] != protocol_hash:
        raise ValueError("Explanation audit run and protocol hashes differ")
    totals, dispositions, reasons, states = Counter(), Counter(), Counter(), Counter()
    details, failures = [], []
    for case in summary["cases"]:
        identity = {name: case[name] for name in ("case_id", "route", "model", "method")}
        artifacts = case["artifacts"]
        if "explanation" not in artifacts and (not rerender or "proposals" not in artifacts):
            states["upstream_unavailable"] += 1
            if case["status"] == "ok" or not case["reasons"]:
                failures.append({**identity, "check": "missing_explanation_artifact"})
            details.append({**identity, "status": case["status"], "reasons": case["reasons"]})
            continue

        def load(stage):
            path = Path(artifacts[stage]).resolve()
            if not path.is_relative_to(directory) or digest(path) != case["checksums"][str(path)]:
                raise ValueError(f"Explanation audit artifact path or SHA-256 differs for {stage}")
            return load_record(path, protocol_sha256=protocol_hash)

        records = {name: load(stage) for name, stage in SOURCE_STAGES.items()}
        explanation = build_explanations(records["proposals"], protocol) if rerender else load("explanation")
        result = audit_explanation(explanation, records)
        states["episodes" if result["episodes"] else "no_eligible_episode"] += 1
        totals.update(result["checks"])
        dispositions.update(result["dispositions"])
        reasons.update(result["reasons"])
        failures.extend({**identity, **issue} for issue in result["failures"])
        details.append({**identity, "status": case["status"],
                        "explanation_semantic_sha256": semantic_hash(explanation), **result})
    return {
        "schema_version": 1, "revision": "explanation-content-audit-1", "protocol_sha256": protocol_hash,
        "source_summary_sha256": digest(directory / "summary.json"),
        "text_source": "rerendered_from_frozen_proposal_evidence" if rerender else "saved_explanation_artifacts",
        "conditions": dict(states),
        "checks_executed": dict(totals), "dispositions": dict(dispositions), "reasons": dict(reasons),
        "failures": failures, "cases": details,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=RUN_ROOT / "evaluation")
    parser.add_argument("--output", type=Path, default=RUN_ROOT / "explanation-content-audit.json")
    parser.add_argument("--rerender", action="store_true", help="Render fresh text from saved proposals for this audit")
    args = parser.parse_args(argv)
    output = output_directory(args.output)
    if output.is_relative_to(output_directory(args.run)):
        parser.error("Explanation audit output must be outside its input run directory")
    result = audit_run(args.run, rerender=args.rerender)
    write_json(output, result)
    print(f"{sum(result['checks_executed'].values())} checks, {len(result['failures'])} failures. {output}")
    return int(bool(result["failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
