# Master's Thesis Action Plan

## Purpose and Working Rules

This document is the working reference for implementing and evaluating the thesis described in [abstract.md](abstract.md). Progress is organized into six milestones with concrete outputs and completion criteria. No milestone has a time estimate.

The required outcome is an evaluated method for uncertainty-aware biomechanical correction of 3D pose sequences, accompanied by verifiable explanations, a reproducible framework, and the thesis. Exercise feedback, a dashboard, retargeting, real-time operation, and external model integration must not become dependencies of the core research.

Use the checkboxes below to track completed work. Record decisions and links to evidence as work progresses; an implemented feature alone does not establish a research finding. All steps are initially pending.

## M1 — Establish the Research Protocol

**Status (2026-10-03):** The documentation package is ready for supervisor review: [M1 summary](Resources/M1-summary.md), [protocol](Resources/M1-protocol.md), and [literature matrix](Resources/M1-literature-matrix.md). M1 is **not complete**: the user has no Fit3D access, no representative data sample has been inspected, actual split IDs remain unavailable, and supervisor agreement is pending. Checked items below denote documented research/protocol work, not implementation or empirical validation. The estimator and exercise choices are provisional pending the data gate.

**Entry condition:** The thesis concept is available for discussion.

### Step 1. Agree on the minimum research scope

- [ ] Confirm the research questions and working title with the supervisor.
- [x] Choose one or two exercises using data availability, observable joint motion, and annotation feasibility as selection criteria.
- [x] Specify the operating conditions: one person, stationary RGB camera, offline analysis, and the supported viewing conditions.
- [ ] Separate required deliverables from optional extensions and record the agreed boundary.

**Output:** A scope statement linking each required feature to a research question.

### Step 2. Review the closest related work

- [x] Review pose estimation, biomechanical pose refinement, temporal filtering, uncertainty calibration, and explanations of optimization-based corrections.
- [x] Build a comparison table covering inputs, constraints, uncertainty, evaluation datasets, metrics, code availability, and reported limitations.
- [x] Identify the closest competing approaches and formulate a provisional novelty claim.
- [x] Record what evidence would support or contradict that claim; revise it with the supervisor as needed.

**Output:** A referenced literature matrix and a defensible description of the proposed contribution.

### Step 3. Verify data feasibility before substantial implementation

- [x] Identify data containing suitable video and synchronized reference motion or joint measurements.
- [ ] Inspect a representative sample for skeleton definitions, units, camera information, synchronization, missing measurements, and reference quality.
- [ ] Check permitted use, storage, and redistribution. If collecting new recordings, determine the required consent and institutional process before collection.
- [ ] Identify whether the data contain genuine movement deviations suitable for testing preservation. If not, narrow that claim or establish a separately approved data collection route.
- [ ] Define participant-disjoint development or training, calibration, and test partitions where the dataset permits them.

**Decision gate:** If suitable references are unavailable, revise the dataset, measurement target, or research scope with the supervisor. Visual plausibility alone cannot replace reference-based accuracy evaluation.

**Output:** A dataset specification, split manifest, and documented limitations.

### Step 4. Define the evaluation protocol

- [x] Select an estimator according to skeleton compatibility, available outputs, reproducibility, licensing, and execution requirements.
- [x] Define the four comparison variants: raw estimator, smoothing, fixed-weight biomechanical correction, and the proposed method.
- [ ] Select primary metrics and define joint mappings, valid-frame masks, coordinate transforms, alignment, and scale handling.
- [x] Define how genuine deviations, uncertainty, explanations, and failures will be evaluated.
- [x] Choose aggregation units and a method for reporting variability across participants or sequences; avoid treating adjacent frames as independent samples.
- [x] Establish development-only parameter selection and rules for freezing the final evaluation.

**M1 completion criterion:** The supervisor-facing protocol identifies feasible data, measurable questions, comparison methods, and the scope of supportable claims.

## M2 — Build the Processing Foundation

**Implementation status (2026-10-03):** The pose prototype now has dataset auditing, participant-disjoint DEV selection, frozen calibration/configuration, and repeatable evaluation. See [M2/M3 implementation evidence](Resources/M2-M3-implementation.md) and [experiment commands](prototype/experiments/README.md). Verified on synthetic inputs only; M1 data access and real-reference validation remain open, so the milestone completion checkboxes below are not advanced by this engineering demonstration.

**Dependency:** M1 confirms a feasible dataset and estimator.

### Step 5. Define the shared pose representation

- [ ] Specify joint names and ordering, skeleton edges, units, axes, origin, timestamps, and coordinate frame.
- [ ] Store estimated positions, available confidence values, validity masks, and sequence metadata separately.
- [ ] Preserve original estimator outputs and reference measurements; correction must produce a separate output.
- [ ] Define mappings between the estimator and reference skeletons, including excluded or derived joints.

**Output:** A documented data schema and an example sequence with validated mappings.

### Step 6. Implement an end-to-end processing path

- [ ] Add video or pose-sequence loading and an adapter for the selected estimator.
- [ ] Handle missing detections and incompatible inputs explicitly.
- [ ] Export pose sequences together with estimator version, configuration, and input identifiers.
- [ ] Implement stickman playback and synchronized inspection of raw and reference motion where available.
- [ ] Check left/right consistency, axis orientation, scale, and synchronization on representative sequences.

**Output:** Framework v0.1 with a reproducible example.

**M2 completion criterion:** A representative input can be processed, exported, reloaded, and inspected without undocumented manual transformations.

## M3 — Establish Trustworthy Baselines

**Implementation status (2026-10-03):** Four methods run through the frozen experiment workflow with participant-level paired results. Two synthetic runs produced identical metric outputs; 39 software tests passed. The [implementation report](Resources/M2-M3-implementation.md) separates this evidence from the still-pending real-data validation.

**Dependency:** M2 provides consistent pose and reference data.

### Step 7. Implement and verify evaluation

- [ ] Implement position and angle errors for the agreed joints and measurements.
- [ ] Report alignment and scale assumptions alongside each metric.
- [ ] Validate metric behavior using identical sequences and deliberately introduced, known perturbations.
- [ ] Define handling of invalid frames and report excluded data rather than silently dropping them.
- [ ] Generate per-sequence and aggregate results with traceable input and configuration identifiers.

**Output:** An evaluation pipeline whose basic correctness has been checked independently of the proposed method.

### Step 8. Implement baseline correction methods

- [ ] Run the estimator without post-processing as the first baseline.
- [ ] Implement a documented temporal smoothing method and select its parameters on development data.
- [ ] Implement fixed-weight biomechanical correction using a limited set of soft constraints.
- [ ] Compare accuracy, amplitude changes, temporal lag, and failure cases on the same development sequences.
- [ ] Document all parameter-selection procedures so that the proposed method receives a comparable evaluation budget.

**M3 completion criterion:** All baselines run through the same evaluation pipeline, and the initial results expose concrete weaknesses that motivate the proposed method.

## M4 — Develop the Proposed Method

**Implementation status (2026-10-03):** Added local joint/interval explanation evidence with half-weight and repeat controls, explicit ambiguous/unverifiable states, and an offline reference audit. Five synthetic failure probes and two solver controls completed; 46 software tests passed. See [M4 evidence and limitations](Resources/M4-implementation.md). Real-data threshold validation, initialization robustness and residual-ranking comparisons remain open; this does not close M4.

**Dependency:** M3 supplies verified baselines and diagnostic examples.

### Step 9. Define the correction objective

- [ ] Specify an observation-fitting term and terms for the chosen biomechanical and temporal constraints.
- [ ] Explain each term, its units or normalization, its weight, and its intended effect.
- [ ] Define how segment lengths and movement bounds are obtained without using test references.
- [ ] Prefer soft constraints where genuine variation should remain possible; document any hard constraints and their justification.
- [ ] Keep exercise-quality templates outside reconstruction.
- [ ] Specify optimizer settings, initialization, convergence checks, and behavior on solver failure.

**Output:** A mathematical specification and an implementation of the correction objective.

### Step 10. Introduce and calibrate uncertainty

- [ ] Define which quantities carry uncertainty: joint positions, derived angles, or selected sequence-level measurements.
- [ ] Identify available signals, such as estimator confidence, missing observations, or temporal inconsistency, and test their relation to actual errors.
- [ ] Specify how those signals change the relative influence of observations and biomechanical constraints.
- [ ] Fit any calibration mapping using only the designated calibration data.
- [ ] Evaluate reliability across uncertainty levels and define when the system flags or abstains from a measurement.
- [ ] Document cases where uncertainty remains poorly estimated, including missing observations with plausible but wrong reconstructions.

**Output:** An uncertainty-aware prototype with explicit calibration and abstention rules.

### Step 11. Produce and test correction explanations

- [ ] Record the affected joints, sequence fragments, correction magnitudes, and relevant constraints.
- [ ] Generate concise explanations connected to those records.
- [ ] Disable or modify selected constraints and rerun correction to test whether the attributed influence is supported.
- [ ] Distinguish an explanation of the algorithm's behavior from proof that the corrected motion is physically accurate.
- [ ] Store examples of supported, ambiguous, and misleading explanations for later analysis.

**M4 completion criterion:** The prototype integrates correction, uncertainty, and testable explanations. Its configuration can be fixed before final evaluation.

## M5 — Run and Analyze the Experiments

**Dependency:** M4 provides the candidate method and a frozen evaluation configuration.

### Step 12. Freeze and execute the comparison

- [ ] Freeze the code revision, dataset splits, metrics, calibration, and selected parameters.
- [ ] Run all four variants on the held-out test partition with the agreed protocol.
- [ ] Record failures, missing outputs, and coverage alongside accuracy.
- [ ] Report sequence or participant-level results and variability, not only a pooled frame average.
- [ ] Keep any subsequent exploratory tuning separate from the original held-out evaluation and disclose it.

**Output:** A traceable result table and experiment manifest.

### Step 13. Investigate why the method helps or fails

- [ ] Remove or replace individual components to test uncertainty weighting, biomechanical constraints, and temporal terms.
- [ ] Evaluate genuine motion deviations against references, including amplitude and trajectory changes introduced by correction.
- [ ] Evaluate explanation interventions using the criteria established in M1.
- [ ] Test supported robustness conditions such as missing joints, occlusions, and different views, distinguishing natural cases from synthetic perturbations.
- [ ] Report uncertainty calibration and error-versus-coverage behavior.
- [ ] Inspect failure cases and relate them to assumptions about scale, view, anatomy, observations, and optimization.
- [ ] Record processing cost as an experimental metric; it is not a project scheduling estimate.

**Output:** Ablation results, robustness analysis, and a categorized set of failures.

### Step 14. Answer each research question

- [ ] Connect every conclusion to a result, figure, or documented case.
- [ ] Distinguish statistically or practically meaningful changes from inconclusive differences using the agreed protocol.
- [ ] Describe conditions where correction worsens the estimate or hides genuine deviations.
- [ ] Revise the contribution claim to match the evidence, including negative findings.

**M5 completion criterion:** Each research question has an evidence-based answer or a clearly justified limitation.

## M6 — Complete the Thesis and Framework

**Dependency:** M5 supplies the final evidence. Writing and documentation begin earlier and are consolidated here.

### Step 15. Add an optional demonstrator

- [ ] Proceed only when core evaluation and reproducibility are sufficiently complete.
- [ ] Display synchronized video and stickman motion, before/after changes, uncertainty, and explanations.
- [ ] If exercise feedback is included, keep assessment rules separate from reconstruction and show abstentions.
- [ ] If claiming feedback quality, obtain suitable expert annotations and compare false feedback at equivalent coverage.
- [ ] If annotations are unavailable, present feedback as an illustration without claiming validated assessment performance.

**Output:** An optional demonstration whose claims remain within the evaluated scope.

### Step 16. Prepare framework v1.0

- [ ] Document installation, dependencies, data preparation, supported formats, and example execution.
- [ ] Provide configurations and instructions for regenerating the main tables and figures.
- [ ] Include data access instructions when source data cannot be redistributed.
- [ ] Check that a clean setup can reproduce a representative experiment within the documented numerical tolerance.
- [ ] Document known limitations and distinguish required components from optional integrations.

**Output:** Framework v1.0 and a reproducibility checklist with recorded evidence.

### Step 17. Complete the written thesis

- [ ] Organize the text around the problem, related work, data and protocol, proposed method, experiments, discussion, and conclusions.
- [ ] Ensure figures and tables identify their data, metric definitions, and experimental configuration.
- [ ] Explain threats to validity, data limitations, failed cases, and the limits of generalization.
- [ ] Check references, terminology, equations, and consistency between the implementation and the written method.
- [ ] Obtain supervisor review and resolve substantive comments.
- [ ] Prepare a defense narrative centered on the research question, contribution, evidence, and limitations.

**M6 completion criterion:** The thesis and framework are coherent, reproducible within the stated limits, and ready for the required academic review. Article preparation is a possible follow-up, not a condition for completing the thesis.

## Records to Maintain Throughout the Work

Maintain a compact decision log and experiment register. Their storage format can be chosen when implementation begins.

| Record | Required contents |
|---|---|
| Decision log | Decision ID, question, selected option, reasoning, evidence, supervisor input if needed, and consequences. |
| Literature matrix | Citation, method, data, evaluation, limitations, and relevance to the novelty claim. |
| Experiment register | Experiment ID, research question, code revision, data split, configuration, outputs, failures, and interpretation. |
| Claim-to-evidence map | Proposed thesis claim, supporting results, counterexamples, and scope limitations. |
| Next-action note | Current milestone, last verified output, unresolved blocker, and the next concrete action. |

## Initial Review Checklist

The following decisions remain open; the plan does not assume they have already been approved:

- [ ] Exercise selection and acceptable camera conditions.
- [ ] Reference dataset, synchronization quality, and evaluation split feasibility.
- [ ] Pose estimator and skeleton mapping.
- [ ] Biomechanical assumptions and permissible participant variation.
- [ ] Primary metrics and evidence needed for uncertainty and explanation claims.
- [ ] Novelty and minimum thesis requirements agreed with the supervisor.

This plan follows the project `AGENTS.md` and the rewritten concept in `abstract.md`. It replaces scheduling estimates with milestones, dependencies, deliverables, and completion criteria.
