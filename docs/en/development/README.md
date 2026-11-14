# Development process

[Polski](../../pl/development/README.md)

Update both language versions when the plan changes. Keep stage and step IDs identical.

This stage defines the research problem, drafts a preliminary abstract, outlines the proposed solution, and reviews related work. Use the [functional concept](../concept.md) as a starting point. Keep the work and deliverables for this stage in `docs/`.

## AI-DLC instructions for the AI agent

1. When the user asks you to carry out a step in this plan, invoke the `$aidlc` skill yourself. Use the step ID, expected output, completion criterion, and relevant documents as context.
2. Follow the workflow for the requested scope. Surface decisions that need the user's input.
3. Work in `docs/en/` and update the matching files in `docs/pl/`, incorporating any changes the author makes in Polish. Check the deliverable against the step's completion criterion and record its location and the result using the [stage template](stage-template.md).

## S1. Define the problem and explore the solution

| Step | Status | Depends on | Expected output | Completion criterion |
| --- | --- | --- | --- | --- |
| S1.1 | Done | None | [Research problem](../problem.md) | The document explains who faces the problem, in what situation, and what they need to learn from an exercise recording. It states the objective and records assumptions and open questions. |
| S1.2 | Done | S1.1 | [Preliminary abstract](../abstract.md) | The abstract summarizes the problem, objective, and expected contribution. It presents any proposed approach as provisional and leaves room for decisions recorded in S1.1. |
| S1.3 | Done | S1.1, S1.2 | [Pipeline and architecture](../architecture.md) | The outline describes how exercise recordings become corrective feedback, identifies the main components and the data passed between them, and shows where the biomechanical model could affect the result. Technology choices remain open. |
| S1.4 | Done | S1.3 | [Literature review](../literature-review.md) and [bibliography](../references.bib) | The review cites relevant publications and documented systems, compares their approaches to movement analysis and corrective feedback, and identifies findings and open questions that may change the outline from S1.3. |

The preliminary abstract can be revisited as the study develops.

S1.3 and S1.4 were completed as preliminary analyses on 14 November 2026. Their documents contain the proposed data flow, component responsibilities, source summaries, and implications for the architecture. Source verification coverage is recorded in the review. These outputs provide material for the next discussion of the solution.
