# P1 local pose-estimation feasibility

[Polski](../pl/pose-feasibility.md)

## Verified implementation

On 2026-11-14, the official MediaPipe Pose Landmarker Full ran locally on Windows with CPython 3.11.15 and the CPU delegate. `uv.lock` pins MediaPipe 1.2.3, OpenCV contrib 5.0.0.93 and NumPy 2.4.6. Only the contrib OpenCV distribution is installed because it also provides `cv2`. No GPU or cloud service was required for this check. Follow [environment setup](runtime.md) before running:

```powershell
.venv/Scripts/motion-bulbulation.exe --config configs/poc.toml --output-dir data/poc/runs/s2-2 pose-smoke --start-frame 130 --frame-count 10
```

The default input is development participant 4's `data/rehab24-6/videos/Ex6/PM_038-Camera17-30fps.mp4`. `--video` selects another video. The implementation in `src/motion_bulbulation/pose_smoke.py` follows the [official Python API](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python): VIDEO mode, one pose, monotonically increasing millisecond timestamps, detection/presence/tracking thresholds of 0.5, no segmentation mask.

## Weights and usage terms

The command downloads the [official Full float16 version 1 bundle](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task) if absent, then verifies its SHA-256. A mismatching existing file is rejected without replacement.

- Local path: `data/poc/models/pose_landmarker_full.task`.
- Size: 9,398,198 bytes.
- SHA-256: `5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1`.
- MediaPipe software is distributed under [Apache License 2.0](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE). The documentation's content license is not treated as a weights license. A separate license statement embedded in the downloaded weights has not been verified; the weights are fetched from the official distribution for this local feasibility experiment and are not committed or redistributed. See the official [BlazePose GHUM model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf) for model context; its retrieval timed out during this check.
- The input sample retains the usage terms recorded in [the data documentation](data.md).

## Observed output and limitations

The run saved `data/poc/runs/s2-2/native-pose.json` and `preview.jpg`. All 10 frames, decoded indices 130 through 139, produced one pose with 33 image landmarks and 33 world landmarks. Each landmark retains its name, x/y/z, visibility and presence. The JSON also records video/model hashes, software versions, timestamps, options and per-frame inference duration. The preview was inspected: the skeleton follows the single visible participant.

Measured initialization took 0.095 s; the ten inference calls totaled 0.147 s, about 14.7 ms per frame. This small CPU smoke test excludes decoding, rendering, hashing and writing from inference timing and is not a throughput benchmark.

Image x/y are normalized coordinates and image z is estimated relative depth. World coordinates are estimated meters with the hip midpoint as origin, in MediaPipe's native frame. They provide a candidate 3D input for subsequent experiments, without establishing metric accuracy, laboratory alignment or a gravity axis. The output is an estimate, not motion-capture ground truth. The 33 names follow MediaPipe order: face landmarks, shoulders, elbows, wrists and hand points, hips, knees, ankles, heels and foot indices.

Before S2.8, the common movement record must define mappings and missing/confidence handling. Before biomechanical fitting, body axes, scale and observation correspondence must be explicit. This smoke run uses zero-based decoded frames; the annotation indexing convention is left to S2.3. Eight focused tests passed with `.venv/Scripts/python.exe -m pytest -q`, including rejection of altered model weights and invalid frame intervals. An additional real-output check verified 33 landmarks in each coordinate representation and strictly increasing timestamps.
