# Plan 8 — Real-Motion Learning and Explanation Validation

**Status:** Not started.  
**Depends on:** Plan 6 GPU environment and Plan 7 real-data readiness, label provenance, partitions and baseline artifacts.  
**Unlocks:** A qualified learned candidate for Plans 9–10; evidence to revisit the original P4 checkpoints.  
**Indicative effort:** Three to five active weeks, excluding unresolved human annotation.

## Outcome

Train a compact reference-conditioned phase/movement representation on authorized real pose sequences, evaluate it against the existing comparators, and establish which outputs can be shown as supported observations. Treat the current 9,801-parameter model as an engineering reference, not as a validated pretrained human-motion model.

Use the [shared protocol](README.md) and [execution log](EXECUTION_LOG.md). A negative comparison against DTW is a valid research result. Model availability and allowed output types are separate from finishing implementation. Plan 9 may proceed with classical results while any data-dependent part of this plan remains open.

## Learning design and workstation budget

Start with canonical COCO17 positions, masks, original seconds and explicit joint/topology identity. Inspect whether translation/scale normalization helps on the real validation set. The existing shared per-joint encoder must not treat five arbitrary procedural channels as known human anatomy. Freeze the pose estimator for the first study; train a compact temporal encoder and two heads, avoiding end-to-end video-backbone training as a prerequisite.

Phase learning may use known time transformations of a real repetition as self-supervision, supplemented by actual cross-person phase anchors. Such transformations provide known temporal correspondence, not evidence of a technique error. Movement learning may use reviewed visible-difference labels and separately labeled controlled perturbations. Never label every frame of a trainer video as universally correct or every unannotated execution as negative. Without relevance annotations, output significance remains unknown.

Target roughly 0.1–2 million parameters initially, 128–256 observation steps per training window, measured batches of 4–16 pairs, and a peak allocation target of at most 12 GB on the confirmed 16 GB card. These are starting limits to revise from a memory pilot. Preserve full-repetition source mapping at inference. AMP, gradient accumulation and cached observations are optional optimizations with numerical checks; no speedup or accuracy benefit is assumed. Do not run an unrestricted hyperparameter search or train the pose detector simultaneously.

## Checkpoints

- [ ] **P8-01 — Freeze the real-motion learning specification.**

  Specify input joints/topology, normalization, masks/padding, phase and movement outputs, losses, positives/negatives, time sampling and supervision sources. Decide whether to extend the existing encoder or add a clearly versioned successor. Define the training budget and model selection rule before final experiments.

  **Acceptance:** The method tolerates permitted time variation without deliberately erasing local movement differences. Exercise names and participant IDs are not required prediction inputs. Each target has an identifiable origin and unsupported clinical targets are excluded.

  **Evidence:** Updated learning specification and `configs/training/real-motion-*.json` examples with schema versions.

- [ ] **P8-02 — Implement the real-sequence data loader.**

  Materialize pairs from the catalog/snapshot with variable-length batching, masks, source times and label-source metadata. Add rights and partition checks before opening a training run. Keep procedural-only loading and its original experiment reproducible.

  **Acceptance:** Padding never contributes to a loss; missing joints are not zero-valued valid evidence. Derived time-warps remain in the parent split. A revoked/unpermitted asset or leaked test reference fails the training audit. Sampling preserves label intervals under transforms.

  **Evidence:** Data audit, batch inspection, target-source counts and focused mask/leakage verification.

- [ ] **P8-03 — Implement the anatomy-aware compact encoder and heads.**

  Add joint identity or skeleton topology and a temporal model of bounded size. Produce one phase embedding stream plus joint/region movement embeddings conditioned on the reference. Keep raw logits/differences separate from calibrated event selection.

  **Acceptance:** The network handles actual COCO17 missing-data patterns, variable lengths and reference swapping with finite outputs. Record exact parameter counts and tensor shapes. Joint permutation/masking checks detect accidental loss of anatomical identity.

  **Evidence:** Architecture note, parameter report, tiny-batch diagnostics and model-version migration policy.

- [ ] **P8-04 — Make training reliable on the single local GPU.**

  Add explicit device selection, deterministic seeds where supported, checkpoints, optimizer/scaler state, resume and controlled precision. Measure memory and choose batch/length limits. Cancellation and OOM leave an incomplete run state, not an apparently selected model.

  **Acceptance:** A short real-data run completes, resumes and records its environment. FP32 versus chosen AMP is compared on a fixed diagnostic batch with finite gradients and declared tolerance. CPU fallback is honest about throughput and does not silently change the learning objective.

  **Evidence:** GPU memory/time pilot, resume log and config/checkpoint hashes.

- [ ] **P8-05 — Train and evaluate phase correspondence.**

  Pretrain/fine-tune using the selected real-sequence phase supervision. Compare against the untrained encoder and Plan 7 DTW with identical inputs. Inspect embedding collapse, normalized-time shortcuts, clip-length shortcuts and confusion between repeated poses.

  **Acceptance:** Report actual correspondence error on held-out validation anchors and time-warp diagnostics separately. Improvement is measured or its absence investigated. Self-supervised same-source success is not described as cross-person generalization.

  **Evidence:** Training curves, validation anchor errors, shortcut controls and retained failed cases.

- [ ] **P8-06 — Train localized reference-conditioned movement scoring.**

  Train on permitted, actually annotated visible differences and any explicitly marked augmentation targets. Handle sparse labels as sparse supervision. Evaluate invariance to tempo-only nuisance, sensitivity to local changes and dependence on the reference.

  **Acceptance:** Results distinguish human-labeled real events from procedural perturbations. A raw score is not called a probability of incorrect technique. If real event labels are absent, this checkpoint remains incomplete for validated movement scoring; phase inference and a labeled research diagnostic can still proceed.

  **Evidence:** Label-source-specific losses/metrics, localization examples, reference-swap controls and limitations.

- [ ] **P8-07 — Integrate learned features with the shared comparison contract.**

  Supply learned phase features to the existing alignment interface. Preserve constrained/unmatched states, original PTS, masks and separate timing measurements. Connect region scoring through the same verified result/evidence bundle consumed by CLI and the future UI.

  **Acceptance:** Complete, partial and unsupported pairs produce appropriate statuses. A learned path cannot silently drop unmatched-phase diagnostics. Inference never accesses generator/annotation correspondence. Method selection changes the algorithm rather than the input data or evidence schema.

  **Evidence:** CLI inference runs, contract parity checks and classical-versus-learned path examples.

- [ ] **P8-08 — Calibrate event selection and output eligibility.**

  Use only real validation labels to choose global event thresholds, support/coverage requirements and ambiguity/abstention behavior. Freeze the operating point. Implement a persisted capability record for each model artifact: research diagnostic, supported descriptive observations, or blocked output, with dataset/domain and reasons.

  **Acceptance:** Plot coverage alongside error and localization. No schema flag alone bypasses missing validation. A model with phase-only validation may provide a diagnostic path while movement commentary remains blocked. Therapeutic relevance stays unknown without the corresponding expert evidence.

  **Evidence:** Calibration report, frozen inference config and model capability card used by Plan 9.

- [ ] **P8-09 — Evaluate explanation faithfulness on plausible real-motion interventions.**

  Design bounded reference-derived edits with observed-joint support, plausible temporal transitions and recorded kinematic limitations. Compare unchanged, matched-size/visibility/smoothness random edits, wrong-region and wrong-time controls. Measure raw-score and event effects both with the original path and after realignment.

  **Acceptance:** Report boundary artifacts, path overlap, effect sizes and counterexamples. Human review is recorded where used to assess plausible motion. The previous synthetic control-smoothness confound is explicitly addressed; a win count alone cannot establish faithfulness or causal physical correctness.

  **Evidence:** Intervention protocol, per-case outputs and an interpretation qualified by available review.

- [ ] **P8-10 — Run a bounded comparison and ablation matrix.**

  Freeze the real development/validation inputs, training budget and metrics. Include resampling, DTW, constrained DTW, an untrained encoder, a single-head learned variant and the proposed dual-head variant. Use at least three model seeds for the selected architecture. Prioritize ablations of reference conditioning, masks and separate timing; add others only when justified.

  **Acceptance:** All attempted runs and seeds remain visible, including worse-than-untrained outcomes. Report person/source-group counts and uncertainty appropriate to those groups. Do not compare scores from different splits or claim measured superiority over an unimplemented paper model.

  **Evidence:** Experiment registry, machine-readable comparison tables and resource totals.

- [ ] **P8-11 — Select and package a candidate or record no eligible winner.**

  Apply the predefined validation selection rule and package weights, inference/normalization configuration, hashes, supported skeleton and capability status. Keep classical methods selectable. Revisit original P4 criteria individually using the new evidence.

  **Acceptance:** Loading checks artifact/config compatibility and preserves feedback restrictions. A learned candidate may be retained as a diagnostic even when DTW remains the default. If no candidate meets a required output criterion, the result records that fact rather than lowering the criterion after inspection.

  **Evidence:** Model card, selection decision and a mapping from P8 evidence to still-open or newly satisfied P4 checkpoints.

- [ ] **P8-12 — Complete the learned-method review gate.**

  Reproduce one real inference run from the selected artifact and review all required experiments. Separate implementation readiness, descriptive-output readiness and unresolved expert/research claims.

  **Acceptance:** P8-01–P8-11 have their required evidence. A genuine negative experimental outcome can complete this plan; missing data or unperformed required experiments cannot. Do not automatically close P4-12 when its stricter criteria are unmet. Plan 9 remains eligible with baseline methods while this gate is open.

  **Evidence:** `docs/phaselens/evidence/P8-12-real-learning-gate.md`, candidate availability table and next research actions.

## Handoff

Plans 9–10 consume the frozen capability/model card, shared bundles and calibration rules. They must display the model's actual support status. External services or an LLM are not required to render grounded observations; controlled templates remain the default.
