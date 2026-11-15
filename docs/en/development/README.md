# Development process

[Polski](../../pl/development/README.md)

Update both language versions when the plan changes. Keep stage and step IDs identical.

The plan progresses from research framing in S1 through a minimal implementation in S2 and model-guided correction generation in S3 to user explanations in S4 and optional outputs in S5. Use the [functional concept](../concept.md) as a starting point. Research documents and specifications belong in `docs/`; implementation and generated outputs follow the locations specified in each stage.

## Execution mode for S2

On 14 November 2026, the author requested autonomous sequential subagent implementation of S2, with local verification and one commit per task. AI-DLC startup was attempted, but its suggested `--propose poc` command is rejected by the installed engine. Implementation continues under the direct instruction to complete the tasks; this is not a successfully initialized AI-DLC workflow.

## AI-DLC instructions for the AI agent

1. When the user asks you to carry out a step in this plan, invoke the `$aidlc` skill yourself. Use the step ID, expected output, completion criterion, and relevant documents as context.
2. Follow the workflow for the requested scope. For S2, use the [autonomy audit and execution rules](autonomous-execution.md) to resolve delegated technical choices without repeated questions and record decisions outside that scope. Verify actual workflow settings before promising unattended execution; preserve mandatory human approvals.
3. Use specifications in `docs/en/` and update matching documentation in `docs/pl/`, incorporating changes the author makes in Polish. Check the deliverable against the step's completion criterion and record its location and verification result in the step's Evidence field or the [stage template](stage-template.md).

## S1. Define the problem and explore the solution

| Step | Status | Depends on | Expected output | Completion criterion |
| --- | --- | --- | --- | --- |
| S1.1 | Done | None | [Research problem](../problem.md) | The document explains who faces the problem, in what situation, and what they need to learn from an exercise recording. It states the objective and records assumptions and open questions. |
| S1.2 | Done | S1.1 | [Preliminary abstract](../abstract.md) | The abstract summarizes the problem, objective, and expected contribution. It presents any proposed approach as provisional and leaves room for decisions recorded in S1.1. |
| S1.3 | Done | S1.1, S1.2 | [Pipeline and architecture](../architecture.md) | The outline describes how exercise recordings become corrective feedback, identifies the main components and the data passed between them, and shows where the biomechanical model could affect the result. Technology choices remain open. |
| S1.4 | Done | S1.3 | [Literature review](../literature-review.md) and [bibliography](../references.bib) | The review cites relevant publications and documented systems, compares their approaches to movement analysis and corrective feedback, and identifies findings and open questions that may change the outline from S1.3. |

The preliminary abstract can be revisited as the study develops.

S1.3 and S1.4 were completed as preliminary analyses on 14 November 2026. Their documents contain the proposed data flow, component responsibilities, source summaries, and implications for the architecture. Source verification coverage is recorded in the review. These outputs provide material for the next discussion of the solution.

## S2. Minimal proof of concept

Current startup state and any execution blockers are recorded in the [execution note](execution-note.md).

Status is `Partial`. Sequential implementation and local evaluation have covered all 26 tasks. S2.1 through S2.25 are `Done`; S2.26 retains `Partial` acceptance because P2's primary metric model variants lack independent physical calibration. The [complete matrix](../variant-matrix.md) records all 670 primary outcomes and 268 separate normalized diagnostic outcomes, including unavailable and failed results. The [S2 implementation specification](s2-poc.md) contains the per-task evidence.

The local video-to-feedback experiment compares geometric analysis, reconstruction with existing OpenSim models, correction validation and two temporal alignment methods on the downloaded squat sample. The [technical variants specification](../technical-variants.md) names the components and experiments; [results](../poc-results.md) support continuing with a separately specified research experiment. Custom body modeling remains a later option. Current evidence establishes implementation behavior, not improved feedback quality.

## S3. Temporal alignment and model-guided correction generation

The [S3 specification and task evidence](s3-model-guided-feedback.md) track the analytical implementation, controlled P4 comparison and spatial replay. S3 performs observation-based alignment before comparing native biomechanical interpretations and generating model-guided corrections.

| Tasks | Deliverable |
| --- | --- |
| S3.1–S3.6 | Separate protocol, stage contracts and verified DTW correspondence before downstream comparison. |
| S3.7–S3.11 | Supported biomechanical parameters, their stability and aligned deviation episodes. |
| S3.12–S3.18 | Model-guided search, interval checks, ranking and evidence-linked bilingual explanations. |
| S3.19–S3.24 | Executable pipeline, interactive replay, controlled comparisons and local findings. |
| S3.25–S3.29 | Animated solid body model, spatial inspection, presentation mode and a verified local demonstration. |

S3 uses existing P1/P2 and K1/K2 components. The numerical policy for the P4 comparison is frozen in `configs/s3/evaluation.json`. P2 uses normalized diagnostics with physical scale unavailable. P5 was inspected in S2 and is outside the controlled S3 evaluation.

## S4. Explanations users can understand and act on

[S4 results](s4-results.md) document the implemented feedback panel and qualitative review. The participant comparison and independent cue assessment remain open. S4 is enabled in the demonstration and opt-in for ordinary S3 exports.

| Tasks | Deliverable |
| --- | --- |
| S4.1–S4.2 | Frozen S3 baseline, evaluation cases, bilingual message contract and scoring rubric. |
| S4.3–S4.4 | Evidence-linked explanations and Motion Lab integration. |
| S4.5–S4.6 | User pilot, independent cue review, results and rollout decision. |

## S5. Descriptive feedback and optional motion animation

[S5 results](s5-results.md) link the interactive walkthrough with four recording pairs and nine analysis conditions. The preview replays the OpenSim result. The published DNO demo ran locally, and the squat conversion failed the validation checks.

[Pose stabilization and phase replay](stabilized-phase-replay.md) describe the follow-up with a raw and stabilized comparison, phase DTW and synchronized playback.
