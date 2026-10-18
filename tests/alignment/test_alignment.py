import pytest

from phaselens.alignment import (AlignmentConfig, align_constrained, align_dtw,
                                 align_resample, frame_cost, mean_mapping)
from phaselens.comparison_features import FeatureFrame, FeatureSequence


def signal(values, *, start=0.0, duration=1.0, missing=()):
    times = tuple(start + duration * i / max(1, len(values) - 1) for i in range(len(values)))
    frames = tuple(FeatureFrame((None if i in missing else (float(value), .25),), (),
                                (None,), (None if i in missing else 1.0,))
                   for i, value in enumerate(values))
    return FeatureSequence("signal", ("marker",), "unit_interval", "real_pose", (times[0], times[-1]),
                           tuple(range(len(values))), times, frames, (), {"marker": (0,)})


def test_linear_identical_crop_offsets_and_duration() -> None:
    a = signal([0, .25, .5, .75, 1], start=2.0, duration=2.0)
    b = signal([0, .25, .5, .75, 1], start=8.0, duration=4.0)
    trace = align_resample(a, b, AlignmentConfig(max_interpolation_gap_s=1.1))
    assert trace.status == "ok"
    assert sum(item.cost for item in trace.matches) == pytest.approx(0)
    assert (trace.matches[0].reference_time_s, trace.matches[0].execution_time_s) == (2.0, 8.0)
    assert (trace.matches[-1].reference_time_s, trace.matches[-1].execution_time_s) == (4.0, 12.0)


def test_known_dtw_path_and_deterministic_duplicates() -> None:
    config = AlignmentConfig(direction_weight=0, velocity_weight=0)
    trace = align_dtw(signal([0, .5, 1]), signal([0, .5, .5, 1]), config)
    assert [(m.reference_index, m.execution_index) for m in trace.matches] == [
        (0, 0), (1, 1), (1, 2), (2, 3)]
    assert mean_mapping(trace)[1][1] == pytest.approx(.5)
    assert trace.total_cost == pytest.approx(0)


def test_low_coverage_is_unknown_and_constrained_skips_it() -> None:
    config = AlignmentConfig(direction_weight=0, velocity_weight=0,
                             max_unmatched_fraction=.4, skip_penalty=.01)
    good = signal([0, .25, .5, .75, 1])
    hidden = signal([0, .25, .5, .75, 1], missing=(2,))
    assert frame_cost(good.frames[2], hidden.frames[2], config) == (None, 0.0)
    trace = align_constrained(good, hidden, config)
    assert trace.status == "ok"
    assert 2 in trace.unmatched_reference_indices and 2 in trace.unmatched_execution_indices
    assert all(m.cost is not None for m in trace.matches)
    all_hidden = signal([0, .25, .5, .75, 1], missing=(0, 1, 2, 3, 4))
    assert align_dtw(good, all_hidden, config).status == "insufficient_observation"
    assert align_constrained(good, all_hidden, config).status == "insufficient_observation"


def test_incompatible_and_severely_underspecified_fail() -> None:
    with pytest.raises(ValueError, match="at least two"):
        align_dtw(signal([0]), signal([0, 1]), AlignmentConfig())
    a = signal([0, 1])
    b = signal([0, 1])
    from dataclasses import replace
    with pytest.raises(ValueError, match="incompatible"):
        align_dtw(a, replace(b, units="meters"), AlignmentConfig())
