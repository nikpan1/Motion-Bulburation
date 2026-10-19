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

## 2026-10-18 — P3-01 masked features

Checkpoint ID: P3-01  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `538122c`, then interval-contract correction `e0df0f1`  
Input/configuration IDs: P2 2D pose contract; analytic trajectory and P1 synthetic occlusion fixture, seed 20261018

Work performed: Added exercise-independent masked positions, bone directions, source-second velocities, bounded interpolation and a fixture adapter; corrected selected interval ownership after the gate caught a contract mismatch.  
Verification actually executed: `.venv/bin/python -m pytest -q` (106 tests, 8 subtests); feature analytic and mask tests; inspected `P3-01-masked-features.svg`.  
Observed result: Derivative of `(t−2)²` at 2.5 s was 1.0 at 10 and 20 Hz; hidden landmarks and derivatives remain null.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; `tests/alignment/test_features.py`; `docs/phaselens/figures/P3-01-masked-features.svg`.  
Acceptance criteria: Generic features, rate-consistent derivative, mask and feature visualization checked.  
Limitations / blockers: P2 is uncalibrated single-view 2D; no learned feature scale.  
Checkpoint action: Checked P3-01.  
Next action: Compare time-normalized resampling with elastic baselines.

## 2026-10-18 — P3-02 linear resampling

Checkpoint ID: P3-02  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `538122c`  
Input/configuration IDs: P1 synthetic seed 20261018; pinned derived engineering pair and `configs/comparison-baselines.json`

Work performed: Added bounded linear interpolation at equal normalized elapsed time with source-time and source-frame support.  
Verification actually executed: `.venv/bin/python -m pytest -q`; `.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v5` (exit 0); inspected resampling figure and raw rows.  
Observed result: Near-zero identical-input cost; 0 speed-only movement events but two false events on start offset; derived complete pair `ok` with 17 correspondences.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; `docs/phaselens/figures/P3-02-resampling.svg`; matrix SHA `7b3bbf52…`.  
Acceptance criteria: Basic, offset, duration and reproducible real-pair behaviors recorded.  
Limitations / blockers: Equal elapsed fraction cannot account for nonuniform phase speed.  
Checkpoint action: Checked P3-02.  
Next action: Conventional DTW.

## 2026-10-18 — P3-03 conventional DTW

Checkpoint ID: P3-03  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `538122c`  
Input/configuration IDs: P1 tiny known paths and published synthetic demo, seed 20261018

Work performed: Added full cost matrix, deterministic path recovery, preserved many-to-one cells and a separately named mean mapping.  
Verification actually executed: `.venv/bin/python -m pytest -q`; `PYTHONPATH=src python scripts/reproduce_alignment_demo.py` (exit 0); inspected DTW figure.  
Observed result: Five principal demo numbers reproduced exactly, including aligned RMSE 0.0423954518 and path length 139; invalid inputs fail explicitly.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; ignored `.artifacts/phaselens/comparisons/p3-demo-reproduction.json`; `docs/phaselens/figures/P3-03-dtw.svg`.  
Acceptance criteria: Known paths, demo reproduction, path provenance and failure behavior checked.  
Limitations / blockers: Conventional DTW can stretch an omitted phase and hide its lack of direct correspondence.  
Checkpoint action: Checked P3-03.  
Next action: Gap-aware constrained alignment.

## 2026-10-18 — P3-04 constrained matches and gaps

Checkpoint ID: P3-04  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1`  
Input/configuration IDs: Synthetic seed 20261018; 0.25 band, 0.003 skip, 60% coverage and 25% unmatched limits

Work performed: Added supported-cell constrained DP, explicit skips, coverage penalty and insufficiency state; ran four-control synthetic ablation.  
Verification actually executed: `.venv/bin/python scripts/ablate_plan3_constraints.py --out .artifacts/phaselens/evaluation/p3-constraint-ablation.json` (16 rows, exit 0); `.venv/bin/python -m pytest -q`; inspected unmatched-path figure.  
Observed result: Omission has four reference and four execution skips; wrong order has 16 each and abstains. High skip penalty instead emits six wrong-order movement events; without coverage gate 25% visible joints yield zero cost.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; ignored ablation SHA `b310ae33…`; `docs/phaselens/figures/P3-04-unmatched.svg`.  
Acceptance criteria: Gaps, poor-coverage counterexample, failure and exact development configuration recorded.  
Limitations / blockers: Band widening had no effect in four chosen cases; parameter optimality needs independent validation.  
Checkpoint action: Checked P3-04 as an engineering configuration, without a superiority claim.  
Next action: Shared mapping and event provenance.

## 2026-10-18 — P3-05 shared correspondence

Checkpoint ID: P3-05  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1`  
Input/configuration IDs: Controlled two-limb coordination fixture and derived 17-frame video pair

Work performed: Applied one temporal path to all body regions, preserved raw many-to-one cells and exported source-frame pairs.  
Verification actually executed: `.venv/bin/python -m pytest -q`; `.venv/bin/python scripts/verify_plan3_gate.py --evaluation .artifacts/phaselens/evaluation/p3-development-v5` (exit 0, each trace/CSV source pair checked).  
Observed result: Delayed right limb still emits a regional difference; successful real methods have 17/17/16 path cells.  
Evidence: `tests/comparison/test_comparison.py`; `scripts/verify_plan3_gate.py`; `docs/phaselens/evidence/P3-12-baseline-gate.md`.  
Acceptance criteria: Shared-path coordination and actual source-frame/time resolution checked.  
Limitations / blockers: No independently annotated temporal correspondence in the real pair.  
Checkpoint action: Checked P3-05.  
Next action: Residual localization.

## 2026-10-18 — P3-06 residual events and negative localization result

Checkpoint ID: P3-06  
State: completed with a negative development metric  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1`  
Input/configuration IDs: Threshold 0.12 from synthetic validation seeds 20261019–21; development seed 20261018

Work performed: Serialized unthresholded masked regional maps with support, applied shared event rule, and tested a 0.7× time-compressed local deviation.  
Verification actually executed: `.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v5` (exit 0); `.venv/bin/python -m pytest -q`; inspected residual heatmap and gate control.  
Observed result: One correct-region event survives time compression, but all three methods have development local event IoU recall 0 at ≥0.30; emitted interval `[2.2,2.466667]` versus oracle `[1.8,2.8]` gives 0.267 IoU.  
Evidence: `docs/phaselens/figures/P3-06-residual-heatmap.svg`; `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; matrix SHA `7b3bbf52…`.  
Acceptance criteria: Raw map, support, shared synthetic-selected threshold and localized controlled example checked; effectiveness remains a negative research observation.  
Limitations / blockers: No expert-calibrated emission point; P1 research operating point stays pending.  
Checkpoint action: Checked implementation/evaluation checkpoint without claiming target performance.  
Next action: Separate timing output.

## 2026-10-18 — P3-07 source-second timing

Checkpoint ID: P3-07  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1`  
Input/configuration IDs: P1 global-speed, shortened-hold and omitted-phase fixtures

Work performed: Added observed and declared durations, quartile time ratios, masked velocity holds, grouped unmatched intervals and source-resolution notes.  
Verification actually executed: `.venv/bin/python -m pytest -q`; synthetic matrix and `P3-07-timing.svg` inspection.  
Observed result: 0.7 duration ratio remains after warping; shortened hold has a separate hold-duration event; constrained DTW catches unmatched omitted phase.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; `docs/phaselens/figures/P3-07-timing.svg`.  
Acceptance criteria: Separate physical time units and distinct speed/hold/missing-phase outputs checked.  
Limitations / blockers: Hold speed threshold is engineering-only and task relevance remains unknown.  
Checkpoint action: Checked P3-07.  
Next action: Alignment ambiguity.

## 2026-10-18 — P3-08 empirical ambiguity

Checkpoint ID: P3-08  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `538122c`  
Input/configuration IDs: Six seeded DTW perturbations, P1 repeated-pose fixture and seven defined-oracle cases

Work performed: Added alternative near-optimal DTW mappings, separated local minima diagnostic and event suppression on ambiguous alignment.  
Verification actually executed: `.venv/bin/python -m pytest -q`; inspected `P3-08-alternative-paths.svg` and `P3-08-stability-vs-error.svg`; matrix raw rows checked.  
Observed result: Repeated pose returns `ambiguous_alignment` and no events; known-oracle cases show correspondence error and mapping spread as separate quantities.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; both P3-08 figures.  
Acceptance criteria: Alternative paths, repeated-pose flag and stability-versus-error visualization provided.  
Limitations / blockers: Stability is empirical, not calibrated probability; repeated case has no unique oracle correspondence.  
Checkpoint action: Checked P3-08.  
Next action: Stable CLI serialization.

## 2026-10-18 — P3-09 comparator CLI

Checkpoint ID: P3-09  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1`  
Input/configuration IDs: Verified P2 derived pair and original incomplete pair, both pinned in `configs/pairs/`

Work performed: Integrated validated input bundles, pinned video hashes, P1 contracts, feature extraction, three methods, JSON/CSV/SVG outputs and failure-only diagnostics.  
Verification actually executed: Two direct `.venv/bin/python -m phaselens compare` commands described in `docs/phaselens/comparison-baselines.md`; tampered-pose and wrong-video-hash tests; gate script.  
Observed result: Complete constrained run `ok`, zero movement and two timing notices; incomplete direct CLI returns status `insufficient_observation` and exit 1; corrupted input releases no valid alignment.  
Evidence: `docs/phaselens/evidence/P3-12-baseline-gate.md`; `tests/comparison/test_compare_cli.py`.  
Acceptance criteria: One documented comparison command, stable artifacts, P1 schemas, provenance and distinct failure semantics checked.  
Limitations / blockers: Two complete video files are derived from one source recording.  
Checkpoint action: Checked P3-09.  
Next action: Baseline matrix.

## 2026-10-18 — P3-10 baseline matrix

Checkpoint ID: P3-10  
State: completed with negative localization result  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1`  
Input/configuration IDs: `configs/evaluation/plan3-development.json`; 8 P1 fixture cases ×3 methods; 2 real engineering conditions ×3

Work performed: Executed synthetic validation threshold sweep, development matrix and separate unlabelled real rows; preserved raw checksums and missing-label nulls.  
Verification actually executed: `.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v5` (exit 0); gate verifier (exit 0).  
Observed result: 24 synthetic/6 real rows; tempo-only false event rates 1/0/0, local IoU recall 0/0/0, timing hits 2/2/4, mean defined-case MAE 0.2174/0.1203/0.1047 s.  
Evidence: `docs/phaselens/evidence/P3-01-through-P3-11-baselines.md`; ignored matrix SHA `7b3bbf521d0f4a11a7a401e35ca90f6a7ce90ca85978b418a6e50e11d18f4dbc`; calibration SHA `dcbf6cd7…`.  
Acceptance criteria: All named cases, errors, failure states, separate real table and null expert labels reported; no test partition tuned.  
Limitations / blockers: Only generator truth; no independent/expert-labeled real research set.  
Checkpoint action: Checked P3-10 as a completed development evaluation, not target attainment.  
Next action: Write the method and results chapter.

## 2026-10-18 — P3-11 thesis method and baseline results

Checkpoint ID: P3-11  
State: completed  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1` code, documentation committed subsequently  
Input/configuration IDs: Frozen P3 matrix and figure generator, synthetic seed 20261018

Work performed: Drafted cost, path, interpolation, masks, timing, uncertainty, positive and negative result interpretations.  
Verification actually executed: `.venv/bin/python scripts/plot_plan3_figures.py --evaluation .artifacts/phaselens/evaluation/p3-development-v5` (8 SVGs, exit 0); `python scripts/docs.py check` (779 local links, 232 hashes); inspected key figures.  
Observed result: Chapter and figures distinguish full-sequence offline processing, synthetic cases, unlabelled real clips and later learned-method expectations.  
Evidence: `docs/phaselens/thesis/04-alignment-and-baselines.md`; `docs/phaselens/figures/`; `docs/phaselens/comparison-baselines.md`.  
Acceptance criteria: Formulae and serialized metrics checked against code, negative cases retained, no live-camera claim.  
Limitations / blockers: The thesis chapter remains a draft for later study updates.  
Checkpoint action: Checked P3-11.  
Next action: Final integration gate.

## 2026-10-18 — P3-12 baseline integration gate

Checkpoint ID: P3-12  
State: completed for engineering handoff to Plan 4  
Execution date/time: 2026-10-18T20:10:00Z  
Executor: root AI agent  
Code revision: `e0df0f1` code, documentation committed subsequently  
Input/configuration IDs: Two FFmpeg-derived files from parent SHA `6462bf4e…`, source group `rohan_bodyweight_squat_results_conservative_group`; pinned P2 runs; matrix SHA `7b3bbf52…`

Work performed: Re-extracted both physical derived video files, ran three methods on the complete and incomplete pairs, verified contract/trace/timing/hash relationships, and included a synthetic warped local deviation.  
Verification actually executed: `.venv/bin/python scripts/verify_plan3_gate.py --evaluation .artifacts/phaselens/evaluation/p3-development-v5` (exit 0); `.venv/bin/python -m pytest -q` (106 tests, 8 subtests); `python scripts/docs.py check` (exit 0).  
Observed result: Two 17-frame P2 pose runs; complete pair 17/17/16 path cells, no movement events; incomplete pair abstains all methods; synthetic 0.7× local deviation yields one region event.  
Evidence: `docs/phaselens/evidence/P3-12-baseline-gate.md`; ignored derived `derivation.json` and P2/P3 bundles; versioned source/video/checksum record.  
Acceptance criteria: P3-01–P3-11 evidenced; end-to-end two-video technical gate, source frames, units, separate outputs, abstention and known warped difference checked.  
Limitations / blockers: Both complete clips share one source person/recording; synthetic local interval misses its frozen IoU criterion; no expert feedback validation or research calibration.  
Checkpoint action: Checked P3-12 **only as the engineering baseline gate**; Plan 4 research work remains dependent on real study data.  
Next action: Plan 4 learned representation and faithful-explanation protocol after data acquisition; retain P3 baselines unchanged as controls.

## 2026-10-18 — P3-12 clean-revision provenance rerun

Checkpoint ID: P3-12  
State: superseded; P3-05/P3-12 reopened by subsequent source-frame audit  
Execution date/time: 2026-10-18T20:12:00Z  
Executor: root AI agent  
Code revision: clean committed `4fa4f28b18b8ba39fef8381baebdc435340d1c9e`  
Input/configuration IDs: same pinned derived video SHA-256 values, unchanged `configs/observation.yaml` and `configs/comparison-baselines.json`; local P2 pose cache hits

Work performed: Archived prior dirty-revision derived P2 and direct P3 bundles without deleting them; reran both video extractions, both direct comparisons, and the complete three-method matrix from a clean committed tree. Figures were regenerated from the clean matrix.  
Verification actually executed: Two `.venv/bin/python -m phaselens extract` commands (exit 0); complete `.venv/bin/python -m phaselens compare` (exit 0); incomplete comparison (expected exit 1, `insufficient_observation`); `.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v6` (exit 0); `.venv/bin/python scripts/verify_plan3_gate.py --evaluation .artifacts/phaselens/evaluation/p3-development-v6` (exit 0).  
Observed result: Both derived P2 and direct P3 manifests report `code_dirty:false`, the exact clean code revision above, unchanged pose SHA values `ccb51c1c…`/`aa672a7f…`, and unchanged matrix SHA `7b3bbf521d0f4a11a7a401e35ca90f6a7ce90ca85978b418a6e50e11d18f4dbc`. P2 run IDs `d523dbd2-4fb0-4480-ac47-972afa46037e`/`ace0a04f-0e7b-4f11-8581-b5c2624d5c6d`; direct comparison IDs `d88ec6c7-25c7-4005-b3b0-2fe9a89b1c29`/`9dd57834-1372-4ff5-be58-fe469e4a44b8`.  
Evidence: `docs/phaselens/evidence/P3-12-baseline-gate.md`; ignored `.artifacts/phaselens/evaluation/p3-development-v6/` and current P2/P3 bundles; old dirty bundles retained under `*-dirty-archive`.  
Acceptance criteria: Clean-revision provenance was confirmed, but later inspection showed that trace/CSV frame indices represented **pose samples**, not original video frames. The original source-frame acceptance criterion was therefore not met by this run.  
Limitations / blockers: Cache hits do not measure cold extraction runtime; source pair still shares one recording/person and no expert labels exist.  
Checkpoint action: Reopened P3-05 and P3-12 when the index mismatch was found; preserved the run as failure history.  
Next action: Repair source-frame mapping and rerun a stronger gate.

## 2026-10-18 — P3-05/P3-12 source-frame correction and final gate

Checkpoint ID: P3-05, P3-09, P3-10, P3-12  
State: completed after reopening and revalidation  
Execution date/time: 2026-10-18T20:16:00Z  
Executor: root AI agent  
Code revision: `181823bb7ab0f29ec09defd4dfde988a3e0cf3bb` frame-ID repair; final clean evaluation `7fad6160a1b6e3ae661473d153364e4508a7b7fe`  
Input/configuration IDs: Same two pinned derived video hashes, unchanged P2 pose hashes, same frozen synthetic seed and comparison configuration

Work performed: Corrected P3 source-frame IDs by translating sampled pose-array positions through the signed P2 `frame-mapping.json`. Strengthened the gate to resolve trace/CSV frame IDs through the original mapping, added a sparse-frame regression fixture (source frames 0,10,20 versus samples 0,1,2), and expanded matrix raw hashes to include all deterministic real alignment, timing, residual and frame-pair artifacts. Archived the prior bundles without deleting history and reran extraction/comparison/evaluation from clean commits.  
Verification actually executed: `.venv/bin/python -m pytest -q` (106 tests, 8 subtests); two clean `.venv/bin/python -m phaselens extract` commands; two direct compare commands (`ok` exit 0, expected incomplete exit 1); clean `.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v10` (exit 0); `.venv/bin/python scripts/verify_plan3_gate.py --evaluation .artifacts/phaselens/evaluation/p3-development-v10` (exit 0). Two additional development reruns, `v8` and `v9`, produced the same new matrix hash.  
Observed result: Real constrained CSV begins `(0,0),(11,11),(20,20),(30,30)` in original video frame IDs. The final matrix binds 54 deterministic real files; SHA `62d2e4bf04851adb5319b0d0d67889d565bb0a465fcfbfbd09af92646726a627` repeats across `v8`, `v9` and clean `v10`. P2 derived run IDs `23ad6142-47a8-48ea-83c6-9158082ac910`/`749202c1-41d6-4842-8d9d-bee08f5cb9c3`; direct P3 IDs `400a9afd-5e04-4036-96c5-bbac4ded1ac7`/`25d9067c-9380-44dd-a9ef-dc89043d04d5`. Numeric summary, abstention and negative synthetic localization result are unchanged.  
Evidence: `docs/phaselens/evidence/P3-12-baseline-gate.md`; `tests/comparison/test_compare_cli.py`; ignored `.artifacts/phaselens/evaluation/p3-development-v10/`; prior runs `v5`/`v6` preserved and explicitly invalidated for source-frame evidence.  
Acceptance criteria: Every real source-frame pair and timestamp now resolves to actual P2/source-video mapping; selected intervals, masks, timing, statuses and known synthetic deviation still pass.  
Limitations / blockers: The complete clips are two excerpts of one recording/person and no expert labels exist; research performance remains unmeasured.  
Checkpoint action: Rechecked P3-05, P3-09, P3-10 and P3-12; Plan 3 engineering gate is complete.  
Next action: Retain versioned baseline controls for Plan 4; acquire independent exercise and expert-annotation data before research claims.

## 2026-10-18 — P4-01 objective, synthetic training and evidence diagnostics

Checkpoint ID: P4-01 (complete); P4-02 through P4-11 (partial); P4-12 (open)  
State: Plan 4 in progress; research and integration gate blocked by real-data rights, partition and labels  
Execution date/time: 2026-10-18T20:30:00Z  
Executor: root AI agent  
Code revision: `d6f0d07` synthetic learning, `47cb64e` inference/evidence/interventions, `7a619cd` isolated model seeds; documentation subsequently committed  
Input/configuration IDs: `configs/training/dual-head-synthetic.json` SHA-256 `178185624ad3b6a9bf0aaeff0dd7bde2d640094e3aaa30650008463b4c1649a7`; data seed `20261018`; P2/P3 engineering pair from the same source group.

Work performed: Froze a 9,801-parameter dual-head objective and source-grouped synthetic generator. Trained the same generated train/validation pairs with model seeds 20261018, 20261019 and 20261020. Implemented hash-checked model reload, learned conventional DTW diagnostics on real P2 runs, explicit feedback block for uncalibrated cross-domain output, structured signed P3 observational evidence rendering, and synthetic reference-derived interventions with matched controls, realignment, reference swap, wrong interval and random-parameter checks. Preserved earlier failed partial training artifact and weaker random-region-only intervention control in ignored archives rather than presenting them as final evidence.  
Verification actually executed: `.venv/bin/python -m phaselens train --config configs/training/dual-head-synthetic.json --model-seed <seed> --out .artifacts/phaselens/learning/p4-model-seed-<seed>` for each of three seeds (all exit 0); `.venv/bin/python -m phaselens compare --method learned` on complete pair (exit 0, 19 path cells) and incomplete pair (expected exit 1, zero path cells); `.venv/bin/python -m phaselens explain-check` (exit 0, 12 cases); `.venv/bin/python -m phaselens render-evidence` on signed P3 run (exit 0, two observational records); `.venv/bin/python -m pytest tests/models tests/evidence -q` (7 passed).  
Observed result: Validation phase MAE selected 0.1317/0.1266/0.2875 s versus untrained 0.2167/0.1395/0.2386 s: the third seed worsened. First-seed weight SHA-256 `c883c4dda7d56ec1e72cba227ac8597fbb2e3288d11f13203e14a87079474fd1`. Synthetic reference-derived edit beat same-region/time random-direction control on fixed path in 11/12 cases; randomized parameters retained a tiny directional effect. Real-video learned output had zero patient feedback and `blocked_uncalibrated_real_domain`.  
Evidence: `docs/phaselens/learning-method.md`; `docs/phaselens/evidence/P4-01-through-P4-11-engineering.md`; `docs/phaselens/evidence/P4-12-learned-feedback-gate.md`; `docs/phaselens/figures/P4-03-learning-curves.svg`; `docs/phaselens/figures/P4-08-interventions.svg`; ignored raw runs under `.artifacts/phaselens/learning/`.  
Acceptance criteria: P4-01 objective, shapes, budget, invariance target, selection and comparator are documented and checked. The remaining checkpoints cannot be checked merely from abstract generator labels or a model that can mechanically consume real 17-joint pose.  
Limitations / blockers: Real clips lack confirmed model-training rights, independent persons/families and expert annotation. No real learned event threshold or calibration, no anatomically plausible intervention and no learned evidence-backed feedback; P4-12 not passed. Seed instability and a control-smoothness confound are retained.  
Checkpoint action: Checked P4-01 only. Left P4-02–P4-12 unchecked; did not advance to Plan 5.  
Next action: Secure authorized independent completed exercise pairs and expert review; then train, calibrate and evaluate on real motion with the frozen P3 controls.

## 2026-10-19 — Local continuation roadmap, Plans 6–10

Checkpoint ID: Planning update only; no P6–P10 implementation checkpoint completed.  
State: Plans written; all 60 new checkpoints unchecked.  
Execution date/time: 2026-10-19T09:07:24Z (UTC).  
Executor: root AI agent.  
Code revision: `6d28f48` as the inspected baseline; planning changes committed subsequently.  
Input/configuration IDs: User's stated local RTX 4070 Ti SUPER; existing P2/P3 implementation, P4 open gate, observation/training configurations and original development plans.

Work performed: Wrote five English continuation plans for local GPU/data setup, real-video observations and benchmark, real-motion learning/explanation validation, a FastAPI/React local comparison playground, and final release/evaluation/thesis updates. Added twelve acceptance/evidence checkpoints per plan. Updated the roadmap and original P4/P5 notes to allow a baseline application branch while retaining unresolved learned-feedback research criteria. The target app supports selecting different recordings, repetition intervals, comparison methods, synchronized playback, pose overlays, residual maps, timing/evidence views, history and export.

Verification actually executed: A Python structural/link audit verified 120 unique ordered IDs across ten plans, the expected new IDs P6-01–P10-12, twelve unchecked boxes and twelve acceptance/evidence blocks per new file, and 48 existing local planning links. `python scripts/docs.py check` passed with 863 local documentation links and 232 verified file hashes; `git diff --check` passed. No implementation or training command was run as part of planning.

Observed result: Exactly five new plans, 60 uniquely identified unchecked checkpoints, and no broken checked planning link. Local operating system, actual GPU availability, participant recordings and future labels remain to be verified during execution.

Evidence: `06-local-gpu-and-real-data-foundation.md`, `07-real-video-observations-and-benchmark.md`, `08-real-motion-learning-and-explanation-validation.md`, `09-local-comparison-playground.md`, `10-local-release-evaluation-and-thesis-update.md`, and the updated plan index.

Acceptance criteria: The planning request is covered; these documents are not implementation evidence.  
Limitations / blockers: No access to the user's local hardware was claimed; data collection and human review are explicit future dependencies.  
Checkpoint action: All P6–P10 boxes remain unchecked; original research gates retain their evidence requirements.  
Next action: Execute Plan 6 on the local workstation, beginning with the actual environment audit and eligible catalog/setup work.
