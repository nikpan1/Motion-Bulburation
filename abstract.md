# Master's Thesis Concept

**Working title:** “Biomechanically Assisted Human Pose Estimation with Uncertainty Assessment and Explainable Corrections from Video.”

## Abstract

This thesis will investigate whether biomechanical constraints and observation uncertainty can improve the reliability of human motion reconstruction from video. Starting from an existing pose estimator, the proposed method will refine sequences of 3D joint positions, assess the reliability of selected measurements, and explain the corrections it introduces. A central challenge is to distinguish reconstruction errors from genuine deviations in the performed movement: a correction should not make an imperfectly executed exercise appear correct.

The study will compare the proposed method against uncorrected pose estimates, temporal smoothing, and biomechanical correction with fixed weights. Evaluation will address reconstruction accuracy, preservation of movement characteristics, uncertainty calibration, and the effects of individual method components. Reference measurements will be required to support claims about accuracy. The engineering outcome will be a reproducible framework for pose processing, evaluation, and visualization. An optional exercise assessment dashboard will demonstrate its use. The contribution will include an analysis of conditions in which correction helps, has no meaningful effect, or degrades reconstruction; improvements are hypotheses to be tested, not assumed results.

## 1. Concept and Scope

The core contribution is a method for correcting estimated motion, supported by an implementation and experimental evaluation. Training a new pose estimator from scratch is outside the initial scope.

The intended processing flow is:

**Video → 3D pose estimation → biomechanical correction and uncertainty assessment → explanations → visualization and optional exercise assessment.**

The initial scope covers one person, a stationary RGB camera, one or two exercises, and offline processing of recorded sequences. Accuracy and reliability take precedence over real-time operation. Metric scale and the coordinate system must be established explicitly; a monocular reconstruction must not be treated as an absolute measurement without validation.

The framework will be the engineering deliverable. Stickman animation and an optional dashboard will illustrate the method without replacing quantitative evaluation.

## 2. Research Problem

Occlusion, perspective, and visual ambiguity can lead to incorrect pose estimates. Biomechanical constraints may improve them, but overly strong corrections may also distort genuine movement.

> **How can biomechanical constraints and observation uncertainty improve human pose estimation while preserving genuine movement deviations and providing verifiable explanations of the corrections?**

For example, an unusual trunk position may reflect either a reconstruction error or the movement actually performed. The system should provide evidence relevant to this distinction and flag ambiguous results when the observations are insufficient.

## 3. Research Objective and Questions

The objective is to develop and experimentally evaluate a method for correcting 3D pose sequences using biomechanical knowledge and observation uncertainty, with explanations that can be checked against the method's behavior.

The research questions are:

1. Does the method reduce joint position and joint angle errors relative to the original estimator and simple temporal smoothing?
2. Does it preserve genuine movement deviations rather than push motion toward an ideal exercise template?
3. Can uncertainty estimates identify unreliable outputs and reduce false exercise feedback?
4. Do the explanations identify constraints whose removal or modification changes the corresponding correction?

Negative and mixed results remain informative if the evaluation establishes the conditions under which the method succeeds or fails.

## 4. Proposed Method

| Component | Purpose |
|---|---|
| Biomechanical model | Represent skeleton structure, segment lengths, soft movement constraints, and temporal continuity. |
| Uncertainty-aware correction | Adjust the influence of observations and constraints according to estimated observation reliability. |
| Reliability assessment | Estimate uncertainty for selected outputs and flag unreliable sequence fragments. |
| Correction explanations | Identify which constraints and observations contributed to a change, supported by controlled interventions. |

The initial implementation should favor an interpretable objective and a small, testable set of constraints. Pose estimator confidence scores may be inputs to uncertainty estimation, but should not be assumed to represent calibrated errors.

Explanations will be investigated through interventions, such as disabling a constraint and measuring the resulting change. The value of a term in the optimization objective alone is insufficient evidence of its influence.

An exercise template belongs to the subsequent assessment stage. It should not enforce “correct” exercise execution during pose reconstruction, because doing so could conceal the deviations the system is intended to detect.

## 5. Expected Deliverables

| Milestone or outcome | Deliverable |
|---|---|
| Framework v0.1 | A shared pose format, estimator adapter, video or pose-sequence input, export, and stickman animation. |
| Experimental environment | Reference data with documented participant splits, baseline methods, metrics, and reproducible configurations. |
| Research contribution | The proposed correction method, uncertainty assessment, intervention-based explanation evaluation, and an analysis of effectiveness and limitations. |
| Framework v1.0 | Documented implementation, examples, evaluation tools, and instructions for reproducing experiments. |
| Written work | The master's thesis and material that may support a research article; publication depends on results and peer review. |
| Optional demonstrator | A dashboard combining video, stickman motion, before/after comparisons, plots, and simple exercise feedback. |
| Future extensions | Personalized exercise assessment, real-time processing, integration with decision or language models, and possible product development. |

Stickman animation should be available in the first framework milestone. Retargeting motion to a skeleton with standard proportions is an optional extension. It should be described as reducing the exposure of appearance information, not as validated anonymization: skeletal motion may still carry identifying information. The original concept includes a [reference on skeletal-data privacy](https://ojs.aaai.org/index.php/AAAI/article/view/26754) for further review.

### Optional role of Jev

The original concept considers **Jev by TypeSafe** as a possible future component for selecting structured feedback. Its intended role would be downstream of reconstruction and research evaluation. It is not required for the core thesis, and its capabilities and suitability should be checked before any integration. The [manufacturer's description](https://typesafe.ai/blog/introducing-system-one-models-and-jev) is retained as a reference.

## 6. Evaluation Strategy

Four variants will be compared using the same inputs and evaluation protocol:

1. The original pose estimator without correction.
2. Simple temporal smoothing.
3. Biomechanical correction with fixed weights.
4. The proposed uncertainty-aware method.

Primary evaluation criteria will include joint position and angle errors against reference measurements, preservation of motion amplitude and trajectory, uncertainty calibration, component ablations, processing cost, and failure cases. Alignment and scale normalization must be reported because they affect what a position-error metric measures.

For the optional exercise demonstrator, evaluation will additionally consider agreement with expert annotations and false feedback at comparable coverage: a method that evaluates fewer attempts must not appear better merely because it abstains more often.

Access to suitable reference data is a prerequisite for accuracy claims. Video and visually convincing animation alone cannot establish improved reconstruction accuracy. Training or development, calibration, and test partitions should separate participants, and test data must remain excluded from parameter selection.

## 7. Short Action Plan

Progress is measured through completed milestones and their acceptance criteria rather than elapsed time.

| Milestone | Main activities | Completion evidence |
|---|---|---|
| M1 — Research protocol | Review related work; choose exercises, reference data, estimator, and research questions. | A feasible protocol and explicit evaluation criteria. |
| M2 — Processing foundation | Implement estimation, the shared data format, export, and stickman visualization. | Framework v0.1 processes a representative sequence end to end. |
| M3 — Baseline evaluation | Implement smoothing and fixed-weight correction; validate metrics. | Reproducible baseline results on development data. |
| M4 — Proposed method | Implement uncertainty-aware correction and explanation interventions. | A research prototype ready for a frozen evaluation protocol. |
| M5 — Experiments | Run comparisons, ablations, robustness checks, and failure analysis. | Traceable results addressing each research question. |
| M6 — Final deliverables | Complete documentation and thesis; optionally add the demonstrator. | Framework v1.0, the thesis, and reproducibility materials. |

Literature notes, methods documentation, and thesis drafting should develop alongside each milestone. The detailed working reference is [masters-plan.md](masters-plan.md).

## 8. Decisions to Confirm with the Supervisor

The proposal is organized around one research method, with the framework as its engineering output and the dashboard as an optional demonstration. The main decisions to confirm are the availability and suitability of reference data, the biomechanical scope, the novelty relative to the closest publications, and the minimum evaluation needed for the thesis.

This document rewrites the original Polish thesis concept under the project's `AGENTS.md` instructions. Existing external references have been retained for subsequent literature review; this rewrite does not constitute an updated review of those sources.
