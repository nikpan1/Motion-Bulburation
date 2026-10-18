"""Auditable linear, conventional DTW and gap-aware constrained alignment."""

from __future__ import annotations

import math
from dataclasses import dataclass

from phaselens.comparison_features import FeatureFrame, FeatureSequence


@dataclass(frozen=True)
class AlignmentConfig:
    min_joint_coverage: float = 0.60
    missing_coverage_penalty: float = 0.015
    direction_weight: float = 0.002
    velocity_weight: float = 0.0005
    max_interpolation_gap_s: float = 0.60
    max_unsupported_match_fraction: float = 0.25
    band_fraction: float = 0.25
    skip_penalty: float = 0.003
    max_unmatched_fraction: float = 0.25

    def __post_init__(self) -> None:
        for name in ("min_joint_coverage", "max_unsupported_match_fraction", "band_fraction",
                     "max_unmatched_fraction"):
            value = getattr(self, name)
            if not 0 <= value <= 1:
                raise ValueError(f"{name} must be in [0, 1]")
        for name in ("missing_coverage_penalty", "direction_weight", "velocity_weight",
                     "skip_penalty", "max_interpolation_gap_s"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be nonnegative")


@dataclass(frozen=True)
class Match:
    reference_index: int
    execution_index: int | None
    reference_time_s: float
    execution_time_s: float
    reference_source_index: int
    execution_source_indices: tuple[int, ...]
    cost: float | None
    joint_coverage: float


@dataclass(frozen=True)
class AlignmentTrace:
    method: str
    status: str
    reason_code: str | None
    matches: tuple[Match, ...]
    unmatched_reference_indices: tuple[int, ...]
    unmatched_execution_indices: tuple[int, ...]
    total_cost: float | None
    cost_matrix: tuple[tuple[float | None, ...], ...]


def _validate_pair(reference: FeatureSequence, execution: FeatureSequence) -> None:
    if reference.joint_names != execution.joint_names or reference.units != execution.units:
        raise ValueError("incompatible feature names or coordinate units")
    if len(reference.frames) < 2 or len(execution.frames) < 2:
        raise ValueError("alignment needs at least two frames per sequence")
    if reference.origin_kind != execution.origin_kind:
        raise ValueError("synthetic and real observations cannot be mixed")


def frame_cost(a: FeatureFrame, b: FeatureFrame, config: AlignmentConfig) -> tuple[float | None, float]:
    """Return squared 2D cost and joint coverage; null is unsupported, never zero."""
    total = len(a.positions)
    if total != len(b.positions) or total == 0:
        raise ValueError("incompatible frame shapes")
    common = [(x, y) for x, y in zip(a.positions, b.positions) if x is not None and y is not None]
    coverage = len(common) / total
    if coverage < config.min_joint_coverage:
        return None, coverage
    position_error = sum((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 for x, y in common) / len(common)
    directions = [(x, y) for x, y in zip(a.directions, b.directions) if x is not None and y is not None]
    direction_error = (sum((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 for x, y in directions)
                       / len(directions)) if directions else 0.0
    velocities = [(x, y) for x, y in zip(a.velocities, b.velocities) if x is not None and y is not None]
    velocity_error = (sum((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 for x, y in velocities)
                      / len(velocities)) if velocities else 0.0
    return (position_error + config.missing_coverage_penalty * (1 - coverage)
            + config.direction_weight * direction_error + config.velocity_weight * velocity_error), coverage


def _matrix(reference: FeatureSequence, execution: FeatureSequence,
            config: AlignmentConfig) -> tuple[tuple[float | None, ...], ...]:
    return tuple(tuple(frame_cost(a, b, config)[0] for b in execution.frames)
                 for a in reference.frames)


def _result(method: str, matches: list[Match], cost_matrix: tuple[tuple[float | None, ...], ...],
            *, unmatched_ref: tuple[int, ...] = (), unmatched_exec: tuple[int, ...] = (),
            total_cost: float | None = None, config: AlignmentConfig) -> AlignmentTrace:
    if not matches:
        return AlignmentTrace(method, "insufficient_observation", "no_supported_correspondence", (),
                              unmatched_ref, unmatched_exec, None, cost_matrix)
    unsupported = sum(match.cost is None for match in matches) / len(matches)
    n, m = len(cost_matrix), len(cost_matrix[0])
    unmatched = max(len(unmatched_ref) / n, len(unmatched_exec) / m)
    if unsupported > config.max_unsupported_match_fraction:
        status, reason = "insufficient_observation", "too_many_unsupported_matches"
    elif unmatched > config.max_unmatched_fraction:
        status, reason = "insufficient_observation", "excessive_unmatched_interval"
    else:
        status, reason = "ok", None
    return AlignmentTrace(method, status, reason, tuple(matches), unmatched_ref, unmatched_exec,
                          total_cost, cost_matrix)


def align_resample(reference: FeatureSequence, execution: FeatureSequence,
                   config: AlignmentConfig) -> AlignmentTrace:
    _validate_pair(reference, execution)
    ref_first, ref_last = reference.times_s[0], reference.times_s[-1]
    exec_first, exec_last = execution.times_s[0], execution.times_s[-1]
    matches = []
    for index, (time_s, frame) in enumerate(zip(reference.times_s, reference.frames)):
        phase = (time_s - ref_first) / (ref_last - ref_first)
        execution_time = exec_first + phase * (exec_last - exec_first)
        other, support = execution.at(execution_time, max_interpolation_gap_s=config.max_interpolation_gap_s)
        cost, coverage = frame_cost(frame, other, config)
        matches.append(Match(index, None, time_s, execution_time, reference.indices[index], support, cost, coverage))
    # Cost matrix is sampled at the same source-pose cells as DTW for audit,
    # while resampling itself evaluates an interpolated execution pose.
    matrix = _matrix(reference, execution, config)
    total = sum(match.cost for match in matches if match.cost is not None)
    return _result("resample", matches, matrix, total_cost=total, config=config)


def align_dtw(reference: FeatureSequence, execution: FeatureSequence,
              config: AlignmentConfig, *, tie_order: tuple[str, str, str] = ("diagonal", "up", "left"),
              perturbation: tuple[tuple[float, ...], ...] | None = None) -> AlignmentTrace:
    _validate_pair(reference, execution)
    if set(tie_order) != {"diagonal", "up", "left"}:
        raise ValueError("tie_order must name each DTW predecessor once")
    matrix = _matrix(reference, execution, config)
    n, m = len(reference.frames), len(execution.frames)
    dp = [[math.inf] * (m + 1) for _ in range(n + 1)]
    previous = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    rank = {name: i for i, name in enumerate(tie_order)}
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            base = matrix[i - 1][j - 1]
            local = 0.10 if base is None else base
            if perturbation is not None:
                local += perturbation[i - 1][j - 1]
            options = ((dp[i - 1][j - 1], "diagonal"),
                       (dp[i - 1][j], "up"), (dp[i][j - 1], "left"))
            score, direction = min(options, key=lambda item: (item[0], rank[item[1]]))
            dp[i][j], previous[i][j] = score + local, direction
    i, j = n, m
    matches = []
    while i > 0 and j > 0:
        cost = matrix[i - 1][j - 1]
        a, b = reference.frames[i - 1], execution.frames[j - 1]
        _, coverage = frame_cost(a, b, config)
        matches.append(Match(i - 1, j - 1, reference.times_s[i - 1], execution.times_s[j - 1],
                             reference.indices[i - 1], (execution.indices[j - 1],), cost, coverage))
        step = previous[i][j]
        if step in ("diagonal", "up"):
            i -= 1
        if step in ("diagonal", "left"):
            j -= 1
    matches.reverse()
    return _result("dtw", matches, matrix, total_cost=dp[n][m], config=config)


def align_constrained(reference: FeatureSequence, execution: FeatureSequence,
                      config: AlignmentConfig) -> AlignmentTrace:
    """Global monotone DP with a phase band and explicit ref/exec skip states."""
    _validate_pair(reference, execution)
    matrix = _matrix(reference, execution, config)
    n, m = len(reference.frames), len(execution.frames)
    dp = [[math.inf] * (m + 1) for _ in range(n + 1)]
    previous = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if i == j == 0:
                continue
            choices = []
            if i and j and matrix[i - 1][j - 1] is not None:
                ref_phase = (reference.times_s[i - 1] - reference.times_s[0]) / (
                    reference.times_s[-1] - reference.times_s[0])
                exec_phase = (execution.times_s[j - 1] - execution.times_s[0]) / (
                    execution.times_s[-1] - execution.times_s[0])
                if abs(ref_phase - exec_phase) <= config.band_fraction + 1e-9:
                    choices.append((dp[i - 1][j - 1] + matrix[i - 1][j - 1], 0, "match"))
            if i:
                choices.append((dp[i - 1][j] + config.skip_penalty, 1, "skip_reference"))
            if j:
                choices.append((dp[i][j - 1] + config.skip_penalty, 2, "skip_execution"))
            score, _, action = min(choices)
            dp[i][j], previous[i][j] = score, action
    i, j = n, m
    matches = []
    unmatched_ref, unmatched_exec = [], []
    while i or j:
        step = previous[i][j]
        if step == "match":
            cost = matrix[i - 1][j - 1]
            _, coverage = frame_cost(reference.frames[i - 1], execution.frames[j - 1], config)
            matches.append(Match(i - 1, j - 1, reference.times_s[i - 1], execution.times_s[j - 1],
                                 reference.indices[i - 1], (execution.indices[j - 1],), cost, coverage))
            i, j = i - 1, j - 1
        elif step == "skip_reference":
            unmatched_ref.append(i - 1)
            i -= 1
        elif step == "skip_execution":
            unmatched_exec.append(j - 1)
            j -= 1
        else:
            raise RuntimeError("constrained alignment traceback is incomplete")
    matches.reverse()
    return _result("constrained-dtw", matches, matrix,
                   unmatched_ref=tuple(sorted(unmatched_ref)),
                   unmatched_exec=tuple(sorted(unmatched_exec)), total_cost=dp[n][m], config=config)


def align(reference: FeatureSequence, execution: FeatureSequence, method: str,
          config: AlignmentConfig) -> AlignmentTrace:
    if method == "resample":
        return align_resample(reference, execution, config)
    if method == "dtw":
        return align_dtw(reference, execution, config)
    if method == "constrained-dtw":
        return align_constrained(reference, execution, config)
    raise ValueError(f"unknown alignment method {method!r}")


def mean_mapping(trace: AlignmentTrace) -> tuple[tuple[int, float], ...]:
    """One mean execution source time per reference index; raw path stays intact."""
    groups: dict[int, list[float]] = {}
    for match in trace.matches:
        groups.setdefault(match.reference_index, []).append(match.execution_time_s)
    return tuple((index, sum(times) / len(times)) for index, times in sorted(groups.items()))
