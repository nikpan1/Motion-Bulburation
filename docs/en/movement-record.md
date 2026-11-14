# Common movement record

[Polski](../pl/movement-record.md)

`MovementRecord` in `src/motion_bulbulation/movement.py` validates and serializes a trajectory independently of its adapter. Construct it with:

| Field | Contract |
| --- | --- |
| `positions` | Float array `[T,J,2]` or `[T,J,3]`; at least one frame and joint. |
| `joint_names` | J unique nonempty names; `joint_index(name)` resolves a name. |
| `timestamps_s`, `frame_indices` | T finite nonnegative seconds and T nonnegative integers, both strictly increasing; original indices may have gaps. |
| `valid` | Boolean `[T,J]` mask; valid points must be finite. Invalid points may retain finite coordinates or NaN. Infinity is rejected. |
| `source` | `kind`, nonempty `id`, nonempty JSON `provenance`. Preferred kinds: `video_estimate`, `reference`, `model_reconstruction`, `synthetic`. |
| `coordinate_frame` | Named frame plus explicit `axes` and `origin` descriptions. Names: `mediapipe_world`, `image`, `camera`, `opensim_ground`, `dataset_native`, `synthetic`. |
| `units` | `m`, `cm`, `mm`, `px`, `normalized` or `dataset_native`; image coordinates require pixels or normalized units. |
| `confidence` | Optional `[T,J]` values with mandatory `confidence_meaning`; preserve native semantics without equating scores across estimators. |
| `metadata`, `extras` | Finite JSON objects for uncertainty, mappings and native fields such as the reference fourth component. |

Unresolved `dataset_native` coordinates require `dataset_native` units, nonempty `metadata.uncertainty` and `metadata.metric_ready: false`. They are not meters. MediaPipe world records can use `m` with the pelvis origin and explicitly uncalibrated axes described in metadata; this does not establish laboratory calibration.

Adapters should expose shared joints as `left_hip`, `left_knee`, `left_ankle`, `right_hip`, `right_knee`, `right_ankle`, `left_shoulder`, `right_shoulder`, preserving native labels and mapping in provenance. The schema permits arbitrary unique names. Store image 2D and world 3D as separate records; never combine normalized image XY with relative image Z for Euclidean movement features.

Use `record.save(path)` / `MovementRecord.load(path)` or `to_dict()` / `from_dict()`. NaN becomes JSON `null` and returns as NaN, with the validity mask preserved; JSON writing forbids nonstandard NaN literals. Serialization revalidates mutable arrays. Source aliases `video_pose`, `reference_trajectory`, and `biomechanical_reconstruction` are also accepted.

`.venv/Scripts/python.exe -m pytest -q` passes all 40 tests, covering round trips, source identity, missing values, native uncertainty, dimensions, chronology and invalid metadata.
