# S2. Minimal proof of concept

[Polski](../../pl/development/s2-poc.md)

## Objective and scope

Build a local, reproducible experiment that turns a pair of squat recordings into a few traceable suggestions. Compare direct geometric analysis, biomechanical reconstruction, and validation of candidate corrections. Use the [downloaded sample](../data.md) and the [architecture outline](../architecture.md).

The proposed first implementation uses Python, a command-line entry point, a pretrained pose estimator, and a static HTML report. Each run processes an explicitly selected person and repetition. Both camera views are separate inputs. Model training and a web platform are possible later extensions.

The [technical variants specification](../technical-variants.md) defines P1/P2 pose routes and K1/K2 existing OpenSim models. Steps S2.1 through S2.20 describe the first working pipeline; S2.21 through S2.26 describe alternatives and comparisons. Availability checks for alternatives may run early when their dependencies are ready. Start with available body models and OpenSim IK. A custom model is a later option requiring evidence from these comparisons.

S2 is exploratory. Its outcome is evidence about integration feasibility, reconstruction behavior, and generated suggestions on the local sample. An independent assessment of correction appropriateness and a larger evaluation set would support later conclusions about feedback quality.

## Instructions for the implementing AI

Implement each named S2 task through a sequential subagent, preserving existing work, verifying locally and committing each task separately. AI-DLC startup has been attempted but is blocked by an inconsistent plan-selection command; do not describe this run as an active AI-DLC lifecycle. Read the English specification and synchronize affected Polish documents. Source code belongs in `src/motion_bulbulation/`, focused regression checks in `tests/`, and generated data in `data/poc/`.

Every step starts as `Planned`. A completed step must record its implemented path, verification command and result in its Evidence field. Mark it `Done` in both versions after its completion criterion passes. If a dependency fails, record the concrete cause and the affected comparison. Existing diagnostic components may still be developed using the reference trajectories.

Use the [autonomy audit and execution rules](autonomous-execution.md) for delegated choices, experimental defaults, resource limits and failure handling. Work through ready dependencies rather than treating step numbers as a mandatory order. Test model availability early. Routine technical decisions belong to AI; mandatory lifecycle or tool approvals still follow their actual rules. Use `In progress` and `Blocked` where appropriate, without marking partial outputs `Done`.

## Experimental rules

- Reserve participant 4 for development and participant 5 for a small held-out check. Select reference repetitions from the development portion using documented correctness labels. Freeze selection and configuration before the held-out run. Report cases excluded due to visibility or data quality.
- Use original 30 FPS frame indices and preserve timestamps. Resolve coordinate systems, units, joint mappings, and the fourth value in the reference 3D arrays before using them.
- Store visual estimates and reference motion-capture trajectories as distinct sources. Reference trajectories supply evaluation targets and a separate diagnostic run. Each result identifies its source.
- Compare B0 geometric features, B1 the same features after constrained reconstruction, and B2 B1 plus validation of proposed corrections. Keep the visual estimator, reference selection, thresholds, alignment, and text templates fixed for this comparison.
- Compare linear alignment and constrained DTW separately on B0. Select the primary alignment on development data before comparing B0/B1/B2.
- Reuse the same person-specific model and constraints for reconstruction and candidate validation. Keep shared geometric features distinct from native OpenSim coordinates, and keep motion-capture calibration out of video-only experiments.
- Run initial implementation checks on development cases. Use the held-out participant only in S2.26 after the complete comparison protocol is frozen.
- Initial suggestions express deviations from the selected reference using explicit experimental tolerances. Dataset correctness labels describe whole repetitions. Their use for an aggregate check and any evaluation of individual suggestions must be reported separately.

## Implementation steps

### S2.1. Create the executable project skeleton

- **Status** Done. **Depends on** S1.3, S1.4.
- **Task** Establish a Python environment, dependency declaration, package, and one CLI entry point with configuration and output-directory arguments.
- **Output** Package under `src/motion_bulbulation/` and documented installation and execution commands in both language trees.
- **Check** A fresh environment can install the package and run its help command. An invalid configuration path produces an actionable error.
- **Evidence** [Local execution and verification](../runtime.md): CPython 3.11.15, fresh package installation in `.venv-check`, CLI help and valid configuration succeeded, missing configuration returned exit code 2, and `.venv/Scripts/python.exe -m pytest -q` passed all 5 tests.

### S2.2. Verify one pretrained estimator can run locally

- **Status** Done. **Depends on** S2.1.
- **Task** Start with P1 MediaPipe Full from the technical variants specification, checking current installation requirements, weight availability, usage terms and local hardware requirements. Run its official minimal inference example and document any necessary change of the initial candidate.
- **Output** A feasibility note recording the exact model, weights, software revision, output joints, coordinate convention, and whether usable 3D output is available.
- **Check** Save one real inference output and measured runtime. Record any missing 3D capability or mapping that must be resolved before S2.8.
- **Evidence** [P1 feasibility](../pose-feasibility.md): `pose-smoke` in `src/motion_bulbulation/pose_smoke.py` processed PM_038 frames 130 through 139 on CPU, producing 10/10 poses with 33 image and world landmarks, native JSON and an inspected overlay. Inference totaled 0.147 s; the linked note records the exact command, weights hash, versions, terms and coordinate limits. All 8 tests passed.

### S2.3. Audit the downloaded sample

- **Status** Done. **Depends on** S2.1.
- **Task** Implement a read-only inventory of the videos, annotations, and 30 FPS joint arrays. Check checksums and verify frame-index, unit, axis, and fourth-component semantics against source documentation.
- **Output** `data/poc/audit.json` and a bilingual data-format note.
- **Check** Account for the four videos and 40 annotations. Flag missing files, out-of-range annotations, invalid trajectory values, and unresolved semantics explicitly.
- **Evidence** [Sample format audit](../data-format.md): `audit-data` produced `data/poc/audit.json`; all 20 checksums, four decoded videos, six 30 FPS arrays and 40 annotations passed integrity checks. PM_038 has 2474 video frames versus 2475 trajectory frames; units, indexing and projection assumptions remain explicit warnings. All 13 tests passed.


### S2.4. Freeze the experiment manifest

- **Status** Done. **Depends on** S2.3.
- **Task** Implement manifest creation for development and held-out repetitions, references, camera views, person selection, and exclusions.
- **Output** A machine-readable manifest with stable case IDs and reasons for reference selection.
- **Check** Participant IDs do not cross partitions. Both views of one performance stay together. Every reference and repetition resolves to an audited source.
- **Evidence** [Frozen sample manifest](../experiment-manifest.md): `freeze-manifest` produced 80 cases from 40 performances, four development references, 33 development queries, 34 held-out queries and nine explicit exclusions. All source hashes were rechecked; all 18 tests passed, including source mutation rejection and reference leakage checks.

### S2.5. Read a repetition from video

- **Status** Done. **Depends on** S2.4.
- **Task** Implement frame decoding for one manifest case while retaining original frame indices and timestamps.
- **Output** A repetition reader with an inspection command that exports its first and last frame.
- **Check** The frame count and boundaries match the verified indexing convention. Reading the same case twice returns identical indices.
- **Evidence** [Repetition reader](../video-reader.md): `inspect-repetition --case PM_038-r002-c17` decoded 80 frames (201 through 280), retained original timestamps and verified identical indices on two reads. First/last images were inspected. The provisional video convention is tested; mocap synchronization remains unresolved. All 24 tests passed.

### S2.6. Define and validate the movement record

- **Status** Done. **Depends on** S2.1.
- **Task** Implement one record format for trajectories, joint names, timestamps, coordinate system, units, missing-value mask, source, and optional confidence.
- **Output** A serializer and validator used by all trajectory adapters.
- **Check** A round trip preserves values and metadata. Invalid dimensions, nonmonotonic timestamps, and unidentified units or frames are rejected. Missing observations remain explicit.
- **Evidence** [Movement record](../movement-record.md): validated 2D/3D trajectories, explicit masks and source/frame/unit declarations serialize through standard JSON with missing values preserved. Round-trip, invalid-schema and native-uncertainty tests pass; the full suite passes 40 tests.

### S2.7. Import reference trajectories

- **Status** Done. **Depends on** S2.4, S2.6.
- **Task** Adapt the reference 3D arrays to the movement record and select the annotated repetition. Import reference 2D arrays for E1 only where camera identity and projection conventions have been verified; otherwise record why that metric is unavailable.
- **Output** A reference adapter retaining source fields and documented conversions.
- **Check** Verify selected joint values and endpoints against the original arrays. Preserve reference-source identity in the output.
- **Evidence** [Reference importer](../reference-adapter.md): PM_038-r002-c17 yielded separate 80-frame native 3D and pixel 2D records. All values, endpoints and the fourth 3D component exactly matched source slice `[201:281]`; 45 tests passed. Imports are diagnostic-only: stored units, synchronization and projection remain unresolved, so reference accuracy metrics are unavailable.

### S2.8. Adapt video inference to the movement record

- **Status** Done. **Depends on** S2.2, S2.5, S2.6.
- **Task** Connect the verified estimator to the repetition reader. Use the person or region specified in the manifest and map its joints into the agreed record.
- **Output** A visual-estimation adapter with a cache keyed by input, model, and configuration.
- **Check** Process one development repetition. Verify person selection on an overlay and frame correspondence. Changes to the input or model invalidate the cache. Identify the usable 3D coordinates and any unresolved mapping.
- **Evidence** [Visual adapter](../pose-adapter.md): `estimate-pose` processed query PM_038-r002-c17 (80 frames) and reference PM_038-r001-c17 (71 frames), retaining 33 image/world joints and original timestamps. Both overlays were inspected; repeated runs hit the verified cache. All 53 tests passed, including cache corruption and changed-source rejection.

### S2.9. Compute geometric movement features

- **Status** Done. **Depends on** S2.6.
- **Task** Implement a small shared set of feature functions, initially left and right knee flexion and trunk inclination where its reference axis is available. Develop against synthetic movement records; real adapter comparisons follow when their inputs are ready.
- **Output** Feature trajectories with definitions, units, and validity masks for B0.
- **Check** Known synthetic configurations produce the expected angles. Translation and uniform scaling preserve angular values. Degenerate segments yield invalid features with a reason.
- **Evidence** [Shared movement features](../features.md): `extract-features` produced source-linked knee features for the cached 80-frame query and 71-frame reference, with complete knee coverage and explicit withholding of unverified trunk inclination. All 67 tests passed, including known angles, translation/scale invariance, missing observations and serialization.

### S2.10. Implement linear time alignment

- **Status** Done. **Depends on** S2.9.
- **Task** Resample each repetition onto normalized progress while preserving the mapping to original frames.
- **Output** A simple alignment baseline and paired feature differences.
- **Check** A sequence aligned with itself has negligible difference. A uniformly time-stretched copy aligns while retaining its original duration.
- **Evidence** [Time alignment](../alignment.md): `align-linear` saved a real 101-sample pair with original durations, timestamps, frame brackets and weights. Both knees have 101 valid pairs; optional trunk absence is explicit. All 80 tests passed, including self-alignment, uniform time stretching and no interpolation across missing observations or frames.

### S2.11. Implement constrained DTW

- **Status** Done. **Depends on** S2.10.
- **Task** Add a monotonic, bounded alignment option using the same valid features and an explicit missing-data rule.
- **Output** A DTW path, matched frame pairs, and alignment diagnostics.
- **Check** Validate identical and time-warped synthetic sequences. An impossible path or insufficient valid observations produces an explicit failure.
- **Evidence** [Bounded DTW](../alignment.md#bounded-dtw): `align-dtw` ran the development pair at radii 5, 10 and 15, saving monotonic paths, original-frame mappings and diagnostics under `data/poc/runs/s2-11/`. Fixed knee costs exclude unavailable trunk data; gaps produce explicit failures. All 95 tests passed, including nonlinear time warping, deterministic ties and native gaps hidden by resampling.

### S2.12. Import the first existing biomechanical model

- **Status** Done. **Depends on** S2.1, S2.6.
- **Task** Load K1 `Rajagopal2016.osim` in OpenSim. Record the asset hash, bodies, coordinate definitions, ranges, locks and coupling constraints. Define model locations corresponding to the shared visual observations and expose forward evaluation through an adapter.
- **Output** A versioned model configuration, observation mapping and command mapping model coordinates to landmark positions.
- **Check** The model loads and evaluates known neutral and flexed configurations. Verify units, observation locations and actual constraint behavior with synthetic inputs; record unsupported coordinates.
- **Evidence** [K1 native model verification](../opensim-model.md): OpenSim 4.6 loaded the pinned Rajagopal2016 asset, inventoried 22 bodies, 39 coordinates and two couplings, and exported neutral/flexed forward records plus constraint probes under `data/poc/runs/s2-12/`. Native knee 0/1 rad produced geometric flexion 1.049/56.849 degrees. All 109 tests passed.

### S2.13. Fit the kinematic model to trajectories

- **Status** Done. **Depends on** S2.8, S2.9, S2.12.
- **Task** Scale K1 once per person under an input-only calibration rule and run OpenSim IK on the same shared observations as B0. Preserve the scaled model as R1. Record mapping, weights, locks, residuals and failures; do not assume built-in temporal regularization. Compute B1's shared features from fitted landmarks and retain native model coordinates separately.
- **Output** Fitted trajectories and the shared features for B1.
- **Check** Recover observable coordinates of a known model pose from synthetic observations within a declared tolerance. Document any ambiguous coordinates and test the declared constraints. Report failed fits, verify fixed person scale and body-local station geometry, and report joint-center distance variation caused by the native model across a real development repetition.
- **Evidence** [Native IK and fixed R1](../opensim-ik.md): one input-only scale of 0.97800663 in `data/poc/person-models/p4-k1-native/` fitted reference 71/71 and query 80/80 frames with the same model hash. Synthetic native-coordinate recovery passed 1e-3 rad/m tolerance; station geometry remained fixed while native knee translations were retained. Final paths and residuals are in `data/poc/runs/s2-13/summary.json`. All 117 tests passed.

### S2.14. Configure the controlled comparisons

- **Status** Done. **Depends on** S2.11, S2.13.
- **Task** Add configuration switches for B0/B1 and linear/DTW alignment. Select the primary alignment on development data and freeze the configuration for the biomechanical comparison.
- **Output** A comparison configuration and a stored pair of aligned B0/B1 feature records.
- **Check** Verify that only the declared variant settings change. Store both alignment paths and identify correspondence changes caused by reconstruction.
- **Evidence** [Controlled comparisons](../comparison.md): frozen `configs/comparison.json` retains A0=linear101 from development evidence. Eight real B0/B1 alignment runs verified identical observation provenance/timing and the same R1; DTW reference matches changed for 23/31/34 query-grid rows at radii 5/10/15 while A0 paths remained identical. Artifacts are in `data/poc/runs/s2-14/`. All 126 tests passed on the local host after the sandbox-only OpenSim DLL failure.

### S2.15. Generate one type of correction candidate

- **Status** Done. **Depends on** S2.10.
- **Task** Implement a rule for a knee-flexion deviation around the deepest squat phase. Use a configurable tolerance and specify the affected side, phase, observed value, reference value, and suggested direction.
- **Output** A structured candidate record with evidence and the rule identifier.
- **Check** Controlled feature differences trigger the expected direction. Values within tolerance or unreliable phases produce no candidate and a recorded reason.
- **Evidence** [Reference-deviation candidates](../corrections.md): the same rule generated B0/B1 candidates from original frames 240-244, with traceable reference brackets/weights and separate window means versus center values. Six real runs cover tolerances 5/10/15 in `data/poc/runs/s2-15/`. All 138 tests passed on the host, including direction, threshold boundary, unreliable phases, gaps, fallback, DTW mapping and provenance rejection.

### S2.16. Validate candidate corrections

- **Status** Done. **Depends on** S2.13, S2.15.
- **Task** Map the proposed feature change to a model-coordinate adjustment, reusing the person's R1 model. Recalculate features and check the realized configuration against declared constraints. Add B2 by retaining or rejecting B1's candidates, with the same ranking rule. Record coupled effects and any unsupported checks.
- **Output** A validation result with the candidate configuration, constraint outcomes, and reason.
- **Check** A synthetic candidate exceeding a limit is rejected and an admissible one passes. B1 and B2 share candidate generation. Report the proposed change's magnitude.
- **Evidence** [Native-model candidate validation](../correction-validation.md) filters unchanged B1 candidates using the frozen R1 and independently checks five-frame geometric realization, ranges, locks and coupling. Both real candidates passed (-27.514 and -23.360 degrees); controlled out-of-range and ambiguous realizations were filtered. Artifacts: `data/poc/runs/s2-16/`. All 148 host tests passed; unsupported contact and combined corrections remain explicit.

### S2.17. Render feedback from recorded evidence

- **Status** Done. **Depends on** S2.15.
- **Task** Create short deterministic text templates for B0/B1 suggestions, B2 validation outcomes and cases with insufficient evidence. Verify the formatting against explicitly synthetic candidate records before real validation is available.
- **Output** Feedback text linked to the candidate, rule, measurements, and validation result.
- **Check** All values and reasons in the text match their source records. A rejected candidate cannot appear as an accepted suggestion.
- **Evidence** [Deterministic feedback](../feedback.md): `render-feedback` exported bilingual B0/B1/B2 records and text under `data/poc/runs/s2-17/`, with exact candidate/validation links and modeled landmark shifts. Rejected or ambiguous results cannot be displayed as accepted suggestions. All 162 host tests passed, including 14 checks of values, provenance, status filtering and language exports.

### S2.18. Export a report for one case

- **Status** Done. **Depends on** S2.5, S2.8, S2.10, S2.17.
- **Task** Generate a static HTML report with reference and input frames, feature plots, aligned moments, suggestions and recorded evidence. Verify a real B0 case first and show unavailable biomechanical results explicitly; integrate real B1/B2 records in S2.19.
- **Output** A local case report under `data/poc/runs/`.
- **Check** Open the report and verify that plots, images, and evidence links resolve and frame labels match the manifest.
- **Evidence** [Static case report](../case-report.md): `export-report` in `src/motion_bulbulation/report.py` exported the real B0 case to `data/poc/runs/s2-18/` with bilingual HTML, exact feedback, original-frame images, feature plots and local JSON evidence. Both full pages were visually inspected using headless Edge; 32 links per language resolve and all 11 PNGs exactly match fresh video decoding. B1/B2 are explicitly absent. `.venv/Scripts/python.exe -m pytest -q` passed all 182 tests on the host after the sandbox OpenSim DLL failure.

### S2.19. Run the complete sample reproducibly

- **Status** Done. **Depends on** S2.4, S2.14, S2.16, S2.18.
- **Task** Add a batch command over the manifest and B0/B1/B2 variants, supporting an explicit partition filter. Execute the development partition first and leave the held-out comparison to S2.26. Keep reference-input diagnostic results and video-input results separately identified.
- **Output** Per-case reports and a machine-readable run summary recording configuration, timings, failures, and withheld feedback.
- **Check** Every case in the requested partition has an outcome. Verify real B1/B2 records reach the report with the correct source and validation status. A rerun reuses valid cached inference. One failing case is recorded and the remaining cases finish; the development run does not read held-out evaluation targets.
- **Evidence** [Development batch runner](../batch-runner.md): `run-batch` produced all 40 development outcomes, including 33 scored query reports (31 full B0/B1/B2 and 2 explicit partial outcomes), plus 33 separately labeled reference diagnostics. First batch: 474.74 s with mixed caches; identical warm rerun: 69.77 s with 66/66 pose, 66/66 IK and 31/31 validation cache hits. `data/poc/runs/s2-19/` contains bilingual indices, per-case reports, frozen configuration, preserved first-run summary and verification of 5,304 links and unchanged B1/B2 evidence. Accepted, withheld and partial reports were visually inspected. All 189 tests passed on the host, including failure/timeout continuation and held-out isolation.

### S2.20. Compare results and decide the next experiment

- **Status** Done. **Depends on** S2.19.
- **Task** Summarize development runtime, coverage, reconstruction residuals, constraint violations, changes to candidates, and text-to-evidence consistency. Compare shared joint features with reference trajectories under documented conventions. Identify integration changes needed before the alternative-component experiments.
- **Output** Bilingual `poc-results.md` with case examples and a reasoned proposal to continue, revise, or stop the current approach.
- **Check** Every reported value resolves to a run artifact. Cover an improvement, degradation, or unchanged outcome as actually observed, and failures. State what remains untested about correction appropriateness.
- **Evidence** [Development results](../poc-results.md) and `summarize-results` reproduce `data/poc/runs/s2-20/results.json` from 765 hashed artifacts: 33 view-cases / 18 physical performances, mixed-cache and warm runtime, 2,665/2,901 reconstructed query frames, declared constraint checks, matched candidate changes and 350 exactly regenerated PL/EN texts. The provisional common-mask native-angle diagnostic is explicitly not validated accuracy; primary ground-truth metrics remain null. Complete, withheld and failed cases support a recommendation to continue with unit/scale, coverage and validation-scope revisions. All 196 host tests passed, including failed-stage aggregation and evidence-integrity checks.

### S2.21. Run the second pose route

- **Status** Done. **Depends on** S2.1.
- **Task** Acquire and smoke-test P2, YOLO26s Pose and the specified MotionBERT checkpoint, in an appropriate environment. Record exact assets, revisions, input format and output conventions.
- **Output** A feasibility record and native inference artifacts, with the official MotionBERT example used to check its lifting stage independently.
- **Check** Both stages produce real outputs on documented inputs. Record installation or checkpoint failures as blockers without substituting a different model silently.
- **Evidence** [P2 feasibility](../p2-feasibility.md): `p2-smoke --case PM_038-r002-c17` in `p2_smoke.py` and isolated `p2_worker.py` saved real YOLO26s Pose detections for 80 frames, finite 80 x 17 x 3 MotionBERT output through a documented provisional bridge, and an independent official `infer_wild.py` run on a local 16-frame synthetic Halpe26 fixture. Exact assets, patches, environments and timings are recorded under `data/poc/runs/s2-21/`; overlays were inspected and native scale remains unverified. `.venv/Scripts/python.exe -m pytest -q` passed 206 tests on the host after the known sandbox OpenSim DLL failure.

### S2.22. Add the second pose adapter

- **Status** Done. **Depends on** S2.21, S2.5, S2.6.
- **Task** Implement COCO-to-H36M mapping, derived-point flags, normalization and temporal-window handling for P2. Convert its output to the existing movement record.
- **Output** A cached P2 adapter and overlay for a manifest-selected development case, shared with P1 when available.
- **Check** Verify person identity, frame correspondence, joint semantics, units and treatment of missing points; retain native observations and transformations.
- **Evidence** [P2 adapter](../p2-adapter.md): `estimate-p2` in `p2_adapter.py` and its isolated worker exported the shared development query/reference with 80/71 selected frames, verified cache reruns and inspected overlays. Separate COCO17 pixel and H36M17 native-normalized records retain derived-point support, masks and exact timing; native 3D is barred from metric IK. The query matched the official S2.21 MotionBERT output with maximum absolute difference 0 at tolerance 1e-5. Evidence is in `data/poc/runs/s2-22/summary.json`; `.venv/Scripts/python.exe -m pytest -q` passed 228 host tests.

### S2.23. Add the second existing body model

- **Status** Done. **Depends on** S2.12.
- **Task** Add K2 `RajagopalLaiUhlrich2023.osim` to the OpenSim adapter, recording differences in coordinates, constraints and observation mapping from K1. Verify its import and forward evaluation independently of real video fitting; reuse the scaling policy when fitting in S2.25.
- **Output** K2 model configuration, documented mapping differences and synthetic forward-evaluation artifacts.
- **Check** Run the same model-adapter checks as K1 and list settings that cannot be identical. Confirm the run uses K2's recorded asset hash.
- **Evidence** [K2 native model and differences](../k2-model.md): pinned import, neutral/flexed and 2.3-rad extended-range forward checks passed. The shared adapter preserves native differences in ten coordinate ranges and two knee observation offsets; K1 person models and caches are unchanged. Native artifacts: `data/poc/runs/s2-23/`, including exact inventory comparison and asset hash. Full host suite: 243 tests passed. Video fitting remains S2.25.

### S2.24. Compare pose routes

- **Status** Done. **Depends on** S2.7, S2.8, S2.9, S2.22.
- **Task** Run E1 on development cases, comparing P1/P2 image points and complete 3D routes against shared reference observations without changing downstream fitting settings.
- **Output** Per-case errors, coverage and timings with documented evaluation transformations.
- **Check** Use identical case IDs and feature definitions, report exclusions and separate similarity-aligned metrics. Identify the comparison as one of complete pose routes rather than isolated 2D detectors.
- **Evidence** [E1 pose-route comparison](../pose-comparison.md): `compare-pose-routes` in `pose_comparison.py` froze evaluation rules and completed both routes for all 33 scored development views and four reference views, retaining three exclusions. Per-case values, common masks, source hashes, separate proper-similarity diagnostics and cache/current timings are in `data/poc/runs/s2-24/`; both-camera overlays were inspected. Primary GT accuracy remains unavailable. Performance-macro knee agreement is 8.497 degrees over 5,696/5,802 common knee observations from 18 performances of one person. `.venv/Scripts/python.exe -m pytest -q` passed 258 host tests.

### S2.25. Compare existing body models

- **Status** Done. **Depends on** S2.23, S2.19.
- **Task** Scale and fit K2 using the same input-only policy as K1. Run E2 with fixed cached P1 observations and K1/K2, then B1/B2 for each model. Keep common observation definitions, criteria, alignment and ranking fixed.
- **Output** Reconstruction, constraint and candidate differences linked to model-specific artifacts.
- **Check** Verify unchanged observation hashes and record unavoidable adapter differences. Compare shared geometric features rather than assuming equal meanings for native model coordinates.
- **Evidence** [E2 model comparison](../model-comparison.md) completed and reverified all 33 scored development views using 37 unchanged cached P1 records and the same calibration/solver/comparison policy. Both models fit 2665/2901 query frames; K1 generated 40 candidates and K2 38, all accepted by their own B2. One K2 phase window withheld feedback because of an invalid observation; both models retain two partial cases. Artifacts: `data/poc/runs/s2-25/`. All 263 host tests passed; K1 evidence/hashes remained unchanged.

### S2.26. Evaluate the complete variant matrix

- **Status** Partial. **Depends on** S2.24, S2.25, S2.20.
- **Task** Freeze the protocol and run E5 on development and held-out cases with partitioned reporting: two pose-specific B0 configurations and eight P1/P2 × K1/K2 × B1/B2 configurations. Update both versions of `poc-results.md` with component and end-to-end findings.
- **Output** Ten configured variants, run manifests, failure records and a reasoned next-step recommendation.
- **Check** Every requested case/variant has an outcome and every reported value resolves to an artifact. Verify held-out targets did not determine calibration or tuning; report untested comparisons and limitations explicitly.
- **Evidence** [Final matrix](../variant-matrix.md): all 67 scored DEV/held-out views have 670 primary outcomes (354 complete, 24 failed, 292 unavailable) and 268 separately labeled normalized diagnostic outcomes (all complete). Missing independent P2 physical calibration leaves 268 required primary cells unavailable; normalization does not complete them. Frozen input-only per-person calibration preserves P5 query/P4 reference identity. Public CLI verification retained all case outcomes exactly. All 272 host tests passed; independent audit passed 1244 feature-recomputation checks, 976 role-model checks, 244 exact B1/B2 bundle comparisons and 62 historical candidate-evidence comparisons. Both bilingual indices were visually checked and all 691 links per language resolved. Artifacts: `data/poc/runs/s2-26/`. Implementation and executable evaluation are finished; primary acceptance remains Partial.

## Completion of S2

The proof of concept processes video to reports with two pose routes and two existing body models, preserving the same estimator within each B0/B1/B2 comparison. The report covers component experiments and the combined matrix. If a required route fails, record its blocker and retain the affected steps and S2 as incomplete; completed baseline work remains usable. A reference-only diagnostic does not complete video integration. Any changed tolerances or model choices after the held-out run require a new declared experiment.
