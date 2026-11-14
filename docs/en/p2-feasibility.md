# P2 native feasibility check

[Polski](../pl/p2-feasibility.md)

S2.21 runs the exact YOLO26s Pose and `FT_MB_lite_MB_ft_h36m_global_lite` models locally. Both produce real model outputs. This is availability evidence, with a provisional real-video bridge; the validated, cached movement adapter belongs to S2.22. No participant 5 data or motion-capture trajectories enter inference.

## Reproduce

The isolated `.venv-p2` uses CPython 3.11.15, torch 2.11.0+cu128, torchvision 0.26.0+cu128 and ultralytics 8.4.212. `requirements-p2.txt` pins the complete tested environment. The main `.venv` is unchanged. CUDA was verified on NVIDIA GeForce RTX 4070 Ti SUPER (16 GB). This smoke runner requires CUDA because the original entrypoint loads DataParallel checkpoint keys; CPU compatibility is not claimed.

```powershell
uv --cache-dir .uv-cache venv .venv-p2 --python 3.11.15
uv --cache-dir .uv-cache pip install --python .venv-p2/Scripts/python.exe torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128
uv --cache-dir .uv-cache pip install --python .venv-p2/Scripts/python.exe -r requirements-p2.txt
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-21 p2-smoke --case PM_038-r002-c17
.venv/Scripts/python.exe -m pytest -q
```

`p2_smoke.py` verifies or acquires pinned assets, extracts source, records compatibility patches and launches `p2_worker.py` in a separate interpreter. It rejects held-out/excluded cases before acquisition. Settings, matplotlib and torch caches stay in `data/poc/`; Ultralytics sync is disabled and inference uses local files. Asset acquisition checks disk space. Approximately 30.98 GiB remained after the smoke, within the 15 GiB additional-storage soft cap and above the 10 GiB reserve.

## Exact assets

| Asset | Source and SHA-256 |
| --- | --- |
| YOLO26s Pose | [Official release](https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26s-pose.pt), asset 340096240, 24,151,790 bytes; `a083adb42303728ae14c4bd6bd56d80da46f82fb2564dbd6f31dcc92ea321646`, matching the upstream release digest. |
| MotionBERT checkpoint | [Author's mirror](https://huggingface.co/walterzhu/MotionBERT/resolve/370a9196aa3c89198b134c82476143b01c0fb32c/checkpoint/pose3d/FT_MB_lite_MB_ft_h36m_global_lite/best_epoch.bin), 64,099,897 bytes; `9811155371db4ca5d20f31a36a232d41012e12e1333882888a564d741861148f`, matching mirror LFS metadata. |
| MotionBERT source | [Pinned archive](https://codeload.github.com/Walter0807/MotionBERT/zip/705d3a95354db8bdb696b3492e47a3b5537174ff); `8976c56aecc45550aa0c6dfb0d13950cc660d224afd3b92f4d1bdd7248fee30d`. |
| Model configuration | `configs/pose3d/MB_ft_h36m_global_lite.yaml`; `672bb3ae05e89966acfbf395d601c7a22df0d2c038942d8ac0e585bce23dc8da`. |

The source declares [Apache 2.0](https://github.com/Walter0807/MotionBERT/blob/705d3a95354db8bdb696b3492e47a3b5537174ff/LICENSE). Ultralytics documents [AGPL-3.0 and commercial licensing](https://www.ultralytics.com/license). These links preserve upstream terms; this smoke does not establish a separate checkpoint redistribution grant.

The official architecture is unchanged: DSTformer, 256 feature dimensions, depth 5, eight heads, 17 joints, maximum 243 frames, flip averaging enabled and `rootrel=False`. Strict checkpoint loading succeeds. No smaller detector or different checkpoint was substituted.

## Official example and compatibility

The [official example](https://github.com/Walter0807/MotionBERT/blob/705d3a95354db8bdb696b3492e47a3b5537174ff/docs/inference.md) runs `infer_wild.py` on video metadata and Halpe26 JSON. The archive contains no bundled sample detections. We independently run this entrypoint on a deterministic, locally generated 16-frame Halpe26 fixture and accompanying video. It is synthetic test input, not official example data or AlphaPose inference.

The reproducible patch function changes only these compatibility details, preserving original and patched hashes in `request.json` and `summary.json`:

- Set DataLoader workers to zero and remove worker-only prefetch/persistence options to avoid Windows spawning from the unguarded entrypoint.
- Add `weights_only=False` for the trusted, hash-verified historical checkpoint under modern PyTorch.
- Omit the renderer's unused SMPL mesh import. Skeleton rendering is unchanged; mesh dependencies and assets are unnecessary.

## Observations and boundaries

Artifacts are under `data/poc/runs/s2-21/`. `yolo-native.json` retains all 80 frames, original indices 201 through 280, timestamps and every detected person's native COCO17 image coordinates/confidence. YOLO predicts 2D pixels, not 3D. Predictions at image size 640 and box threshold 0.25 detected the central performer and a low-confidence partial edge candidate in every frame. Overlays at 201, 240 and 280 were visually inspected.

The first strict single-box bridge rejected this ambiguity. The documented smoke rule now requires a hip midpoint inside the manifest ROI and confidence at least 0.5 for both hips, knees and ankles, with exactly one eligible detection. Index 0 is selected in all 80 frames. This conservative completeness rule may reduce coverage relative to P1 and requires evaluation in S2.22.

For real lifting, COCO17 is copied into Halpe slots 0 through 16. Head is an eye-midpoint proxy, neck the shoulder midpoint and pelvis the hip midpoint; derived confidence is the minimum of the two contributors. Unused foot slots are zero. The official Halpe-to-H36M conversion and whole-sequence `crop_scale([1,1])` normalization then run unchanged. This is an explicit provisional mapping, especially for the head, not anatomically verified correspondence.

`official-motionbert/X3D.npy` contains finite, nonconstant 16 x 17 x 3 output from the independent fixture. `real-motionbert/X3D.npy` contains finite, nonconstant 80 x 17 x 3 output from real YOLO detections. Both official render videos are saved; the synthetic render was decoded and visually inspected. Neither short sequence needs padding or multiple temporal windows. Longer-window boundaries remain S2.22 work.

One measured run took 2.907 s for all YOLO predict calls, including 2.302 s for the first call; peak allocated CUDA memory was 102,408,704 bytes. Official lifting wall times including imports and rendering were 3.810 s for the synthetic fixture and 6.868 s for the real repetition. Reruns retain their own exact timing in `summary.json`; these are smoke timings, not a speed comparison.

MotionBERT output remains in native normalized image-related coordinates. Input x points right and y down; metric scale, gravity and the physical depth-axis interpretation are unverified. `rootrel=False` only zeros first-frame root z in the official script, so this is not per-frame root centering. Do not relabel output as meters or feed it directly into metric IK. No accuracy or model-superiority claim follows from finite output.

The full suite passed 206 tests, including asset corruption rejection, source-patch drift rejection, the held-out guard, explicit derived confidence and ambiguous/missing/outside-ROI selection checks.
