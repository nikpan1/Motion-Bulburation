# PhaseLens — Master's Thesis and Proof-of-Concept Development Plans

**Project:** PhaseLens, selected concept 06.  
**Current planning status (2026-10-19):** Original Plans 1–3 have engineering evidence; Plan 4 remains partial and its research gate is open. A LaTeX thesis and synthetic demonstration exist. New Plans 6–10 are written for local real-data work and start unchecked.  
**Original planning baseline:** Repository commit `6a589317fc1195acf893c72ceb8cfffd9dc26c7d`. **Continuation baseline:** `6d28f48`.  
**Scope:** Original Plans 1–5 plus five continuation plans for the user's RTX 4070 Ti SUPER workstation and a local comparison playground.

PhaseLens compares an exercise reference video with a user's execution. It must identify corresponding movement phases, separate movement differences from timing differences, and attach evidence to feedback. Exercise names must not select hardcoded angle rules. A reference is a demonstration for a particular task; deviation from it is not automatically an error or a medical recommendation.

## Original plans 1–5

| Order | Plan | Main deliverable | Entry dependency | Indicative effort |
|---|---|---|---|---|
| 1 | [Foundations, research protocol, and data](01-foundations-research-and-data.md) | Reproducible project, versioned contracts, usable data, frozen evaluation protocol | Existing research and synthetic demo | 2 active weeks |
| 2 | [Video ingestion and pose observation](02-video-and-pose-observation.md) | Two real videos converted to auditable pose sequences | Plan 1 integration gate | 3 active weeks |
| 3 | [Temporal correspondence and comparison baselines](03-temporal-alignment-and-baselines.md) | Offline comparison with independent movement and timing outputs | Plan 2 integration gate | 4 active weeks |
| 4 | [Learned representations and faithful explanations](04-learning-and-explainable-feedback.md) | Trained phase/movement representation and tested evidence-based feedback | Plan 3 integration gate; training data available | 5 active weeks |
| 5 | [Integrated PoC, evaluation, and thesis delivery](05-poc-evaluation-and-thesis.md) | Reproducible application, benchmark report, demonstration, and thesis draft | Plan 4 integration gate | 4 active weeks |

Allow approximately two additional weeks for integration or data delays: about 20 active weeks in total. These are planning estimates, not deadlines or guarantees. Data acquisition and expert annotation can start in Plan 1 and continue alongside implementation. Each plan has twelve uniquely identified checkpoints, including its integration gate: **60 checkpoints in total**.

The plans are successive stages of one project. They are not five competing architectures. Do not implement the other nine thesis concepts as mandatory dependencies.

## Local continuation: plans 6–10

These plans make the next phase concrete for local execution on a powerful single-GPU workstation. They extend the existing implementation; they do not restart it, claim that the original Plan 4 gate passed, or require completion of the old Plan 5 before starting Plan 6. The user requested real-data work ending in an application where different recordings can be selected and compared.

| Order | Plan | Concrete deliverable | Entry dependency | Indicative effort |
|---|---|---|---|---|
| 6 | [Local GPU environment and real-data foundation](06-local-gpu-and-real-data-foundation.md) | Tested CUDA environment, local asset catalog, authorized real-video pilot | Existing code and the local workstation | 1–2 active weeks |
| 7 | [Real-video observations, annotation, and benchmark](07-real-video-observations-and-benchmark.md) | Resumable pose extraction, reviewed pairs/labels, real baselines and UI-ready bundles | Plan 6 real-data/GPU gate | 2–3 active weeks |
| 8 | [Real-motion learning and explanation validation](08-real-motion-learning-and-explanation-validation.md) | Real-data-trained candidate or a documented negative result, calibrated output capabilities | Plan 7 data/label readiness | 3–5 active weeks |
| 9 | [Local video comparison playground](09-local-comparison-playground.md) | Browser app with library, pair selection, playback, overlays, residual maps and method comparison | Plan 6 catalog + Plan 7 bundles; Plan 8 only for learned outputs | 2–4 active weeks |
| 10 | [Local release, evaluation, and thesis update](10-local-release-evaluation-and-thesis-update.md) | Reproducible local release, actual app recording, hardware/research results and revised thesis | Working Plan 9 app; eligible frozen research artifacts | 2–3 active weeks |

The sequence is **6 → 7 → 8 → 9 → 10**, with an explicit engineering branch **7 → 9** when real-learning or expert evidence is pending. The result must include a working playground even if classical DTW remains the best available method. Unvalidated learned scores remain diagnostic or blocked according to their artifact's capability card. Do not ask the user to approve ordinary implementation again merely because a research checkpoint is open.

There are **60 new checkpoints**, twelve per continuation plan, and **120 across both roadmaps**. New IDs are `P6-01` through `P10-12`; all start unchecked. The estimates total 10–17 active weeks and exclude recording/reviewer availability; they are not a commitment or a reason to defer an eligible task. Reassess them using actual data volume and local measurements.

### Target application

The user launches one local command, selects/imports a reference and execution from a video library, marks a repetition, chooses a method and presses Compare. The result shows two videos with source timestamps and pose overlays, a phase-linked cursor, an independent natural-time mode, region–time residuals, timing differences and clickable evidence. The user can switch videos/methods, reopen history and export a report. A missing or unsupported observation is visibly different from zero difference. No exercise-specific angle-rule catalog or universal correctness percentage is required.

Use a **FastAPI service + React/TypeScript frontend + SQLite catalog + local artifact store**, with one background GPU worker initially. Reuse the current comparison core, contracts and evidence renderer. Ordinary use serves a built frontend from the local API and needs no cloud account. A proposed `phaselens playground` launcher, `doctor` command and batch import/extraction entry points are implementation targets, not available commands at this planning revision.

### Local compute and data assumptions

Confirm the installed RTX 4070 Ti SUPER and its normally 16 GB VRAM rather than assuming a fixed environment. Target Linux or tested Windows/WSL2, a compatible CUDA-enabled PyTorch build, cached pose observations and compact sequence models. Start with a measured training budget of at most 12 GB allocated VRAM and serialized GPU jobs. Existing CPU experiment profiles stay reproducible. No latency or training-performance claim is made before local measurements.

Local access allows user-owned/authorized recordings to be imported; it does not retroactively clear the old smoke clips for training. Record rights per use, source/subject/session/family provenance, real human label origin and train/validation/test partitions. One person's many clips can support a functional demo, but cannot establish unseen-person generalization. Independent expert interpretation is separate from visible-difference annotation and mechanical software verification.

### Relationship to the original open gates

| Existing obligation | Continuation evidence expected | Completion rule |
|---|---|---|
| P1/P2 data, provenance and observation updates | Plans 6–7 | Revalidate affected criteria after data/backend changes; preserve historical experiments. |
| P4 real pairs, learning, calibration, ablations and explanations | Plans 7–8 | Close each original checkbox only when its actual acceptance criteria have evidence. |
| P5 app service, playback and export | Plan 9 | The baseline app can ship independently of the original learned-feedback research gate. |
| P5 locked evaluation and human review | Plan 10 | Keep missing studies open; AI checks do not stand in for people or experts. |
| P5 reproducibility, demonstration and thesis | Plans 9–10 | Update the existing artifacts from measured results; do not rewrite synthetic evidence as real. |

Original Plan 4/5 research requirements are preserved. Continuation Plans 6–10 are the operational route for new execution, including the independent app branch. A delivered baseline app and a pending research claim are compatible statuses; a pending study must not cause the working application to be withheld.

### How to run the continuation with an AI agent

Begin with: `Implement .ai/Development Plans/06-local-gpu-and-real-data-foundation.md on this local workstation. Follow the shared checkpoint protocol, inspect the existing implementation first, record actual evidence, and commit coherent changes.`

For each following stage, name its exact plan file. Read the current gate report rather than assuming every earlier checkbox is complete. Execute safe eligible work, report concrete data/human dependencies, and keep unsupported criteria unchecked. If Plan 8 is waiting for external evidence, implement Plan 9's classical-method branch while keeping learned outputs restricted. The final handoff includes the exact local start command and a real application walkthrough.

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

The checkboxes inside the ten plan files are the source of truth. Use this workflow:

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
- `src/phaselens/`, `configs/`, `tests/`, and the original CLI were proposed at the original baseline and now exist. Continuation plans must inspect and extend them. New app files, commands and configurations described in Plans 6–10 remain proposed until implemented and verified.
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

The original roadmap used the existing literature review. Continuation plans additionally use the repository's recorded P2–P4 engineering results, thesis and current contracts. Creating Plans 6–10 does not constitute a new literature review, a local RTX benchmark, a real-data training run or a completed application.
