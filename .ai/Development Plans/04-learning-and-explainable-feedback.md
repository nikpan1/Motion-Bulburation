# Plan 4 — Learned Representations and Faithful Explanations

**Status:** In progress; real-motion training, expert validation, and the integration gate remain unavailable under the current data rights and partitions.  
**Depends on:** P3-12, training/validation data from Plan 1, and the annotation protocol.  
**Unlocks:** [Plan 5](05-poc-evaluation-and-thesis.md).  
**Indicative effort:** Five active weeks.

**Continuation note (2026-10-19):** Local data/GPU work and the detailed implementation route are now covered by Plans 6–8 in the [roadmap](README.md). Preserve this checklist as the original research acceptance record. Plan 9's baseline playground may proceed from Plan 7 evidence while this learned-feedback gate remains open; doing so does not close P4-12.

## Outcome

Implement the central research contribution: a reference-conditioned representation that supports phase matching while preserving execution differences, plus localized feedback whose evidence can be tested through intervention. Learning must be demonstrated by actual training and held-out measurements.

Use the [shared checkpoint protocol](README.md) and [execution log](EXECUTION_LOG.md). The original report motivates TCC/CARL and soft-DTW, but an initial implementation should use one manageable learning approach rather than attempting every published architecture.

## Proposed model

Start with a small temporal encoder over the canonical skeleton and visibility masks. Produce body-region tokens with two heads:

- a phase head trained to recognize corresponding progress under allowed global time changes;
- a movement head trained to preserve local execution differences and support localized comparison.

Use phase tokens for a shared alignment path. Compare movement tokens under that path, while retaining a separate timing output from original timestamps. A small learned timing scorer is optional; the separate timing evidence is mandatory. Keep fixed generic geometric checks available as observation controls and ablations, not as exercise-specific quality definitions.

Training can combine known synthetic transformations with available paired/annotated motions. Synthetic supervision teaches only its generator's transformations; it cannot establish clinical significance. A full PoC must include training and inference evidence on the authorized real-motion path, even if a frozen pretrained encoder and a small trained adapter are the feasible implementation.

## Checkpoints

- [x] **P4-01 — Freeze the learning objective and model budget.**

  Write an implementation-level model specification: inputs, tensor shapes, output tokens, losses, batch construction, trainable/frozen parameters, compute budget, and model-selection criterion. Select one practical representation-learning baseline and explain its relationship to the proposed dual-head method.

  **Acceptance:** The objective explains which variations should be invariant for the phase head and which must remain visible to the movement head. Exercise IDs may control evaluation grouping but cannot select runtime rules or be necessary inputs for a new exercise.

  **Evidence:** Model specification and versioned training configuration.

- [ ] **P4-02 — Prepare training pairs and label provenance.**

  Materialize train/validation pairs, visibility masks, correspondence supervision where available, synthetic-change labels, and actual expert/observer labels. Keep the source of each target explicit. Group all variants of a source movement under the same split.

  **Acceptance:** Re-run the P1 leakage audit on the materialized training set. Admissible positive augmentations do not erase the deviations that the movement head should detect. At least a documented real-motion subset is available; all-synthetic training remains a limited experiment, not the full claim.

  **Evidence:** Data counts by source and exercise family, pair-generation settings, annotation provenance, and leakage report.

- [ ] **P4-03 — Implement the phase-representation training path.**

  Train a compact phase encoder using a chosen contrastive/cycle-consistency formulation or a clearly documented adaptation. Add batch padding/masking and sequence sampling that respect source timestamps and repetition intervals.

  **Acceptance:** A tiny non-degenerate batch can be learned as a diagnostic, and validation correspondence improves over a random/untrained encoder or the absence of improvement is investigated and recorded. Constant features cannot pass merely by exploiting batch padding or clip length.

  **Evidence:** Training/validation curves, collapse checks, checkpoint hashes, and a fixed diagnostic set.

- [ ] **P4-04 — Implement the movement head and reference conditioning.**

  Add region-specific execution features and a localized difference scorer conditioned on the reference. Use meaningful supervised labels where available and explicitly labeled synthetic deviations elsewhere. Keep task relevance separate from an observed difference when expert labels are absent.

  **Acceptance:** Tempo-only changes and local movement changes do not receive indistinguishable representations by construction. Swapping the reference can change the result appropriately. The method does not reduce to classifying the exercise name or identity of the person.

  **Evidence:** Counterexample pairs, label-source-specific validation tables, and parameter/checkpoint records.

- [ ] **P4-05 — Integrate learned alignment and stable numerical behavior.**

  Connect phase features to the P3 alignment interface. If soft-DTW is used in training, use a stable implementation and document temperature, local cost, sequence normalization, and gradient handling. Retain conventional DTW for inference unless an alternative is justified.

  **Acceptance:** Gradients are finite on representative sequence lengths and masking patterns. A differentiable training loss, which may have scale or sign peculiarities, is not presented directly as a calibrated quality score. Inference preserves original timing and unmatched states.

  **Evidence:** Numerical checks, training diagnostics, and learned-versus-classical path examples.

- [ ] **P4-06 — Calibrate event selection and abstention on validation data.**

  Select global event thresholds, uncertainty/coverage criteria, and a maximum of two prioritized observations per repetition. Evaluate alignment stability, observation quality, and score calibration separately. Include an out-of-scope or wrong-task handling policy without building a catalog of exercise rules.

  **Acceptance:** Report coverage alongside error rates. Lowering coverage cannot be portrayed as unconditional improvement. Raw model confidence is not called a correctness probability without calibration evidence. Thresholds are frozen before final testing.

  **Evidence:** Validation risk–coverage plots, operating-point rationale, and a frozen inference configuration.

- [ ] **P4-07 — Implement the structured evidence record and feedback renderer.**

  For each observation, store body region, reference/execution intervals, frame IDs, movement/timing type, magnitude in declared units, support count, confidence/stability, and a significance status. Generate short text from these fields using controlled templates initially.

  **Acceptance:** Every substantive statement links to its evidence. A template is an output renderer, not an exercise-quality rule. The renderer cannot invent a diagnosis or corrective direction absent from the record. Remove or invalidate a record and its statement must disappear.

  **Evidence:** Serialized examples, invalid-evidence cases, and rendering checks. An LLM is optional and cannot be necessary for this gate.

- [ ] **P4-08 — Implement intervention-based faithfulness measurements.**

  Replace or modify the highlighted region/time fragment using a plausible reference-derived variant. Include matched-size random controls and unchanged-input controls. Measure the score/event change both with fixed correspondence and after rerunning the full alignment.

  **Acceptance:** All interventions are labeled as model diagnostics, not prescribed human corrections. Record plausibility checks and boundary artifacts. A claimed explanation benefit must survive comparison to matched controls; moving the alignment to hide the edited fragment is reported rather than counted as success.

  **Evidence:** Intervention protocol, effects before/after realignment, controls, and retained counterexamples.

- [ ] **P4-09 — Run reference, localization, and randomization sanity checks.**

  Test an irrelevant/reference-swapped video, a wrong highlighted interval, a matched-visibility random region, randomized model parameters where meaningful, and missing evidence. Check whether the supposedly informative output depends on the learned model and actual input.

  **Acceptance:** Failures of the explanation are detectable and recorded. Attention or saliency images alone do not establish faithfulness. An explanation that remains unchanged after destroying the relevant model behavior cannot be labeled validated.

  **Evidence:** Sanity-check matrix and examples of both passing and failing behaviors.

- [ ] **P4-10 — Compare learned variants and required ablations.**

  On development/validation partitions, compare the P3 baselines, a learned single representation, and the proposed dual-head method. Ablate the timing output, visibility handling, generic biomechanical correction, and alignment constraints one at a time where computationally feasible.

  **Acceptance:** Use the same observation backend, data partitions, and selection budget. Measure movement sensitivity, tempo false observations, timing detection, and explanation effects. Run at least three training seeds for the selected small model or explicitly bound any single-seed exploratory result.

  **Evidence:** Ablation tables, seed/configuration ledger, runtime and training-cost notes, and a model-selection decision.

- [ ] **P4-11 — Freeze the candidate and draft the learned-method chapter.**

  Select the candidate using validation results only. Save weights, their hash, preprocessing, training provenance, inference configuration, and limitations. Draft the architecture, supervision, losses, evidence record, and faithfulness method.

  **Acceptance:** Reloading the frozen artifact reproduces the same declared predictions on a fixed diagnostic slice. No hidden exercise-specific configuration is required. If the candidate does not beat the baseline, the chapter states that clearly and preserves both for final evaluation.

  **Evidence:** Model card and `docs/phaselens/thesis/05-learning-and-explanations.md`.

- [ ] **P4-12 — Pass the learned-feedback integration gate.**

  Process a real engineering pair from video through the frozen learned model to evidence-backed feedback. Reproduce at least one intervention diagnostic, one abstention/ambiguity example, and the classical comparator result on the same input.

  **Acceptance:** P4-01 through P4-11 have evidence, including actual training and real-motion evaluation. Checkpoint reload works, outputs validate, and feedback resolves to original frames. Positive scientific superiority is not required, but a trained method and honest comparison are.

  **Evidence:** `docs/phaselens/evidence/P4-12-learned-feedback-gate.md` and frozen artifacts for Plan 5.

## Proposed verification interface

These interfaces must be implemented; they are not present at the planning baseline:

```bash
python -m phaselens train --config configs/training/dual-head.yaml --out .artifacts/phaselens/training
python -m phaselens compare --pair configs/pairs/engineering.yaml --method learned --model .artifacts/phaselens/models/candidate --out .artifacts/phaselens/learned
python -m phaselens explain-check --run .artifacts/phaselens/learned --controls matched-random unchanged --realign
python -m pytest tests/models tests/evidence tests/interventions
```

## Risks and bounded fallback

With limited compute, train a small temporal network or adapter and reduce sequence length using a documented sampling policy. Preserve the baseline, temporal-resolution audit, and unseen-exercise split. A frozen foundation model with no task learning must not be described as a trained dual-head contribution.

With limited expert labels, separate observational-difference learning from task-relevance evaluation. An annotation-free deployment does not mean supervision-free training. If data are insufficient for a final claim, leave that claim explicitly unsupported and complete the engineering evidence that is possible.

**Handoff:** Provide the frozen candidate, baselines, inference configuration, and explanation failure taxonomy to [Plan 5](05-poc-evaluation-and-thesis.md).
