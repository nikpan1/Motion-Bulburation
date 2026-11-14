# Architecture and its development

[Polski](../pl/architecture.md)

## Implemented S3 architecture

The author's clarified direction is **pose observations → alignment features → DTW → biomechanical interpretation → aligned parameter differences → model-guided correction generation → checks and explanations**. The biomechanical model should help determine the change through interpretable joint/segment parameters and predicted effects, not merely check a proposal made by a separate angle rule.

DTW stores correspondence while IK retains each recording's original timestamps. Unsupported parameters remain unavailable. The [S3 results](development/s3-results.md) document the evaluated numerical policy, and the [interactive viewer](interactive-viewer.md) shows native body animation and selected correction effects.

## Historical S1/S2 outline

The remainder preserves the earlier design and its then-open choices. Its reconstruction-first diagram and statements about integrations not yet being verified describe that historical stage, not the current implementation or the new S3 target.

This S1.3 outline develops the [research problem](problem.md) into a proposed flow from exercise recordings to corrective feedback. It uses the author's initial concept in `papers/concept/main.tex` as a starting point. Component boundaries and the comparison below are working proposals informed by the [preliminary literature review](literature-review.md).

## Input and output

The analysis receives a recording of the person's performance, a reference recording of the same exercise variation, and a description of the intended execution. That description identifies the phases and features to evaluate, such as depth or relative segment orientation. Its criteria and tolerances need a documented basis.

For an initial experiment, each recording can contain one selected person and one identified repetition. The reference must be appropriate for the exercise variation. Each person's body proportions are estimated separately.

The output contains a small set of prioritized corrections, the moments they concern, and the observations supporting them. It also reports parts of the movement that could not be assessed reliably. An outcome can contain no corrections when the evaluated criteria support the performance.

## Proposed flow

```mermaid
flowchart TD
    A["Two recordings and exercise criteria"] --> B["Check recordings and select repetitions"]
    B --> C["Estimate movement separately in each recording"]
    C --> D["Prepare comparable movement features"]
    C --> E["Fit a biomechanical model to each person"]
    E --> D
    D --> F["Match corresponding movement phases"]
    F --> G["Find deviations and propose corrections"]
    G --> H["Check and prioritize corrections"]
    E --> H
    H --> I["Generate explanations and visual feedback"]
    B --> J["Record observations, uncertainty and decisions"]
    C --> J
    D --> J
    F --> J
    G --> J
    H --> J
    J --> I
```

The biomechanical branch is enabled for the variants that use it. The same logical components can initially run in one analysis program. Their inputs and outputs make their roles testable.

| Component | Input | Output and responsibility |
| --- | --- | --- |
| Recording preparation | Videos, timestamps, exercise description | Selected person and repetition, visible body regions, missing frames, and reasons to reject an unusable segment. |
| Movement estimation | Prepared frames | Body landmark trajectories with timestamps and observation confidence. A 3D representation is a candidate where the exercise requires spatial comparison. |
| Biomechanical reconstruction | Landmark trajectories and person-specific proportions | Estimated joint configurations, model parameters, and reconstruction residuals. Inverse kinematics is one candidate method. |
| Feature preparation | Estimated movement or reconstructed configurations | Features with explicit joint definitions, units, coordinate frames, scale and orientation conventions, and uncertainty. |
| Phase alignment | Comparable feature sequences | Correspondence between moments and phases, plus alignment quality and original timing. |
| Correction generation | Aligned features and exercise criteria | Candidate adjustments linked to a phase, body part, observed deviation, and applicable criterion. |
| Correction validation | Candidates, movement sequence, and model when enabled | Accepted or rejected candidates with reasons, and an order for presenting the accepted suggestions. |
| Feedback presentation | Selected suggestions and recorded evidence | Concise wording and highlighted video segments showing what to change, when, and why. |

## Role of the biomechanical model

S2 starts with existing OpenSim models: `Rajagopal2016.osim` and `RajagopalLaiUhlrich2023.osim`, with Gait2392 as a later comparator. OpenSim IK fits the selected model to observations. The same person-specific model and constraints are reused to validate correction candidates. A custom model remains a later experiment motivated by observed limitations. No integration has been verified locally yet. The [technical variants specification](technical-variants.md) defines model files, adapters, R1 reuse and comparison rules.

The model has two proposed uses. During reconstruction it expresses the observed movement through segment relationships and joint coordinates. Each fit should retain its residual error and the portions of the recording that supplied its observations.

During correction validation the model checks a proposed configuration or trajectory against its defined joint limits and structural relationships. A candidate may be revised or rejected if it violates those constraints. Any revision requires another check. The resulting statement concerns compliance with the chosen model. Claims about loads or clinical benefit would require additional models and evidence.

These uses support different questions. Reconstruction may change the deviation the system detects, while validation may change which suggestions survive. Their contributions should be measured separately.

The literature review identifies direct joint-angle extraction from body-model rotations as another candidate for the representation stage. OpenCap Monocular and MonoMSK also motivate evaluating the feasibility of integrated reconstruction. The corresponding recent preprints should inform candidate selection and the design of the comparison. [Review of the 2025–2026 work](literature-review.md)

## Comparable movement and uncertainty

Before alignment, both recordings need compatible joint definitions, coordinate frames, and orientation. Normalize features whose magnitude depends on body proportions using each person's estimated dimensions. Preserve the original estimates and document transformations so a correction can be traced back to the video.

Temporal alignment should match phases while retaining differences in their original durations. Bound the permitted alignment so it cannot freely match unrelated phases. If a phase is absent, the result should identify it as missing.

Carry uncertainty through the pipeline. Landmark confidence, reconstruction residuals, and alignment quality provide different evidence about reliability and should remain separately inspectable. A suggestion based on an occluded joint, unstable reconstruction, or ambiguous phase needs an explicit withholding rule. The values for those rules remain to be established. Report withheld suggestions and their reasons alongside the feedback coverage.

## Selecting and explaining corrections

A candidate should connect an observed deviation to a documented exercise criterion. Rank candidates using their relevance to that criterion, observation reliability, and consistency with the other proposed changes. The ranking rule and any thresholds must be recorded.

Each suggestion should retain the source recording and frames, feature values, reference values, criterion, proposed direction of change, validation result, and selection reason. The explanation can then be generated from this record. A fixed wording template is a useful initial candidate for keeping presentation comparable across variants.

A proposed adjustment may be assessed by recomputing the relevant feature on a candidate movement. Report this as the predicted effect within the analysis. Visualizations of an adjusted movement should be labelled as generated proposals.

## Comparison for the research question

| Variant | Movement representation | Candidate validation |
| --- | --- | --- |
| B0 | Features computed geometrically from pose estimates | Shared exercise criteria and observation reliability checks. |
| B1 | Comparable features obtained through biomechanical reconstruction | The same shared checks as B0. |
| B2 | The same reconstruction as B1 | Shared checks plus constraints from the biomechanical model. |

Compare B0 with B1 to study reconstruction and B1 with B2 to study model-based validation. Use the same recordings, pose estimator, reference selection, exercise criteria, alignment procedure, and presentation rules. Changes in aligned phases caused by reconstruction should be recorded and may need a secondary comparison with fixed alignment.

Evaluate correction appropriateness, clarity, explanation faithfulness, and the share of recordings that receive feedback. Expert assessment remains dependent on reviewer availability. Agreement with model constraints can be measured directly, while the appropriateness of a correction requires an independent basis. Keep recordings of one person together when separating development and evaluation data.

## Decisions for the next iteration

### Concrete candidates for S2

The [technical variants specification](technical-variants.md) is the source of concrete model choices and interfaces. It defines MediaPipe Full and YOLO26s Pose plus MotionBERT as initial pose routes, existing OpenSim models for reconstruction, linear alignment and constrained DTW, and deterministic feedback with HTML reporting.

First build one working pipeline, then compare pose routes and body models independently, and finally run the combined experiment matrix. The [S2 plan](development/s2-poc.md) covers the initial pipeline and incremental comparisons. Acquire and verify each dependency before marking it usable; a model documented here is not yet an implemented component.

### Remaining choices

- Choose exercises, views, and reference-selection rules supported by available recordings.
- Define exercise criteria and an independent basis for judging corrections.
- Determine which joint coordinates are observable reliably from the available views.
- Select the representation, model, fitting method, and treatment of missing observations.
- Specify alignment restrictions, confidence thresholds, candidate generation, and ranking.
- Use the literature review to assess these choices and revise this outline before implementation.
