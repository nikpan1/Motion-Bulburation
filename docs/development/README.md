# Development process

[Polski](README.pl.md)

Update both language versions when the plan changes. Keep stage and step IDs identical.

This draft breaks the [functional concept](../concept.md) into stages for building and evaluating a first prototype. The proposed starting scope is one exercise and a small set of video pairs. The exercise, the rules for acceptable variation, and the evaluation criteria are decisions for Stage 1.

## How to use this plan

- Use the [stage template](stage-template.md) when a stage needs its own specification. Keep the stage and step IDs so dependencies and evidence can refer to them.
- Start a step when its prerequisites are met. Record unresolved decisions and use `Blocked` when a missing decision or input prevents work.
- Mark a step `Done` when its completion criterion is met and its evidence is recorded. A stage is complete when all its required steps are done.

## Implementation with AI-DLC

1. In Codex, start with `$aidlc` and describe the change. Include the step ID, a link to its specification, the expected output, and the completion criterion.
2. Review the proposed plan and follow the AI-DLC workflow through implementation and verification. Use the step's completion criterion to assess the result.
3. Record the verification result and link to the deliverable in the stage document before marking the step `Done`.

## Stages

All steps start as `Planned`. Each stage uses the results of the preceding stage.

### S1. Define the first exercise and evaluation cases

| Step | Action | Expected output | Completion criterion |
| --- | --- | --- | --- |
| S1.1 | Select an exercise variation and define how it should be performed. | Exercise description with phases and relevant movement differences. | The description identifies which differences can warrant a correction and which are acceptable variations. |
| S1.2 | Define recording requirements and prepare example pairs. | Recording guidelines and examples with expected outcomes. | The examples include a correctable difference, acceptable variation, and footage that cannot support a reliable comparison. |
| S1.3 | Define how to judge the system's feedback. | Evaluation criteria for the comparison, suggestions, and explanations. | A reviewer can use the criteria to judge each example from S1.2. |

### S2. Compare movement across recordings

| Step | Action | Expected output | Completion criterion |
| --- | --- | --- | --- |
| S2.1 | Check whether each video shows the movement needed for comparison. | A recording assessment and a reason when footage is insufficient. | The assessment identifies the missing evidence in the unusable example. |
| S2.2 | Estimate movement and match corresponding exercise phases. | Matched phases and observations about movement differences. | A reviewer can trace a reported difference to the corresponding moments in both recordings, including when the performers move at different speeds. |

### S3. Generate and present feedback

| Step | Action | Expected output | Completion criterion |
| --- | --- | --- | --- |
| S3.1 | Select differences that warrant feedback and check proposed adjustments against the model's joint movement limits. | Prioritized adjustments tied to observations and the outcome of each check. | Each returned adjustment addresses a defined exercise criterion and meets the modeled joint limits. |
| S3.2 | Present the feedback and highlight the relevant movement. | Suggestions with a visual comparison, or a message explaining why there are no suggestions. | A reviewer can identify when, where, and why to adjust in the correctable case and distinguish acceptable variation from insufficient footage. |

### S4. Evaluate the prototype

| Step | Action | Expected output | Completion criterion |
| --- | --- | --- | --- |
| S4.1 | Run the prototype on the evaluation cases and review the outputs against the criteria from S1. | Results for each case with supporting observations. | Each case has a recorded result and any difference from its expected outcome is explained. |
| S4.2 | Summarize limitations and decide what to refine next. | Evaluation summary and prioritized follow-up steps. | Each proposed follow-up links to an observed limitation or an unresolved decision. |
