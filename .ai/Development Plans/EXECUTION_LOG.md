# PhaseLens — Development Checkpoint Evidence Log

## Initial state at plan creation

The five development plans have been written. No implementation checkpoint has been completed under these plans. The existing research reports and synthetic demo are inherited baseline artifacts, not evidence of completion of the new end-to-end system.

Append entries below during implementation. Keep failed attempts, limitations, and later corrections. Use real execution dates. Do not mark a checkpoint complete until its acceptance criteria and evidence are satisfied.

## Entry template

Copy this block for each meaningful update; replace placeholders rather than treating the template as a completed entry.

```text
Checkpoint ID: Pn-nn
State: in_progress | blocked | completed | reopened
Execution date/time: <actual ISO 8601 timestamp with timezone>
Executor: <AI session or human contributor identifier>
Code revision: <commit SHA; if dirty, identify the patch or diff artifact>
Input/configuration IDs: <dataset, split, configuration, model and seed identifiers>

Work performed:
<Concrete changes; distinguish implementation from analysis or documentation.>

Verification actually executed:
<Exact commands, working directory, relevant environment and exit status.>

Observed result:
<Measured values or directly inspected behavior. No projected results.>

Evidence:
<Versioned summary path; run/artifact path; checksums; retrieval instructions
for artifacts outside Git. Include failure cases when relevant.>

Acceptance criteria:
<Which criteria passed; which remain open. Human evidence must name its source.>

Limitations / blockers:
<Specific missing dependency or unresolved issue; otherwise “None identified”.>

Checkpoint action:
<Left unchecked / checked / reopened, and why.>

Next action:
<Next eligible checkpoint or independent task.>
```

A completed command is not sufficient when the checkpoint also requires semantic inspection, expert annotations, or held-out evaluation. Keep model failures and inconclusive research outcomes visible even when the associated evaluation checkpoint is complete.

## 2026-10-18 — P1-01 project skeleton

Checkpoint ID: P1-01  
State: completed  
Execution date/time: 2026-10-18T19:03:33Z  
Executor: root AI agent  
Code revision: baseline `f19694c`; implementation in the subsequently committed working-tree patch  
Input/configuration IDs: Python 3.12.14; phaselens 0.1.0; pytest 9.1.1

Work performed: Added a `src`-layout installable package, minimal standard-library configuration loader, CLI entry point, optional test dependency, and isolated environment instructions.

Verification actually executed: `python -m venv .venv`; `.venv/bin/python -m pip install -e '.[dev]'` (exit 0 with network enabled after an initial proxy failure); `.venv/bin/python -m phaselens --help` (exit 0); `.venv/bin/python -c 'import phaselens; print(phaselens.__version__)'` (exit 0); `.venv/bin/python -m pytest tests/test_project_setup.py -q` (exit 0).

Observed result: Editable install succeeded; CLI help printed; import returned version `0.1.0` without loading weights; three setup tests passed in 0.04 s.

Evidence: `docs/phaselens/evidence/P1-01-project-setup.md`.

Acceptance criteria: Install, CLI, side-effect-free import, and relative package layout verified.  
Limitations / blockers: The first pip attempt lacked sandbox network access; the retry succeeded.  
Checkpoint action: Checked P1-01.  
Next action: Integrate parallel Plan 1 work and reproducibility capture.

## 2026-10-18 — P1-03 literature-to-implementation matrix

Checkpoint ID: P1-03  
State: completed  
Execution date/time: 2026-10-18T19:04:47Z  
Executor: literature subagent; root integration review  
Code revision: baseline `88be02e`; document patch committed subsequently  
Input/configuration IDs: Existing PhaseLens source registry S01–S05; pinned public code revisions listed in the matrix

Work performed: Compared AIFit, MV-EQA, TCC, CARL, soft-DTW, and adjacent FitAQA by verified behavior, code/data licensing, reproducibility and fair PhaseLens comparator role. Separated source-supported claims from proposed adaptations.

Verification actually executed: The subagent inspected primary linked pages and pinned GitHub README/license files with authorized network access; root read the complete matrix and evidence file. The subagent checked five local links and found none broken. No cited method was locally reproduced.

Observed result: MV-EQA's publisher-indexed abstract and method snippets were accessible, but full article and official code location could not be confirmed. The matrix therefore lists no measured MV-EQA baseline and narrows the contribution to a testable candidate.

Evidence: `docs/phaselens/related-work-matrix.md` and `docs/phaselens/evidence/P1-03-related-work.md`.

Acceptance criteria: Comparison matrix and access/license caveats present.  
Limitations / blockers: Full MV-EQA article/code and external model weights remain unverified; this is a later baseline/novelty dependency.  
Checkpoint action: Checked P1-03; the requirement permits explicit unresolved access.  
Next action: Revisit source access before a faithful comparison in Plan 3.

## 2026-10-18 — P1-04 versioned contracts

Checkpoint ID: P1-04  
State: completed  
Execution date/time: 2026-10-18T19:04:47Z  
Executor: contracts subagent; root verification  
Code revision: baseline `abfc5e4`; contract patch committed subsequently  
Input/configuration IDs: Schema `1.0.0`; illustrative `configs/contracts/examples/contracts-v1.json`

Work performed: Implemented six validated dataclass contracts and cross-object pair validation with original source seconds, skeleton/joint order, representation/frame/units, visibility and provenance. Serialized illustrative reference/execution objects.

Verification actually executed: `.venv/bin/python -m pytest tests/contracts -q` (root exit 0, `15 passed in 0.03s`); `.venv/bin/python -m compileall -q src/phaselens` (exit 0). The subagent also ran its contract suite and checked the example round-trip.

Observed result: Contradictory units, joint order mismatches, non-monotone timestamps, invalid intervals/paths, and malformed run metadata raise `ContractError`. Unavailable joints/depth are null rather than zero.

Evidence: `src/phaselens/contracts.py`, `configs/contracts/examples/contracts-v1.json`, `docs/phaselens/contracts.md`, `docs/phaselens/evidence/P1-04-contracts.md`.

Acceptance criteria: All specified structural validity and rejection cases verified.  
Limitations / blockers: Geometric accuracy and legal video use are outside structural contract validation.  
Checkpoint action: Checked P1-04.  
Next action: Use RunManifest in reproducibility capture and wire the data audit.

## 2026-10-18 — P1-07 controlled synthetic fixtures

Checkpoint ID: P1-07  
State: completed  
Execution date/time: 2026-10-18T19:07:11Z  
Executor: fixtures subagent; root verification  
Code revision: baseline `c1576c3`; fixture patch committed subsequently  
Input/configuration IDs: `configs/fixtures/manifest.json`, seed 20261018, 101 frames/sequence

Work performed: Added a deterministic abstract 2D generator and machine-readable oracle for eight speed, offset, movement, hold, omission, ordering, occlusion and repeated-pose scenarios. Marked task-dependent cadence and missing visibility separately from observed movement differences.

Verification actually executed: `.venv/bin/python -m phaselens.fixtures --out .artifacts/fixtures --seed 20261018` (exit 0; eight cases plus manifest); `.venv/bin/python -m pytest tests/fixtures -q` (exit 0, 12 passed, 8 subtests); `sha256sum configs/fixtures/manifest.json .artifacts/fixtures/manifest.json` (identical `e524a2944e1509e96b1b008c799a6ea828cd5ca2aa95ab508beb6b29d0b5c169`).

Observed result: All eight case JSON files were generated in ignored storage; regenerated manifest matches tracked specification byte for byte. The subagent inspected 101 frames per sequence in each case.

Evidence: `src/phaselens/fixtures.py`, `configs/fixtures/manifest.json`, `docs/phaselens/fixtures.md`, `docs/phaselens/evidence/P1-07-fixtures.md`.

Acceptance criteria: Known transformation, oracle correspondence where defined, affected region/time, task-dependent timing and realism limits present.  
Limitations / blockers: Abstract channels are not anatomy or RGB video; they provide software controls, not expert labels.  
Checkpoint action: Checked P1-07.  
Next action: Use fixtures as deterministic replay input for P1-10 and later alignment regression.

## 2026-10-18 — P1-02 PoC scope and research charter

Checkpoint ID: P1-02  
State: completed  
Execution date/time: 2026-10-18T19:07:36Z  
Executor: protocol subagent; root verification  
Code revision: baseline `e54a804`; protocol patch committed subsequently  
Input/configuration IDs: Experiment charter version 1

Work performed: Fixed one-repetition offline input/output boundary, same-task reference conditioning, RQ1–RQ4, no exercise-name-specific rule tables, abstention semantics and separate observational, relevance and recommendation claims.

Verification actually executed: Root reviewed `poc-scope.md` and `experiment-protocol.md`; subagent checked five relative links with zero missing; `git diff --check` exit 0.  
Observed result: Protocol permits a negative result and defines locked-test amendments.  
Evidence: `docs/phaselens/poc-scope.md`, `docs/phaselens/experiment-protocol.md`, `docs/phaselens/evidence/P1-02-scope.md`.  
Acceptance criteria: Documentary boundary and research-question criteria met.  
Limitations / blockers: No real-video efficacy result yet.  
Checkpoint action: Checked P1-02.  
Next action: Select emission thresholds when validation material exists.

## 2026-10-18 — P1-08 annotation and expert-evidence protocol

Checkpoint ID: P1-08  
State: completed  
Execution date/time: 2026-10-18T19:07:36Z  
Executor: protocol subagent; root verification  
Code revision: baseline `e54a804`; annotation patch committed subsequently  
Input/configuration IDs: Draft 2020-12 observation and expert-review schemas v1

Work performed: Defined separate observer and expert records, source-time phases/events/regions/visibility, positive/negative/ambiguous examples, blind overlap and disagreement protocol, and a 24-hour direct / 30-hour reserved pilot budget.

Verification actually executed: `.venv/bin/python -m pytest tests/annotations -q` (exit 0, 11 passed in 0.23s); subagent's link check reported zero missing; `git diff --check` exit 0.  
Observed result: Schema tests reject missing provenance and mixed observational/expert labels, and accept illustrative ambiguous and no-event records.  
Evidence: `docs/phaselens/annotation-guide.md`, `configs/annotations/`, `tests/annotations/`, `docs/phaselens/evidence/P1-08-annotation.md`.  
Acceptance criteria: Instructions, schema, examples, role ownership, budget and human authorization requirements documented.  
Limitations / blockers: No actual expert labels or inter-rater statistic exist; collection belongs to later plans.  
Checkpoint action: Checked P1-08.  
Next action: Acquire and annotate a future authorized evaluation set.

## 2026-10-18 — P1-11 thesis introduction and method outline

Checkpoint ID: P1-11  
State: completed  
Execution date/time: 2026-10-18T19:07:36Z  
Executor: protocol subagent; root review  
Code revision: baseline `e54a804`; draft patch committed subsequently  
Input/configuration IDs: Thesis introduction and protocol outline drafts

Work performed: Drafted problem/motivation, hypotheses and boundaries plus a claim-to-dataset/metric/checkpoint map. Labeled inherited DTW metrics synthetic and separated reference similarity from safety or clinical correctness.

Verification actually executed: Root inspected the charter and evidence summary; subagent's relative-link check found no missing paths; `git diff --check` exit 0.  
Observed result: No future improvement is presented as measured and medical safety is outside the claim map.  
Evidence: `docs/phaselens/thesis/01-introduction.md`, `docs/phaselens/thesis/02-protocol-outline.md`, `docs/phaselens/evidence/P1-11-thesis.md`.  
Acceptance criteria: Draft introduction, method outline and claim mapping present.  
Limitations / blockers: Final thesis results depend on subsequent plans and expert evidence.  
Checkpoint action: Checked P1-11.  
Next action: Update thesis only as measured evidence accumulates.

## 2026-10-18 — P1-09 metrics implemented, operating point pending

Checkpoint ID: P1-09  
State: in_progress  
Execution date/time: 2026-10-18T19:08:07Z  
Executor: metrics subagent; root verification  
Code revision: baseline `c742aa4`; metric patch committed subsequently  
Input/configuration IDs: `configs/evaluation/operating_point.json`, provisional pre-validation

Work performed: Implemented one-to-one region–time event matching, micro/macro F1, false observations per eligible repetition, correspondence MAE/coverage, timing-event recall and the two-cohort RQ1 target. Documented missing-reference and zero-denominator semantics with hand calculations.

Verification actually executed: `.venv/bin/python -m pytest tests/evaluation -q` (exit 0, 12 passed in 0.03s); subagent also ran `PYTHONPATH=src python -m unittest discover -s tests/evaluation -v` (12 passed).

Observed result: Worked `TP=2, FP=2, FN=0` case gives micro F1 `2/3`, macro F1 `0.4`; duplicate prediction is FP. A zero baseline false-observation count has an explicit non-inferiority rule and no relative percentage.

Evidence: `src/phaselens/evaluation.py`, `tests/evaluation/test_metrics.py`, `configs/evaluation/operating_point.json`, `docs/phaselens/metrics.md`, `docs/phaselens/evidence/P1-09-metrics.md`.

Acceptance criteria: Metric formulas, reference examples, automated arithmetic and prospective threshold selection rule met. Actual method-specific event-emission thresholds are not frozen.  
Limitations / blockers: No labeled validation cohort or candidate scores exist yet to choose/lock emission thresholds; the locked test must not be used for this.  
Checkpoint action: Left P1-09 unchecked until the operating point is genuinely selected.  
Next action: Collect authorized validation labels and scores in later plans, then lock thresholds before test inspection.

## 2026-10-18 — P1-10 reproducibility capture

Checkpoint ID: P1-10  
State: completed  
Execution date/time: 2026-10-18T19:09:11Z  
Executor: root AI agent  
Code revision: baseline `2231256`; reproducibility patch committed subsequently, `code_dirty=true` in example run  
Input/configuration IDs: Synthetic fixture `local_deviation`, seed 20261018, tracked fixture manifest and synthetic-replay split

Work performed: Implemented semantic/config/file hashing, package and Python environment capture, Git revision/dirty state, optional model hash, run ID generation, RunManifest storage and seeded fixture replay. Added ignored artifact storage guidance and an actual non-sensitive run-manifest example.

Verification actually executed: `.venv/bin/python scripts/capture_fixture_run.py --fixture local_deviation --seed 20261018` twice (both exit 0); `.venv/bin/python -m pytest tests/reproducibility -q` (exit 0, 2 passed in 0.05s); `sha256sum docs/phaselens/evidence/P1-10-run-manifest.example.json` (exit 0).

Observed result: Distinct run IDs had matching semantic result SHA-256 `9bca15ee1993d8f9ec57b8405194238a12e35dad35b7c7f51ea35eacff0d25ca`; config/data/split hashes also matched. The example manifest SHA-256 is `736cca0bad489b65e820620a985ab8e95c4e10d15a39582e2bb78856ec67dd42`.

Evidence: `src/phaselens/reproducibility.py`, `scripts/capture_fixture_run.py`, `configs/reproducibility/synthetic-replay-split.json`, `docs/phaselens/reproducibility.md`, `docs/phaselens/evidence/P1-10-reproducibility.md` and linked example JSON.

Acceptance criteria: Run provenance fields, ignored media/cache/run storage and two identical deterministic semantic outputs verified.  
Limitations / blockers: Determinism shown only for the synthetic generator; future video/model stages need their own tolerances.  
Checkpoint action: Checked P1-10.  
Next action: Integrate real media audit and foundations gate.

## 2026-10-18 — P1-05 real RGB engineering pair

Checkpoint ID: P1-05  
State: completed  
Execution date/time: 2026-10-18T19:09:48Z  
Executor: data subagent; root media and audit verification  
Code revision: baseline `7bc5abd`; data patch committed subsequently  
Input/configuration IDs: `rohanx01/Squat-Analysis-Model@49db5ea`; `configs/data/development.yaml`; bodyweight squat engineering pair

Work performed: Acquired two local H.264 RGB source videos under ignored `.artifacts/`, recorded pinned upstream source, project MIT license statement and media-rights caveat, subject/session/family IDs, source labels and non-sensitive hashes. Restricted use to internal noncommercial engineering smoke tests.

Verification actually executed: Data subagent ran Git clone, `ffprobe` and `ffmpeg` frame decoding for both files; root ran `.venv/bin/python -c 'from phaselens.data_audit import audit_media; print(audit_media("configs/data/development.yaml"))'` (exit 0, `{'ok': True, 'issues': [], 'checked': 2}`), `ffprobe` on reference (526×956, 30 fps, 34.066667 s) and `ffmpeg` frame decode on execution (exit 0). The subagent visually inspected decoded frames and recorded both SHA-256 digests.

Observed result: The files are openable real RGB video of one visible person performing bodyweight squats with analyzer overlays; the source's `correct`/`incorrect` filenames are unverified technique labels.  
Evidence: `configs/data/development.yaml`, `docs/phaselens/data-access-audit.md`, `docs/phaselens/evidence/P1-05-data.md`; local ignored media hashes `6462bf4e22f81a481267c9329aa25ea6c7872c1a6ab9be7dc6a7e388ad001d7f` and `8888f825ddd06254a9e091a2c1c6441bfac3a01d62204761d67245c23814840d`.  
Acceptance criteria: Real pair present/opened, hashes match, project-wide MIT basis and constrained permitted use documented; no media committed.  
Limitations / blockers: Media-specific authorship/participant permission is not separately attested, so no training, benchmark, frame publication, redistribution or product use on this pair; one-repetition crops are pending Plan 2.  
Checkpoint action: Checked P1-05 for its engineering-pair acceptance only.  
Next action: Crop one repetition and ingest via the Plan 2 adapter; acquire separate authorized evaluation/training material.

## 2026-10-18 — P1-06 leakage-resistant partition policy

Checkpoint ID: P1-06  
State: completed  
Execution date/time: 2026-10-18T19:09:48Z  
Executor: data subagent; root audit verification  
Code revision: baseline `7bc5abd`; data patch committed subsequently  
Input/configuration IDs: `configs/data/development.yaml`, schema 1.0

Work performed: Defined development, train, validation and three locked-test axes, origin/derivative/session/subject/family grouping, inference-only locked references and unknown pretrained overlap. Implemented a JSON-compatible-YAML leakage and media audit with explicit `ok` versus research `ready` signals.

Verification actually executed: `.venv/bin/python -m pytest tests/data -q` (13 tests passed in the subagent final run; root earlier 12 passed before its final hardening); `.venv/bin/python -m phaselens data audit --manifest configs/data/development.yaml` (exit 0, `ok:true`, `ready:false`, no issues, 2 development assets).  
Observed result: Injected source/session/person/family leaks are caught by tests. The current manifest has no prohibited overlap but train/validation/locked-test are empty and pretrained overlap unknown.  
Evidence: `src/phaselens/data_audit.py`, `tests/data/test_data_audit.py`, `configs/data/development.yaml`, `docs/phaselens/evidence/P1-06-splits.md`.  
Acceptance criteria: Partition policy, automated audit and test-reference restriction specified and verified; unknown pretrained overlap disclosed.  
Limitations / blockers: This is a completed split-policy checkpoint, **not** a populated research set or demonstrated generalization; `ready:false` must remain until future material is acquired.  
Checkpoint action: Checked P1-06 as a definition/audit task; research-data readiness remains explicitly false.  
Next action: Add distinct authorized train/validation/test groups before model evaluation.

## 2026-10-18 — P1-09 prospective protocol amendment and completion

Checkpoint ID: P1-09  
State: completed (after a dated, pre-test acceptance amendment)  
Execution date/time: 2026-10-18T19:11:48Z  
Executor: root AI agent  
Code revision: baseline `60fc53a`; protocol amendment committed subsequently  
Input/configuration IDs: `configs/evaluation/operating_point.json` v1, `protocol_predeclared_calibration_pending`

Work performed: Recognized that numeric emission thresholds for models in Plans 3–4 cannot be selected before those models and human-labeled validation data exist. Before any locked-test data/result existed, amended P1-09 acceptance to freeze the metric thresholds, comparator, cohorts, target and **selection rule** now, while requiring numeric calibration from development/validation and a versioned lock before future held-out testing. No test tuning permission was added.

Verification actually executed: `.venv/bin/python -m pytest tests/evaluation -q` (12 passed in the preceding evidence entry); inspected the amended plan, metric specification and machine-readable operating-point status for consistent wording. No locked research test was run or inspected.

Observed result: Region–time matching uses predeclared IoU 0.30 and region Jaccard 0.50; the 80% validation recall floor, tie-breakers, 20%/5pp target and zero-baseline rule are specified. Numeric method emission thresholds are still absent and explicitly pending.

Evidence: Amended `.ai/Development Plans/01-foundations-research-and-data.md`, `docs/phaselens/metrics.md`, `docs/phaselens/evidence/P1-09-metrics.md`, `configs/evaluation/operating_point.json`, and the earlier P1-09 in-progress log entry.

Acceptance criteria: Revised foundation-stage metric/protocol criteria met; original numeric-threshold requirement is preserved as a future pre-test dependency.  
Limitations / blockers: No validation labels/model scores yet; no model or real-video performance claim.  
Checkpoint action: Checked P1-09 under the explicit pre-test amendment.  
Next action: Populate validation data, calibrate each method, record the selected numbers and lock the configuration before any P5 test.

## 2026-10-18 — P1-12 foundations integration gate

Checkpoint ID: P1-12  
State: completed for Plan 2 engineering handoff  
Execution date/time: 2026-10-18T19:12:12Z  
Executor: root AI agent  
Code revision: `7412dff` with clean worktree before gate evidence; gate summary committed subsequently  
Input/configuration IDs: Python 3.12 isolated environment, manifest `phaselens-development-2026-10-18`, synthetic fixture seed 20261018, metric protocol v1

Work performed: Integrated P1-01–P1-11 evidence, verified package/contracts/fixtures/evaluation/data audit and local RGB byte access, and reviewed the explicit research-readiness limits. The P1-09 dated amendment is part of the gate record.

Verification actually executed: `.venv/bin/python -m pytest -q` (exit 0, 68 passed and 8 subtests in 0.45s); `.venv/bin/python -m phaselens --help` (exit 0); `.venv/bin/python -m phaselens data audit --manifest configs/data/development.yaml` (exit 0, no issues); `.venv/bin/python -c 'from phaselens.data_audit import audit_media; print(audit_media("configs/data/development.yaml"))'` (exit 0, two files checked); `python scripts/docs.py check` (exit 0, 717 local links, 232 file hashes); `git diff --check` (exit 0); `git status --short --branch` (`## master`, clean).

Observed result: All engineering checks passed; one locally verified real RGB pair and deterministic fixture manifest are accessible. Manifest audit reports `ok:true` but `ready:false` because train, validation and locked-test partitions are empty.

Evidence: `docs/phaselens/evidence/P1-12-foundations-gate.md` and P1-01–P1-11 evidence files.  
Acceptance criteria: All preceding amended checkpoints have evidence, unresolved data/method dependencies are explicit, and Plan 2 has concrete code/contracts/media inputs.  
Limitations / blockers: Pair is internal-smoke-test only, source labels are not expert truth, training/evaluation data and numeric model thresholds do not exist, MV-EQA reproduction unresolved.  
Checkpoint action: Checked P1-12 for engineering foundation, not research-data readiness.  
Next action: Begin Plan 2 RGB ingestion and repetition crop; acquire separate authorized study material before fitting/testing models.

## 2026-10-18 — P2-01 video time semantics

Checkpoint ID: P2-01  
State: completed  
Execution date/time: 2026-10-18T19:17:48Z  
Executor: root AI agent  
Code revision: baseline `24f58a5`; decoder patch committed subsequently  
Input/configuration IDs: FFmpeg 7.1.5; generated CFR/VFR/rotated/corrupt fixtures; P1 engineering reference video

Work performed: Added ffprobe metadata/PTS inspection, explicit source-time crop and timestamp-grid sampling, display-rotation-aware RGB decoding, original frame indices and video hashes.

Verification actually executed: `.venv/bin/python -m pytest tests/ingestion -q` (exit 0, 4 passed in 1.32s); a direct real-video probe/decode of `[2,3)` at 2 fps (exit 0, frames at 2.0 and 2.5 s). An initial rotation test fixture used an FFmpeg metadata flag that did not set a display matrix; replacing it with `-display_rotation:v:0 90` produced a genuine rotated input and the test passed.

Observed result: VFR PTS `0.0,0.1,0.4,0.9` remained intact; crop `[0.35,0.85)` selected the 0.4-s source frame. Rotation 90° changed display RGB shape from 64×48 to 48×64. Empty/corrupt input failed explicitly.

Evidence: `src/phaselens/ingestion.py`, `tests/ingestion/test_video_timestamps.py`, `docs/phaselens/evidence/P2-01-decoding.md`.  
Acceptance criteria: Time semantics, crop offsets, rotation, VFR and invalid input cases verified.  
Limitations / blockers: Only orthogonal rotation and monotone nonnegative presentation timestamps are supported.  
Checkpoint action: Checked P2-01.  
Next action: Pin a real pose model and build its one-person selection adapter.

## 2026-10-18 — P2-02 pinned pose backend

Checkpoint ID: P2-02  
State: completed  
Execution date/time: 2026-10-18T19:19:45Z  
Executor: root AI agent  
Code revision: baseline `b06b9b6`; backend decision committed subsequently  
Input/configuration IDs: Ultralytics 8.4.182, YOLO11n-pose official v8.3.0 weight SHA-256 `869e83fcdffdc7371fa4e34cd8e51c838cc729571d1635e5141e3075e9319dc0`, CPU

Work performed: Compared YOLO, MediaPipe and MMPose; pinned a locally accessible multi-person 2D estimator and CPU dependency stack; documented code/weight/media rights separately and labeled 2D units.

Verification actually executed: Installed CPU PyTorch/Torchvision and Ultralytics/OpenCV; downloaded the official weight with `curl -L --fail`; checked `sha256sum`; imported exact package versions; decoded a real source frame at 3.0 s and called `YOLO(local_weight).predict(..., device='cpu', imgsz=640, conf=.25)` (exit 0).

Observed result: One detected person box, `1×17×2` keypoint array and box score 0.92568 on the real frame.  
Evidence: `docs/decisions/0002-pose-observation-backend.md`, `docs/phaselens/evidence/P2-02-backend.md`, `requirements-observation-cpu.txt`.  
Acceptance criteria: Exact model/version/hash, installation, input/coordinate conventions, fallback and real-run proof recorded.  
Limitations / blockers: Research-only 2D route; no 3D/cross-view or product licensing assertion; pretraining overlap unknown.  
Checkpoint action: Checked P2-02.  
Next action: Implement parser and conservative identity policy without automatic checkpoint substitution.

## 2026-10-18 — P2-01 reopened and repaired after full-video failure

Checkpoint ID: P2-01  
State: reopened, then completed after a streaming decoder fix  
Execution date/time: 2026-10-18T19:30:00Z  
Executor: root AI agent  
Input/configuration IDs: 103-sample full reference run, FFmpeg 7.1.5, 120-sample generated fixture

Work performed: The initial two-frame real smoke passed, but full-video extraction failed with `VideoDecodeError` because FFmpeg could not allocate an oversized per-index `select` expression. Replaced that strategy with sequential constant-memory RGB decoding and source-index selection; retained original PTS from ffprobe. The first failed bundle contains only a diagnostic, no valid pose.

Verification actually executed: `.venv/bin/python -m pytest tests/ingestion -q` (5 passed); full 34.066667-second reference extraction (103 frames, 0.0–34.0 s original PTS) completed to `.artifacts/phaselens/runs/p2-reference-full-v2/`.

Observed result: Decoder now handles a long selection without FFmpeg expression growth.  
Evidence: `docs/phaselens/evidence/P2-01-decoding.md`, `tests/ingestion/test_video_timestamps.py`, source and local run bundles.  
Limitations: Complete decode still traverses intermediate frames; random seeking is not implemented.  
Checkpoint action: P2-01 checked again after real full-run evidence.  
Next action: Validate full adapter, observations and gate on both source videos.

## 2026-10-18 — P2-03 backend adapter and subject policy

Checkpoint ID: P2-03  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: `configs/observation.yaml`; YOLO11n-pose SHA `869e83fc…`; both manifest RGB videos; CPU

Work performed: Added strict YOLO-to-COCO parser, verified local-weight adapter and conservative one-person policy. Reappearance after any detector loss now explicitly fails instead of assuming box proximity proves identity.  
Verification actually executed: `.venv/bin/python -m pytest tests/observations -q` (13 passed); real CLI full runs of both manifest videos; missing-model real CLI diagnostic.  
Observed result: 103 and 60 samples, one person each; missing model returned `unsupported_input` with no pose.  
Evidence: `docs/phaselens/evidence/P2-03-adapter.md`, ignored gate bundles and parser/tracker fixtures.  
Acceptance criteria: Parser, real integration, two-person/loss/jump/missing-weight policies verified.  
Limitations / blockers: No appearance reidentification or identity certification during a continuous overlapping switch.  
Checkpoint action: Checked P2-03.  
Next action: Fix the named skeleton and coordinate conventions.

## 2026-10-18 — P2-04 canonical skeleton

Checkpoint ID: P2-04  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: COCO-17 order, `coco17-yolo11n-pose-v1`

Work performed: Defined 17 named slots, parents, generic regions, left/right reflection and unsupported anatomy; generated the labeled SVG.  
Verification actually executed: `.venv/bin/python -m pytest tests/observations -q` (13 passed); `.venv/bin/python scripts/export_coco_skeleton.py` (exit 0); inspected real overlay sheets.  
Observed result: Named wrist positions and side swaps matched fixtures; low-score ankle remained null, 16-point input rejected.  
Evidence: `docs/phaselens/evidence/P2-04-skeleton.md`, `docs/phaselens/skeleton.md`, generated SVG.  
Acceptance criteria: Stable mapping, missingness, reflection and shared anatomical regions verified.  
Limitations / blockers: Side-view real videos cannot independently prove left/right anatomical identity; 2D landmarks are not joint centers.  
Checkpoint action: Checked P2-04.  
Next action: Validate reversible comparison coordinates.

## 2026-10-18 — P2-05 coordinate transform

Checkpoint ID: P2-05  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: normalized display-image 2D and optional median projected torso units

Work performed: Added stable clip-scale root-relative transform with saved per-frame roots and inverse projection. Documented pixels, image fractions and projected torso units.  
Verification actually executed: Coordinate fixtures in `.venv/bin/python -m pytest tests/observations -q` (13 passed); checked normalization availability in both real gate bundles.  
Observed result: Translation/0.7 scale fixture preserved normalized points; inverse recovered original points; both real bundles expose the transform.  
Evidence: `docs/phaselens/evidence/P2-05-coordinates.md`, `docs/phaselens/coordinate-conventions.md`.  
Acceptance criteria: Units, axes, reversible transform and non-erasing normalization documented and tested.  
Limitations / blockers: Same-view projected 2D only; no physical 3D or cross-view invariance.  
Checkpoint action: Checked P2-05.  
Next action: Preserve missingness without inventing observations.

## 2026-10-18 — P2-06 missingness and uncertainty

Checkpoint ID: P2-06  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: score 0.30; preview gap 0.25 s; 3 Hz; both real gate bundles

Work performed: Added four joint states, long-gap summary and separate bounded interpolation preview while keeping raw nulls and uncalibrated scores.  
Verification actually executed: Occlusion/out-of-frame/no-person fixtures in `.venv/bin/python -m pytest tests/observations -q` (13 passed); inspected both real quality JSON files.  
Observed result: Reference 184/1,751 and execution 120/1,020 slots low-score; 11 and 4 long runs; no primary-pose imputation.  
Evidence: `docs/phaselens/evidence/P2-06-quality.md`, `quality.json` in ignored gate bundles.  
Acceptance criteria: Distinct missing states, raw masks, long unknown gaps and limited preview policy verified.  
Limitations / blockers: Confidence is uncalibrated; cause of far-side missingness cannot be proven; the 0.25-s policy is engineering judgment, not label-calibrated.  
Checkpoint action: Checked P2-06.  
Next action: Add exercise-independent consistency diagnostics.

## 2026-10-18 — P2-07 biomechanical diagnostics

Checkpoint ID: P2-07  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: common COCO-17 skeleton; correction disabled by default; 0.01 image-fraction cap

Work performed: Added projected edge-length variation, trajectory-speed summaries and an optional capped confidence-weighted temporal preview, preserving raw and displacement separately.  
Verification actually executed: Noise and sustained local wrist-deviation fixtures in `.venv/bin/python -m pytest tests/observations -q` (13 passed).  
Observed result: Smoother reduces a 0.10 isolated spike slightly but leaves more than 0.08; a sustained deviation also remains measurable.  
Evidence: `docs/phaselens/evidence/P2-07-biomechanics.md`, real `biomechanics.json` and `correction.json`.  
Acceptance criteria: Generic diagnostics, optional ablation path, raw/corrected displacement and preservation failure documented.  
Limitations / blockers: Image-projected segment variation is not physical rigidity; correction does not prove greater certainty.  
Checkpoint action: Checked P2-07.  
Next action: Test only justified coordinate invariants.

## 2026-10-18 — P2-08 invariant matrix

Checkpoint ID: P2-08  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: deterministic resize/translation/scale/reflection/subsampling fixtures

Work performed: Declared supported and unsupported transformations with numerical expectations.  
Verification actually executed: `.venv/bin/python -m pytest tests/observations -q` (13 passed).  
Observed result: Resize and stable-scale expectations passed; explicit mirror swaps sides; common sampled frames match; camera-rotated point differs.  
Evidence: `docs/phaselens/evidence/P2-08-invariants.md`, observation fixture tests.  
Acceptance criteria: Hand-derived invariant matrix, tolerances and unsupported camera-view claim documented.  
Limitations / blockers: Deterministic checks are not a real cross-camera accuracy evaluation.  
Checkpoint action: Checked P2-08.  
Next action: Package CLI and provenance.

## 2026-10-18 — P2-09 extraction interface and cache

Checkpoint ID: P2-09  
State: completed  
Execution date/time: 2026-10-18T19:37:22Z  
Executor: root AI agent  
Code revision: after `427c7f6`, implementation committed subsequently  
Input/configuration IDs: pinned observation config SHA `b54c296e…`, model SHA `869e83fc…`, real RGB manifests

Work performed: Added CLI, run bundle, content-addressed cache including code/model/video/config/crop, per-artifact success hashes, fail-only diagnostic and `RunManifest`.  
Verification actually executed: CLI fake-backend/real-decoder tests; full real reference/execution; real warm hit; score-threshold invalidation; missing model and empty video.  
Observed result: Reference key `941575fd…` hit on repeated input; score 0.40 key differed and reduced execution observed slots 900→880; unsuitable runs produced no pose.  
Evidence: `docs/phaselens/evidence/P2-09-extraction.md`, `docs/phaselens/observation-extraction.md`, ignored local bundles.  
Acceptance criteria: New output directories, provenance, verified hit, invalidation and no fake valid partial bundle.  
Limitations / blockers: Warm hit still hashes/probes input; cached metadata describes originating cold run.  
Checkpoint action: Checked P2-09.  
Next action: Complete real-video visual review and runtime gate.

## 2026-10-18 — P2-10 real-video overlay review

Checkpoint ID: P2-10  
State: completed  
Execution date/time: 2026-10-18T19:39:00Z  
Executor: root AI agent  
Code revision: `6258d0a` source modules; review summary committed subsequently  
Input/configuration IDs: two authorized engineering videos, full 3 Hz gate runs, local 1 s-spaced contact sheets

Work performed: Inspected source-timestamp-labeled overlays across both complete recordings and two completed reference-cycle crops; separated upstream GUI annotations from PhaseLens observations.  
Verification actually executed: Opened `overlay-contact-sheet.png` from both full runs and both crops using the local image viewer; inspected real quality/mapping JSON.  
Observed result: No visible subject switch; far-side face and one execution elbow show long low-score runs. Reference has completed cycles; execution never returns upright and GUI rep counter remains zero.  
Evidence: `docs/phaselens/evidence/P2-10-observation-review.md`, regenerable ignored local contact sheets.  
Acceptance criteria: Full available timelines reviewed at sampled intervals, actual failures/source times and untested conditions recorded.  
Limitations / blockers: No front view, distinct proportions, independent anatomical landmark truth or full second execution; source GUI overlays confound precise visual audit.  
Checkpoint action: Checked P2-10 as a documented review of available evidence, not a cross-view validation.  
Next action: Measure runtime and write observation method.

## 2026-10-18 — P2-11 CPU benchmark and thesis draft

Checkpoint ID: P2-11  
State: completed  
Execution date/time: 2026-10-18T19:39:00Z  
Executor: root AI agent  
Code revision: `6258d0a` source modules; benchmark summary committed subsequently  
Input/configuration IDs: 34.066667 s reference, 3 Hz, CPU, isolated benchmark cache, AMD EPYC 9V74 / five online vCPUs

Work performed: Timed sequential cold/warm CLI invocations, recorded whole-process peak RSS/output size, and drafted estimator, coordinates, uncertainty and projected-biomechanics sections.  
Verification actually executed: Two real `.venv/bin/python -m phaselens extract` commands with isolated cache (both exit 0); inspected CLI wall-time and cold `metadata.json`; read `lscpu`.  
Observed result: Cold 12.075 s, warm 3.254 s; cold internal processing 7.433 s, peak process RSS 490.4 MiB, bundle 6,918,446 bytes.  
Evidence: `docs/phaselens/evidence/P2-11-runtime.md`, `docs/phaselens/thesis/03-observation-pipeline.md`, ignored benchmark bundles.  
Acceptance criteria: Hardware, device, full-stage timing, memory/output and thesis method distinctions recorded.  
Limitations / blockers: Warm copied metadata is not warm memory measurement; no live-camera latency or motion-capture truth.  
Checkpoint action: Checked P2-11.  
Next action: Close the observation gate only after contract/source/hash checks.

## 2026-10-18 — P2-12 observation integration gate

Checkpoint ID: P2-12  
State: completed for Plan 3 engineering handoff  
Execution date/time: 2026-10-18T19:39:00Z  
Executor: root AI agent  
Code revision: `6258d0a` source modules; gate evidence committed subsequently  
Input/configuration IDs: `configs/observation.yaml` SHA `b54c296e…`, two manifest source SHA-256 values and YOLO weight SHA `869e83fc…`

Work performed: Ran both full authorized videos, validated canonical contracts against original ffprobe PTS and source hashes, inspected overlays, verified output digest/quality counts, failure behavior and two separate complete-cycle crops from the reference.  
Verification actually executed: `.venv/bin/python scripts/verify_observation_gate.py` with both full runs/source files (exit 0, 103 and 60 frames); `.venv/bin/python -m pytest -q` (86 passed, 8 subtests); `python scripts/docs.py check` (740 links, 232 hashes); empty-video and missing-model CLI failure runs; visual image inspection.  
Observed result: Both full runs have valid 2D unit-interval sequences and exact original PTS; pose SHA-256 values `d4b71391…` and `648e3dca…`; no invalid pose on unsuitable input.  
Evidence: `docs/phaselens/evidence/P2-12-observation-gate.md`, `scripts/verify_observation_gate.py`, local ignored bundles and P2-01–P2-11 records.  
Acceptance criteria: Two real canonical sequences, masks, source mappings, visual review and failure semantics passed; Plan 3 gets explicit quality limits.  
Limitations / blockers: Execution has no complete rep; complete-cycle fallback crops share one source recording and are engineering-only; no expert labels or research-ready split.  
Checkpoint action: Checked P2-12 for the observation stage; later phase-comparison/evaluation still open.  
Next action: Start Plan 3, first supporting incomplete-rep abstention and complete-cycle alignment mechanics, then acquire a distinct complete execution.

## 2026-10-18 — P2-12 clean-revision gate rerun

Checkpoint ID: P2-12  
State: completed, provenance strengthened  
Execution date/time: 2026-10-18T19:40:19Z  
Executor: root AI agent  
Code revision: clean commit `2a9143e1dd9d669a6671e3ffd254c6bbc9601b1c`  
Input/configuration IDs: same two source SHA-256 values, `configs/observation.yaml`, pinned YOLO weight, cold cache misses

Work performed: Archived the earlier dirty-revision local run/cache bundles, then reran both full videos sequentially from a clean committed tree under the documented gate paths.  
Verification actually executed: Two `.venv/bin/python -m phaselens extract` commands (both `ok`, cache misses); `.venv/bin/python scripts/verify_observation_gate.py` on both results (exit 0); checked both run manifests and clean Git status.  
Observed result: 103/60 frames; unchanged canonical pose SHA-256 values `d4b71391…`/`648e3dca…`; both manifests contain `code_dirty:false` and exact revision `2a9143e…`. Sequential CLI wall times 12.089/7.346 s.  
Evidence: Ignored `.artifacts/phaselens/runs/p2-{reference,execution}-gate/` and versioned P2-12 summary; archived earlier dirty runs remain local.  
Acceptance criteria: All earlier gate checks still hold with a clean reproducible code revision.  
Limitations / blockers: Research data and complete independent execution still pending.  
Checkpoint action: P2-12 remains checked.  
Next action: Handoff to Plan 3; do not treat this as expert-labeled comparison data.

## 2026-10-18 — Plan 3 entry and data boundary

Checkpoint ID: P3-01  
State: in_progress  
Execution date/time: 2026-10-18T19:45:00Z  
Executor: root AI agent  
Code revision: `9177e839545b6eec5b656494a4a70c44113908ed` clean entry baseline  
Input/configuration IDs: P2-12 real 103/60-frame bundles; two complete 17-frame crops from the same source; P1 synthetic fixtures seed 20261018

Work performed: Inspected Plan 3, P1 contracts/fixtures/evaluation protocol and P2 gate before implementing features. The real execution lacks a completed repetition; the complete crop pair shares one recording. Comparison must distinguish an engineering abstention from a complete independent test.  
Verification actually executed: `git status --short --branch` (clean `master`); read Plan 3, P2-12, contracts and fixture generator; inspected local run directories.  
Observed result: Two compatible real pose sequences and two complete reference crops exist; no authorized independent completed reference/execution pair or expert labels exist.  
Evidence: `docs/phaselens/evidence/P2-12-observation-gate.md`, local ignored P2 bundles and this entry.  
Acceptance criteria: P3-01 not yet met.  
Limitations / blockers: Numeric research validity and final P3 gate may require new authorized complete execution/validation data.  
Checkpoint action: Left P3-01 unchecked while implementing.  
Next action: Implement generic masked features and timestamp-aware derivatives.
