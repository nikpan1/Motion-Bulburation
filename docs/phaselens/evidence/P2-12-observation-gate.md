# P2-12 — Observation integration gate

**Result, 2026-10-18:** Passed for the Plan 2 engineering observation
handoff. This is not a passed exercise-feedback or research-validity gate.
P2-01–P2-11 each have code, tests or concrete evidence linked from the
[Plan 2 checklist](../../../.ai/Development%20Plans/02-video-and-pose-observation.md).

The two source videos are the verified authorized engineering pair in
`configs/data/development.yaml`. With the pinned CPU environment, local
YOLO11n-pose weight and `configs/observation.yaml`, run from the repository
root:

```bash
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/correct_results.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/p2-reference-gate
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/incorrect_results.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/p2-execution-gate
.venv/bin/python scripts/verify_observation_gate.py --run .artifacts/phaselens/runs/p2-reference-gate --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/correct_results.mp4 --run .artifacts/phaselens/runs/p2-execution-gate --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/incorrect_results.mp4
```

Use new `--out` names if these ignored run directories already exist. The
verification script deserializes `PoseSequence` and `RunManifest`, checks
unit-interval 2D units, source video SHA-256, exact source-frame PTS mapping,
joint-state counts and every success-artifact hash.

| Input | Source SHA-256 | Frames and source PTS | Canonical pose SHA-256 | Observed joints |
| --- | --- | --- | --- | ---: |
| Reference | `6462bf4e22f81a481267c9329aa25ea6c7872c1a6ab9be7dc6a7e388ad001d7f` | 103; 0.0–34.0 s | `d4b713914399ad78a67e26ea4bfedacdd0b3d41a723805eb5bce263335cf2047` | 1,567/1,751 |
| Execution | `8888f825ddd06254a9e091a2c1c6441bfac3a01d62204761d67245c23814840d` | 60; 0.0–19.666667 s | `648e3dca049823e358529ecef541735ec224aadac26e3d5fbb8ae6cc76cf81fb` | 900/1,020 |

Both runs contain `pose.json`, raw detections, quality masks, source-frame
mappings, normalization and biomechanical diagnostics, human-review overlays,
and `ok` manifests. The [visual review](P2-10-observation-review.md) spans
both source timelines. Empty video and absent pinned model returned
`unsupported_input` with diagnostics and no valid pose. A long-selection
decoder fault was found on the first full run, repaired and regression-tested
before this gate. The final suite passed **86 tests and 8 subtests**; the
documentation checker passed **748 local links and 232 file hashes**.

The final two full runs were repeated as cold cache misses from clean code
revision `2a9143e1dd9d669a6671e3ffd254c6bbc9601b1c`; both run manifests
record `code_dirty:false`. The canonical pose hashes in the table remained
identical. Sequential CLI wall times were 12.089 s and 7.346 s. Earlier
dirty-revision attempts remain in local ignored archives for failure history.

## Handoff to Plan 3

The exact two canonical sequences above are available for source observation
and for testing *insufficient phase coverage*: the execution file has no
completed return to standing. A complete-cycle engineering alignment pair
can instead use two separate source-time crops from the reference video:
`[0,5.5)` and `[6,11.5)`, yielding 17 samples each, at
`.artifacts/phaselens/runs/p2-complete-reference-cycle-{1,2}/`. Their
canonical pose hashes are respectively
`6cdace18005a0dc6e098561e9ec7decda5781ae0298c0bc153e6fb709ef369c6`
and `24d95a045ab8c94a2707bf1d3a969f546f203a5b2e41da58ba47c956d2fb0943`.
These two cycles come from **one source recording and apparently one person**;
they are useful for alignment mechanics only, not a matched good/bad pair,
an independent research sample or proof of generic feedback. The names and
upstream GUI text are not expert form labels. Obtain a distinct, authorized,
complete execution and expert annotations before evaluation claims.

The current output is uncalibrated side-view 2D. Cross-view, 3D biomechanics,
physical units, trained comparison, real-time feedback and clinical
interpretation remain outside the observation result. Read
[`coordinate-conventions.md`](../coordinate-conventions.md) and the
[thesis-method draft](../thesis/03-observation-pipeline.md) before using
the sequences for comparison.
