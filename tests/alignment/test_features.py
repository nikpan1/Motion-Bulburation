from math import isclose

from phaselens.comparison_features import extract_features
from phaselens.contracts import PoseSequence
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture


def trajectory(dt: float, *, missing_at: float | None = None) -> PoseSequence:
    count = round(1 / dt) + 1
    times = tuple(2 + k * dt for k in range(count))
    positions = tuple(((None if missing_at is not None and isclose(t, missing_at, abs_tol=1e-8)
                        else ((t - 2) ** 2, 0.25)),) for t in times)
    return PoseSequence("analytic", "video-analytic", "abstract-two-point-v1", ("marker",),
                        "normalized_2d", "normalized_image", "unit_interval", times,
                        positions, tuple(((None if row[0] is None else 1.0),) for row in positions),
                        (2.0, 3.0))


def test_velocity_uses_original_seconds_across_sample_rates() -> None:
    for dt in (0.1, 0.05):
        feature = extract_features(trajectory(dt))
        mid = next(i for i, time in enumerate(feature.times_s) if isclose(time, 2.5))
        assert isclose(feature.frames[mid].velocities[0][0], 1.0, abs_tol=1e-10)
        assert isclose(feature.frames[mid].positions[0][0], .25, abs_tol=1e-10)


def test_hidden_marker_is_not_zero_and_interpolation_requires_both_endpoints() -> None:
    feature = extract_features(trajectory(.1, missing_at=2.5))
    assert feature.frames[5].positions[0] is None
    assert feature.frames[5].velocities[0] is None
    sampled, support = feature.at(2.55, max_interpolation_gap_s=.2)
    assert support == (5, 6)
    assert sampled.positions[0] is None


def test_selected_interval_is_preserved_in_feature_contract() -> None:
    feature = extract_features(trajectory(.1), interval_s=(2.2, 2.8))
    assert feature.source_interval_s == (2.2, 2.8)
    assert feature.indices[0] == 2 and feature.indices[-1] == 8


def test_synthetic_fixture_keeps_abstract_units_and_masks() -> None:
    data = generate_fixture("occlusion", samples_per_sequence=31)
    feature = fixture_features(data, "execution")
    assert feature.units == "arbitrary_normalized_units"
    assert feature.origin_kind == "synthetic_fixture"
    assert any(frame.positions[feature.joint_names.index("right_upper_limb")] is None
               for frame in feature.frames)
