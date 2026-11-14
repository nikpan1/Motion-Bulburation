# Visual movement adapter

[Polski](../pl/pose-adapter.md)

S2.8 connects the [verified MediaPipe Full model](pose-feasibility.md) to the streaming repetition reader and `MovementRecord`. Run from the repository root:

```powershell
.venv/Scripts/motion-bulbulation.exe --output-dir data/poc/pose estimate-pose --case PM_038-r002-c17
.venv/Scripts/motion-bulbulation.exe --output-dir data/poc/pose estimate-pose --case PM_038-r001-c17
.venv/Scripts/python.exe -m pytest -q
```

`export_pose(dataset_root, manifest_path, case_id, model, output, options=None, ...)` in `src/motion_bulbulation/pose_adapter.py` returns the paths of `world.json`, `image.json`, `overlay.jpg` and a cache key. Load trajectories with `MovementRecord.load(path)`. Held-out and excluded cases require explicit overrides. HD video frames are consumed one at a time; only landmark arrays remain in memory.

## Selection and observations

Inference processes the full original image in VIDEO mode with up to two detected people. The manifest ROI is normalized `[left, top, right, bottom]`. Exactly one detected hip midpoint must lie inside it. Zero candidates produce `missing_or_outside_roi`; two produce `ambiguous`. Both retain the original frame and timestamp with missing coordinates and a false validity mask. This is a conservative selection rule for the annotated single performer, not identity recognition; undetected bystanders or identity replacement remain limitations. ROI filtering does not crop or rescale the image.

Both records use the 33 canonical names in `LANDMARK_NAMES`. The world record contains estimated meters in the native hip-centered MediaPipe frame. It does not establish gravity, laboratory orientation or metric accuracy. The separate image record contains normalized x/y in original image coordinates; relative image z is deliberately excluded. The original frame indices and exact `index / fps` times are preserved; rounded milliseconds are used only at the model API boundary. Dataset annotation synchronization remains provisional as recorded by the audit.

`confidence` preserves visibility. `extras.presence` preserves the distinct presence likelihood. A landmark is valid when its coordinates are finite and both scores are at least 0.5. Low-confidence coordinates remain available but masked; absent or ambiguous poses have null serialized coordinates/scores. These scores are not calibrated geometric errors. The defaults also use detection and tracking thresholds of 0.5. Custom score thresholds can be passed in the API options and change the cache key.

## Cache integrity and verification

Each cache directory is named by the SHA-256 of the complete manifest case, manifest hash, model hash, options, software versions and adapter revision. These include video checksum, person/ROI and selected bounds. Every invocation rehashes the source video and verifies the pinned model before looking up cached results. Modified frozen inputs are rejected. Cache hits require matching record/overlay checksums, valid movement records and exact original indices/times; corrupt or incomplete entries are recomputed.

On 2026-11-14 the query `PM_038-r002-c17` produced 80 frames (201 through 280), all selected, with 1.799 s of inference. Its reference `PM_038-r001-c17` produced 71 frames (130 through 200), all selected, with 1.479 s of inference. World landmark validity was 100% and 99.957% respectively; knee observations were valid throughout both. Both first-frame overlays were inspected against the visible performer. This verifies selection on those previews, not anatomical accuracy throughout the motion. Repeating both commands returned `cache_hit: true`.

The 53-test suite passed, including ROI ambiguity/missing cases, input/ROI/model/software/options cache-key changes, corrupted-cache recovery and rejection of modified video/model assets even when a cache exists. Outputs remain ignored under `data/poc/pose/`; reference motion-capture data are not used by this adapter.
