import numpy as np
import pytest

from motion_bulbulation.dtw import DEFAULT_COST_FEATURES, DtwFailure
from motion_bulbulation.features import FeatureRecord
from motion_bulbulation.movement import MovementRecord
from motion_bulbulation.phase_alignment import align_phases
from motion_bulbulation.pose_stabilization import stabilize_pose
from motion_bulbulation.s3_alignment import path_quality, time_map
from motion_bulbulation.s3_protocol import CONFIG_ROOT, load_s3_protocol


PROTOCOL = load_s3_protocol(CONFIG_ROOT / "stabilized.json")


def angles(values, source, missing=()):
    values = np.asarray(values, dtype=float).copy()
    values[list(missing)] = np.nan
    valid = np.isfinite(values)
    return FeatureRecord(values, valid, np.where(valid, "", "occluded"), DEFAULT_COST_FEATURES,
                         np.linspace(0, 3, len(values)), np.arange(len(values)),
                         {"kind": "synthetic", "id": source, "provenance": {"person_id": 1}})


def pose(values, *, lost=None):
    count = len(values)
    return MovementRecord(values, ("left_hip", "left_knee", "left_ankle"), np.arange(count)/30,
                          np.arange(count), np.isfinite(values).all(axis=2),
                          {"kind": "synthetic", "id": "stable", "provenance": {"person_id": 1}},
                          {"name": "image", "axes": "right and down", "origin": "top left"},
                          "px", np.full((count, 3), .9), "Synthetic confidence",
                          extras={"selection_status": ["missing" if i == lost else "selected"
                                                       for i in range(count)]})


def test_stabilization_rejects_geometry_spike_and_preserves_long_gaps():
    frame = np.arange(37)
    base = np.stack((frame, 18*np.sin(frame/12)), axis=1)
    expected = base[:, None, :] + np.array([[0, 0], [0, 30], [0, 60]])
    rng = np.random.default_rng(5)
    noisy = expected + rng.normal(0, 1, size=expected.shape)
    noisy[8, 1] += [50, 60]
    noisy[19:23, 1] = np.nan
    noisy[30, 1] = np.nan
    original = pose(noisy, lost=33)
    stable = stabilize_pose(original, PROTOCOL["stabilization"])
    assert np.array_equal(stable.frame_indices, original.frame_indices)
    assert np.array_equal(stable.timestamps_s, original.timestamps_s)
    assert stable.extras["stabilization_rejected"][8][1]
    assert stable.extras["stabilization_interpolated"][30][1]
    assert not stable.valid[19:23, 1].any() and not stable.valid[33].any()
    comparable = original.valid & stable.valid
    assert np.mean((stable.positions[comparable]-expected[comparable])**2) < np.mean(
        (original.positions[comparable]-expected[comparable])**2)


def warped_squat(bottom_at, amplitude):
    x = np.linspace(0, 1, 101)
    phase = np.interp(x, [0, bottom_at, 1], [0, .5, 1])
    depth = np.sin(np.pi * phase)**2
    return np.column_stack((7 + amplitude*depth, 10 + .86*amplitude*depth))


def test_phase_dtw_recovers_known_warp_without_normalizing_reported_angles():
    q_bottom, r_bottom = .52, .37
    query = angles(warped_squat(q_bottom, 97), "query")
    reference = angles(warped_squat(r_bottom, 64), "reference")
    policy = PROTOCOL["phase_matching"]
    path = align_phases(query, reference, {}, {}, 101, policy["radius"], policy)
    clock = time_map(path)
    q, r = np.asarray(clock["query_s"]), np.asarray(clock["reference_s"])
    true_time = np.interp(q, [0, q_bottom*3, 3], [0, r_bottom*3, 3])
    assert np.quantile(np.abs(r-true_time), .95) < .08
    assert abs(r[52]-r_bottom*3) < .05
    assert q[0] == r[0] == 0 and q[-1] == r[-1] == 3
    assert (np.diff(r) >= 0).all()
    assert path_quality(path["pairs"], 101, policy["radius"])["max_repeated_match"] <= 2
    differences = path["differences"]
    assert np.nanmax(np.asarray(differences["values"], dtype=float)[:, 0]) > 30


@pytest.mark.parametrize("fault, expected", [
    ("gap", "missing_observations"),
    ("missing_ascent", "incomplete_squat_phase"),
    ("second_squat", "ambiguous_bottom"),
])
def test_phase_dtw_withholds_unreliable_correspondence(fault, expected):
    reference = angles(warped_squat(.44, 96), "reference")
    x = np.linspace(0, 1, 101)
    values = {"missing_ascent": 10 + 85*x, "second_squat": 10+85*np.sin(2*np.pi*x)**2}
    query = (angles(warped_squat(.55, 92), "query", missing=range(38, 55)) if fault == "gap"
             else angles(np.stack((values[fault], values[fault]*.95), axis=1), "query"))
    policy = PROTOCOL["phase_matching"]
    with pytest.raises(DtwFailure) as error:
        align_phases(query, reference, {}, {}, 101, policy["radius"], policy)
    assert error.value.code == expected
