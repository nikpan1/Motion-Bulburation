# Decision 0002 — Pinned 2D pose observation backend

**Date:** 2026-10-18. **Status:** accepted for the Plan 2 same-view engineering path. This is not a decision that 2D is adequate for cross-view or clinical assessment.

## Decision

Use **Ultralytics YOLO11n-pose** through Python package `ultralytics==8.4.182`
on CPU for the initial observation adapter. Use the official `yolo11n-pose.pt`
release asset from
[`ultralytics/assets` v8.3.0](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n-pose.pt),
SHA-256 `869e83fcdffdc7371fa4e34cd8e51c838cc729571d1635e5141e3075e9319dc0`.
The model emits 17 COCO-order 2D keypoints, detection boxes and per-keypoint
scores. In PhaseLens the canonical coordinates are image-normalized x/y, not
metric 3D; raw pixel outputs and masks are retained. A 2D view cannot establish
depth, joint centers, contact forces or camera-view invariance.

Pin the local CPU stack with [`requirements-observation-cpu.txt`](../../requirements-observation-cpu.txt):
`torch 2.5.1+cpu`, `torchvision 0.20.1+cpu`, `ultralytics 8.4.182`,
`opencv-python 4.12.0.88` (observed `numpy 2.2.6`). FFmpeg 7.1.5 supplies
decoding. Model access is an explicit local path and SHA-256 check; extraction
must fail if the model file is absent or changed, without auto-download.

## Candidate comparison

| Candidate | Modality and person count | Availability/rights checked here | Decision |
| --- | --- | --- | --- |
| [Ultralytics YOLO11 pose](https://github.com/ultralytics/ultralytics) | RGB → multi-person boxes + 17 COCO 2D landmarks | Exact PyPI package installed and local official release weight downloaded and hashed. PyPI declares AGPL-3.0; [project license](https://github.com/ultralytics/ultralytics/blob/main/LICENSE) and enterprise terms must be reviewed before any product. Weight artifact is publicly accessible but its separate redistribution terms were not established. | Selected for a conservative multi-person policy and a locally reproducible CPU smoke run. Research use only under the available license; no product-rights claim. |
| [MediaPipe Pose](https://github.com/google-ai-edge/mediapipe) 0.10.21 | RGB → pose landmarks; legacy Pose solution targets one prominent person, with predicted relative depth/world landmarks | CPython 3.12 wheel listed on PyPI and project code is Apache-2.0. Bundled weights and their provenance were not audited in this plan. | Deferred: a one-person output cannot by itself establish that another person has entered and avoid a silent target switch. It remains a possible single-subject fallback after separate model/rights inspection. |
| [MMPose](https://github.com/open-mmlab/mmpose) | Multiple 2D/3D configurations, often detector + pose estimator | Open-source code is accessible; exact compatible checkpoint, dependency stack and coordinate convention were not locally validated. | Deferred due to extra configuration and weight uncertainty for the engineering gate. Could replace the backend after a new decision and matched comparison. |

YOLO's source license and availability do not automatically grant rights to the
training corpus or to the person in the engineering video. The pretraining
overlap with future PhaseLens research sets remains unknown. Model confidence
is a detection/landmark score, **not** a calibrated probability of geometric
correctness.

## Installation and observed smoke run

From a Python 3.12 environment and a network allowed to reach PyPI, the
PyTorch CPU wheel index and GitHub releases:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements-observation-cpu.txt
.venv/bin/python -m pip install -e '.[dev]'
mkdir -p .artifacts/phaselens/models
curl -L --fail https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n-pose.pt -o .artifacts/phaselens/models/yolo11n-pose.pt
sha256sum .artifacts/phaselens/models/yolo11n-pose.pt
```

On the real P1 engineering reference at source time **3.0 s**, the local
model loaded on CPU and returned **one person box**, keypoints shape
`1×17×2`, and box score `0.92568`. This is a smoke run, not landmark-quality
validation. The backend adapter requires explicit `device=cpu` by default;
changing device is a versioned run configuration, and no GPU speed or depth
claim follows from this CPU result. If the pinned model is missing, unsuitable
or rights cannot support future use, fail explicitly or create a new pinned
backend decision; do not silently substitute a downloaded checkpoint.
