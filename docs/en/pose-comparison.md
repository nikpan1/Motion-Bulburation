# E1: complete pose-route comparison

[Polski](../pl/pose-comparison.md)

Both P1 MediaPipe Full and P2 YOLO26s Pose plus MotionBERT completed all **33 scored development views, representing 18 physical performances of one participant**, and four unique reference views. Three excluded views remain explicit metadata outcomes, accounting for all 40 development entries. All 74 eligible case/route calls succeeded. No held-out inference or target loading occurred.

This compares complete pose routes, including their different 3D reconstruction, confidence and person selection. It is not an isolated 2D detector benchmark. Primary ground-truth accuracy remains unavailable because synchronization, anatomical correspondence, stored units and projection conventions are unverified. These results do not select a winner or change downstream fitting, alignment or correction thresholds.

## Reproduction and evidence

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-24 compare-pose-routes
.venv/Scripts/python.exe -m pytest tests/test_pose_comparison.py -q
.venv/Scripts/python.exe -m pytest -q
```

API: `pose_comparison.run_pose_comparison(dataset_root, manifest_path, audit_path, output, *, p1_cache, p2_cache, p1_model, p2_python)`. It reuses `data/poc/pose` and `data/poc/pose-p2`. P1 runs in a bounded subprocess with limit `min(1920,max(240,int(180+2.5*frame_count)))` seconds. E1 calls the P2 adapter directly; that adapter owns its single GPU worker and terminates it on its existing timeout, without an outer process that could leave an orphan. P2 asset/environment preflight has separate bounded operations. Failures retain reasons and do not stop the other route or later cases.

The [protocol](../../data/poc/runs/s2-24/protocol.json) was frozen before new inference or metrics. It fixes cases, models, options, joints, masks, transformations and aggregation. Conflicting rules in the same directory are rejected. [summary.json](../../data/poc/runs/s2-24/summary.json), [the preserved first run](../../data/poc/runs/s2-24/history/summary-001.json) and [HTML index](../../data/poc/runs/s2-24/index.html) link all cases. Later completed runs receive separate history snapshots.

Each `cases/<case-id>/metrics.json` retains per-observation values/masks, original indices, source record hashes and route outcomes/timings. Shape diagnostics preserve every transform and normalizer. Original detections and derived-point flags remain in the linked adapter records. Native reference is read only after video inference and saved as `evaluation-only-reference3d.json`; it never enters inference, calibration or IK.

## Metric definitions and restrictions

- **Image agreement:** compare the eight shared hip/knee/ankle/shoulder points. Convert P1 normalized coordinates using original width/height, retain P2 pixels and use the common pair mask. Report Euclidean pixel distance and distance divided by image diagonal. This is route agreement, not accuracy. Image-reference accuracy is withheld for both cameras, including Camera18's unresolved projection/orientation.
- **Knee angles:** retain the shared definition, 180 degrees minus the hip-knee-ankle interior angle. Match identical original zero-based inclusive indices, without shifting, interpolation or progress resampling. All three angular differences use the same P1/P2/native-reference mask per knee. Native-reference comparison assumes temporal and anatomical correspondence, without claiming either verified.
- **Separate shape diagnostic:** fit a proper similarity transform per route and frame to the same reference points, with translation, positive uniform scale and rotation determinant +1. Reflections are prohibited. Require at least six common points, including both hip-knee-ankle chains, and geometry of rank at least two. Divide aligned point distances by that frame's mean of four reference thigh/shank lengths. Both routes use identical points and normalizers. Target-derived transforms serve evaluation only, never calibration. This dimensionless measure removes scale/orientation/translation per frame, can conceal temporal inconsistencies, and remains sensitive to unverified anatomy, synchronization and handedness. It is not millimeter MPJPE or primary accuracy.

Derived head, pelvis, spine and neck points are excluded from the eight-point comparison. Estimator confidence rules remain unchanged. P1 retains native meters with unvalidated scale/orientation, P2 `model_normalized`, and reference `dataset_native`. There is no metric recasting. Gravity-dependent trunk inclination remains unavailable.

## Results and denominators

Queries contain **2,901 original view-frames** and **23,208 possible shared joint observations**. P1 has 23,102 valid observations and 2,795 complete eight-point frames; P2 has 23,208 and 2,901. Greater availability does not establish greater accuracy, and confidence scores are not calibrated across estimators.

Aggregation first averages valid observations within a view, then available views per physical performance, then the 18 performance means. Every metric is available for all 33 query views and 18 performances. Views are not independent participants or trials. Counts below describe common-mask coverage, not aggregation weights.

| Descriptive metric | Performance-macro mean | Valid / planned observations |
| --- | ---: | ---: |
| P1/P2 image agreement, fraction of diagonal | 0.005377 | 23,102 / 23,208 |
| P1/P2 knee-angle agreement | 8.497° | 5,696 / 5,802 |
| P1/native-reference knee diagnostic | 11.591° | 5,696 / 5,802 |
| P2/native-reference knee diagnostic | 12.307° | 5,696 / 5,802 |
| P1 similarity shape diagnostic, reference leg-segment units | 0.140254 | 22,360 / 23,208 |
| P2 similarity shape diagnostic, reference leg-segment units | 0.210782 | 22,360 / 23,208 |

The numerical ordering of provisional reference discrepancies does not establish superiority. Unlike S2.20's B0/B1/reference mask, 101 progress samples and pooled aggregation, E1 uses P1/P2/reference masks, original frames and performance-macro aggregation. Thus 11.591° versus the earlier P1 value is not an inference regression or improvement.

Four representative overlays for PM_038-r002, one per route/camera, were inspected. Both routes selected the same central performer. This checks identity and placement on those frames, not localization accuracy throughout the dataset.

The first mixed-cache run took **232.78 s**. P1 had **37/37 cache hits**, 11.96 s current call time and 68.81 s retained original inference time. P2 had **2/37 hits**, 216.99 s current call time and 89.85 s retained original inference time. Historical inference timing is not newly executed work on a cache hit. P1 uses CPU and P2 CUDA, so these are not hardware-independent speed comparisons. Reference views occur once in runtime counts and are excluded from query metrics.

All **258 host tests passed**, including 15 E1 checks for masks, conversion, identity, proper-similarity invariance/reflection rejection, frame mismatch, aggregation, frozen rules, held-out exclusion, timeouts and a surviving route after another route fails. Existing inference, caches and IK settings remain unchanged.

The final warm verification took **26.54 s**, with **37/37 cache hits for each route** and identical aggregate metrics to the preserved first run. It also includes removal of the redundant outer P2 process, so the elapsed-time difference is not a pure cache-speedup comparison. See `history/summary-003.json`; original inference timings remain unchanged.
