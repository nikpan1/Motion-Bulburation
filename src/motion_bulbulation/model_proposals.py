"""Bounded S3 searches over native configurations of a frozen person model."""

from copy import deepcopy
from itertools import product
import math

import numpy as np

from .criterion import build_criteria, episode_criterion, objective, validate_criterion
from .experiment_manifest import semantic_hash
from .s3_records import make_record, validate_record
from .validation import replay_coordinates

SEARCH_REVISION = "bounded-native-search-1"


def _model_id(adapter) -> str:
    return adapter.asset.get("parent_asset", adapter.asset)["id"]


def _semantic_evaluator(adapter, semantic):
    if semantic is not None:
        return semantic
    from .parameter_registry import semantic_values

    def evaluate(coordinates, positions):
        return semantic_values(_model_id(adapter), coordinates, positions, tuple(adapter.frames))

    return evaluate


def prepare_baseline(adapter, native: dict, *, saved_landmarks=None, semantic=None,
                     replay_tolerance: float = 1e-5) -> dict:
    """Replay the complete original configuration using the shared S2 baseline checks."""
    requested, normalization = replay_coordinates(adapter, native)
    forward = adapter.evaluate(requested)
    if not forward["constraints"]["passes"]:
        raise ValueError("Stored baseline fails its model constraints")
    positions = forward["positions"]
    if saved_landmarks is not None and not np.allclose(
        positions, saved_landmarks, atol=replay_tolerance, rtol=0
    ):
        raise ValueError("Baseline landmarks differ from the original reconstruction")
    coordinates = forward["realized_coordinates"]
    if any(abs(coordinates[name] - value) > replay_tolerance for name, value in requested.items()):
        raise ValueError("Baseline assembly altered an independent coordinate")
    return {
        "requested": requested, "native": coordinates, "landmarks": positions,
        "semantic": _semantic_evaluator(adapter, semantic)(coordinates, positions),
        "constraints": forward["constraints"], "normalization": normalization,
    }


def evaluate_change(adapter, native: dict, delta_rad: dict, *, semantic=None,
                    baseline=None, tolerance: float = 1e-5) -> dict:
    """Apply independent angular changes, checking native bounds, locks and couplings."""
    if baseline is None:
        try:
            baseline = prepare_baseline(adapter, native, semantic=semantic, replay_tolerance=tolerance)
        except (RuntimeError, ValueError) as exc:
            return {"status": "rejected", "reason": "baseline_replay_failed",
                    "detail": str(exc), "native_before": native, "delta_rad": delta_rad}
    evidence = {
        "native_before": baseline["native"], "landmarks_before": baseline["landmarks"],
        "semantic_before": baseline["semantic"], "constraints_before": baseline["constraints"],
        "baseline_normalization": baseline["normalization"], "delta_rad": delta_rad,
    }
    requested = dict(baseline["requested"])
    for name, delta in delta_rad.items():
        coordinate = adapter.coordinates.get(name)
        if coordinate is None or name in adapter.dependent or coordinate.getMotionType() == 2:
            return {**evidence, "status": "rejected", "reason": "unsupported_independent_coordinate",
                    "coordinate": name}
        if type(delta) not in (int, float) or not math.isfinite(delta):
            raise ValueError("Native correction requires finite angular changes in radians")
        if coordinate.getDefaultLocked():
            return {**evidence, "status": "rejected", "reason": "locked_coordinate", "coordinate": name}
        requested[name] += delta
        if not coordinate.getRangeMin() <= requested[name] <= coordinate.getRangeMax():
            return {**evidence, "status": "rejected", "reason": "coordinate_range_violation",
                    "coordinate": name, "requested": requested[name],
                    "range": [coordinate.getRangeMin(), coordinate.getRangeMax()]}
    if any(delta_rad.values()):
        try:
            forward = adapter.evaluate(requested)
        except (RuntimeError, ValueError) as exc:
            return {**evidence, "status": "rejected", "reason": "native_forward_failure", "detail": str(exc)}
        native_after, landmarks = forward["realized_coordinates"], forward["positions"]
        constraints = forward["constraints"]
        semantic_after = _semantic_evaluator(adapter, semantic)(native_after, landmarks)
    else:
        native_after, landmarks = baseline["native"], baseline["landmarks"]
        constraints, semantic_after = baseline["constraints"], baseline["semantic"]
    evidence.update(
        native_after=native_after, landmarks_after=landmarks, semantic_after=semantic_after,
        constraints=constraints,
        dependent_changes={name: native_after[name] - baseline["native"][name]
                           for name in sorted(adapter.dependent)},
    )
    if not constraints["passes"]:
        return {**evidence, "status": "rejected", "reason": "model_constraint_failure"}
    altered = [name for name, value in requested.items() if abs(native_after[name] - value) > tolerance]
    unintended = [name for name in altered if name not in delta_rad]
    if unintended:
        return {**evidence, "status": "rejected", "reason": "unrequested_independent_coordinate_change",
                "coordinates": unintended}
    if altered:
        return {**evidence, "status": "rejected", "reason": "requested_coordinate_not_realized",
                "coordinates": altered}
    return {**evidence, "status": "evaluated", "reason": "native_checks_passed"}


def validate_search(policy: dict) -> None:
    if not isinstance(policy, dict) or policy.get("revision") != SEARCH_REVISION:
        raise ValueError("Unsupported S3 search policy")
    if policy.keys() != {"revision", "amplitudes_deg", "max_native_evaluations", "ramp_frames",
                         "max_change_rate_deg_s", "coordinate_tolerance"}:
        raise ValueError("Unexpected or incomplete S3 search fields")
    for key in ("max_native_evaluations", "ramp_frames"):
        if type(policy.get(key)) is not int or policy[key] < 1:
            raise ValueError(f"S3 search requires a positive integer {key}")
    for key in ("max_change_rate_deg_s", "coordinate_tolerance"):
        if type(policy.get(key)) not in (int, float) or not math.isfinite(policy[key]) or policy[key] <= 0:
            raise ValueError(f"S3 search requires a finite positive {key}")
    values = policy.get("amplitudes_deg")
    if not isinstance(values, list) or not values or any(
        type(value) not in (int, float) or not math.isfinite(value) or not 0 < abs(value) <= 180
        for value in values
    ) or sorted(set(values)) != values:
        raise ValueError("S3 search amplitudes must be unique sorted nonzero angular changes")
    if values[0] > 0 or values[-1] < 0:
        raise ValueError("S3 search requires changes in both directions")


def _alternatives(groups: tuple, amplitudes: list) -> list[dict]:
    alternatives = [{}]
    for group in groups:
        if len(group) not in (1, 2) or len(set(group)) != len(group):
            raise ValueError("S3 search groups require one or two distinct native coordinates")
        alternatives.extend(dict(zip(group, values)) for values in product(amplitudes, repeat=len(group)))
    return alternatives


def _rank_key(alternative: dict) -> tuple:
    amplitudes = alternative["amplitudes_deg"]
    return (round(alternative["objective"]["total"], 12), sum(abs(v) for v in amplitudes.values()),
            len(amplitudes), tuple(sorted(amplitudes.items())))


def _change_profile(amplitude: dict, count: int, ramp: int) -> dict:
    # First and last rows are untouched source configurations outside the episode.
    weights = [0.0] + [min(1.0, i / ramp, (count - 1 - i) / ramp)
                       for i in range(1, count - 1)] + [0.0]
    return {name: [math.radians(value) * weight for weight in weights]
            for name, value in amplitude.items()}


def check_continuity(samples: list, deltas: dict, max_rate_deg_s: float) -> dict:
    context = [bool(sample.get("context")) for sample in samples]
    frames = [sample["frame_index"] for sample in samples]
    times = np.asarray([sample["timestamp_s"] for sample in samples], dtype=float)
    if len(samples) < 5 or context != [True] + [False] * (len(samples) - 2) + [True]:
        return {"passes": False, "reason": "original_boundary_context_missing"}
    if any(right != left + 1 for left, right in zip(frames, frames[1:])) or (
        not np.isfinite(times).all() or (np.diff(times) <= 0).any()
    ):
        return {"passes": False, "reason": "original_boundary_or_episode_gap"}
    rates = {}
    for name, values in deltas.items():
        values = np.asarray(values, dtype=float)
        if values.shape != times.shape or not np.isfinite(values).all():
            return {"passes": False, "reason": "change_profile_missing_or_nonfinite"}
        if np.any(np.abs(values[[0, -1]]) > 1e-12):
            return {"passes": False, "reason": "boundary_context_changed"}
        if np.count_nonzero(np.abs(values) > 1e-12) == 1:
            return {"passes": False, "reason": "single_frame_change_spike"}
        rates[name] = float(np.max(np.abs(np.diff(np.rad2deg(values)) / np.diff(times))))
    passed = all(rate <= max_rate_deg_s + 1e-9 for rate in rates.values())
    return {"passes": passed, "reason": "continuity_checks_passed" if passed else "change_rate_exceeds_limit",
            "maximum_rates_deg_s": rates, "limit_deg_s": max_rate_deg_s,
            "context_frame_indices": [frames[0], frames[-1]]}


def _evaluate_profile(adapter, samples, deltas, criterion, criterion_policy, search_policy, semantic) -> dict:
    frames = []
    for index, sample in enumerate(samples):
        changes = {name: values[index] for name, values in deltas.items() if values[index]}
        result = evaluate_change(adapter, sample["baseline"]["native"], changes,
                                 semantic=semantic, baseline=sample["baseline"],
                                 tolerance=search_policy["coordinate_tolerance"])
        frames.append({"frame_index": sample["frame_index"], "timestamp_s": sample["timestamp_s"],
                       "context": bool(sample.get("context")), **result})
    continuity = check_continuity(samples, deltas, search_policy["max_change_rate_deg_s"])
    evidence = {"frames": frames, "objective": None, "continuity": continuity}
    failed = [frame for frame in frames if frame["status"] != "evaluated"]
    if failed:
        return {**evidence, "status": "rejected", "reason": failed[0]["reason"]}
    if not continuity["passes"]:
        return {**evidence, "status": "rejected", "reason": continuity["reason"]}
    achieved = [frame["semantic_after"] for frame in frames if not frame["context"]]
    try:
        score = objective(criterion, [values[criterion["parameter"]] for values in achieved],
                          deltas, [sample["timestamp_s"] for sample in samples],
                          {name: [values.get(name, math.nan) for values in achieved]
                           for name in criterion["monitored"]}, criterion_policy)
    except (KeyError, ValueError) as exc:
        return {**evidence, "status": "rejected", "reason": "missing_modeled_effect", "detail": str(exc)}
    return {**evidence, "status": "evaluated", "reason": "native_and_continuity_checks_passed",
            "objective": score}


def search_episode(adapter, criterion: dict, samples: list, groups: tuple, criterion_policy: dict,
                   search_policy: dict, *, semantic=None) -> dict:
    """Enumerate a finite declared grid of no-change, single and paired motions."""
    validate_criterion(criterion_policy)
    validate_search(search_policy)
    episode_id = criterion["episode_id"]
    result = {
        "episode_id": episode_id, "criterion": criterion, "alternatives": [], "evaluations": 0,
        "selected_alternative_id": None, "rank": None, "improvement": None,
    }
    if not check_continuity(samples, {}, search_policy["max_change_rate_deg_s"])["passes"]:
        return {**result, "status": "withheld", "reason": "original_boundary_context_missing",
                "convergence": "not_started"}
    result["baseline_replays"] = len(samples)
    for amplitude in _alternatives(groups, search_policy["amplitudes_deg"]):
        deltas = _change_profile(amplitude, len(samples), search_policy["ramp_frames"])
        cost = len(samples) - 2 if amplitude else 0  # Reuse baseline at the untouched context frames.
        if result["baseline_replays"] + result["evaluations"] + cost > search_policy["max_native_evaluations"]:
            return {**result, "status": "withheld", "reason": "native_evaluation_budget_exhausted",
                    "convergence": "budget_exhausted"}
        result["evaluations"] += cost
        evaluation = _evaluate_profile(adapter, samples, deltas, criterion, criterion_policy,
                                       search_policy, semantic)
        result["alternatives"].append({
            "alternative_id": semantic_hash({"criterion": criterion["criterion_id"], "amplitudes": amplitude})[:24],
            "amplitudes_deg": amplitude, **evaluation,
        })
    result["convergence"] = "declared_grid_exhausted"
    evaluated = [item for item in result["alternatives"] if item["status"] == "evaluated"]
    unchanged = result["alternatives"][0]
    if unchanged["status"] != "evaluated":
        return {**result, "status": "withheld", "reason": "invalid_no_change_baseline"}
    if not groups:
        return {**result, "status": "withheld", "reason": "no_supported_coordinate_groups"}
    if len(evaluated) == 1:
        return {**result, "status": "withheld", "reason": "all_nonzero_changes_rejected"}
    for rank, item in enumerate(sorted(evaluated, key=_rank_key), 1):
        item["objective_rank"] = rank
        item["rank_reason"] = "objective; total absolute amplitude; group size; lexical coordinates and amplitudes"
    chosen = min(evaluated, key=_rank_key)
    improvement = unchanged["objective"]["total"] - chosen["objective"]["total"]
    if not chosen["amplitudes_deg"] or improvement <= criterion_policy["improvement_margin"]:
        return {**result, "status": "no_change", "reason": "no_change_or_improvement_below_margin",
                "improvement": improvement}
    return {**result, "status": "selected", "reason": "lowest_objective_with_sufficient_improvement",
            "selected_alternative_id": chosen["alternative_id"], "improvement": improvement}


def _prepare_episode(adapter, interpretation: dict, criterion: dict, search_policy: dict) -> tuple:
    from .parameter_registry import coordinate_name, proposal_groups

    timing, payload = interpretation["timing"]["input"], interpretation["payload"]
    rows = {frame: index for index, frame in enumerate(timing["frame_indices"])}
    indices = [rows[frame] for frame in criterion["frame_indices"]]
    if [timing["timestamps_s"][row] for row in indices] != criterion["timestamps_s"]:
        raise ValueError("Criterion timestamps differ from original interpretation timestamps")
    first, last = indices[0] - 1, indices[-1] + 1
    if first < 0 or last >= len(timing["frame_indices"]) or (
        timing["frame_indices"][first] != criterion["frame_indices"][0] - 1
        or timing["frame_indices"][last] != criterion["frame_indices"][-1] + 1
    ):
        return None, "original_boundary_context_missing"
    context_indices = [first, *indices, last]
    if len(context_indices) > search_policy["max_native_evaluations"]:
        return None, "native_evaluation_budget_exhausted"
    support = {name for name, parameter in payload["parameters"].items()
               if all(parameter["valid"][index] for index in context_indices)}
    if criterion["parameter"] not in support:
        return None, "target_support_or_boundary_context_missing"
    target = payload["parameters"][criterion["parameter"]]
    if target["unit"] != "deg":
        raise ValueError("Interpretation target unit differs from the criterion")
    if not np.allclose([target["values"][row] for row in indices], criterion["query_deg"], atol=1e-8, rtol=0):
        raise ValueError("Criterion query values differ from the supported interpretation")
    if not set(criterion["monitored"]).issubset(payload["parameters"]):
        raise ValueError("Criterion includes an unknown monitored parameter")
    for name, compared in criterion["monitored"].items():
        item = payload["parameters"][name]
        for offset, values in compared.items():
            row = indices[int(offset)]
            if (not item["valid"][row] or item["unit"] != "deg"
                    or abs(item["values"][row] - values["query_deg"]) > 1e-8):
                raise ValueError("Monitored criterion lacks matching support in the interpretation")
    model_id = interpretation["identities"]["input"]["model"]
    if _model_id(adapter) != model_id or adapter.asset["sha256"] != interpretation["sources"]["scaled_model"]:
        raise ValueError("Proposal adapter differs from the interpretation's frozen person model")
    target_coordinate = coordinate_name(model_id, criterion["parameter"])
    groups = tuple(group for group in proposal_groups(model_id, support) if target_coordinate in group)
    samples = []
    for row in context_indices:
        configuration = payload["native_coordinates"][row]
        if configuration is None:
            raise ValueError("Original configuration unavailable inside episode")
        saved = payload["positions"][row]
        baseline = prepare_baseline(adapter, configuration, saved_landmarks=saved,
                                    replay_tolerance=search_policy["coordinate_tolerance"])
        samples.append({"frame_index": timing["frame_indices"][row],
                        "timestamp_s": timing["timestamps_s"][row], "baseline": baseline,
                        "context": row in (first, last)})
    return samples, groups


def _selected_alternative(episode: dict) -> dict:
    return next(item for item in episode["alternatives"]
                if item["alternative_id"] == episode["selected_alternative_id"])


def prioritize_proposals(outcomes: list[dict]) -> list[dict]:
    """Rank positive improvements and retain overlap exclusions in the same evidence."""
    outcomes = deepcopy(outcomes)
    choices = [item for item in outcomes if item["status"] == "selected"]
    choices.sort(key=lambda item: (-round(item["improvement"], 12),
                                   *_rank_key(_selected_alternative(item))[1:],
                                   item["episode_id"]))
    selected, excluded = [], []
    for item in choices:
        candidate = _selected_alternative(item)
        affected = set(item["criterion"]["frame_indices"])
        overlap = next((prior for prior in selected
                        if affected.intersection(prior["criterion"]["frame_indices"])), None)
        if overlap is not None:
            previous = _selected_alternative(overlap)
            duplicate = (affected == set(overlap["criterion"]["frame_indices"])
                         and candidate["amplitudes_deg"] == previous["amplitudes_deg"])
            item.update(
                status="alternative", reason="duplicate_change" if duplicate else "overlapping_interval",
                selected_alternative_id=None, proposed_alternative_id=candidate["alternative_id"],
                alternative_to_episode_id=overlap["episode_id"],
                rank_reason="Earlier standalone proposal ranked higher in the affected interval",
            )
            excluded.append(item)
            continue
        item.update(rank=len(selected) + 1,
                    rank_reason="Largest objective improvement, then smaller amplitude and group, then stable IDs",
                    combination_status="evaluated_independently")
        selected.append(item)
    other = [item for item in outcomes if item["status"] not in ("selected", "alternative")]
    for item in other:
        item["rank_reason"] = item["reason"]
    return [*selected, *excluded, *other]


def generate_proposals(adapter, interpretation: dict, episodes, protocol: dict) -> dict:
    """Generate model effects for source-verified original query episodes."""
    validate_record(interpretation, kind="interpretation", protocol_sha256=semantic_hash(protocol))
    criterion_policy, search_policy = protocol["criterion"], protocol["search"]
    validate_criterion(criterion_policy)
    validate_search(search_policy)
    if isinstance(episodes, dict):
        criteria = build_criteria(episodes, interpretation, protocol)
    else:
        targets = [episode_criterion(episode, criterion_policy) for episode in episodes]
        criteria = make_record(
            "criteria", protocol, identities=interpretation["identities"], timing=interpretation["timing"],
            sources={"episodes": semantic_hash(episodes), "interpretation": semantic_hash(interpretation)},
            units={"angles": "deg", "time": "s", "score": "dimensionless"},
            payload={"eligible": targets, "excluded": [], "policy": criterion_policy},
        )
    outcomes = []
    for criterion in criteria["payload"]["eligible"]:
        try:
            samples, groups = _prepare_episode(adapter, interpretation, criterion, search_policy)
            if samples is None:
                outcome = _withheld(criterion, groups)
            else:
                outcome = search_episode(adapter, criterion, samples, groups, criterion_policy, search_policy)
        except (KeyError, ValueError, RuntimeError) as exc:
            outcome = {**_withheld(criterion, "unsupported_episode_replay"), "detail": str(exc)}
        outcomes.append(outcome)
    return make_record(
        "proposals", protocol, identities=criteria["identities"], timing=criteria["timing"],
        sources={"criteria": semantic_hash(criteria), "interpretation": semantic_hash(interpretation),
                 **{key: digest for key, digest in criteria["sources"].items() if key != "interpretation"}},
        units={"angles": "deg", "native_delta": "rad", "score": "dimensionless",
               "landmarks": interpretation["units"]["landmarks"]},
        payload={"criteria": criteria, "episodes": prioritize_proposals(outcomes), "search_policy": search_policy},
        status="ok" if outcomes else "withheld", reasons=[] if outcomes else ["no_eligible_episodes"],
    )


def _withheld(criterion: dict, reason: str) -> dict:
    return {"episode_id": criterion["episode_id"], "criterion": criterion, "status": "withheld",
            "reason": reason, "alternatives": [], "evaluations": 0, "baseline_replays": 0,
            "convergence": "budget_exhausted" if reason == "native_evaluation_budget_exhausted" else "not_started",
            "rank": None, "selected_alternative_id": None, "improvement": None}
