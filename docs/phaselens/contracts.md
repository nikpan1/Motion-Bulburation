# PhaseLens interchange contracts (v1.0.0)

These Python dataclasses establish a serializable boundary between ingestion, pose observation, correspondence, difference detection, and run tracking. They validate structural facts, not clinical correctness. All durations and intervals are in **seconds in the original source video**; frame numbers and time-normalized fractions cannot be substituted. Read the complete machine-readable example in [`configs/contracts/examples/contracts-v1.json`](../../configs/contracts/examples/contracts-v1.json).

| Contract | Purpose | Identity and provenance | Main validity checks |
| --- | --- | --- | --- |
| `VideoAsset` | Identify an RGB clip and its authorized source interval | `asset_id`, `source_id`, `source_uri`, `task_id`, exercise family, optional subject/session, license/uses, SHA-256, provenance | Positive interval within known duration; original frame timestamps strictly increasing and within interval |
| `PoseSequence` | Timestamped 2D or metric 3D joint observations | `sequence_id`, `video_asset_id`, `skeleton_id`, ordered `joint_names`, provenance | One pose/visibility vector per timestamp; joint count and dimensionality; compatible frame and units; strictly increasing source timestamps |
| `PairSpec` | Bind the intended reference and execution of one task | Pair and all four asset/sequence IDs, task ID, original intervals, provenance | Different source assets; `validate_sequences` checks IDs, skeleton, exact joint order, representation, frame, units, and observable intervals |
| `AlignmentResult` | Map reference to execution source time | Alignment/pair/sequence IDs, method ID, provenance | Status/path agreement, monotone original-time path, bounds and pair identity; no asserted path on a non-`ok` result |
| `DifferenceEvent` | Report an observed region–time deviation | Event/pair/alignment IDs, region, observed feature, original intervals, provenance | At least one interval present; confidence in `[0,1]`; event can be attached only to an `ok` alignment and must remain within its source intervals |
| `RunManifest` | Identify repeatable inputs, software state, and outputs | Run ID, UTC creation time, artifact IDs/types, code revision and dirty flag, hashes, environment, seed, output IDs, provenance | Valid SHA-256 digests and UTC time; non-`ok` run requires a reason code |

Each object has `schema_version="1.0.0"`, `to_dict()` (JSON-native values), and `from_dict()` (validated parse). Unknown fields and unsupported versions fail explicitly. The example fixture uses illustrative identifiers, paths, and hashes; it is **not** evidence that any RGB clip exists or was evaluated. Producers should persist these objects as UTF-8 JSON. A schema change needs an explicit version increment and migration, not silent field coercion.

## Pose representation and missingness

The PoC permits the following exact combinations:

| `representation_type` | `coordinate_frame` | `units` | Values per observed joint |
| --- | --- | --- | --- |
| `image_2d` | `image_pixels` | `pixels` | `(x, y)` |
| `normalized_2d` | `normalized_image` | `unit_interval` | `(x, y)` |
| `camera_3d` | `camera_metric` | `meters` | `(x, y, z)` |
| `world_3d` | `world_metric` | `meters` | `(x, y, z)` |

`positions[frame][joint]` is `null` when that joint is unavailable; its visibility must be `null` or zero. An observed position requires a visibility value above zero. A 3D position always requires three actual finite coordinates. The contract therefore rejects a 2D position mislabeled as 3D and a zero-confidence `(x, y, 0)` placeholder, although it cannot prove whether a claimed nonzero-confidence depth estimate is scientifically sound. The extractor must report that uncertainty faithfully. `visibility` is a per-joint value in `[0,1]`, not a guarantee of correctness.

`PairSpec.validate_sequences(ref, execution)` requires **identical ordered joint names**; it does not silently reorder or project skeletons. Viewpoint differences remain possible and must be handled by an explicit later transformation with its own provenance. Comparing image-pixel coordinates across camera views merely because both sequences have `image_2d` is scientifically invalid; matching contracts indicate compatible storage, not valid geometry.

## Status and evidence meaning

| Status | Meaning | Path/event policy |
| --- | --- | --- |
| `ok` | Required observations and a defensible correspondence are available | `AlignmentResult` has a path; zero difference events is valid |
| `insufficient_observation` | Missing, occluded, or too-short evidence prevents a claim | No path or difference events; record reason code |
| `ambiguous_alignment` | Several plausible correspondences remain unresolved | No asserted path or difference events; record reason code |
| `unsupported_input` | The task, representation, or input cannot be handled by this run | No path or difference events; record reason code |
| `technical_failure` | The pipeline failed unexpectedly | No path or difference events; preserve diagnostic reason code |

`DifferenceEvent` describes a visible difference. Its `task_relevance` is initially `unknown`; `expert_supported`, `expert_rejected`, and `uncertain` encode later human judgment. A deviation from a reference is not automatically a bad or unsafe exercise performance. No recommendation or medical-safety claim is part of this contract.

## Validation

Run `python -m pytest tests/contracts -q` from an installed development environment. Tests cover JSON round-trips, invalid source intervals, duplicate or reversed timestamps, incompatible units/frames/joint order, absent 3D coordinates, nonmonotone correspondence, status/path conflicts, event bounds, and run provenance. Downstream modules should call cross-object validators before processing a pair, alignment, or event.
