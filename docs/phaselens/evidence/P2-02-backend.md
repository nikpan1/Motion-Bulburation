# P2-02 — Pose backend selection and first real frame

Decision and candidate comparison: [Decision 0002](../../decisions/0002-pose-observation-backend.md).

On 2026-10-18, the pinned YOLO11n-pose release weight was downloaded from
the official GitHub release into ignored local storage. `sha256sum` returned
`869e83fcdffdc7371fa4e34cd8e51c838cc729571d1635e5141e3075e9319dc0`.
Python version was 3.12.14; installed versions after pinning were Ultralytics
8.4.182, PyTorch 2.5.1+cpu, Torchvision 0.20.1+cpu, OpenCV 4.12.0 and NumPy
2.2.6. In the first direct invocation, the decoder supplied source frame at
3.0 s from the authorized engineering reference; `YOLO(local_path).predict`
on CPU returned one box, 17 two-coordinate landmarks and score 0.92568.

The model was **actually loaded and run**; the release asset was not merely
listed as a URL. The weight stays out of Git. Media rights, model license and
the lack of cross-view/3D evidence are separated in Decision 0002. This smoke
does not quantify accuracy. Adapter-specific failure and identity checks are
verified under P2-03.
