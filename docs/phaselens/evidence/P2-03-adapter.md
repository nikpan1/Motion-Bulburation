# P2-03 — Adapter and person policy

The pinned `YoloPoseBackend` checks the local weight SHA-256 before loading,
accepts only `cpu` or an explicit `cuda:N`, and converts a decoded display RGB
frame to a YOLO input. `parse_yolo_result` requires a box, box score, and
exactly 17 x/y points and scores for every detected person. It rejects missing,
wrong-shaped or non-finite arrays. `SinglePersonTracker` emits no pose if more
than one person appears, the box center jumps more than 0.25 of the image
diagonal in normalized coordinates, or a detected subject reappears after any
loss. A disappearance longer than 1.0 s is a separate failure. This policy
is intentionally conservative: a nearby replacement cannot be identified
from box geometry. Early empty frames are allowed until the first detection;
an all-empty clip fails.

Real CPU integration, `configs/observation.yaml`, 2026-10-18:

| Video | Run bundle | Sample frames | Detection/quality outcome |
| --- | --- | ---: | --- |
| Reference | `.artifacts/phaselens/runs/p2-reference-gate/` | 103 | One visible subject at every sample; 1,567/1,751 joint slots observed. |
| Execution | `.artifacts/phaselens/runs/p2-execution-gate/` | 60 | One visible subject at every sample; 900/1,020 slots observed. |

Both contain `raw-detections.json`, `pose.json`, `frame-mapping.json` and an
`ok` manifest. The first direct model invocation at reference PTS 3.0 s
returned one box, `1×17×2` landmark shape and score 0.92568. Tests in
`tests/observations/test_backend_skeleton.py` simulate two people, short
loss/reappearance, a center jump and a long gap, plus malformed model output.
The real missing-model CLI run `.artifacts/phaselens/runs/p2-missing-model/`
has `unsupported_input`, `BackendError`, and no `pose.json` or success marker.

This is a single-person *policy*, not appearance-based identity recognition.
It cannot prove identity during uninterrupted overlapping subjects or certify
anatomical accuracy. Multi-person input and any reidentification after loss
need a future tracker or an explicit rejection.
