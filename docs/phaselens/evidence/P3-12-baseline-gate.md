# P3-12 — Baseline comparison integration gate

**Result, 2026-10-18:** Passed as an **engineering** gate for an offline two-video pipeline and source-traceable classical baselines. It is not a passed research-validity, clinical-feedback, cross-view, or live-camera gate. [P3-01–P3-11 evidence](P3-01-through-P3-11-baselines.md) and the [method chapter](../thesis/04-alignment-and-baselines.md) record each earlier checkpoint and the negative results.

## Source and split boundary

The authorized engineering parent video is the `correct_results.mp4` listed in [the data access audit](../data-access-audit.md), SHA-256 `6462bf4e22f81a481267c9329aa25ea6c7872c1a6ab9be7dc6a7e388ad001d7f`. `scripts/make_plan3_engineering_pair.py` extracts two **physical MP4 files** from intervals `[0,5.5)` and `[6,11.5)` s. Their SHA-256 values are `9ca1010a400af5f7ad4643ce1e048299aa2c0b6ee6a95e870f19344b7a66e5ec` and `d9c9029c4a3031180c23d227e40408566c950fcdfb330e31c6fdc658c030c572`. PTS restarts at zero for each derived file; parent source-time offsets remain in the ignored `derivation.json`. The files share a source recording, apparently one participant, and **have no independent expert movement or timing labels**. Media, model weights and raw outputs are ignored by Git; source acquisition and restrictions are documented in the audit. The separate original `incorrect_results.mp4` file is incomplete and must abstain.

The pinned pair configurations are `configs/pairs/engineering-derived-two-videos.json` for a visually reviewed complete-cycle *mechanics* test and `configs/pairs/engineering-incomplete.json` for an abstention test. The frozen method configuration is `configs/comparison-baselines.json`; the synthetic and real development matrix protocol is `configs/evaluation/plan3-development.json`. Research operating-point calibration remains pending in `configs/evaluation/operating_point.json`.

An audit after the first clean run found that its trace and CSV labeled **sample indices** as original video frame indices. For example, P2 sample 1 came from source frame 11. The `v5`/`v6` comparison traces therefore fail the source-frame identity requirement and are retained only as archived history; the earlier gate claim was reopened. Revision `181823b` translates sampled indices through signed P2 `frame-mapping.json` and changes the verifier to look up actual frame IDs. Revision `7fad616` binds the matrix checksum to all deterministic real trace/CSV artifacts rather than only comparison status files. The `v10` result below passed that strengthened gate from a clean revision.

## Reproduce and verify

From the repository root, after installing the project and obtaining the authorized media/pinned Plan 2 model:

```bash
.venv/bin/python scripts/make_plan3_engineering_pair.py
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/plan3-derived-complete-cycles/reference_cycle.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/p3-derived-reference
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/plan3-derived-complete-cycles/execution_cycle.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/p3-derived-execution
.venv/bin/python -m phaselens compare --pair configs/pairs/engineering-derived-two-videos.json --method constrained-dtw --out .artifacts/phaselens/comparisons/p3-constrained-cli
.venv/bin/python -m phaselens compare --pair configs/pairs/engineering-incomplete.json --method constrained-dtw --out .artifacts/phaselens/comparisons/p3-incomplete-cli
.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v10
.venv/bin/python scripts/verify_plan3_gate.py --evaluation .artifacts/phaselens/evaluation/p3-development-v10
.venv/bin/python -m pytest -q
python scripts/docs.py check
```

Choose fresh `--out` names or archive existing ignored results before a rerun. A legitimate incomplete comparison exits with status 1 and writes `comparison.json` with `insufficient_observation`; that CLI exit is expected. The gate script checks both derived files' SHA-256, P2 `success.json` hashes, P2 pose and original clip PTS mappings, P1 `PairSpec`/`AlignmentResult`/`DifferenceEvent` contracts, each P3 `success.json`, every source-frame pair in `trace.json` and `frame-pairs.csv`, source-second timing, complete/incomplete output separation, the raw matrix hashes, and a synthetic local deviation under 0.7× tempo. Source-video hashes are also pinned in the pair config and checked by the comparator itself.

## Observed engineering results

Each derived video produced **17 pose samples** from clip source times `0.0–5.366667` s and observed-joint fraction `258/289 = 0.8927335640`. Canonical pose JSON hashes are reference `ccb51c1cefd31a02f92f1fa189547f28ad7782645052dc490588e72912a6275b` and execution `aa672a7fb836dbd0345951b39cc2a8e62014574515d3b759c5328ab64fc978df`. Clean-revision (`181823bb7ab0f29ec09defd4dfde988a3e0cf3bb`, `code_dirty:false`) derived P2 run IDs are `23ad6142-47a8-48ea-83c6-9158082ac910` and `749202c1-41d6-4842-8d9d-bee08f5cb9c3`. Direct complete and incomplete constrained-comparison run IDs are `400a9afd-5e04-4036-96c5-bbac4ded1ac7` and `25d9067c-9380-44dd-a9ef-dc89043d04d5`. The original Plan 2 full-video run IDs are recorded in [P2-12](P2-12-observation-gate.md). Full manifests remain in ignored local bundles and can be regenerated by the commands above.

The final matrix comparison run manifests report clean revision `7fad6160a1b6e3ae661473d153364e4508a7b7fe`, `code_dirty:false`. A representative constrained trace starts with source-frame pairs `(0,0)`, `(11,11)`, `(20,20)`, `(30,30)`; sampled pose-array indices would have been `(0,0)`, `(1,1)`, `(2,2)`, `(3,3)`. The gate checks all remaining source indices against the actual P2 mapping and all time values against clip PTS.

| Method | Derived two-video cycle | Source-frame path cells | Movement events | Timing events | Original incomplete pair |
| --- | --- | ---: | ---: | ---: | --- |
| Resampling | `ok` | 17 | 0 | 0 | `insufficient_observation`, 0 events |
| Conventional DTW | `ok` | 17 | 0 | 0 | `insufficient_observation`, 0 events |
| Constrained DTW | `ok` | 16 | 0 | 2 unmatched-interval notices | `insufficient_observation`, 0 events |

The two constrained timing notices are not labeled as true or false by an expert. The synthetic gate control compresses a known local-deviation execution to 70% of its original duration: conventional DTW still emits one right-upper-limb movement event and timing ratio 0.7. The full development matrix, generated on 24 synthetic and 6 unlabelled real-engineering rows, has SHA-256 `62d2e4bf04851adb5319b0d0d67889d565bb0a465fcfbfbd09af92646726a627`; its synthetic calibration file has SHA-256 `dcbf6cd73a0f29c764b35b7fe94a620753016f4da65f11d8595e296e903e968d`. The matrix binds 54 deterministic files from the six real comparisons, including their original-frame CSV and alignment traces, plus all synthetic raw outputs. Its method table and negative localization result are in [the comparator guide](../comparison-baselines.md). The separate 16-row constraint ablation JSON has SHA-256 `b310ae333b6f659b1b927a73d97f777df389fd00ce6ed4c7d064bbb91c89a9a9`.

**Acceptance decision:** The software path from two files to verified poses and comparator outputs runs; frame and time evidence, masks, independent timing, explicit abstention and a warped synthetic local deviation are verified. These frozen baselines can be reused as Plan 4 controls. A later research evaluation still needs authorized independent complete recordings, cross-participant/exercise-family partitions, expert labels, a validation-calibrated operating point and locked-test measurement. The synthetic local event fails its fixed IoU criterion, so no reliable feedback claim follows from this gate.
