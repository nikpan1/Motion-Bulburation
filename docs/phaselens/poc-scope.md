# PhaseLens proof-of-concept scope, version 1

**Status:** research specification, not a completed video system. **Decision date:** 2026-10-18. **Owner:** PhaseLens Plan 1, P1-02. Changes to the task boundary or test criteria require a versioned protocol amendment before inspecting locked-test outcomes.

## The task

Given a **reference** video demonstrating one intended exercise repetition and an **execution** video of one person's repetition of that same intended task, PhaseLens estimates corresponding movement phases and reports localized, inspectable differences. The first implementation works **offline**, after both recordings exist. A caller may supply crop intervals; it does not need automatic repetition discovery. Each input is authorized local RGB video with source timestamps. Same viewpoint is a valid initial engineering restriction, and any such result must be labeled same-view 2D; it is not evidence of cross-view 3D performance.

The user-facing output consists of a validated run status, a monotone correspondence (or an explicit reason it is unavailable), synchronized source intervals, separate **movement** and **timing** observations, visibility/uncertainty information, and at most two prioritized evidence-backed observations. An observation identifies a reference interval, an execution interval, a body region, and the original frames that support it. Both the raw result and a local two-video view should permit a reviewer to inspect those intervals. A global similarity number is optional and never sufficient feedback by itself.

The reference conditions the comparison **at inference time**; one reference video does not imply that the representation was trained from one example. The intended learned representation may be trained on other exercises and people. An exercise name can identify a task or split group but cannot select a hardcoded angle, distance, or velocity threshold table. General geometric features, visibility checks, temporal continuity, and confidence calibration are permitted. Task-specific cadence or a therapeutic instruction may be supplied as explicit metadata and must be distinguished from a generic learned observation.

## Three claims that must remain separate

| Layer | What may be reported | Evidence and authority | What it cannot establish alone |
|---|---|---|---|
| **Observed difference** | “At 1.2–1.5 s in your clip, the right-arm trajectory differs from the matched 0.8–1.1 s in the reference.” | RGB/pose observations, phase correspondence, source frames, visibility, calibrated uncertainty | That the reference is ideal, that this difference is harmful, or that a treatment should change |
| **Task relevance** | “For the stated task, an expert rated this difference consequential / inconsequential / unclear.” | Separate blinded expert label and task instruction, with reviewer identity and disagreement recorded | Clinical benefit or safety beyond that task/context |
| **Recommendation** | “Review this segment with your trainer” or a professional's approved instruction | A named expert, documented authority, or separately validated decision policy | An automatic medical or rehabilitation prescription from video similarity |

The PoC's algorithm is evaluated primarily on the first layer. Expert relevance labels can test whether prioritization corresponds to professional judgment. The PoC does **not** generate independent clinical advice. If a trainer's instruction specifies a pause, a shortened pause is a timing difference and may be relevant; global tempo changes are not declared universally harmless.

## Research questions and falsifiable hypotheses

| Question | Intended comparison and possible negative finding |
|---|---|
| **RQ1:** Can phase-aware comparison reduce observations caused only by tempo changes while preserving local movement sensitivity? | Compare identical operating-point baseline and proposed methods on tempo-only and local-change pairs. The answer is negative if false observations do not decrease, movement sensitivity falls, or benefit vanishes on new exercise families. |
| **RQ2:** Does a separate timing output retain meaningful timing deviations hidden by elastic alignment? | Test shortened holds, omitted phases, order changes and cadence-constrained examples. The answer is negative if timing recall does not improve or movement findings are merely relabeled as timing. |
| **RQ3:** Do localized explanations identify evidence that changes the model's result under controlled interventions? | Replace indicated segments, rerun correspondence, and compare the resulting score change with length-matched random replacements. The answer is negative if evidence is unstable or no more consequential than controls. This is model faithfulness, not medical causality. |
| **RQ4:** How does performance change for unseen people, exercise families, camera conditions and imperfect pose observation? | Report scenario-stratified results and abstention. The answer may be that transfer is inadequate or that the supported camera domain is narrow. |

The candidate target of **20% relative fewer tempo-induced false observations with no more than 5 percentage points of lost movement sensitivity** is a preregistered *aspiration*, not a result. Its exact denominators, comparator and zero-baseline behavior live in [the metric specification](metrics.md). A failed target remains a reportable thesis outcome.

## Input policy and failure states

Input validation checks authorization metadata, decodability, source timestamps, single-person scope, crop bounds, representation compatibility, and whether both clips describe the same intended task. Incorrect or unknown task identity is `unsupported_input` unless a human deliberately changes the pair's task metadata. A low-confidence wrong-task detector, if built, may abstain; it must not silently issue movement criticism.

`insufficient_observation` covers too few visible joints, occlusion, lost tracking or too little usable time to support a specific comparison. `ambiguous_alignment` covers multiple plausible monotone correspondences whose difference matters for feedback. In both states, the display explains the missing evidence and does not force a ranked technique observation. `unsupported_input` is reserved for an input outside declared scope, such as multiple people or an incompatible task. A **technical failure** means a software/decoding/model error and is logged separately from valid abstention. `ok` means the declared evidence criteria were met, **not** that the movement is correct or safe. Later contracts define exact serialization of these states.

An unseen exercise family is **not** automatically unsupported: transfer to it is part of RQ4 when the pair is in the same intended task. A cross-view pair is admissible only under a validated camera-aware representation; an initial same-view 2D model must label it out of domain. Missing 3D depth remains missing and must not be encoded as confident zero depth.

## Excluded from the first PoC

Live-camera or causal feedback, automatic segmentation of sets and repetitions, simultaneous multi-person tracking, injury diagnosis, rehabilitation prescriptions, proof that a reference is biomechanically ideal, unsupervised training of a large foundation model from scratch, commercial deployment, and claims of universal exercise support. Any later addition requires its own validation. Processing time is measured **after** the repetition; offline accuracy cannot be presented as live latency.

## Completion boundary

The engineering PoC is a reproducible local command from two real authorized RGB videos to a structured result and inspectable paired playback. The *research* claim requires locked, group-separated evaluation and comparison to classical and learned baselines. A classical DTW viewer alone is an intermediate milestone. A learned method that loses to a strong baseline can still yield a valid thesis if the failure modes, evidence and limits are reported. See [the experiment charter](experiment-protocol.md), [annotation guide](annotation-guide.md), and [development plans](../../.ai/Development%20Plans/README.md).
