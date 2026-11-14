# P2 movement adapter

[Polski](../pl/p2-adapter.md)

S2.22 exports separate original-image COCO17 observations and MotionBERT-native H36M17 trajectories, retaining source identity, original frames and timestamps. It uses the exact assets and isolated environment established in [P2 feasibility](p2-feasibility.md). Metric scale remains unresolved. The native 3D record supports explicitly labeled angular diagnostics and is rejected by the existing meter-only IK interface.

## Commands and API

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose-p2 estimate-p2 --case PM_038-r002-c17
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/pose-p2 estimate-p2 --case PM_038-r001-c17
.venv/Scripts/python.exe -m pytest tests/test_p2_adapter.py -q
.venv/Scripts/python.exe -m pytest -q
```

`motion_bulbulation.p2_adapter.export_p2(dataset_root, manifest_path, case_id, output, *, python=Path('.venv-p2/Scripts/python.exe'), asset_root=Path('data/poc'), options=None)` returns the cache key, cache-hit status, record/overlay/native paths, selection counts and original inference timings. `--p2-python` overrides the isolated interpreter. No PyTorch dependency is added to the main environment. Excluded and held-out cases are rejected before inference; only the two named development cases were processed here.

`output/<cache-key>/` contains `image.json`, `world.json`, `overlay.jpg`, `native-detections.json`, `normalized-input.npy`, `native3d.npy`, `transforms.json`, `inference.json`, `request.json`, `worker.log` and `cache.json`. The filename `world.json` follows the existing adapter API; its declared frame is `motionbert_native`, not calibrated world coordinates.

## Joint mapping and confidence

The 2D record contains the 17 observed COCO joints in pixels, x right and y down, with no derived points. The 3D order is pelvis, right hip/knee/ankle, left hip/knee/ankle, spine, neck, nose, head, left shoulder/elbow/wrist and right shoulder/elbow/wrist.

| H36M location | COCO input support | Derived |
| --- | --- | --- |
| Pelvis | Mean of left/right hip | Yes |
| Spine | Mean of the shoulder midpoint and hip midpoint | Yes |
| Neck | Mean of left/right shoulder | Yes |
| Head | Mean of left/right eye; proxy, not observed head top | Yes |
| Nose and limb joints | Corresponding named COCO point | No |

`transforms.json` records contributors and semantics per joint; the 3D record carries matching derived-point flags. The bridge follows the provisional Halpe conversion independently checked in S2.21. Input arrays retain the smoke's float32 intermediate conversion and the official H36M order. This verifies implementation correspondence, not anatomical equivalence to motion-capture joints.

The 3D record's confidence is the minimum confidence of its contributing 2D observations. It describes input support, not a MotionBERT confidence estimate or calibrated 3D error. To match the official converter, the network's spine confidence averages the neck/pelvis channels, while the validity mask uses the minimum of all four contributing joints. Every supported point must reach the configured keypoint threshold, initially 0.5. A finite prediction with insufficient support is retained in the native array but marked invalid in the movement record. Downstream features honor that mask.

## Selection, normalization and temporal policy

YOLO uses image size 640 and box threshold 0.25. Selection requires the hip midpoint inside the frozen manifest ROI and both hips, knees and ankles at confidence at least 0.5. Exactly one eligible candidate is required. Each original detection, selected index and rejection reason is preserved. Missing/ambiguous frames retain their original place, missing coordinates and invalid masks. This completeness policy is stricter than P1 and may reduce coverage. It is not identity recognition.

Normalization matches the [pinned official utility](https://github.com/Walter0807/MotionBERT/blob/705d3a95354db8bdb696b3492e47a3b5537174ff/lib/utils/utils_data.py): take nonzero-confidence mapped coordinates over all selected frames of the repetition; let `s=max(xmax-xmin, ymax-ymin)` and `o=(minimum+maximum-s)/2`; apply `clip(2*((xy-o)/s-0.5), -1, 1)`, then float32 conversion. Preserve crop bounds, origin and pixel scale per case. These transforms belong to metadata, not shared query/reference options. A degenerate crop withholds lifting. Global crop bounds may use observations on both sides of a gap, but temporal model context never crosses that gap.

Contiguous selected frames are split into nonoverlapping windows of at most 243. The last short window is kept short; there is no padding, interpolation, duplication or blending. Missing/ambiguous frames and nonconsecutive original indices split model context. The exact backbone and strict checkpoint loading are preserved. Prediction averages original and horizontally flipped inference using the official left/right permutation. With `rootrel=False`, only root z in each window's first frame is zeroed. Root trajectories are not centered per frame, and window boundaries can introduce discontinuities. Every window and its root-zero frame is recorded.

## Native units and cache guarantees

The 3D record declares `units=model_normalized`, `coordinate_frame=motionbert_native`, `metric_ready=false`, explicit uncertainty and `angular_diagnostic_only=true`. It cannot be relabeled as meters while retaining that native frame. `extract_features` permits its 3D knee angles as diagnostics; 2D image projections remain rejected. Trunk inclination stays unavailable without verified gravity. Neither reference trajectories nor target-derived body scale are used. Existing P1 schemas and caches remain valid.

Cache identity includes case and video SHA-256, manifest, ROI, exact model/source/config hashes, implementation hashes, software versions, adapter revision and options. Input video and model assets are verified before every lookup. Cache hits recheck the complete artifact set and checksums, record schemas/provenance/frame indices/timestamps, native-array equality and finite nonnegative recorded inference times. Corrupt or incomplete entries are recomputed. Query/reference provenance satisfies the existing comparison signature and report source contracts.

The worker timeout is saved before launch: `min(1800, max(120, int(60 + 2.5*frame_count)))` seconds. This uses a 20-fold margin over the S2.21 sub-10-second 80-frame smoke, plus startup allowance. Inference remains local with existing cache/settings isolation.

## Verification evidence

`data/poc/runs/s2-22/summary.json` records first exports, verified cache reruns, source-linked features, matching query/reference signatures and the independent official-output comparison. The selected-person overlays for both cases were visually checked.

| Case | Original frames | Selected | Valid knee features | Worker time | YOLO / lifting compute |
| --- | --- | --- | --- | --- | --- |
| Query PM_038-r002-c17 | 201 through 280 | 80/80 | 80/80 each side | 3.341 s | 2.260 / 0.038 s |
| Reference PM_038-r001-c17 | 130 through 200 | 71/71 | 71/71 each side | 3.055 s | 2.135 / 0.028 s |

Both cache reruns were hits with unchanged original timing evidence. CUDA compute timings synchronize the device; worker time additionally includes initialization, decoding and serialization. These are integration timings, not a P1/P2 speed comparison.

The 80-frame native output exactly matched `data/poc/runs/s2-21/real-motionbert/X3D.npy` from the independently executed official entrypoint: maximum absolute difference 0 with acceptance tolerance `1e-5`. Both files and hashes are recorded. This checks mapping, normalization, flip averaging and the short-window root convention against official code; it does not establish metric accuracy.

All 228 host tests passed, including 22 P2 adapter tests covering mapping, support confidence, missing/ambiguous frames, 243/244/486-frame boundaries, frame-index gaps, unit/IK guards, source/config/ROI/software cache identity, corrupted artifacts/timings and held-out rejection. No all-development batch or held-out evaluation ran in S2.22.
