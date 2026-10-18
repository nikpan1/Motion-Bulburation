from dataclasses import replace

import pytest

from phaselens.biomechanics import consistency_report, correction_preview
from phaselens.contracts import PoseSequence
from phaselens.coordinates import project_back, root_relative
from phaselens.quality import interpolate_preview, summarize_quality
from phaselens.skeleton import JOINT_NAMES, map_keypoints, mirror_named_pose


def sequence(*, times=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5), missing=(), wrist_offsets=None):
    wrist_offsets = wrist_offsets or {}
    base = [(0.30 + (j % 3) * 0.07, 0.3 + (j // 3) * 0.07) for j in range(len(JOINT_NAMES))]
    for name, point in {
        "left_shoulder": (0.38, 0.38), "right_shoulder": (0.58, 0.38),
        "left_hip": (0.40, 0.58), "right_hip": (0.56, 0.58),
        "left_wrist": (0.25, 0.48), "right_wrist": (0.7, 0.48),
    }.items():
        base[JOINT_NAMES.index(name)] = point
    positions = []
    visibility = []
    for t in range(len(times)):
        row = list(base)
        j = JOINT_NAMES.index("left_wrist")
        row[j] = (row[j][0] + wrist_offsets.get(t, 0), row[j][1])
        for frame, joint in missing:
            if frame == t:
                row[joint] = None
        positions.append(tuple(row))
        visibility.append(tuple(None if point is None else 0.8 for point in row))
    return PoseSequence(sequence_id="seq", video_asset_id="video", skeleton_id="coco17-yolo11n-pose-v1",
                        joint_names=JOINT_NAMES, representation_type="normalized_2d",
                        coordinate_frame="normalized_image", units="unit_interval",
                        timestamps_s=times, positions=tuple(positions), visibility=tuple(visibility),
                        source_interval_s=(0.0, max(times) + 0.1))


def test_stable_scale_translation_scale_invariant_and_reversible() -> None:
    source = sequence()
    first = root_relative(source)
    transformed = replace(source, positions=tuple(
        tuple(None if point is None else (0.1 + .7 * point[0], .05 + .7 * point[1]) for point in frame)
        for frame in source.positions))
    second = root_relative(transformed)
    assert second.scale == pytest.approx(.7 * first.scale)
    for frame_a, frame_b in zip(first.positions, second.positions):
        for point_a, point_b in zip(frame_a, frame_b):
            assert point_b == pytest.approx(point_a)
    for frame, root, normalized in zip(source.positions, first.roots, first.positions):
        assert root is not None
        for original, point in zip(frame, normalized):
            assert point is not None and original is not None
            assert project_back(point, root, first.scale) == pytest.approx(original)


def test_explicit_mirroring_is_not_camera_rotation_invariance() -> None:
    source = sequence()
    reflected = mirror_named_pose(source.positions[0])
    left = JOINT_NAMES.index("left_wrist")
    right = JOINT_NAMES.index("right_wrist")
    assert reflected[left][0] == pytest.approx(1 - source.positions[0][right][0])
    assert reflected[right][0] == pytest.approx(1 - source.positions[0][left][0])
    rotated_camera_point = (source.positions[0][left][1], 1 - source.positions[0][left][0])
    assert rotated_camera_point != pytest.approx(source.positions[0][left])


def test_image_resize_and_source_frame_rate_do_not_change_common_2d_points() -> None:
    source = sequence(wrist_offsets={2: .06, 4: .04})
    xy_a = [(point[0] * 100, point[1] * 100) for point in source.positions[2]]
    xy_b = [(point[0] * 200, point[1] * 150) for point in source.positions[2]]
    scores = [.8] * len(JOINT_NAMES)
    mapped_a = map_keypoints(xy_a, scores, width=100, height=100, min_score=.3)[0]
    mapped_b = map_keypoints(xy_b, scores, width=200, height=150, min_score=.3)[0]
    for a, b in zip(mapped_a, mapped_b):
        assert a == pytest.approx(b)
    subsampled = replace(source, timestamps_s=source.timestamps_s[::2],
                         positions=source.positions[::2], visibility=source.visibility[::2])
    full_norm = root_relative(source)
    sparse_norm = root_relative(subsampled)
    for full_frame, sparse_frame in zip(full_norm.positions[::2], sparse_norm.positions):
        for a, b in zip(full_frame, sparse_frame):
            assert a == pytest.approx(b)


def test_short_preview_imputation_never_changes_raw_and_long_gap_stays_missing() -> None:
    left = JOINT_NAMES.index("left_wrist")
    source = sequence(missing=((1, left), (3, left), (4, left)))
    preview = interpolate_preview(source, max_gap_s=.25)
    assert source.positions[1][left] is None
    assert preview.positions[1][left] is not None
    assert preview.imputed[1][left]
    assert preview.positions[3][left] is None
    assert preview.positions[4][left] is None
    states = tuple(tuple("observed" if point is not None else "low_score" for point in frame)
                   for frame in source.positions)
    report = summarize_quality(source, states, max_short_gap_s=.15)
    assert report["joint_states"]["low_score"] == 3
    assert any(gap["joint"] == "left_wrist" for gap in report["long_missing_runs"])


def test_quality_keeps_out_of_frame_and_no_person_distinct() -> None:
    j = JOINT_NAMES.index("left_wrist")
    source = sequence(missing=((1, j), (2, j)))
    states = [["observed"] * len(JOINT_NAMES) for _ in source.timestamps_s]
    states[1][j] = "out_of_frame"
    states[2][j] = "no_person"
    quality = summarize_quality(source, tuple(tuple(row) for row in states), max_short_gap_s=.25)
    assert quality["joint_states"]["out_of_frame"] == 1
    assert quality["joint_states"]["no_person"] == 1
    assert source.positions[1][j] is None and source.positions[2][j] is None


def test_correction_is_optional_bounded_and_preserves_real_local_event() -> None:
    j = JOINT_NAMES.index("left_wrist")
    source = sequence(wrist_offsets={2: .04, 3: .10, 4: .10})
    disabled = correction_preview(source, enabled=False)
    corrected = correction_preview(source, enabled=True, max_displacement=.01)
    assert disabled.positions == source.positions
    assert corrected.displacement[2][j] <= .01 + 1e-12
    # A large, sustained local movement remains clearly separated from base.
    assert corrected.positions[3][j][0] - source.positions[0][j][0] > .08
    assert consistency_report(source)["segment_statistics"]["left_elbow:left_wrist"]["samples"] == 6


def test_correction_reduces_isolated_noise_but_cannot_fully_remove_it() -> None:
    j = JOINT_NAMES.index("left_wrist")
    source = sequence(wrist_offsets={2: .1})
    preview = correction_preview(source, enabled=True, max_displacement=.01)
    baseline_x = source.positions[0][j][0]
    noisy_x = source.positions[2][j][0]
    corrected_x = preview.positions[2][j][0]
    assert baseline_x < corrected_x < noisy_x
    assert noisy_x - corrected_x <= .01 + 1e-12
    assert corrected_x - baseline_x > .08  # known failure: capped smoother leaves most of a spike
