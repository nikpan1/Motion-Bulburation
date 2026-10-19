# Plan 5 — Integrated PoC, Evaluation, and Thesis Delivery

**Status:** Original integrated research gate not completed. A thesis draft/PDF and synthetic demonstration exist; they do not automatically complete the checkpoints below.  
**Depends on:** P4-12 and the frozen experiment protocol, baseline configurations, and model candidate.  
**Final deliverable:** A reproducible local proof of concept and an evidence-based master's thesis draft.  
**Indicative effort:** Four active weeks, excluding unresolved external annotation delays.

**Continuation note (2026-10-19):** Follow Plans 6–10 in the [roadmap](README.md) for the authorized local-workstation implementation. Plan 9 delivers the baseline-capable playground; Plan 10 verifies the release and updates the existing thesis. Preserve this checklist for the original research claims and close entries only against actual evidence. The original P4 prerequisite does not prohibit the new independent baseline application branch.

## Outcome

Connect the implemented pipeline to a usable comparison view, run the locked evaluation, and assemble the work into a defensible research result. Completion means the application and evidence are reproducible; it does not require every hypothesis to be confirmed.

Use the [shared checkpoint protocol](README.md) and [execution log](EXECUTION_LOG.md). Final evaluation and feedback usability are different studies and must be reported separately.

## Application scope

Use a small local application with a Python service and a lightweight browser interface. Reuse the same comparison core as the CLI. Do not add accounts, payments, multi-tenant infrastructure, public uploads, a mobile app, or live-camera processing to the required PoC.

The user selects a reference and execution plus optional repetition intervals. The service produces a run ID and exposes progress, results, source snippets, and diagnostic information. The interface shows up to two grounded observations and a reason when the available observation is insufficient. It must not convert uncertainty into a perfect score or present a relative difference as a clinical conclusion.

## Checkpoints

- [ ] **P5-01 — Integrate the pipeline behind one application service.**

  Wrap ingestion, extraction/cache, alignment, comparison, and evidence rendering without duplicating their logic. Provide a documented local API for starting analysis, checking status, and retrieving a result. Use a simple bounded worker suitable for long offline processing rather than production queue infrastructure.

  **Acceptance:** CLI and API produce semantically equivalent results on the same frozen inputs/configuration. Technical failure, an unfinished job, and model abstention are distinguishable. File selection and output access remain scoped to the configured local workspace.

  **Evidence:** API contract, equivalent-output check, and error-path examples.

- [ ] **P5-02 — Build synchronized comparison playback.**

  Show both source videos with pose overlays, an alignment-driven phase cursor, and original timestamps. Allow independent playback and a return to a selected evidence interval. Display the difference between synchronized viewing and actual recorded duration.

  **Acceptance:** Seeking an event opens the correct original frames in both videos, including cropped-input offsets and many-to-one correspondences. Overlay coordinates match each video's original geometry. Temporal warping is visible as a viewing aid, not a modified source recording.

  **Evidence:** Browser verification and a short authorized screen recording or screenshot sequence with known event times.

- [ ] **P5-03 — Add grounded feedback, quality states, and export.**

  Render the structured evidence from Plan 4 as short observations with region, phase, observed direction only when supported, and significance status. Show at most two prioritized observations. Add an export of the result JSON and a readable summary.

  **Acceptance:** An occluded region can produce insufficient information rather than “correct”. Each substantive statement opens its source evidence. No extra corrective advice appears solely because the UI knows an exercise name. Exported results retain provenance and units.

  **Evidence:** UI examples for useful feedback, no detected supported difference, ambiguity, and technical failure.

- [ ] **P5-04 — Freeze the release candidate and execute the locked test.**

  Verify that partitions and thresholds match the P1/P4 freeze, then run classical and learned methods on the locked test. Report new-person, new-exercise-family, combined, and changed-view conditions only where the actual data support them. Evaluate known/reference poses separately from estimated RGB poses where available.

  **Acceptance:** Final labels do not tune model weights or thresholds. Counts of people, sessions, exercise families, references, and independent repetitions are reported. Any partition change or model revision triggers a new, explicitly labeled evaluation rather than replacing the old result.

  **Evidence:** Locked run manifests, dataset/split checksums, prediction bundles, and raw evaluation outputs.

- [ ] **P5-05 — Analyze effectiveness, uncertainty, and failure cases.**

  Compute the preregistered metrics, paired baseline comparisons, movement/timing tradeoffs, and explanation effects. Use cluster-aware uncertainty estimates appropriate to subjects/sessions/exercises rather than treating frames as independent samples. Report empty-label and small-sample limitations.

  **Acceptance:** Each research question has an answer supported by a table or a documented limitation. The proposed 20% / 5 percentage-point target is evaluated exactly as defined, including a zero-baseline case. A negative or inconclusive finding is retained.

  **Evidence:** Reproducible analysis script/notebook, machine-readable tables, and `docs/phaselens/thesis/06-experimental-results.md`.

- [ ] **P5-06 — Obtain independent review of a bounded feedback slice.**

  Use the P1 annotation guide and a frozen sample to obtain actual human judgments of evidence localization, correctness of descriptive claims, and task relevance where appropriate. Prefer two qualified reviewers for expertise-dependent judgments; keep disagreement rather than forcing consensus. Include unsupported and no-difference examples.

  **Acceptance:** Reviewer identity/qualification is recorded appropriately, conditions are blinded where practical, and the sample and responses exist. Report sample size and agreement only when it can be calculated. AI-generated judgments or synthetic labels cannot stand in for this checkpoint's human evidence.

  **Evidence:** De-identified review summary, annotation provenance, and any disagreement analysis. If reviewers are unavailable, this checkpoint remains open while other work continues.

- [ ] **P5-07 — Run a small interface comprehension pilot.**

  Ask authorized participants to use the comparison view to identify the highlighted phase, understand the observation, and distinguish uncertainty from success. Compare a simple score/text baseline with the evidence view if the sample supports such a comparison. Measure task completion, misunderstanding, and review time, not health outcomes.

  **Acceptance:** The protocol, participant count, actual observations, and limitations are recorded. A small pilot is described as formative usability evidence, not a powered clinical efficacy study. Do not ask participants to perform unsafe movements for the demonstration.

  **Evidence:** `docs/phaselens/evidence/P5-07-usability-pilot.md` and appropriately retained response records.

- [ ] **P5-08 — Verify reproducibility, runtime, and resource limits.**

  Install and run the PoC from a clean checkout or equivalent isolated environment using documented authorized data acquisition. Reproduce one synthetic regression case and one real-video pair. Measure end-to-end wall time, cache behavior, memory, and failure recovery.

  **Acceptance:** The result can be regenerated without hidden workspace files, stale caches, or undocumented model downloads. Hardware and input duration accompany latency claims. Tested CPU/GPU paths and their limitations are explicit; no production SLA or streaming performance is inferred.

  **Evidence:** Clean-run log, artifact hashes, runtime table, and a troubleshooting note.

- [ ] **P5-09 — Assemble the runnable PoC release bundle.**

  Prepare installation/run instructions, pinned dependencies, example configurations, contracts, model card, data card, failure-state guide, and permitted sample artifacts. Keep private/restricted media and unauthorized weights outside the repository. Record how an authorized user obtains them.

  **Acceptance:** A reader can locate the selected reference/execution pair, invoke the analysis, inspect evidence, and reproduce the documented demonstration. Package scope and licensing are explicit. Public deployment and commercial readiness are not implied by a local release bundle.

  **Evidence:** `docs/phaselens/poc-user-guide.md`, release manifest, and a coherent reviewable code/documentation change set.

- [ ] **P5-10 — Assemble the complete thesis draft.**

  Integrate the drafts from Plans 1–4 with the final results, application, limitations, conclusions, and future work. Include problem/context, objective, motivation, scope, methods, material, measured results, and contribution. Align terminology, equations, figure captions, and bibliography with the implementation.

  **Acceptance:** Every reported number traces to a versioned evaluation output. Literature results, inherited synthetic demo results, and new experiments are distinguished. Claims of novelty acknowledge close methods; missing experiments are not disguised as successful outcomes. Use the institution's format if supplied, otherwise retain a coherent editable draft with figures and references.

  **Evidence:** Thesis draft, claim-to-evidence table, bibliography, and figure/table provenance.

- [ ] **P5-11 — Prepare the demonstration and defense material.**

  Create a short architecture explanation, one successful comparison, one case where an important difference survives alignment, one ambiguity/failure case, and a concise experimental summary. Explain how the learned method differs from classical DTW and where it fails.

  **Acceptance:** The demonstration works from the documented setup, does not depend on a fabricated webcam stream, and can fall back to clearly labeled recorded outputs if hardware is unavailable. A 90-second architecture walkthrough identifies actual modules and artifacts.

  **Evidence:** Presentation outline/slides, demo script, selected run IDs, and a limitations checklist tied to observed results.

- [ ] **P5-12 — Pass the final PoC and thesis handoff gate.**

  Review the preceding 59 checkpoints and their evidence, rerun the essential smoke/contract checks, inspect the final real-video example, and audit the claim-to-evidence table. Reopen any checkpoint invalidated by later changes before completing this final checkpoint.

  **Acceptance:** The application, learned and classical comparison results, independent review, usability evidence, reproduction guide, and thesis draft are delivered. Remaining research limitations are explicit. Positive hypotheses are not required; missing required evidence cannot be marked complete by calling it future work.

  **Evidence:** `docs/phaselens/evidence/P5-12-final-handoff.md`, final artifact manifest, and the final execution-log entry.

## Proposed verification interface

Implement and document these commands; they are not available at the planning baseline:

```bash
python -m phaselens serve --config configs/poc.yaml --host 127.0.0.1 --port 8000
python -m phaselens evaluate --protocol configs/evaluation/locked-test.yaml --model .artifacts/phaselens/models/candidate
python -m phaselens reproduce --manifest .artifacts/phaselens/releases/candidate/run-manifest.json
python -m pytest tests/integration tests/evaluation
python scripts/docs.py check
```

Keep the local service private by default. Remote hosting, publication of participant footage, or changes to repository visibility are separate tasks and are not completion criteria here.

## Research result versus delivery status

A complete thesis may conclude that the learned model is not better than DTW, that the timing channel helps only under certain conditions, or that explanation faithfulness is fragile. These are valid findings when the experiment is controlled and the evidence is complete.

A working UI without learning, a synthetic-only result presented as real-video evidence, or feedback with no traceable source does not satisfy the full PoC definition. If time or data constraints force a reduced delivery, revise the scope explicitly, preserve the original unmet checkpoints, and describe the deliverable accurately.

**Handoff:** The project is ready for a thesis review and a concrete discussion of the next engineering iteration. Potential later work includes causal streaming, automatic repetition segmentation, broader clinical validation, and commercial-data licensing; none is silently assumed complete.
