from types import SimpleNamespace

import pytest

from phaselens.observation_backend import (
    BackendError, PersonDetection, PersonPolicyError, SinglePersonTracker,
    YoloPoseBackend, parse_yolo_result,
)
from phaselens.skeleton import JOINT_NAMES, SkeletonError, map_keypoints, mirror_named_pose


def detection(x: float = 10) -> PersonDetection:
    return PersonDetection((x, 10, x + 40, 90), 0.9,
                           tuple((x + 10, 20.0) for _ in JOINT_NAMES),
                           tuple(0.9 for _ in JOINT_NAMES))


class FakeTensor:
    def __init__(self, value):
        self.value = value

    def tolist(self):
        return self.value


def fake_result(count=1, joints=17, scores=True):
    return SimpleNamespace(
        boxes=SimpleNamespace(xyxy=FakeTensor([[0, 0, 20, 80]] * count),
                              conf=FakeTensor([0.9] * count)),
        keypoints=SimpleNamespace(xy=FakeTensor([[[5.0, 10.0]] * joints for _ in range(count)]),
                                  conf=FakeTensor([[0.9] * joints for _ in range(count)]) if scores else None),
    )


def test_parser_accepts_coco_order_and_rejects_missing_outputs() -> None:
    assert len(parse_yolo_result(fake_result(2))) == 2
    assert parse_yolo_result(fake_result(0)) == ()
    with pytest.raises(BackendError, match="COCO-17"):
        parse_yolo_result(fake_result(joints=16))
    with pytest.raises(BackendError, match="per-keypoint"):
        parse_yolo_result(fake_result(scores=False))


def test_missing_weight_fails_before_model_import(tmp_path) -> None:
    with pytest.raises(BackendError, match="missing local model"):
        YoloPoseBackend(tmp_path / "absent.pt", "0" * 64)
    weight = tmp_path / "bad.pt"
    weight.write_bytes(b"not a model")
    with pytest.raises(BackendError, match="SHA-256 mismatch"):
        YoloPoseBackend(weight, "0" * 64)


def test_tracker_never_silently_switches_after_multi_person_or_gap() -> None:
    tracker = SinglePersonTracker(max_missing_s=0.6, max_center_jump_fraction=0.25)
    assert tracker.select((detection(),), timestamp_s=0, width=100, height=100)
    assert tracker.select((), timestamp_s=0.2, width=100, height=100) is None
    with pytest.raises(PersonPolicyError, match="identity_after_detection_loss"):
        tracker.select((detection(12),), timestamp_s=0.4, width=100, height=100)
    with pytest.raises(PersonPolicyError, match="multiple_people"):
        tracker.select((detection(), detection(50)), timestamp_s=0.6, width=100, height=100)
    continuous = SinglePersonTracker(max_missing_s=0.6, max_center_jump_fraction=0.25)
    continuous.select((detection(),), timestamp_s=0, width=100, height=100)
    with pytest.raises(PersonPolicyError, match="identity_jump"):
        continuous.select((detection(60),), timestamp_s=0.2, width=100, height=100)
    with pytest.raises(PersonPolicyError, match="tracking_gap"):
        tracker.select((), timestamp_s=1.2, width=100, height=100)


def test_mapping_missingness_reflection_and_joint_order() -> None:
    xy = [[40.0, 30.0] for _ in JOINT_NAMES]
    scores = [0.9] * len(JOINT_NAMES)
    xy[JOINT_NAMES.index("left_wrist")] = [20.0, 35.0]
    xy[JOINT_NAMES.index("right_wrist")] = [80.0, 35.0]
    scores[JOINT_NAMES.index("left_ankle")] = 0.1
    positions, visibility, states = map_keypoints(xy, scores, width=100, height=100, min_score=0.3)
    assert positions[JOINT_NAMES.index("left_wrist")] == (0.2, 0.35)
    assert positions[JOINT_NAMES.index("left_ankle")] is None
    assert visibility[JOINT_NAMES.index("left_ankle")] is None
    assert states[JOINT_NAMES.index("left_ankle")] == "low_score"
    mirrored = mirror_named_pose(positions)
    assert mirrored[JOINT_NAMES.index("left_wrist")] == pytest.approx((0.2, 0.35))
    assert mirrored[JOINT_NAMES.index("right_wrist")] == pytest.approx((0.8, 0.35))
    with pytest.raises(SkeletonError, match="expected 17"):
        map_keypoints(xy[:-1], scores, width=100, height=100, min_score=0.3)
