"""Reference evaluation for observable region–time differences.

This module has no model or exercise-specific dependencies. The caller must
provide an exhaustively reviewed ground-truth event set for every eligible
repetition. In particular, an empty set is a *reviewed negative*, not a
missing annotation. See ``docs/phaselens/metrics.md`` for the metric contract.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
from statistics import mean
from typing import Iterable, Sequence


TIMING_EVENT_KINDS = frozenset({"timing", "order", "omission"})
SCORABLE_EVENT_KINDS = TIMING_EVENT_KINDS | {"movement"}


def _finite_nonnegative(value: float, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite nonnegative number")
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite nonnegative number")


def _ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _f1(tp: int, fp: int, fn: int) -> float | None:
    denominator = 2 * tp + fp + fn
    return 2 * tp / denominator if denominator else None


@dataclass(frozen=True)
class RegionTimeEvent:
    """A positive difference event, timed on the execution video in seconds.

    Region identifiers are ontology leaf IDs chosen in the experiment protocol,
    not exercise names or dimensions inferred from a skeleton. The half-open
    interval ``[start_s, end_s)`` must have positive duration.
    """

    event_id: str
    start_s: float
    end_s: float
    regions: frozenset[str]
    kind: str = "movement"

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("event_id must be a nonempty string")
        if not isinstance(self.kind, str) or not self.kind.strip():
            raise ValueError("kind must be a nonempty string")
        if self.kind not in SCORABLE_EVENT_KINDS:
            raise ValueError(f"kind must be one of {sorted(SCORABLE_EVENT_KINDS)}; uncertain labels are not scorable")
        _finite_nonnegative(self.start_s, "start_s")
        _finite_nonnegative(self.end_s, "end_s")
        if self.end_s <= self.start_s:
            raise ValueError("event interval must have positive duration")
        if isinstance(self.regions, (str, bytes)):
            raise ValueError("regions must be an iterable of region IDs, not a string")
        try:
            regions = frozenset(self.regions)
        except TypeError as exc:
            raise ValueError("regions must be an iterable of region IDs") from exc
        if not regions or any(not isinstance(r, str) or not r.strip() for r in regions):
            raise ValueError("regions must contain nonempty string IDs")
        object.__setattr__(self, "regions", regions)


@dataclass(frozen=True)
class EvaluationConfig:
    """Frozen operating point; thresholds must be selected before locked test."""

    min_temporal_iou: float = 0.30
    min_region_jaccard: float = 0.50
    require_kind_match: bool = True

    def __post_init__(self) -> None:
        for field in ("min_temporal_iou", "min_region_jaccard"):
            value = getattr(self, field)
            _finite_nonnegative(value, field)
            if value > 1:
                raise ValueError(f"{field} must be at most 1")
        if not isinstance(self.require_kind_match, bool):
            raise ValueError("require_kind_match must be a boolean")

    @classmethod
    def from_json(cls, path: str | Path) -> EvaluationConfig:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("evaluation configuration must be a JSON object")
        match = payload.get("matching")
        if not isinstance(match, dict):
            raise ValueError("evaluation configuration requires a matching object")
        expected = {"min_temporal_iou", "min_region_jaccard", "require_kind_match"}
        if set(match) != expected:
            raise ValueError(f"matching must contain exactly {sorted(expected)}")
        return cls(**match)


@dataclass(frozen=True)
class RepetitionEvaluation:
    """One annotated repetition and its predicted events.

    Availability applies to the whole repetition. Partially unobservable
    repetitions are excluded until an independently fixed evaluable-window
    protocol is introduced. Ground-truth events must be exhaustive when both
    availability flags are true.
    """

    repetition_id: str
    ground_truth: tuple[RegionTimeEvent, ...]
    predictions: tuple[RegionTimeEvent, ...]
    reference_available: bool = True
    observation_available: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.repetition_id, str) or not self.repetition_id.strip():
            raise ValueError("repetition_id must be a nonempty string")
        for name in ("reference_available", "observation_available"):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} must be a boolean")
        for name in ("ground_truth", "predictions"):
            values = tuple(getattr(self, name))
            if any(not isinstance(item, RegionTimeEvent) for item in values):
                raise ValueError(f"{name} must contain RegionTimeEvent values")
            ids = [item.event_id for item in values]
            if len(set(ids)) != len(ids):
                raise ValueError(f"{name} event IDs must be unique per repetition")
            object.__setattr__(self, name, values)


@dataclass(frozen=True)
class RepetitionScore:
    repetition_id: str
    matched_pairs: tuple[tuple[str, str], ...]
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float | None
    recall: float | None
    f1: float | None
    timing_true_positives: int
    timing_ground_truth: int


@dataclass(frozen=True)
class EvaluationSummary:
    included_event_kinds: tuple[str, ...] | None
    eligible_repetitions: int
    total_repetitions: int
    excluded_reference_unavailable: int
    excluded_observation_unavailable: int
    excluded_both_unavailable: int
    reviewed_empty_repetitions: int
    true_positives: int
    false_positives: int
    false_negatives: int
    micro_precision: float | None
    micro_recall: float | None
    micro_f1: float | None
    macro_f1: float | None
    macro_f1_denominator: int
    false_observations_per_repetition: float | None
    timing_true_positives: int
    timing_ground_truth: int
    timing_event_recall: float | None
    per_repetition: tuple[RepetitionScore, ...]


def temporal_iou(first: RegionTimeEvent, second: RegionTimeEvent) -> float:
    intersection = max(0.0, min(first.end_s, second.end_s) - max(first.start_s, second.start_s))
    union = (first.end_s - first.start_s) + (second.end_s - second.start_s) - intersection
    return intersection / union


def region_jaccard(first: RegionTimeEvent, second: RegionTimeEvent) -> float:
    return len(first.regions & second.regions) / len(first.regions | second.regions)


def _match_events(
    ground_truth: Sequence[RegionTimeEvent],
    predictions: Sequence[RegionTimeEvent],
    config: EvaluationConfig,
) -> tuple[tuple[int, int], ...]:
    """Maximum-cardinality bipartite matching with deterministic edge order.

    Edge order prefers higher temporal IoU, then region overlap, then stable
    IDs. This tie breaker does not claim maximum total IoU among all maximum
    cardinality matchings; the primary metric depends only on cardinality.
    """

    candidates: dict[int, list[int]] = {}
    for pred_index, pred in enumerate(predictions):
        edges: list[tuple[float, float, str, int]] = []
        for truth_index, truth in enumerate(ground_truth):
            if config.require_kind_match and pred.kind != truth.kind:
                continue
            iou = temporal_iou(pred, truth)
            overlap = region_jaccard(pred, truth)
            if iou >= config.min_temporal_iou and overlap >= config.min_region_jaccard:
                edges.append((-iou, -overlap, truth.event_id, truth_index))
        candidates[pred_index] = [entry[3] for entry in sorted(edges)]

    truth_to_pred: dict[int, int] = {}

    def augment(pred_index: int, seen_truth: set[int]) -> bool:
        for truth_index in candidates[pred_index]:
            if truth_index in seen_truth:
                continue
            seen_truth.add(truth_index)
            previous = truth_to_pred.get(truth_index)
            if previous is None or augment(previous, seen_truth):
                truth_to_pred[truth_index] = pred_index
                return True
        return False

    for pred_index in sorted(range(len(predictions)), key=lambda i: predictions[i].event_id):
        augment(pred_index, set())
    return tuple(sorted(((pred_index, truth_index) for truth_index, pred_index in truth_to_pred.items()), key=lambda pair: predictions[pair[0]].event_id))


def evaluate_repetitions(
    repetitions: Iterable[RepetitionEvaluation],
    config: EvaluationConfig,
    *,
    kinds: Iterable[str] | None = None,
) -> EvaluationSummary:
    """Aggregate event metrics, preserving undefined zero-denominator values."""

    if kinds is None:
        kind_filter = None
    else:
        kind_filter = frozenset(kinds)
        if not kind_filter or not kind_filter <= SCORABLE_EVENT_KINDS:
            raise ValueError(f"kinds must be a nonempty subset of {sorted(SCORABLE_EVENT_KINDS)}")
    rows = tuple(repetitions)
    ids = [row.repetition_id for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("repetition IDs must be unique")
    scored: list[RepetitionScore] = []
    unavailable_reference = unavailable_observation = unavailable_both = 0
    empty_empty = 0
    for row in rows:
        if not row.reference_available or not row.observation_available:
            if not row.reference_available and not row.observation_available:
                unavailable_both += 1
            elif not row.reference_available:
                unavailable_reference += 1
            else:
                unavailable_observation += 1
            continue
        truth = tuple(event for event in row.ground_truth if kind_filter is None or event.kind in kind_filter)
        predictions = tuple(event for event in row.predictions if kind_filter is None or event.kind in kind_filter)
        matches = _match_events(truth, predictions, config)
        tp = len(matches)
        fp = len(predictions) - tp
        fn = len(truth) - tp
        timing_truth = sum(event.kind in TIMING_EVENT_KINDS for event in truth)
        timing_tp = sum(truth[truth_i].kind in TIMING_EVENT_KINDS for _, truth_i in matches)
        if not truth and not predictions:
            empty_empty += 1
        scored.append(
            RepetitionScore(
                repetition_id=row.repetition_id,
                matched_pairs=tuple((predictions[p].event_id, truth[t].event_id) for p, t in matches),
                true_positives=tp,
                false_positives=fp,
                false_negatives=fn,
                precision=_ratio(tp, tp + fp),
                recall=_ratio(tp, tp + fn),
                f1=_f1(tp, fp, fn),
                timing_true_positives=timing_tp,
                timing_ground_truth=timing_truth,
            )
        )
    tp = sum(row.true_positives for row in scored)
    fp = sum(row.false_positives for row in scored)
    fn = sum(row.false_negatives for row in scored)
    timing_tp = sum(row.timing_true_positives for row in scored)
    timing_truth = sum(row.timing_ground_truth for row in scored)
    defined_f1 = [row.f1 for row in scored if row.f1 is not None]
    eligible = len(scored)
    return EvaluationSummary(
        included_event_kinds=tuple(sorted(kind_filter)) if kind_filter is not None else None,
        eligible_repetitions=eligible,
        total_repetitions=len(rows),
        excluded_reference_unavailable=unavailable_reference,
        excluded_observation_unavailable=unavailable_observation,
        excluded_both_unavailable=unavailable_both,
        reviewed_empty_repetitions=empty_empty,
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        micro_precision=_ratio(tp, tp + fp),
        micro_recall=_ratio(tp, tp + fn),
        micro_f1=_f1(tp, fp, fn),
        macro_f1=mean(defined_f1) if defined_f1 else None,
        macro_f1_denominator=len(defined_f1),
        false_observations_per_repetition=fp / eligible if eligible else None,
        timing_true_positives=timing_tp,
        timing_ground_truth=timing_truth,
        timing_event_recall=_ratio(timing_tp, timing_truth),
        per_repetition=tuple(scored),
    )


@dataclass(frozen=True)
class CorrespondenceAnchor:
    """A reference anchor paired with an execution time in seconds."""

    anchor_id: str
    reference_time_s: float
    execution_time_s: float

    def __post_init__(self) -> None:
        if not isinstance(self.anchor_id, str) or not self.anchor_id.strip():
            raise ValueError("anchor_id must be a nonempty string")
        _finite_nonnegative(self.reference_time_s, "reference_time_s")
        _finite_nonnegative(self.execution_time_s, "execution_time_s")


@dataclass(frozen=True)
class CorrespondenceScore:
    annotated_anchors: int
    predicted_anchors: int
    matched_anchors: int
    missing_anchors: int
    unmatched_predictions: int
    coverage: float | None
    mean_absolute_error_s: float | None


def evaluate_correspondence(
    ground_truth: Iterable[CorrespondenceAnchor],
    predictions: Iterable[CorrespondenceAnchor],
) -> CorrespondenceScore:
    """Score anchor-time error over matched IDs; always report coverage too."""

    true_rows = tuple(ground_truth)
    predicted_rows = tuple(predictions)
    if len({anchor.anchor_id for anchor in true_rows}) != len(true_rows):
        raise ValueError("ground-truth anchor IDs must be unique")
    if len({anchor.anchor_id for anchor in predicted_rows}) != len(predicted_rows):
        raise ValueError("predicted anchor IDs must be unique")
    true_by_id = {anchor.anchor_id: anchor for anchor in true_rows}
    pred_by_id = {anchor.anchor_id: anchor for anchor in predicted_rows}
    matched = true_by_id.keys() & pred_by_id.keys()
    errors: list[float] = []
    for anchor_id in matched:
        truth = true_by_id[anchor_id]
        pred = pred_by_id[anchor_id]
        if not math.isclose(truth.reference_time_s, pred.reference_time_s, abs_tol=1e-9, rel_tol=0):
            raise ValueError(f"anchor {anchor_id} has inconsistent reference time")
        errors.append(abs(truth.execution_time_s - pred.execution_time_s))
    return CorrespondenceScore(
        annotated_anchors=len(true_rows),
        predicted_anchors=len(predicted_rows),
        matched_anchors=len(matched),
        missing_anchors=len(true_rows) - len(matched),
        unmatched_predictions=len(predicted_rows) - len(matched),
        coverage=_ratio(len(matched), len(true_rows)),
        mean_absolute_error_s=mean(errors) if errors else None,
    )


@dataclass(frozen=True)
class ResearchTargetScore:
    false_observation_target_met: bool | None
    sensitivity_target_met: bool | None
    joint_target_met: bool | None
    relative_false_observation_reduction: float | None
    sensitivity_loss_percentage_points: float | None
    baseline_zero_false_observations: bool


def evaluate_research_target(
    baseline_tempo: EvaluationSummary,
    candidate_tempo: EvaluationSummary,
    baseline_local: EvaluationSummary,
    candidate_local: EvaluationSummary,
    *,
    minimum_relative_false_observation_reduction: float = 0.20,
    maximum_sensitivity_loss_percentage_points: float = 5.0,
) -> ResearchTargetScore:
    """Assess RQ1 on separate tempo-only and local-movement cohorts.

    Each baseline/candidate pair must cover the same eligible repetitions. The
    caller must pass *movement events only* to both cohorts and verify equal
    ground-truth IDs, locked thresholds, and cohort membership externally.
    Summary counts cannot certify those experimental conditions.
    """

    for name, baseline, candidate in (
        ("tempo-only", baseline_tempo, candidate_tempo),
        ("local-movement", baseline_local, candidate_local),
    ):
        if baseline.included_event_kinds != ("movement",) or candidate.included_event_kinds != ("movement",):
            raise ValueError("research target requires movement-only event summaries")
        baseline_ids = {row.repetition_id for row in baseline.per_repetition}
        candidate_ids = {row.repetition_id for row in candidate.per_repetition}
        if baseline_ids != candidate_ids:
            raise ValueError(f"baseline and candidate must cover identical eligible {name} repetitions")
        base_truth_counts = {row.repetition_id: row.true_positives + row.false_negatives for row in baseline.per_repetition}
        candidate_truth_counts = {row.repetition_id: row.true_positives + row.false_negatives for row in candidate.per_repetition}
        if base_truth_counts != candidate_truth_counts:
            raise ValueError(f"baseline and candidate must use identical {name} ground-truth event counts")
    _finite_nonnegative(minimum_relative_false_observation_reduction, "minimum_relative_false_observation_reduction")
    if minimum_relative_false_observation_reduction > 1:
        raise ValueError("minimum_relative_false_observation_reduction must be at most 1")
    _finite_nonnegative(maximum_sensitivity_loss_percentage_points, "maximum_sensitivity_loss_percentage_points")
    baseline_fp = baseline_tempo.false_observations_per_repetition
    candidate_fp = candidate_tempo.false_observations_per_repetition
    if baseline_fp is None or candidate_fp is None:
        false_target = None
        relative_reduction = None
    elif baseline_fp == 0:
        false_target = candidate_fp == 0
        relative_reduction = None
    else:
        relative_reduction = (baseline_fp - candidate_fp) / baseline_fp
        false_target = relative_reduction >= minimum_relative_false_observation_reduction - 1e-12
    if baseline_local.micro_recall is None or candidate_local.micro_recall is None:
        sensitivity_target = None
        sensitivity_loss = None
    else:
        sensitivity_loss = 100 * (baseline_local.micro_recall - candidate_local.micro_recall)
        sensitivity_target = sensitivity_loss <= maximum_sensitivity_loss_percentage_points + 1e-12
    joint = None if false_target is None or sensitivity_target is None else false_target and sensitivity_target
    return ResearchTargetScore(
        false_observation_target_met=false_target,
        sensitivity_target_met=sensitivity_target,
        joint_target_met=joint,
        relative_false_observation_reduction=relative_reduction,
        sensitivity_loss_percentage_points=sensitivity_loss,
        baseline_zero_false_observations=baseline_fp == 0,
    )
