# Development process

[Polski](../../pl/development/README.md)

Update both language versions when the plan changes. Keep stage and step IDs identical.

The current goal is to define the problem Motion-Bulbulation should address and draft a preliminary thesis abstract. Use the [functional concept](../concept.md) as a starting point for considering possible approaches. The solution remains open. Keep the work and deliverables for this stage in `docs/`.

## AI-DLC instructions for the AI agent

1. When the user asks you to carry out a step in this plan, invoke the `$aidlc` skill yourself. Use the step ID, expected output, completion criterion, and relevant documents as context.
2. Follow the workflow for the requested scope. Surface decisions that need the user's input.
3. Work in `docs/en/` and update the matching files in `docs/pl/`, incorporating any changes the author makes in Polish. Check the deliverable against the step's completion criterion and record its location and the result using the [stage template](stage-template.md).

## S1. Define the problem and draft the abstract

| Step | Status | Depends on | Expected output | Completion criterion |
| --- | --- | --- | --- | --- |
| S1.1 | In progress | None | [Research problem](../problem.md) | The document explains who faces the problem, in what situation, and what they need to learn from an exercise recording. It states the objective and records assumptions and open questions. |
| S1.2 | In progress | S1.1 | [Preliminary abstract](../abstract.md) | The abstract summarizes the problem, objective, and expected contribution. It presents any proposed approach as provisional and leaves room for decisions recorded in S1.1. |

Both drafts are available for review. Revise the abstract after agreeing on the research problem.
