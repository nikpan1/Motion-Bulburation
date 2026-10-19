# Plan 7 — Real-Video Observations, Annotation, and Benchmark

**Status:** Not started.  
**Depends on:** P6-12 for real runs; existing P2/P3 contracts and comparators.  
**Unlocks:** Real-motion learning in Plan 8 and baseline-backed application integration in Plan 9.  
**Indicative effort:** Two to three active weeks; human annotation is additional elapsed time.

## Outcome

Turn the local catalog into trustworthy pose caches, reviewed repetition pairs, a reproducible real-video baseline and a frozen evaluation dataset. Establish what can be observed from the chosen 2D camera setup before interpreting a model score. Preserve useful negative cases and the original synthetic regression suite.

Use the [shared protocol](README.md) and [execution log](EXECUTION_LOG.md). A reference demonstration alone is not a ground-truth error label. Exercise names remain metadata for sampling/evaluation and never select a hardcoded angle rule.

## Design constraints

Start with the current COCO17 estimator and shared alignment path. Benchmark 3, 10 and 15 Hz observation sampling on a bounded development slice; choose a default based on localization, missed short phases and compute, not smooth-looking playback. Preserve the actual decoded frame IDs/PTS and masks at all rates. A higher sampling rate does not mean a more accurate pose estimator.

Keep compatible views as the main condition. Different camera views may be a separate robustness condition with explicit support limits. Optional root/scale normalization must preserve the transform and raw image-coordinate observations. A 2D projection cannot establish a joint's physical 3D angle or contact with the floor.

Separate label types: completion and phase anchors; visible region–time differences; timing events; task relevance and any expert interpretation. Each label records its source, reviewer role and uncertainty. An observer can mark a frame or visible difference without being credited with a physiotherapy judgment. Missing labels are unknown, not negative.

## Checkpoints

- [ ] **P7-01 — Freeze observation and label schemas for real data.**

  Review `PoseSequence`, `PairSpec`, existing annotation guidance and the local catalog. Define compatible repetition intervals, phase-anchor format, region–time labels, confidence/uncertainty fields and reviewer provenance. Include invalid/out-of-scope/wrong-task labels where actually observed.

  **Acceptance:** A complete pair, an incomplete repetition and a partially occluded pair validate with distinct semantics. Existing synthetic contracts remain distinguishable from real anatomical observations. Label revisions are versioned.

  **Evidence:** Schema examples and `docs/phaselens/real-data-protocol.md`.

- [ ] **P7-02 — Build resumable batch pose extraction.**

  Add a proposed `extract-batch` entry point consuming catalog/manifest IDs and reusing the existing extraction core. Process a bounded batch, write atomic completed bundles, isolate per-asset failures and support resuming only verified cache hits.

  **Acceptance:** A run interrupted after some assets resumes without recomputing valid identical inputs or accepting partial outputs. Cache identity includes source hash, interval, observation configuration, estimator weights, coordinate convention and relevant implementation/precision version.

  **Evidence:** Batch manifest, interruption/resume demonstration and invalidation examples.

- [ ] **P7-03 — Measure observation sampling and backend quality.**

  Compare the planned sampling rates on the same development clips and manually inspected phase anchors. Measure visibility, event duration resolution, extraction cost and downstream alignment. Keep estimator replacement optional; if another checkpoint is tried, hold inputs fixed and document its own license and budget.

  **Acceptance:** A chosen observation profile has a measured rationale. It does not claim landmark accuracy without labeled landmarks. Short holds or motion extrema missed by a low rate remain recorded failure cases.

  **Evidence:** Rate/backend comparison table, example frame IDs and selected profile hash.

- [ ] **P7-04 — Review image geometry and source timing.**

  Exercise rotation metadata, portrait/landscape aspect ratios, mirrored captures, variable frame rate and cropped intervals. Retain display transforms and mapping from observation samples to the original recording. Prepare a browser-playable proxy only when necessary and keep its time mapping explicit.

  **Acceptance:** Known anchors and pose overlays land on the correct displayed pixels and source times in these cases. A crop offset is applied once. Mirroring is never inferred solely to make two executions appear closer; explicit user/source metadata controls it.

  **Evidence:** Geometry/PTS verification cases and proxy mapping contract for Plan 9.

- [ ] **P7-05 — Create reviewed repetitions and compatible pairs.**

  Provide a minimal local interval-review tool or CLI-assisted review workflow. Select start/end, completeness, task and viewpoint compatibility, reference role and pair provenance. Permit manually cropped single repetitions; automatic repetition segmentation is optional.

  **Acceptance:** Independently recorded reference/execution pairs exist for the pilot's supported families. Incomplete or different-task examples are retained for abstention evaluation, not quietly discarded from every table. Editing an interval invalidates dependent comparisons.

  **Evidence:** Versioned pair schema, private reviewed pair manifest and de-identified pair counts.

- [ ] **P7-06 — Obtain real phase and difference annotations.**

  Annotate a bounded slice before scaling: e.g. 20–30 development pairs with phase anchors, visible region–time differences, timing events and uncertainty. Double-review a subset where a second reviewer is available. Record reviewer qualifications for task-relevance labels; never synthesize an expert review.

  **Acceptance:** Actual annotation records and source IDs exist. Report reviewed counts, disagreements and missing fields. Self-annotations can support engineering/development comparisons but are not described as independent expert ground truth. Unavailable expert interpretation remains unknown.

  **Evidence:** Annotation guide, de-identified summary, private labels and agreement analysis only where supported.

- [ ] **P7-07 — Freeze leakage-safe research partitions.**

  Materialize source-group partitions for training, validation and locked evaluation. Plan separate unseen-person, unseen-family and combined conditions only where the available people/families support them. Keep all derivatives and paired source reuse within the intended split policy; audit connected pair/reference dependencies.

  **Acceptance:** Held-out family references may be inference inputs but cannot have trained the PhaseLens representation or tuned its thresholds. Known-view/person and new-family conditions are not conflated. Conditions with inadequate independent data are marked unavailable rather than approximated by random frame splits.

  **Evidence:** Split hashes, exclusion rationale, dependency audit and counts per condition.

- [ ] **P7-08 — Establish classical real-video baselines.**

  Run resampling, DTW and constrained DTW on identical real pose bundles and pairs. Retain one shared path for all regions, raw residuals, masks, timing output and source-frame evidence. Freeze development choices without inspecting locked-test labels.

  **Acceptance:** Every method handles complete, incomplete and occluded cases according to its declared contract. Report event/phase metrics only where matching labels exist; otherwise report engineering outputs. The old local-IoU failure remains visible in synthetic regression results.

  **Evidence:** Real development matrix, original synthetic regression matrix and failure examples.

- [ ] **P7-09 — Calibrate descriptive events and abstention.**

  On validation data, select generic thresholds for observed differences, coverage and path ambiguity. Analyze risk versus coverage and the event-matching IoU criterion. Inspect whether camera/normalization effects dominate. Preserve separate task-relevance status.

  **Acceptance:** The selected operating point is frozen and tied to a dataset/observation version. No threshold is an exercise-name lookup. With insufficient labels, uncalibrated residuals remain available for investigation while categorical quality feedback remains withheld.

  **Evidence:** Validation curves, operating-point record and model/method availability status.

- [ ] **P7-10 — Export a UI-ready comparison bundle.**

  Define a compact result manifest linking media IDs, source and proxy mapping, pose arrays, path cells, unmatched spans, region–time residuals, timing metrics, events and provenance. Avoid serving repeated huge arrays in every polling response. Keep raw values and unsupported cells distinct from display-scaled colors.

  **Acceptance:** A client can retrieve two videos, scrub a path and inspect one event without calling a second comparison implementation. Missing evidence is null/masked; no event is distinct from a failed or blocked analysis. Use explicit units and stable IDs.

  **Evidence:** Bundle schema and authorized real/synthetic sample manifests without committed private video.

- [ ] **P7-11 — Publish the dataset and baseline report.**

  Write the dataset card, sampling choice, partition counts, annotation provenance, baseline table and representative failures. Include observed processing costs on the RTX workstation. Create a reusable dataset snapshot/export command that excludes personal/raw material by default.

  **Acceptance:** Every reported metric points to actual labels and a reproducible run. A research-ready split is distinguished from the engineering pilot. No absent test condition appears as a zero score or completed evaluation.

  **Evidence:** `docs/phaselens/evidence/P7-11-real-baselines.md` and snapshot manifest hashes.

- [ ] **P7-12 — Pass the real-comparison handoff gate.**

  Rebuild pose bundles for an authorized real pair, execute all classical baselines and open the exported evidence in the review workflow. Audit partition and rights metadata for the proposed learning dataset.

  **Acceptance:** P7-01–P7-11 have the required evidence. Separately report `baseline_playground_ready` and `real_training_ready`; the latter requires actual train-permitted real sequences and usable supervision for the selected objective. A missing independent/expert subset keeps its criterion open without preventing Plan 9 baseline UI work.

  **Evidence:** `docs/phaselens/evidence/P7-12-real-comparison-gate.md`, including which branches of Plan 8 are eligible.

## Handoff

Plan 8 receives real canonical observations, provenance-aware supervision, frozen partitions and classical comparators. Plan 9 receives catalog IDs and the comparison bundle independent of learned-model readiness. Reference/example choices in the eventual demo must not be cherry-picked and reported as an unbiased benchmark.
