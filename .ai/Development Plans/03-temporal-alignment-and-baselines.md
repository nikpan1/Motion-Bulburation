# Plan 3 — Temporal Correspondence and Comparison Baselines

**Status:** Completed for the offline engineering baseline gate. Research calibration and independent performance validation remain pending.  
**Depends on:** P2-12 and the frozen evaluation definitions from Plan 1.  
**Unlocks:** [Plan 4](04-learning-and-explainable-feedback.md).  
**Indicative effort:** Four active weeks.

## Outcome

Build a trustworthy offline comparator before introducing a learned representation. Given two pose sequences, return a shared phase correspondence, localized movement residuals, a separate description of timing, and explicit ambiguity or missing-observation states.

Follow the [shared checkpoint protocol](README.md) and [execution log](EXECUTION_LOG.md). Classical baselines are required controls for the thesis; they are not the final learned contribution.

## Method boundary

Implement three named comparators with the same input contracts: linear resampling, conventional DTW, and a constrained/missingness-aware DTW variant. Keep original source times alongside normalized progress. Use a shared correspondence path across body regions; fully independent per-limb warping can hide coordination differences.

A low warped distance does not imply correct timing. The output must retain relative phase durations, holds, skips, and unmatched intervals. Do not equate the horizontal/vertical steps of a discrete DTW path directly with physical speed; smooth or aggregate them in source-time intervals and explain the resolution limits.

## Checkpoints

- [x] **P3-01 — Extract exercise-independent comparison features.**

  Implement a small common feature set such as normalized joint positions, bone directions, and timestamp-aware velocities, with explicit visibility masks. Keep geometric features and raw observations separate. Record any feature standardization learned from training/development data.

  **Acceptance:** Features never branch on an exercise name. Different time sampling of the same analytic trajectory gives consistent derivatives within a stated tolerance. Hidden joints do not become zero-valued evidence.

  **Evidence:** Feature contract, hand-derived fixtures, and feature visualizations.

- [x] **P3-02 — Implement the linear-resampling baseline.**

  Compare one repetition from each input using normalized elapsed time and declared interpolation. Compute local residuals only on eligible observations and retain source-time correspondences.

  **Acceptance:** Identical inputs have the expected near-zero residual; start/crop offsets and mismatched durations produce explainable behavior. The baseline is intentionally capable of failing under nonuniform tempo variation and that failure is documented.

  **Evidence:** Baseline outputs on P1 fixtures and a reproducible real-pair result.

- [x] **P3-03 — Implement conventional DTW as an auditable baseline.**

  Add cost-matrix construction, path recovery, deterministic tie handling, and a documented path-to-correspondence reduction. Define how endpoint assumptions apply to complete repetitions and how duplicated matches are aggregated.

  **Acceptance:** Tiny matrices with known optimal paths pass independent checks. The published synthetic demo's principal metrics can be reproduced or any intentional difference is explained. Empty, incompatible, and severely underspecified inputs fail explicitly.

  **Evidence:** DTW fixtures, path plots, and a baseline reproduction note.

- [x] **P3-04 — Add constrained alignment and unmatched states.**

  Introduce globally configured path bands or slope constraints, quality-aware cost aggregation, and an explicit mechanism to identify unsupported/unmatched intervals. Select these controls on development/validation data, not separately for each test exercise.

  **Acceptance:** Omitted phases or very poor matches are not silently stretched across the entire reference. Low joint coverage cannot make a poor match look perfect by averaging only a convenient visible joint. An alignment can return insufficient observation rather than an arbitrary path.

  **Evidence:** Constraint ablations and failure examples with the exact configuration.

- [x] **P3-05 — Preserve shared body correspondence and mapping provenance.**

  Map a single alignment to all region-specific residuals. Produce source intervals and frame identifiers for both inputs. Define behavior for many-to-one matches, temporal reversals in the observation, and changing visibility.

  **Acceptance:** A controlled inter-limb coordination difference survives shared alignment. A diagnostic independent-per-limb comparison may illustrate what would be lost, but is not the default. Every reported event resolves to actual source frames.

  **Evidence:** Coordination fixture, correspondence mapping checks, and exported frame pairs.

- [x] **P3-06 — Compute movement differences without absorbing them into normalization.**

  Calculate region–time residuals after alignment and a transparent baseline event detector with thresholds fitted on validation data. Preserve the raw residual map, masking, and support count behind each event.

  **Acceptance:** Known local deviations remain localized after tempo changes. Thresholds and region aggregation are shared across exercise families. Poor visibility lowers confidence or coverage rather than being described as successful execution.

  **Evidence:** Residual heatmaps, event files, and per-case detection outcomes.

- [x] **P3-07 — Add a separate timing-difference output.**

  Compare total duration, relative durations of matched phases, holds, and unmatched intervals using original timestamps. Separate observed timing differences from task relevance; a prescribed tempo can make a duration change important even when its movement path is similar.

  **Acceptance:** A global speed-only case and a missing-hold case remain distinguishable after DTW. Timing events are not inferred solely from the final warped movement distance. No exercise-specific cadence rule is introduced.

  **Evidence:** Timing profiles, short-hold/omitted-phase examples, and a clear definition of timing units.

- [x] **P3-08 — Quantify correspondence ambiguity and limit unsupported feedback.**

  Estimate alignment stability using a documented small set of alternative paths, perturbations, or near-optimal candidates. Handle repeated/symmetric poses where multiple correspondences are plausible. Describe this as empirical stability unless a calibrated probability model is actually validated.

  **Acceptance:** Ambiguous fixtures produce a wider range or an ambiguity flag. Final outputs distinguish uncertainty in observation from uncertainty in correspondence. A deterministic single path is not presented as certainty.

  **Evidence:** Alternative-path plots and stability-versus-error analysis on labeled fixtures.

- [x] **P3-09 — Implement the comparator CLI and stable result serialization.**

  Integrate input validation, feature extraction, baseline selection, alignment, movement/timing outputs, and run provenance. Export machine-readable result JSON plus diagnostic plots; no frontend is required yet.

  **Acceptance:** One documented command processes the engineering pair from Plan 2. Results conform to the P1 schema, include method/configuration IDs, and can be inspected without rerunning inference. Technical failure, unsupported input, and legitimate abstention have distinct semantics.

  **Evidence:** Real-video comparison bundle and invalid-input runs.

- [x] **P3-10 — Evaluate the baseline matrix on development data.**

  Compare resampling, conventional DTW, and constrained DTW with the same observations and partitions. Include speed-only, local movement, missing hold, wrong order, missing joints, and ambiguous-correspondence cases. Separate synthetic and real-video tables.

  **Acceptance:** Report false observations, movement and timing detection, correspondence error where known, and missing-label cases. Tuning uses development/validation data only. Negative cases and failures are retained.

  **Evidence:** Baseline comparison tables, evaluation command, raw outputs, and their checksums.

- [x] **P3-11 — Draft the correspondence method and baseline-results chapter.**

  Explain costs, constraints, path interpretation, time preservation, region aggregation, and uncertainty. Include examples showing both the benefit of alignment and a case where it can conceal a difference.

  **Acceptance:** Mathematical definitions match the code and metric implementation. Recorded results are distinguished from final-test expectations. Offline full-sequence processing is not described as a live-camera method.

  **Evidence:** `docs/phaselens/thesis/04-alignment-and-baselines.md` and traceable figure-generation inputs.

- [x] **P3-12 — Pass the baseline comparison integration gate.**

  Reproduce an end-to-end two-video comparison using P2 extraction and the P3 comparator. Verify source-frame links, time units, separate outputs, the missing-observation state, and a known deviation that survives warping.

  **Acceptance:** P3-01 through P3-11 have evidence. The baseline matrix is frozen for fair comparison with Plan 4. A JSON file or attractive heatmap without source-frame traceability is insufficient.

  **Evidence:** `docs/phaselens/evidence/P3-12-baseline-gate.md`, selected run IDs, and the handoff configuration.

## Proposed verification interface

Implement these interfaces during this plan; they are not commands available at the planning baseline:

```bash
python -m phaselens compare --pair configs/pairs/engineering.yaml --method resample --out .artifacts/phaselens/resample
python -m phaselens compare --pair configs/pairs/engineering.yaml --method dtw --out .artifacts/phaselens/dtw
python -m phaselens compare --pair configs/pairs/engineering.yaml --method constrained-dtw --out .artifacts/phaselens/constrained
python -m phaselens evaluate --protocol configs/evaluation/development.yaml --methods resample dtw constrained-dtw
python -m pytest tests/alignment tests/comparison
```

## Risks and bounded fallback

If a single-view observation cannot disambiguate motion phases, expose the ambiguity and evaluate on better-observed cases separately. If the constrained method offers no advantage, retain conventional DTW as the stronger baseline and document why. Do not adjust the test cases until the proposed method wins.

For multiple repetitions, start with explicit input intervals. Automated segmentation is a later extension unless the actual dataset format makes it a necessary adapter. Avoid increasing scope before the one-repetition comparison is reliable.

**Handoff:** Supply the frozen baseline configurations, result schemas, development results, and failure taxonomy to [Plan 4](04-learning-and-explainable-feedback.md).
