# PhaseLens — Master's Thesis and Proof-of-Concept Development Plans

**Project:** PhaseLens, selected concept 06.  
**Baseline status:** Initial roadmap; all implementation checkpoints start unchecked. Current progress is recorded in the plan checklists and execution log.  
**Baseline:** Repository commit `6a589317fc1195acf893c72ceb8cfffd9dc26c7d`.  
**Scope:** Five sequential plans covering research preparation, implementation, evaluation, and thesis material.

PhaseLens compares an exercise reference video with a user's execution. It must identify corresponding movement phases, separate movement differences from timing differences, and attach evidence to feedback. Exercise names must not select hardcoded angle rules. A reference is a demonstration for a particular task; deviation from it is not automatically an error or a medical recommendation.

## The five plans

| Order | Plan | Main deliverable | Entry dependency | Indicative effort |
|---|---|---|---|---|
| 1 | [Foundations, research protocol, and data](01-foundations-research-and-data.md) | Reproducible project, versioned contracts, usable data, frozen evaluation protocol | Existing research and synthetic demo | 2 active weeks |
| 2 | [Video ingestion and pose observation](02-video-and-pose-observation.md) | Two real videos converted to auditable pose sequences | Plan 1 integration gate | 3 active weeks |
| 3 | [Temporal correspondence and comparison baselines](03-temporal-alignment-and-baselines.md) | Offline comparison with independent movement and timing outputs | Plan 2 integration gate | 4 active weeks |
| 4 | [Learned representations and faithful explanations](04-learning-and-explainable-feedback.md) | Trained phase/movement representation and tested evidence-based feedback | Plan 3 integration gate; training data available | 5 active weeks |
| 5 | [Integrated PoC, evaluation, and thesis delivery](05-poc-evaluation-and-thesis.md) | Reproducible application, benchmark report, demonstration, and thesis draft | Plan 4 integration gate | 4 active weeks |

Allow approximately two additional weeks for integration or data delays: about 20 active weeks in total. These are planning estimates, not deadlines or guarantees. Data acquisition and expert annotation can start in Plan 1 and continue alongside implementation. Each plan has twelve uniquely identified checkpoints, including its integration gate: **60 checkpoints in total**.

The plans are successive stages of one project. They are not five competing architectures. Do not implement the other nine thesis concepts as mandatory dependencies.

## Definition of the PoC

A complete PoC accepts two authorized local videos containing one completed repetition each, or explicit repetition intervals. It produces a validated result file and a local comparison view containing:

- synchronized reference/execution playback using estimated phase correspondence;
- visible pose observations and their limitations;
- separate descriptions of movement and timing differences;
- at most two prioritized observations with body region, source intervals, and evidence;
- a clear insufficient-observation or ambiguous-correspondence state;
- a reproducible run manifest and measured processing time.

Manual repetition cropping is acceptable for the first PoC. Automatic repetition segmentation, causal live-camera processing, multi-person tracking, medical prescriptions, commercial deployment, and training a large foundation model from scratch are outside its required scope.

The research contribution includes a learned representation. A classical DTW viewer is an intermediate baseline, not completion of the entire roadmap. The learned method may fail to outperform a strong baseline; that is a legitimate research result if evaluated honestly. It is not acceptable to hide the failure or rename the baseline as the proposed model.

## AI checkpoint protocol

The checkboxes inside the five plan files are the source of truth. Use this workflow:

1. Read this index, the selected plan, the latest [execution log](EXECUTION_LOG.md), and relevant existing decisions. Inspect the current working tree before editing.
2. Select an unchecked checkpoint whose dependencies are satisfied. Complete safe independent work while external data or human evidence is pending.
3. Implement the smallest coherent change needed for that checkpoint. Use the plan's acceptance criteria; document justified revisions before measuring the affected final test.
4. Run the specified verification. Inspect failures and outputs, not only the process exit code.
5. Append an evidence entry to `EXECUTION_LOG.md`, using its template. Record actual commands, result locations, environment/configuration identifiers, and limitations. A command that was not run is not evidence.
6. Change `- [ ] Pn-nn` to `- [x] Pn-nn` only when all acceptance criteria are met and the evidence entry exists. If a criterion is not met, leave the checkbox unchecked and log `in_progress` or `blocked` with the precise reason.
7. Summarize the current checkpoint, verified result, and next available checkpoint. Do not mark later stages complete because a document describes their future behavior.

Update the active plan's status header to `In progress` when execution begins, `Blocked` only when no eligible work in that plan can proceed, and `Completed` only after its integration gate passes. These labels summarize the checklists; they do not replace their evidence.

Human annotations, participant consent, expert review, and dataset access cannot be simulated by the AI and reported as real evidence. A checkpoint requiring such evidence remains open until the evidence exists. This is an evidentiary requirement, not a blanket request for user approval before routine implementation. Do not ask for permission already supplied by the user or stop unrelated reversible work.

If an upstream schema, dataset split, or model changes, identify dependent completed checkpoints and reopen those whose evidence is no longer valid. Preserve their old evidence entries and state why revalidation is needed. Never silently delete failed runs or revise a frozen test partition to improve results.

## Evidence and artifact conventions

- Paths in the plans refer to the repository root unless explicitly linked otherwise.
- `src/phaselens/`, `configs/`, `tests/`, and runtime CLI commands are **proposed future artifacts**. They do not exist at the planning baseline.
- Version small configurations, schemas, split identifiers, code, and concise non-sensitive evidence summaries. Use `docs/phaselens/evidence/` for durable summaries created during execution.
- Put local recordings, pose caches, model weights, and run bundles in ignored storage such as `.artifacts/phaselens/`. Extend ignore rules before writing large or personal data. Record a content hash and an authorized retrieval procedure if an artifact cannot be committed.
- An ignored local path alone is not durable evidence. Pair it with a versioned summary, checksums, and a reproducibility description.
- Every run should identify code revision or working-tree diff, configuration hash, data/split version, seed, dependency environment, checkpoint hash where applicable, coordinate convention, and whether inputs are synthetic or real.
- Development checkpoints below mean task milestones. Learned model checkpoints mean saved model weights; record their hashes separately.

Do not maintain a second editable checkbox list in this index. Plan completion is determined by the integration gate and its referenced checkpoints, not a manually entered percentage.

## Shared research questions and decision rules

**RQ1:** Can phase-aware comparison reduce false observations caused by tempo variation while retaining sensitivity to local movement differences?

**RQ2:** Does a separate timing output preserve meaningful timing deviations that elastic alignment otherwise hides?

**RQ3:** Do localized explanations identify evidence that actually changes the model's result under controlled interventions?

**RQ4:** How do the results change for unseen people, exercise families, camera conditions, and imperfect pose observations?

The original concept proposes a target of at least 20% relative reduction in tempo-induced false observations with at most a 5 percentage-point loss of movement-deviation sensitivity. Plan 1 must define the comparator, denominator, operating point, and treatment of a zero baseline rate before adopting this target. It is a research target, not a measured result or a requirement to obtain a positive finding.

Primary research metrics are region–time event localization, false observations per repetition, correspondence error where reference labels exist, timing-event detection, and intervention faithfulness. Software gates concern working contracts, reproducibility, and correct failure behavior. Keep these two types of success separate.

## Proposed thesis structure and ownership

| Thesis material | Main producing plans |
|---|---|
| Introduction, problem, motivation, research questions | 1 |
| Related work, novelty boundaries, data and licensing | 1, updated in 4 and 5 |
| Observation pipeline and biomechanical assumptions | 2 |
| Temporal correspondence and classical baselines | 3 |
| Learned method and explanation protocol | 4 |
| Experimental protocol, results, uncertainty, and ablations | Protocol in 1; results in 3–5 |
| Application, reproducibility, limitations, conclusions | 5, with evidence from all plans |

Write methods and evidence summaries as work proceeds. Do not postpone provenance reconstruction until the thesis-writing stage.

## Existing project references

- [Selected concept and agreed scope](../../docs/phaselens/README.md).
- [Decision 0001](../../docs/decisions/0001-wybor-phaselens.md).
- [Complete PhaseLens concept report](../../docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.md).
- [Research history and source limitations](../../docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/research/historia_analizy_i_researchu.md).
- [Existing synthetic DTW demo](../../docs/biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md).

These plans use the existing literature review; they do not claim that another literature search or any implementation experiment has been completed.
