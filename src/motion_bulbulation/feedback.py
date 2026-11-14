"""Deterministic bilingual feedback from candidate and validation evidence only."""

from copy import deepcopy
import json
import math
from pathlib import Path
from statistics import mean

from .corrections import NUMERICAL_EPSILON_DEG, RULE_ID, SIDES
from .experiment_manifest import semantic_hash

REVISION = "evidence-templates-1"
SIDE_WORDS = {"en": {"left": "Left knee", "right": "Right knee", "all": "Movement"},
              "pl": {"left": "Lewe kolano", "right": "Prawe kolano", "all": "Ruch"}}
REASONS = {
    "insufficient_side_coverage": ("insufficient valid observations for this side", "za mało wiarygodnych obserwacji tej strony"),
    "no_jointly_valid_phase_center": ("no jointly valid deepest-phase center", "brak wiarygodnych obserwacji do wyznaczenia najgłębszej fazy"),
    "deepest_phase_lacks_centered_window": ("the deepest phase lacks a centered original-frame window", "za mało klatek wokół najgłębszej fazy"),
    "query_phase_frame_gap": ("missing original query frames in the deepest phase", "brakujące oryginalne klatki próby w najgłębszej fazie"),
    "query_phase_invalid_observation": ("invalid observations in the deepest query phase", "brak wiarygodnych obserwacji w najgłębszej fazie próby"),
    "reference_phase_invalid_observation": ("invalid reference observations at the matched phase", "brak wiarygodnych obserwacji wzorca w dopasowanej fazie"),
    "reference_phase_invalid_interval": ("an invalid reference interval between matched samples", "brak wiarygodnych obserwacji wzorca między dopasowanymi próbkami"),
    "reference_phase_frame_gap": ("missing original reference frames in the matched interval", "brakujące oryginalne klatki wzorca w dopasowanym przedziale"),
    "reference_time_outside_record": ("the matched time is outside the reference recording", "dopasowany czas wykracza poza nagranie wzorcowe"),
    "baseline_constraint_failure": ("the starting model configuration did not pass its declared constraints", "początkowa konfiguracja modelu nie spełniła zadeklarowanych ograniczeń"),
    "target_coordinate_locked": ("the required model coordinate is locked", "wymagana współrzędna modelu jest zablokowana"),
    "target_outside_unsigned_geometric_angle_range": ("the target is outside the unsigned geometric-angle interval", "cel wykracza poza przedział geometrycznego kąta bez znaku"),
    "target_not_attainable_in_bounded_search": ("the bounded model search did not find the target", "ograniczone przeszukiwanie modelu nie znalazło celu"),
    "ambiguous_native_realization": ("more than one native model realization was found", "znaleziono więcej niż jedną realizację w natywnych współrzędnych modelu"),
    "target_realization_tolerance_exceeded": ("the modeled target exceeded the declared numerical tolerance", "realizacja celu w modelu przekroczyła zadeklarowaną tolerancję numeryczną"),
    "realized_constraint_failure": ("the resulting configuration did not pass the declared model constraints", "wynikowa konfiguracja nie spełniła zadeklarowanych ograniczeń modelu"),
    "unrequested_independent_coordinate_change": ("an additional independent coordinate changed", "zmieniła się dodatkowa niezależna współrzędna"),
    "native_proposal_changed_by_assembly": ("model assembly changed the proposed coordinate", "złożenie modelu zmieniło proponowaną współrzędną"),
    "at_least_one_frame_or_mean_failed": ("at least one frame or the window mean was not confirmed", "nie potwierdzono co najmniej jednej klatki lub średniej okna"),
}
UNSUPPORTED_PL = {"Ground contact": "kontakt z podłożem", "Balance": "równowaga",
    "Dynamics, forces and muscle effort": "dynamika, siły i wysiłek mięśni",
    "Individual anatomical limits": "indywidualne ograniczenia anatomiczne",
    "Clinical safety or exercise correctness": "bezpieczeństwo kliniczne lub poprawność ćwiczenia",
    "Combined application of multiple candidates": "łączne zastosowanie wielu propozycji"}


def _number(value, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be finite numeric evidence")
    return float(value)


def _equal(value, expected: float, label: str, tolerance: float = 1e-8) -> None:
    if not math.isclose(_number(value, label), expected, abs_tol=tolerance, rel_tol=0):
        raise ValueError(f"{label} disagrees with recorded evidence")


def _format(value: float, language: str, digits: int = 1) -> str:
    text = f"{value:.{digits}f}"
    return text.replace(".", ",") if language == "pl" else text


def _verify_bundle(bundle: dict) -> None:
    if bundle.get("schema_version") != 1 or bundle.get("rule_id") != RULE_ID:
        raise ValueError("Unsupported feedback candidate collection")
    if _number(bundle["tolerance_deg"], "collection tolerance") <= 0 or bundle.get("numerical_epsilon_deg") != NUMERICAL_EPSILON_DEG:
        raise ValueError("Candidate tolerance or numerical rule differs from the declared generator")
    candidates = bundle["candidates"]
    if (candidates and bundle.get("status") != "candidates") or (not candidates and bundle.get("status") not in ("withheld", "no_candidate")):
        raise ValueError("Candidate collection status conflicts with its contents")
    if candidates != sorted(candidates, key=lambda c: (-c["magnitude_deg"], SIDES.index(c["side"]))) or [c["rank"] for c in candidates] != list(range(1, len(candidates) + 1)):
        raise ValueError("Candidate ranks are not the original deterministic order")
    if len({c["candidate_id"] for c in candidates}) != len(candidates):
        raise ValueError("Duplicate candidate IDs")
    for candidate in candidates:
        payload = {k: v for k, v in candidate.items() if k not in ("candidate_id", "rank")}
        if candidate["candidate_id"] != semantic_hash(payload)[:24] or candidate.get("rule_id") != RULE_ID or candidate.get("units") != "deg":
            raise ValueError("Candidate identity, rule or units are invalid")
        samples = candidate["evidence"]["samples"]
        phase = candidate["phase"]
        if phase != bundle["phase"] or len(samples) != 5 or len(phase["query_frames"]) != 5 or any(b - a != 1 for a, b in zip(phase["query_frames"], phase["query_frames"][1:])):
            raise ValueError("Feedback requires the unchanged five-original-frame phase")
        if [sample["query_frame"] for sample in samples] != phase["query_frames"]:
            raise ValueError("Candidate sample frames differ from their phase")
        for key in ("query_feature_sha256", "reference_feature_sha256", "alignment_sha256"):
            if candidate["evidence"][key] != bundle[key]:
                raise ValueError("Candidate evidence hash differs from the collection")
        observed = mean(_number(s["query_value_deg"], "query value") for s in samples)
        target = mean(_number(s["reference"]["value_deg"], "reference value") for s in samples)
        _equal(candidate["observed_deg"], observed, "observed mean")
        _equal(candidate["reference_deg"], target, "reference mean")
        _equal(candidate["reference_minus_observed_deg"], target - observed, "signed delta")
        _equal(candidate["magnitude_deg"], abs(target - observed), "delta magnitude")
        if candidate["direction"] != ("increase_flexion" if target > observed else "decrease_flexion"):
            raise ValueError("Candidate direction disagrees with its measured delta")
        tolerance = _number(candidate["tolerance_deg"], "candidate tolerance")
        if tolerance != bundle["tolerance_deg"] or abs(target - observed) <= tolerance + bundle["numerical_epsilon_deg"]:
            raise ValueError("Candidate does not exceed its declared tolerance")


def _verify_validation(bundle: dict, validation: dict) -> dict:
    if validation.get("schema_version") != 1 or validation.get("variant") != "B2" or validation.get("source_candidates_sha256") != semantic_hash(bundle):
        raise ValueError("Validation source candidate hash or variant does not match")
    candidates = bundle["candidates"]
    if validation.get("source_candidate_ids") != [c["candidate_id"] for c in candidates]:
        raise ValueError("Validation candidate IDs or order differ from the source")
    if validation.get("source_status") != bundle["status"] or validation.get("no_candidate_reasons") != bundle["no_candidate_reasons"]:
        raise ValueError("Validation does not preserve the source outcome")
    if any(validation["source_hashes"].get(key) != bundle[key] for key in ("query_feature_sha256", "reference_feature_sha256", "alignment_sha256", "protocol_sha256")):
        raise ValueError("Validation evidence hashes differ from the source")
    results = validation["validation_results"]
    if len(results) != len(candidates) or [v["candidate_id"] for v in results] != [c["candidate_id"] for c in candidates]:
        raise ValueError("Validation results must cover the original candidates once and in order")
    accepted = []
    for candidate, result in zip(candidates, results):
        if result.get("rank") != candidate["rank"] or result.get("side") != candidate["side"] or result.get("status") not in ("accepted", "rejected"):
            raise ValueError("Validation candidate rank, side or status is inconsistent")
        for key, expected in (("observed_mean_deg", candidate["observed_deg"]), ("reference_mean_deg", candidate["reference_deg"]), ("requested_mean_delta_deg", candidate["reference_minus_observed_deg"])):
            _equal(result[key], expected, key)
        frames = result["frames"]
        if [frame["original_frame"] for frame in frames] != candidate["phase"]["query_frames"]:
            raise ValueError("Validation frames differ from the candidate phase")
        if any(frame.get("status") not in ("accepted", "rejected", "unsupported") or not isinstance(frame.get("reason"), str) for frame in frames):
            raise ValueError("Unknown per-frame validation outcome")
        for frame, sample in zip(frames, candidate["evidence"]["samples"]):
            _equal(frame["before_deg"], sample["query_value_deg"], "validation starting angle")
            _equal(frame["requested_delta_deg"], candidate["reference_minus_observed_deg"], "validation requested delta")
            _equal(frame["target_deg"], frame["before_deg"] + frame["requested_delta_deg"], "validation target")
        if result["status"] == "accepted":
            if result.get("reason") != "declared_model_checks_passed" or any(frame["status"] != "accepted" or frame.get("constraints", {}).get("passes") is not True or frame.get("baseline_constraints", {}).get("passes") is not True for frame in frames):
                raise ValueError("Accepted validation contains a failed or unsupported frame")
            tolerance = _number(validation["policy"]["feature_tolerance_deg"], "validation tolerance")
            after = mean(_number(frame["after_deg"], "realized angle") for frame in frames)
            for frame in frames:
                _equal(frame["realized_delta_deg"], frame["after_deg"] - frame["before_deg"], "realized frame delta")
                _equal(frame["after_deg"], frame["target_deg"], "realized frame target", tolerance)
            _equal(result["realized_mean_deg"], after, "realized mean")
            _equal(result["realized_mean_delta_deg"], after - candidate["observed_deg"], "realized mean delta")
            _equal(after - candidate["observed_deg"], candidate["reference_minus_observed_deg"], "realized target", tolerance)
            accepted.append(candidate)
    if validation["candidates"] != accepted:
        raise ValueError("Retained B2 candidates differ from accepted original IDs, ranks or contents")
    if not isinstance(validation.get("unsupported_checks"), list) or any(not isinstance(item, str) for item in validation["unsupported_checks"]):
        raise ValueError("Validation must preserve its unsupported-check declarations")
    return {v["candidate_id"]: v for v in results}


def _effects(result: dict, normalized: bool = False) -> dict:
    landmarks, shared = [], {}
    suffix = "normalized_units" if normalized else "m"
    for frame in result["frames"]:
        for joint, effect in frame.get("landmark_effects", {}).items():
            displacement = _number(effect["displacement_" + suffix], "landmark displacement")
            if displacement < 0:
                raise ValueError("Landmark displacement cannot be negative")
            _equal(displacement, math.dist(effect["before_" + suffix], effect["after_" + suffix]), "landmark displacement")
            landmarks.append({"original_frame": frame["original_frame"], "joint": joint, "displacement_" + suffix: displacement})
        for name, effect in frame.get("shared_feature_effects", {}).items():
            _equal(effect["change_deg"], effect["after_deg"] - effect["before_deg"], "shared feature change")
            shared.setdefault(name, []).append(effect["change_deg"])
    return {"maximum_landmark_displacement": max(landmarks, key=lambda item: item["displacement_" + suffix]) if landmarks else None,
            "shared_feature_change_ranges_deg": {name: {"minimum": min(values), "maximum": max(values)} for name, values in shared.items()},
            "source": "Recorded forward-model effects; changes are not a contact, balance or safety assessment"}


def _reason_text(code: str, language: str) -> str:
    fallback = ("the recorded evidence did not confirm the proposal", "zapisane dowody nie potwierdziły propozycji")
    return REASONS.get(code, fallback)[0 if language == "en" else 1]


def render_feedback(bundle: dict, variant: str, validation: dict | None = None, *, analysis_scope: str = "primary") -> dict:
    if analysis_scope not in ("primary", "normalized_p2_diagnostic", "angular_diagnostic"):
        raise ValueError("Unknown feedback analysis scope")
    normalized = analysis_scope == "normalized_p2_diagnostic"
    declared = bundle["source"]["query"].get("provenance", {}).get("analysis_scope")
    if normalized != (declared == "normalized_p2_diagnostic") or (validation is not None and normalized != (validation.get("analysis_scope") == "normalized_p2_diagnostic")):
        raise ValueError("Feedback scope disagrees with normalized evidence")
    if variant not in ("B0", "B1", "B2"):
        raise ValueError("Feedback variant must be B0, B1 or B2")
    _verify_bundle(bundle)
    source_kind = bundle["source"]["query"]["kind"]
    if variant in ("B1", "B2") and source_kind not in ("model_reconstruction", "biomechanical_reconstruction", "synthetic"):
        raise ValueError("B1/B2 feedback requires reconstruction candidates")
    if variant == "B0" and source_kind not in ("video_estimate", "video_pose", "synthetic", "reference", "reference_trajectory"):
        raise ValueError("B0 feedback cannot relabel reconstruction candidates")
    if (variant == "B2") != (validation is not None):
        raise ValueError("Only B2 feedback requires and consumes a validation record")
    validated = _verify_validation(bundle, validation) if validation is not None else {}
    bundle_hash = semantic_hash(bundle)
    validation_hash = semantic_hash(validation) if validation is not None else None
    records = []
    for index, candidate in enumerate(bundle["candidates"]):
        check = validated.get(candidate["candidate_id"])
        status, codes, effects = "proposed", [], None
        if check is not None:
            codes = list(dict.fromkeys(frame["reason"] for frame in check["frames"] if frame["status"] != "accepted"))
            if check["status"] == "accepted":
                status = "accepted_by_model"
                effects = _effects(check, normalized)
            elif any(frame["status"] == "unsupported" or frame["reason"] in ("ambiguous_native_realization", "target_coordinate_locked") for frame in check["frames"]):
                status = "withheld"
            else:
                status = "rejected"
            if check["status"] != "accepted" and not codes:
                codes = [check["reason"]]
        suggest = status in ("proposed", "accepted_by_model")
        measurements = {key: candidate[key] for key in ("observed_deg", "reference_deg", "reference_minus_observed_deg", "magnitude_deg", "tolerance_deg", "units")}
        texts = {}
        for language in ("en", "pl"):
            side = SIDE_WORDS[language][candidate["side"]]
            observed, target, magnitude = [_format(candidate[key], language) for key in ("observed_deg", "reference_deg", "magnitude_deg")]
            first, last = candidate["phase"]["query_frames"][0], candidate["phase"]["query_frames"][-1]
            if language == "en":
                text = f"{side}, frames {first}-{last}: mean flexion {observed}°, reference {target}°. "
                direction = "increase" if candidate["direction"] == "increase_flexion" else "decrease"
                text += f"Proposal relative to this reference: {direction} flexion by {magnitude}°." if suggest else ("Proposal withheld: " if status == "withheld" else "Proposal not retained: ") + "; ".join(_reason_text(code, language) for code in codes) + "."
            else:
                text = f"{side}, klatki {first}-{last}: średnie zgięcie {observed}°, wzorzec {target}°. "
                direction = "zwiększenie" if candidate["direction"] == "increase_flexion" else "zmniejszenie"
                text += f"Propozycja względem tego wzorca: {direction} zgięcia o {magnitude}°." if suggest else ("Propozycja wstrzymana: " if status == "withheld" else "Propozycja odrzucona: ") + "; ".join(_reason_text(code, language) for code in codes) + "."
            if status == "accepted_by_model":
                text += " Declared model checks passed." if language == "en" else " Zadeklarowane kontrole modelu zakończyły się powodzeniem."
                maximum = effects["maximum_landmark_displacement"]
                if maximum is not None:
                    suffix = "normalized_units" if normalized else "m"
                    displacement = _format(maximum["displacement_" + suffix], language, 3)
                    unit = ("calibration-thigh units" if language == "en" else "jednostek uda kalibracyjnego") if normalized else "m"
                    text += f" Largest modeled landmark shift: {displacement} {unit}." if language == "en" else f" Największe przemieszczenie punktu w modelu: {displacement} {unit}."
            texts[language] = text
        records.append({"status": status, "display_as_suggestion": suggest, "candidate_id": candidate["candidate_id"],
            "rule_id": candidate["rule_id"], "rank": candidate["rank"], "side": candidate["side"],
            "phase": deepcopy(candidate["phase"]), "measurements": measurements, "text": texts,
            "reason_codes": codes, "coupled_effects": effects,
            "validation_status": check["status"] if check else None,
            "evidence": {"source_candidates_sha256": bundle_hash, "candidate_pointer": f"/candidates/{index}",
                "candidate_sha256": semantic_hash(candidate), "source_validation_sha256": validation_hash,
                "validation_pointer": f"/validation_results/{index}" if check else None,
                "measurement_source": "Candidate five-original-frame means; signed delta is reference minus observed"}})
    for index, reason in enumerate(bundle["no_candidate_reasons"]):
        side, code = reason.get("side", "all"), reason["code"]
        if side not in (*SIDES, "all"):
            raise ValueError("Unknown no-candidate side")
        texts = {}
        within = code == "within_tolerance"
        if within:
            delta = _number(reason["reference_deg"], "reference mean") - _number(reason["observed_deg"], "observed mean")
            _equal(reason["reference_minus_observed_deg"], delta, "within-tolerance delta")
            tolerance = _number(reason["tolerance_deg"], "tolerance")
            if tolerance != bundle["tolerance_deg"] or abs(delta) > tolerance + bundle["numerical_epsilon_deg"]:
                raise ValueError("Within-tolerance evidence exceeds its tolerance")
        for language in ("en", "pl"):
            label = SIDE_WORDS[language][side]
            if within:
                amount, limit = _format(abs(delta), language), _format(tolerance, language)
                texts[language] = f"{label}: measured difference {amount}° within the experimental tolerance {limit}°. No change proposed." if language == "en" else f"{label}: zmierzona różnica {amount}° mieści się w eksperymentalnej tolerancji {limit}°. Bez propozycji zmiany."
            else:
                texts[language] = f"{label}: no suggestion because of {_reason_text(code, language)}." if language == "en" else f"{label}: brak sugestii z powodu: {_reason_text(code, language)}."
        records.append({"status": "within_tolerance" if within else "withheld", "display_as_suggestion": False,
            "candidate_id": None, "rule_id": bundle["rule_id"], "rank": None, "side": side,
            "reason_codes": [code], "text": texts, "recorded_reason": deepcopy(reason),
            "evidence": {"source_candidates_sha256": bundle_hash, "reason_pointer": f"/no_candidate_reasons/{index}",
                         "source_validation_sha256": validation_hash}})
    unsupported = validation["unsupported_checks"] if validation is not None else []
    scope = {"en": "These proposals describe differences from a selected reference, not proof of exercise correctness or correction appropriateness.",
             "pl": "Propozycje opisują różnice względem wybranego wzorca; nie potwierdzają poprawności ćwiczenia ani zasadności korekty."}
    if validation is not None:
        scope["en"] += " Model acceptance covers only the recorded checks. Not checked: " + "; ".join(unsupported) + "."
        scope["pl"] += " Akceptacja modelu dotyczy wyłącznie zapisanych kontroli. Nie sprawdzono: " + "; ".join(UNSUPPORTED_PL.get(item, item) for item in unsupported) + "."
    if analysis_scope != "primary":
        scope["en"] += " Nonmetric angular diagnostic only; no physical calibration. Model distances, if present, use fixed calibration-thigh units, not meters."
        scope["pl"] += " Wyłącznie niemetryczna diagnostyka kątowa; brak kalibracji fizycznej. Odległości modelu, jeśli występują, używają stałych jednostek uda kalibracyjnego, nie metrów."
    phase_note = None
    phase = bundle.get("phase") or {}
    if phase.get("single_side_fallback"):
        selected = phase["selection_sides"]
        if len(selected) != 1 or selected[0] not in SIDES:
            raise ValueError("Invalid single-side phase declaration")
        phase_note = {"en": f"Phase selection uses only the {selected[0]} knee.",
                      "pl": "Wybór fazy opiera się wyłącznie na " + ("lewym" if selected[0] == "left" else "prawym") + " kolanie."}
    result = {"schema_version": 1, "revision": REVISION, "variant": variant,
            "source": deepcopy(bundle["source"]),
            "source_candidates_sha256": bundle_hash, "source_validation_sha256": validation_hash,
            "source_hashes": {key: bundle[key] for key in ("query_feature_sha256", "reference_feature_sha256", "alignment_sha256", "protocol_sha256")},
            "records": records, "suggestion_count": sum(item["display_as_suggestion"] for item in records),
            "source_status": bundle["status"], "scope_note": scope, "phase_note": phase_note,
            "person_model": deepcopy(validation.get("person_model")) if validation is not None else None,
            "unsupported_checks": deepcopy(unsupported)}
    if analysis_scope != "primary":
        result["analysis_scope"] = analysis_scope
    return result


def export_feedback(candidates_path: Path, output: Path, variant: str,
                    validation_path: Path | None = None) -> dict:
    targets = [output / "feedback.json", output / "feedback.en.txt", output / "feedback.pl.txt"]
    if any(target.resolve() == source.resolve() for target in targets for source in (candidates_path, validation_path) if source is not None):
        raise ValueError("Feedback output must not overwrite an input")
    bundle = json.loads(candidates_path.read_text(encoding="utf-8"))
    validation = json.loads(validation_path.read_text(encoding="utf-8")) if validation_path is not None else None
    result = render_feedback(bundle, variant, validation)
    result["source_artifacts"] = {"candidates": str(candidates_path.resolve()), "validation": str(validation_path.resolve()) if validation_path else None}
    output.mkdir(parents=True, exist_ok=True)
    targets[0].write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    for language in ("en", "pl"):
        paragraphs = [result["scope_note"][language]]
        if result["phase_note"]:
            paragraphs.append(result["phase_note"][language])
        paragraphs.extend(item["text"][language] for item in result["records"])
        (output / f"feedback.{language}.txt").write_text("\n\n".join(paragraphs) + "\n", encoding="utf-8")
    return {"artifact": str(targets[0]), "variant": variant, "records": len(result["records"]),
            "suggestion_count": result["suggestion_count"], "languages": ["en", "pl"]}
