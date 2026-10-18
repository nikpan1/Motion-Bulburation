# Plan 1 — Foundations, Research Protocol, and Data

**Status:** Completed for the Plan 2 engineering handoff; research-data readiness remains false.  
**Depends on:** Existing PhaseLens concept and selection decision.  
**Unlocks:** [Plan 2](02-video-and-pose-observation.md).  
**Indicative effort:** Two active weeks, with acquisition and annotation continuing later.

## Outcome

Create a reproducible foundation on which an AI executor can implement and evaluate PhaseLens without guessing the task, data boundaries, or meaning of success. No new algorithmic superiority is expected at this stage.

Read the [shared checkpoint protocol](README.md) before execution. Record work in the [execution log](EXECUTION_LOG.md). Every path below is a proposed repository-root path unless it already exists.

## Architecture and scope decisions to establish

Use Python 3.12 for the initial backend and research code, consistent with the existing demo. Prefer a small `src/phaselens` package with independently callable modules for ingestion, observations, correspondence, comparison, evidence, evaluation, and delivery. Keep configuration and serialized contracts outside UI components.

Start with offline analysis of one completed repetition per input. An explicit crop is an acceptable input. Reference and execution are recordings of the same intended task, but not necessarily identical technique, duration, body proportions, or viewpoint. Wrong-task inputs must have an explicit handling policy.

The first baseline may use a restricted same-view 2D representation if clearly labeled. The intended research path evaluates camera-aware 3D or another justified representation before making cross-view claims. Model and data choices are provisional until their access, coordinate conventions, and applicability are checked.

## Checkpoints

- [x] **P1-01 — Establish the runnable project skeleton.**

  Create `pyproject.toml`, `src/phaselens/`, minimal configuration loading, a CLI entry point, and a development dependency specification. Preserve all published research artifacts. Separate optional training dependencies from the runtime where practical.

  **Acceptance:** Installation in a clean environment succeeds; `python -m phaselens --help` exits successfully; importing the package does not download weights or start a server. No machine-specific `/workspace` import paths are required.

  **Evidence:** Environment setup log and `docs/phaselens/evidence/P1-01-project-setup.md` with the actual command and dependency versions.

- [x] **P1-02 — Freeze the PoC boundary and research questions.**

  Write a short scope specification and experiment charter covering RQ1–RQ4 from the index. Separate observational differences, expert-rated task relevance, and recommendations. Define the conditions under which the system can return insufficient information.

  **Acceptance:** Scope names the input/output, excluded features, permitted reference conditioning, and explicit absence of exercise-specific rule tables. A negative research result remains reportable.

  **Evidence:** `docs/phaselens/poc-scope.md` and `docs/phaselens/experiment-protocol.md`.

- [x] **P1-03 — Turn the literature review into an implementation comparison matrix.**

  Revisit AIFit, MV-EQA, TCC/CARL, and soft-DTW using the source registry. Record exact access status, available code, licensing, assumptions, and what would constitute a fair comparison. Prioritize the full MV-EQA method because it is a close competitor; document unresolved access instead of inventing details.

  **Acceptance:** The matrix separates verified paper behavior from proposed adaptations. A non-reproduced method is not listed as a measured baseline, and novelty is expressed as a testable candidate.

  **Evidence:** `docs/phaselens/related-work-matrix.md`, with source URLs and verified versions.

- [x] **P1-04 — Specify versioned data and result contracts.**

  Define contracts for `VideoAsset`, `PoseSequence`, `PairSpec`, `AlignmentResult`, `DifferenceEvent`, and `RunManifest`. Include original timestamps, skeleton definition, coordinate frame, units, visibility, representation type, reference/execution IDs, and provenance. Define `ok`, `insufficient_observation`, `ambiguous_alignment`, `unsupported_input`, and technical failure semantics.

  **Acceptance:** Valid sample objects pass validation; contradictory units, mismatched joint orders, non-monotone timestamps, and invalid source intervals fail with useful errors. Do not represent missing 3D as confident zero-depth coordinates.

  **Evidence:** Contract definitions, versioned example fixtures, and contract verification output.

- [x] **P1-05 — Materialize an authorized engineering data slice.**

  Select accessible data for development and future learning. Create a manifest recording source, subject/session/exercise-family identifiers, modalities, licenses, permitted uses, and acquisition procedure. Obtain at least one real RGB reference/execution pair suitable for a smoke test without committing restricted recordings.

  **Acceptance:** The selected pair can actually be opened locally, hashes match the manifest, and the right to use it is documented. A dataset URL, an unapproved access request, or synthetic motion alone does not satisfy the real-video requirement.

  **Evidence:** Non-sensitive manifest and access audit; ignored artifact paths plus authorized retrieval instructions.

- [x] **P1-06 — Define leakage-resistant data partitions.**

  Specify development, training, validation, and locked test partitions. Group derived clips, all views, crops, retargeted variants, and synthetic edits of one source recording. Distinguish new-person, new-exercise-family, and combined tests. Audit known overlap with pretrained model data where possible.

  **Acceptance:** An automated audit finds no prohibited group overlap. Test references are allowed inference inputs but provide no tuning labels. Unknown pretraining overlap is disclosed; “unseen in fine-tuning” is not presented as “never seen by any model”.

  **Evidence:** Split manifests, leakage report, and partition rationale in the experiment protocol.

- [x] **P1-07 — Build a controlled fixture specification.**

  Extend the existing synthetic scenario design to include global speed changes, start offsets, local movement deviations, shortened holds, omitted phases, swapped movement order, occlusion, and ambiguous repeated poses. Keep nuisance-only and meaningful-change cases distinct.

  **Acceptance:** Each case has a known transformation, expected correspondence where definable, affected region/time labels, and an explicit scope of realism. Global speed changes are not assumed acceptable when the task intent requires a specific cadence.

  **Evidence:** Fixture manifest and generation specification. Reuse the existing DTW demo as a regression reference, not as the entire benchmark.

- [x] **P1-08 — Specify annotation and expert-evidence protocols.**

  Define phase anchors, temporal events, affected body regions, visibility, and “difference of uncertain significance”. Separate labels obtainable from observation from labels requiring expertise. Plan disagreement recording, blind annotation, and a small overlap set for inter-rater analysis.

  **Acceptance:** Instructions include positive, negative, and ambiguous examples and identify who can supply each label. Synthetic perturbation labels are kept separate from human observations. Any collection from people follows the applicable authorization and institutional process.

  **Evidence:** `docs/phaselens/annotation-guide.md`, annotation schema, and a realistic annotation budget. Actual expert annotations are required later, not invented here.

- [x] **P1-09 — Freeze metric definitions and the operating-point selection rule.**

  Define region–time event matching, temporal IoU threshold, region compatibility, one-to-one matching, F1 aggregation, false observations per repetition, correspondence error, and timing-event recall. Specify unavailable-reference cases and missing-data denominators. Define the comparator and operating point for the proposed 20% / 5 percentage-point research target.

  **Acceptance (amended 2026-10-18, before any locked-test result):** Hand-calculated examples and automated checks agree, including duplicate predictions and empty-positive sets. Predeclare region–time matching thresholds and the comparator, cohorts, target and method-specific emission-threshold selection rule. Select numeric emission thresholds from future development/validation scores once candidate methods and labels exist, **before** opening the locked test; record that calibration with a versioned configuration and run evidence. Zero baseline false-observation counts have a documented interpretation instead of division by zero. The original acceptance text required numeric model thresholds during Plan 1, before those models or labels exist; this amendment moves only calibration to the evaluation stage, without allowing test-driven tuning.

  **Evidence:** Metric specification, reference examples, and machine-readable evaluation configuration.

- [x] **P1-10 — Establish reproducibility and artifact storage.**

  Implement run identifiers, seeds, configuration hashes, data/split versions, model hashes, and environment capture. Keep local media, caches, and model files out of ordinary Git commits. Add appropriate ignore rules before generating them.

  **Acceptance:** Two runs with identical deterministic settings produce the same declared semantic outputs or document unavoidable tolerances. A clean machine can identify required inputs without private paths embedded in code.

  **Evidence:** Example `RunManifest`, storage conventions, and a short reproduction guide.

- [x] **P1-11 — Prepare the thesis introduction and methodology outline.**

  Draft the problem, motivation, objective, hypotheses, contribution boundaries, related-work outline, and planned validation. Map every intended claim to a dataset, metric, and responsible future checkpoint.

  **Acceptance:** Existing synthetic measurements are labeled as such; future improvements are stated as hypotheses. The draft explains why reference similarity alone does not establish correct or safe technique.

  **Evidence:** `docs/phaselens/thesis/01-introduction.md` and `docs/phaselens/thesis/02-protocol-outline.md`.

- [x] **P1-12 — Pass the foundations integration gate.**

  Review P1-01 through P1-11 and run the project setup, contract checks, leakage audit, and existing documentation check from a clean working context. Confirm the engineering pair and fixture manifest are accessible.

  **Acceptance:** All preceding checkpoints have evidence; unresolved external dependencies are explicit. Plan 2 can start from concrete files and interfaces. If real footage is unavailable, independent adapter work may continue, but this gate stays open.

  **Evidence:** `docs/phaselens/evidence/P1-12-foundations-gate.md` and the execution-log entry.

## Verification commands to create during this plan

These commands are proposed interfaces, not implemented features at the planning baseline:

```bash
python -m phaselens --help
python -m pytest tests/contracts tests/evaluation
python -m phaselens data audit --manifest configs/data/development.yaml
python scripts/docs.py check
```

## Risks and bounded fallback

If restricted datasets are unavailable, use authorized local clips and clearly labeled synthetic fixtures for engineering. Do not silently replace the proposed cross-exercise study with a same-exercise test. If the full paper of a competing system is inaccessible, record the unresolved comparison and implement a transparent classical baseline; do not claim a faithful reproduction.

**Handoff:** The next executor receives validated contracts, working input data, split and metric definitions, and an installable package. Continue with [Plan 2](02-video-and-pose-observation.md).
