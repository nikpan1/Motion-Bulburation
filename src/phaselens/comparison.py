"""Shared-path regional residuals and separate timing descriptions."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from phaselens.alignment import AlignmentConfig, AlignmentTrace, align, mean_mapping
from phaselens.ambiguity import alignment_stability
from phaselens.comparison_features import FeatureSequence
from phaselens.contracts import AlignmentResult, DifferenceEvent
from phaselens.timing import timing_profile


@dataclass(frozen=True)
class ComparisonConfig:
    alignment: AlignmentConfig = AlignmentConfig()
    movement_threshold: float = 0.12
    min_region_coverage: float = 0.60
    min_event_samples: int = 2
    hold_speed_limit: float = 0.025
    min_hold_s: float = 0.15
    duration_ratio_notice: float = 0.10
    seed: int = 20261018
    threshold_origin: str = "synthetic_validation_seeds_20261019_20261021_only"

    def __post_init__(self) -> None:
        if self.movement_threshold < 0 or not 0 <= self.min_region_coverage <= 1:
            raise ValueError("invalid movement threshold or coverage")
        if self.min_event_samples < 1 or self.seed < 0:
            raise ValueError("invalid event sample count or seed")


def _region_row(a, b, indices: tuple[int, ...], min_coverage: float) -> tuple[float | None, int, float]:
    common = [(a.positions[i], b.positions[i]) for i in indices
              if a.positions[i] is not None and b.positions[i] is not None]
    coverage = len(common) / len(indices)
    if coverage < min_coverage:
        return None, len(common), coverage
    return sum(math.dist(x, y) for x, y in common) / len(common), len(common), coverage


def residual_rows(reference: FeatureSequence, execution: FeatureSequence,
                  trace: AlignmentTrace, config: ComparisonConfig) -> list[dict]:
    """Preserve each path cell and the source frame(s) behind each residual."""
    rows = []
    for match in trace.matches:
        a = reference.frames[match.reference_index]
        if match.execution_index is not None:
            b = execution.frames[match.execution_index]
        else:
            b, _ = execution.at(match.execution_time_s,
                                max_interpolation_gap_s=config.alignment.max_interpolation_gap_s)
        regions = {}
        for region, members in reference.regions.items():
            value, supported, coverage = _region_row(a, b, members, config.min_region_coverage)
            regions[region] = {"mean_joint_distance": value,
                               "supported_joints": supported, "total_joints": len(members),
                               "coverage": coverage}
        rows.append({"reference_index": match.reference_index,
                     "execution_index": match.execution_index,
                     "reference_source_frame_index": match.reference_source_index,
                     "execution_source_frame_indices": match.execution_source_indices,
                     "reference_time_s": match.reference_time_s,
                     "execution_time_s": match.execution_time_s,
                     "alignment_cost": match.cost,
                     "joint_coverage": match.joint_coverage,
                     "regions": regions})
    return rows


def _time_bounds(times: tuple[float, ...], start: int, end: int,
                 interval: tuple[float, float]) -> tuple[float, float]:
    left = times[start]
    right = times[end + 1] if end + 1 < len(times) else interval[1]
    if right <= left:
        left = max(interval[0], left - (times[1] - times[0]) / 2)
        right = times[end]
    return left, right


def movement_events(pair_id: str, alignment_id: str, reference: FeatureSequence,
                    execution: FeatureSequence, rows: list[dict],
                    config: ComparisonConfig) -> tuple[list[dict], list[dict]]:
    """Emit shared-threshold engineering events, retaining unthresholded maps."""
    by_reference: dict[int, list[dict]] = {}
    for row in rows:
        by_reference.setdefault(row["reference_index"], []).append(row)
    map_rows = []
    for index in range(len(reference.times_s)):
        samples = by_reference.get(index, [])
        regions = {}
        for region in reference.regions:
            observed = [s["regions"][region] for s in samples
                        if s["regions"][region]["mean_joint_distance"] is not None]
            regions[region] = {
                "mean_joint_distance": (sum(s["mean_joint_distance"] for s in observed) / len(observed)
                                        if observed else None),
                "mean_coverage": (sum(s["coverage"] for s in observed) / len(observed)
                                  if observed else 0.0),
                "path_support_count": len(observed),
                "joint_support_min": min((s["supported_joints"] for s in observed), default=0),
            }
        map_rows.append({"reference_index": index, "reference_source_frame_index": reference.indices[index],
                         "reference_time_s": reference.times_s[index], "regions": regions})
    events = []
    for region in reference.regions:
        start = None
        for index in range(len(map_rows) + 1):
            active = (index < len(map_rows) and
                      map_rows[index]["regions"][region]["mean_joint_distance"] is not None and
                      map_rows[index]["regions"][region]["mean_joint_distance"] >= config.movement_threshold)
            if active and start is None:
                start = index
            if not active and start is not None:
                end = index - 1
                if end - start + 1 >= config.min_event_samples:
                    relevant = [row for row in rows if start <= row["reference_index"] <= end]
                    execution_times = [row["execution_time_s"] for row in relevant]
                    exec_lo = min(range(len(execution.times_s)),
                                  key=lambda j: abs(execution.times_s[j] - min(execution_times)))
                    exec_hi = min(range(len(execution.times_s)),
                                  key=lambda j: abs(execution.times_s[j] - max(execution_times)))
                    ref_interval = _time_bounds(reference.times_s, start, end, reference.source_interval_s)
                    exec_interval = _time_bounds(execution.times_s, exec_lo, exec_hi,
                                                 execution.source_interval_s)
                    coverages = [map_rows[i]["regions"][region]["mean_coverage"]
                                 for i in range(start, end + 1)]
                    event = DifferenceEvent(
                        event_id=f"{pair_id}-{region}-{len(events)+1}", pair_id=pair_id,
                        alignment_id=alignment_id, body_region=region,
                        observed_feature="mean_joint_position_residual",
                        reference_interval_s=ref_interval, execution_interval_s=exec_interval,
                        confidence=sum(coverages) / len(coverages),
                        task_relevance="unknown",
                        explanation="Observed 2D landmark discrepancy; task relevance is unreviewed.",
                        provenance={"threshold_origin": config.threshold_origin,
                                    "confidence_semantics": "joint_coverage_proxy_not_calibrated_probability",
                                    "source_frame_indices": ",".join(str(reference.indices[i])
                                                                     for i in range(start, end + 1))},
                    )
                    events.append(event.to_dict())
                start = None
    return map_rows, events


def compare_features(reference: FeatureSequence, execution: FeatureSequence,
                     *, pair_id: str, method: str, config: ComparisonConfig,
                     completion_review: str = "complete") -> dict:
    """Return a P1 alignment contract and fully traceable engineering outputs."""
    if completion_review not in {"complete", "incomplete", "unreviewed"}:
        raise ValueError("completion_review must be complete, incomplete or unreviewed")
    alignment_id = f"alignment-{pair_id}-{method}"
    if completion_review == "incomplete":
        alignment = AlignmentResult(alignment_id, pair_id, reference.sequence_id,
                                    execution.sequence_id, "insufficient_observation", (),
                                    reference.source_interval_s, execution.source_interval_s,
                                    ("reviewed_incomplete_repetition",), method_id=method,
                                    provenance={"completion_review": completion_review})
        return {"status": alignment.status, "reason_codes": alignment.reason_codes,
                "alignment": alignment.to_dict(), "events": [], "residual_map": [],
                "timing": None, "ambiguity": None, "trace": None,
                "observation_uncertainty": "independent_of_alignment_uncertainty"}
    if completion_review == "unreviewed":
        alignment = AlignmentResult(alignment_id, pair_id, reference.sequence_id,
                                    execution.sequence_id, "unsupported_input", (),
                                    reference.source_interval_s, execution.source_interval_s,
                                    ("repetition_completion_not_reviewed",), method_id=method)
        return {"status": alignment.status, "reason_codes": alignment.reason_codes,
                "alignment": alignment.to_dict(), "events": [], "residual_map": [],
                "timing": None, "ambiguity": None, "trace": None,
                "observation_uncertainty": "independent_of_alignment_uncertainty"}
    trace = align(reference, execution, method, config.alignment)
    stability = alignment_stability(reference, execution, trace, config.alignment, seed=config.seed)
    status = trace.status
    reason_codes = (trace.reason_code,) if trace.reason_code else ()
    if status == "ok" and stability["ambiguous"]:
        status, reason_codes = "ambiguous_alignment", ("unstable_or_repeated_pose_correspondence",)
    alignment = AlignmentResult(
        alignment_id, pair_id, reference.sequence_id, execution.sequence_id,
        status,
        tuple((match.reference_time_s, match.execution_time_s) for match in trace.matches)
        if status == "ok" else (),
        reference.source_interval_s, execution.source_interval_s,
        reason_codes,
        ambiguity_score=min(1.0, max(stability["separated_local_cost_minima_fraction"],
                                     stability["max_mapping_range_fraction_of_execution"])),
        method_id=method,
        provenance={"ambiguity_semantics": "empirical_stability_not_probability",
                    "feature_units": reference.units,
                    "threshold_origin": config.threshold_origin},
    )
    rows = residual_rows(reference, execution, trace, config)
    residual_map, events = movement_events(pair_id, alignment_id, reference, execution, rows, config)
    if status != "ok":
        events = []  # diagnostics remain, unsupported feedback is suppressed
    timing = timing_profile(reference, execution, trace,
                            hold_speed_limit=config.hold_speed_limit, min_hold_s=config.min_hold_s,
                            duration_ratio_notice=config.duration_ratio_notice)
    return {
        "status": status, "reason_codes": reason_codes,
        "alignment": alignment.to_dict(), "events": events,
        "residual_map": residual_map, "timing": timing,
        "ambiguity": stability,
        "trace": {"method": trace.method, "status": trace.status,
                  "reason_code": trace.reason_code, "matches": [asdict(m) for m in trace.matches],
                  "unmatched_reference_indices": trace.unmatched_reference_indices,
                  "unmatched_execution_indices": trace.unmatched_execution_indices,
                  "total_cost": trace.total_cost, "cost_matrix": trace.cost_matrix,
                  "mean_execution_time_per_reference_index": mean_mapping(trace)},
        "observation_uncertainty": "joint_coverage_and_raw_masks_in_input_runs;_distinct_from_correspondence_stability",
    }
