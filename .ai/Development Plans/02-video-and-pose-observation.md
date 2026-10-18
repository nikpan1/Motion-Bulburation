# Plan 2 — Video Ingestion and Pose Observation

**Status:** Completed for the Plan 3 engineering handoff; see the P2-12 gate and its explicit data limitations.  
**Depends on:** P1-12, especially the contracts, engineering data, and storage conventions.  
**Unlocks:** [Plan 3](03-temporal-alignment-and-baselines.md).  
**Indicative effort:** Three active weeks.

## Outcome

Convert two real exercise videos into reproducible pose observations with original timestamps, named joints, visible limitations, and a reversible link back to source frames. This is an observation pipeline, not an exercise-quality classifier.

Follow the [shared protocol](README.md) and record evidence in the [execution log](EXECUTION_LOG.md). Work on independent decoders and adapters may begin before all data acquisition is complete; the integration gate still requires actual authorized video evidence.

## Proposed architecture

Keep video decoding, person selection, estimator-specific output parsing, skeleton mapping, coordinate normalization, quality flags, and caching as separate modules. Store raw estimator output alongside the canonical representation. A later biomechanical filter must not overwrite the original observation.

The default route should use one pinned, existing pose estimator. Decide between direct 3D recovery and 2D detection plus a 3D lifting model after checking available inputs and model conventions. A same-view 2D fallback is useful for debugging, but it must not share unlabeled units or claims with a 3D experiment.

The target serialized output is a `PoseSequence` with coordinates shaped `T×J×D`, where `D` and representation type are explicit, plus timestamps, visibility/availability masks, skeleton metadata, camera assumptions, and provenance. Estimator confidence is not automatically a calibrated probability of geometric accuracy.

## Checkpoints

- [x] **P2-01 — Decode videos without losing time semantics.**

  Implement media probing, decoding, rotation metadata handling, and explicit repetition crops. Preserve a mapping between sampled frames and original presentation timestamps. Handle differing frame rates and variable-frame-rate input instead of reconstructing time solely from frame number.

  **Acceptance:** Known timestamp fixtures, a rotated clip, a variable-rate clip, and an empty/corrupt input produce the specified outputs or errors. Cropping keeps original source-time offsets. Sampling policy is recorded.

  **Evidence:** Decoder verification results and representative metadata in `docs/phaselens/evidence/P2-01-decoding.md`.

- [x] **P2-02 — Select and pin the observation backend.**

  Compare a small number of practical estimator candidates against modality, license, weight availability, coordinate convention, device requirements, and exercise-pose limitations. Prefer a usable documented backend over a larger unverified model.

  **Acceptance:** Record the exact model/version, weight hash, installation procedure, input requirements, and fallback policy. At least one real authorized clip runs successfully. Do not declare unavailable weights installed or assume a code license also covers the weights.

  **Evidence:** `docs/decisions/0002-pose-observation-backend.md` and a smoke-run summary.

- [x] **P2-03 — Implement the backend adapter and person policy.**

  Convert model output into the P1 contract. Support one selected person; maintain identity across frames or return an explicit unsupported/ambiguous state when identity cannot be maintained. Make device selection and failures visible.

  **Acceptance:** Two-person appearance, temporary detection loss, and a missing model file do not silently switch the tracked subject or produce a fake valid sequence. Tests exercise parser failures using small fixtures; real inference verifies the actual model integration.

  **Evidence:** Adapter output samples, model invocation logs, and person-selection examples.

- [x] **P2-04 — Implement and validate skeleton mapping.**

  Specify canonical joint order, joint definitions, anatomical regions, parent links, left/right labels, and unsupported joints. Distinguish joint centers from surface landmarks. Record virtual-joint construction where needed.

  **Acceptance:** Named fixture joints map to the expected indices; missing joints stay marked unavailable. Reflection and left/right tests detect swapped sides. Region definitions are shared across exercises and never chosen by an exercise-specific rule table.

  **Evidence:** Skeleton specification and a labeled overlay or diagram with mapping verification.

- [x] **P2-05 — Define comparison coordinates and normalization.**

  Separate image coordinates, model camera coordinates, root-relative coordinates, and any calibrated physical coordinates. Use stable morphology estimates for optional scale normalization. Preserve raw transforms so outputs can be projected back to each video.

  **Acceptance:** Units and axis directions are explicit. Image-normalized or arbitrary-scale 3D coordinates are not labeled as meters. Do not normalize each trajectory by its own maximum excursion or fit an independent body rotation per frame if this removes the movement differences under study.

  **Evidence:** Coordinate transformation tests and `docs/phaselens/coordinate-conventions.md`.

- [x] **P2-06 — Carry missingness and observation uncertainty.**

  Represent unavailable landmarks, occlusions, low-confidence estimates, and long gaps separately. Define a limited interpolation policy with a maximum gap selected on development data. Expose quality summaries without treating confidence as ground-truth accuracy.

  **Acceptance:** Long occlusions remain unknown; they cannot become a “no difference” observation. Later modules can distinguish missing values from true zero displacement. Simulated missing joints and real occlusions produce documented flags.

  **Evidence:** Occlusion fixtures, before/after masks, and a quality-policy configuration.

- [x] **P2-07 — Add generic biomechanical consistency checks.**

  Measure segment-length stability, trajectory continuity, and reconstruction plausibility in the declared coordinate system. If correction is used, implement it as an optional, confidence-weighted layer with raw and corrected outputs plus per-joint displacement.

  **Acceptance:** Checks operate on the common skeleton without named-exercise thresholds. Genuine local movement deviations remain measurable after correction. The layer can be disabled for an ablation, and uncertainty is not falsely reduced merely because a constraint was applied.

  **Evidence:** Raw/corrected comparison on noise and injected-deviation fixtures, with a preservation failure case if found.

- [x] **P2-08 — Verify coordinate and observation invariants.**

  Test known transformations: image resize, allowed global translation/scale changes, explicit mirroring, and source frame-rate changes. Verify only invariants that the declared representation should support; camera rotation is not automatically an invariant of 2D landmarks.

  **Acceptance:** Deterministic fixtures agree with hand-derived transformations within documented numerical tolerances. Unsupported transformations expose limitations instead of passing through overly broad normalization.

  **Evidence:** A compact invariant matrix and the executed checks. Tolerances are numerical/observational controls, not exercise-quality rules.

- [x] **P2-09 — Deliver extraction CLI, cache, and provenance.**

  Implement a command accepting a video and optional interval and writing `PoseSequence`, metadata, overlay preview, and `RunManifest`. Cache keys include video hash, crop, sampling, estimator/weight version, mapping, and normalization configuration.

  **Acceptance:** Reusing identical inputs can hit the cache; changing a relevant parameter invalidates it. Partial failures leave a diagnostic record, not an apparently valid cache entry. Neither extraction nor cache lookup silently uses a different model.

  **Evidence:** CLI run bundles and cache hit/invalidation demonstration.

- [x] **P2-10 — Inspect a representative real-video observation slice.**

  Inspect overlays from the development slice, including side/front views where available, different proportions, partial occlusion, and a challenging exercise pose. Record identity swaps, left/right mistakes, depth ambiguities, and missing frames separately from downstream comparison errors.

  **Acceptance:** At least the materialized reference/execution pair is visually inspected end to end. Additional unavailable conditions are documented as untested, not implied by synthetic tests. Inspection notes identify source intervals and actual failures.

  **Evidence:** `docs/phaselens/evidence/P2-10-observation-review.md` with non-sensitive thumbnails or authorized local artifact references.

- [x] **P2-11 — Measure runtime and draft the observation-method chapter.**

  Measure cold and warm extraction time, input duration, sampling rate, device, peak memory where available, and output size. Draft the estimator, coordinate, uncertainty, and biomechanical-assumption sections.

  **Acceptance:** Runtime is measured on named hardware and includes relevant decoding/inference stages. “Real time” is not claimed from a GPU-only kernel measurement. The chapter distinguishes model outputs from ground-truth motion capture.

  **Evidence:** Timing table and `docs/phaselens/thesis/03-observation-pipeline.md`.

- [x] **P2-12 — Pass the observation integration gate.**

  Run both videos of the engineering pair from the documented CLI in a clean environment. Validate contracts, inspect overlays, confirm timestamps and units, and verify failure behavior on an unsuitable input.

  **Acceptance:** P2-01 through P2-11 have evidence. Plan 3 receives two canonical pose sequences, masks, source-frame mappings, and documented quality limits. The gate cannot be closed with only synthetic arrays or a prerecorded screenshot.

  **Evidence:** `docs/phaselens/evidence/P2-12-observation-gate.md` and reproducible run references.

## Proposed verification interface

Create these interfaces during implementation; they are not available in the planning baseline:

```bash
python -m phaselens extract --video .artifacts/phaselens/media/reference.mp4 --config configs/observation.yaml --out .artifacts/phaselens/reference-pose
python -m phaselens extract --video .artifacts/phaselens/media/execution.mp4 --config configs/observation.yaml --out .artifacts/phaselens/execution-pose
python -m pytest tests/ingestion tests/observations
```

The concrete media paths must come from P1's authorized manifest. Do not fabricate files just to make these command examples appear successful.

## Risks and bounded fallback

If 3D reconstruction is unreliable, retain the raw evidence and continue with a labeled, same-view 2D engineering baseline while treating 3D and cross-view claims as unresolved. If a correction erases the target difference, keep the correction optional or reject it. A prettier skeleton is not necessarily a better observation for exercise comparison.

**Handoff:** Pass the canonical artifacts and the remaining observation risks to [Plan 3](03-temporal-alignment-and-baselines.md).
