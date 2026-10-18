"""Offline video-to-pose observation with raw output and failure provenance."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from phaselens.biomechanics import consistency_report, correction_preview
from phaselens.contracts import PoseSequence
from phaselens.coordinates import root_relative
from phaselens.ingestion import VideoProbe, choose_frames, decode_frames
from phaselens.observation_backend import PersonPolicyError, SinglePersonTracker, YoloPoseBackend
from phaselens.quality import interpolate_preview, summarize_quality
from phaselens.skeleton import JOINT_NAMES, SKELETON_ID, map_keypoints


class ObservationError(RuntimeError):
    def __init__(self, status: str, reason_code: str, processed_frames: int):
        super().__init__(reason_code)
        self.status, self.reason_code, self.processed_frames = status, reason_code, processed_frames


@dataclass(frozen=True)
class ObservationBundle:
    pose: PoseSequence
    raw_detections: tuple[dict[str, Any], ...]
    frame_mapping: tuple[dict[str, float | int], ...]
    quality: dict[str, Any]
    normalization: dict[str, Any]
    biomechanics: dict[str, Any]
    correction: dict[str, Any]
    interpolation: dict[str, Any]
    previews: tuple[Any, ...]
    processing_seconds: float


def observe_video(
    probe: VideoProbe, backend: YoloPoseBackend, *, start_s: float, end_s: float,
    sample_fps: float, min_joint_score: float = 0.3, max_missing_s: float = 0.6,
    max_center_jump_fraction: float = 0.25, interpolation_max_gap_s: float = 0.25,
    correction_enabled: bool = False, preview_every_s: float = 1.0,
) -> ObservationBundle:
    selected = choose_frames(probe, start_s=start_s, end_s=end_s, sample_fps=sample_fps)
    tracker = SinglePersonTracker(max_missing_s=max_missing_s,
                                  max_center_jump_fraction=max_center_jump_fraction)
    positions = []
    visibilities = []
    states = []
    raw = []
    mapping = []
    previews = []
    next_preview_s = start_s
    started = time.perf_counter()
    for frame in decode_frames(probe, selected):
        try:
            detections = backend.predict(frame.rgb, frame.display_width, frame.display_height)
            person = tracker.select(detections, timestamp_s=frame.source_timestamp_s,
                                    width=frame.display_width, height=frame.display_height)
        except PersonPolicyError as exc:
            status = "unsupported_input" if exc.reason_code == "multiple_people_detected" else "insufficient_observation"
            raise ObservationError(status, exc.reason_code, len(positions)) from exc
        raw.append({
            "source_frame_index": frame.source_index,
            "source_timestamp_s": frame.source_timestamp_s,
            "people": [{"box_xyxy_pixels": person.box_xyxy, "box_score": person.box_score,
                        "keypoints_xy_pixels": person.xy_pixels,
                        "keypoint_scores_uncalibrated": person.keypoint_scores}
                       for person in detections],
        })
        if person is None:
            coords = tuple(None for _ in JOINT_NAMES)
            visible = tuple(None for _ in JOINT_NAMES)
            state = tuple("no_person" for _ in JOINT_NAMES)
        else:
            coords, visible, state = map_keypoints(
                person.xy_pixels, person.keypoint_scores,
                width=frame.display_width, height=frame.display_height,
                min_score=min_joint_score,
            )
        positions.append(coords)
        visibilities.append(visible)
        states.append(state)
        mapping.append({"sample_index": len(mapping), "source_frame_index": frame.source_index,
                        "source_timestamp_s": frame.source_timestamp_s})
        if frame.source_timestamp_s + 1e-8 >= next_preview_s:
            previews.append((frame, coords))
            next_preview_s = frame.source_timestamp_s + preview_every_s
    if not tracker.ever_seen:
        raise ObservationError("insufficient_observation", "no_person_detected", len(positions))
    pose = PoseSequence(
        sequence_id=f"pose-{probe.sha256[:16]}-{selected[0].index}-{selected[-1].index}",
        video_asset_id=f"video-{probe.sha256[:16]}",
        skeleton_id=SKELETON_ID,
        joint_names=JOINT_NAMES,
        representation_type="normalized_2d",
        coordinate_frame="normalized_image",
        units="unit_interval",
        timestamps_s=tuple(item["source_timestamp_s"] for item in mapping),
        positions=tuple(positions),
        visibility=tuple(visibilities),
        source_interval_s=(start_s, end_s),
        provenance={"video_sha256": probe.sha256, "model_sha256": backend.model_sha256,
                    "sampling_policy": "first_source_pts_at_or_after_crop_grid",
                    "camera_assumption": "uncalibrated_2d_same_view_only"},
    )
    quality = summarize_quality(pose, tuple(states), max_short_gap_s=interpolation_max_gap_s)
    quality["per_frame_joint_states"] = states
    imputed = interpolate_preview(pose, max_gap_s=interpolation_max_gap_s)
    interpolation = {"max_gap_s": interpolation_max_gap_s,
                     "imputed_mask": imputed.imputed,
                     "imputed_positions": imputed.positions,
                     "use_for_primary_comparison": False}
    try:
        normalized = root_relative(pose)
        normalization = {"available": True, "units": normalized.units, "axes": normalized.axes,
                         "scale_image_fraction": normalized.scale,
                         "per_frame_root": normalized.roots,
                         "positions": normalized.positions,
                         "transform_reversible": True}
    except ValueError as exc:
        normalization = {"available": False, "reason": str(exc), "transform_reversible": False}
    correction = correction_preview(pose, enabled=correction_enabled)
    return ObservationBundle(
        pose, tuple(raw), tuple(mapping), quality, normalization,
        consistency_report(pose),
        {"enabled": correction.enabled, "positions": correction.positions,
         "displacement_image_fraction": correction.displacement,
         "raw_pose_preserved": True},
        interpolation, tuple(previews), time.perf_counter() - started,
    )
