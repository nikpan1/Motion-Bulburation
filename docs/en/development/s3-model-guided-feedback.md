# S3. Temporal alignment and model-guided correction generation

[Polski](../../pl/development/s3-model-guided-feedback.md)

| Field | Value |
| --- | --- |
| Status | Implementation and local verification complete |
| Objective | Align executions with DTW, interpret movement using an existing biomechanical model, and use that interpretation to generate and explain corrections. |
| Starting point | [S2](s2-poc.md), [matrix outcomes](../variant-matrix.md), [interactive viewer](../interactive-viewer.md) and the author's clarification of the model's role. |
| First scope | Existing squat recordings, selected repetitions and references; P1/K1 first, followed by P2 and K2 compatibility. |
| Deliverables | Reusable components, a separate S3 protocol and run directory, traceable comparison results, updated interactive replay and mirrored documentation. |

## Architectural decision

The model must support **generating corrections**, not merely reconstruct observations and filter proposals already produced by a knee-angle rule. This is the agreed direction. The numerical method below is an implementation proposal, not a demonstrated improvement in feedback quality.

| Responsibility | Existing S2 path | Proposed S3 path |
| --- | --- | --- |
| Temporal correspondence | Linear alignment after feature extraction; DTW exists as a diagnostic alternative. | Bounded DTW on observation-derived features, before comparative interpretation and correction generation. |
| Biomechanical representation | Reconstruction followed mainly by shared geometric knee features. | Explicit, quality-qualified joint and segment parameters and their model relationships. |
| Correction generation | More than 10 degrees of knee discrepancy in five deepest-phase frames. | Supported parameter differences define targets; forward-model evaluations guide selection of bounded parameter changes. |
| Explanation | Numeric discrepancy and pass/fail checks inserted into a template. | Observations, interpreted parameters, selection criteria, evaluated alternatives and predicted effects support each statement. |

The logical data flow is:

```mermaid
flowchart TD
    V["Two videos and selected repetitions"] --> P["Separate pose estimation"]
    P --> F["Observation-derived alignment features"]
    F --> A["DTW and correspondence quality gates"]
    A --> I["Biomechanical interpretation at original timestamps"]
    P --> I
    K["Existing person-specific OpenSim models"] --> I
    I --> D["Compare supported parameters at matched moments"]
    A --> D
    D --> C["Generate and evaluate changes in model parameters"]
    K --> C
    C --> Q["Constraints, temporal consistency and prioritization"]
    Q --> E["Evidence-linked explanations and interactive replay"]
```

DTW produces a correspondence, not a replacement motion trajectory. Keep original timestamps, point observations and person-specific calibration. IK still fits each recording independently at its original frames; apply the DTW mapping when comparing the resulting interpretation records. Cached fits may be reused if their complete provenance matches. Neither a reference recording nor DTW may change the query person's anatomy or calibration.

## Initial implementation policy

1. **Preserve S2.** Keep its frozen protocols, results, commands and B0/B1/B2 meanings. Store new configuration under `configs/s3/` and outputs under `data/poc/runs/s3/`. A distinct command/configuration selects S3; never silently change `run-matrix` into a different experiment.
2. **Correspondence first.** Start with the existing 101-sample knee features and constrained DTW. Keep linear alignment as a baseline. DTW failure or ambiguous correspondence yields an explicit unavailable comparison; never silently fall back to linear alignment. Test radii 5/10/15 on synthetic and development cases. Select using known temporal correspondence and stability, not merely lower post-alignment angle error. Retain amplitude differences and native durations; do not normalize each execution's angular range independently.
3. **Interpretation is more than renaming points.** Define physical meaning, units, native-coordinate mapping, dependencies and support requirements for each exposed parameter. Start with bilateral knee flexion and investigate hip flexion and relative thigh/trunk relationships. Gravity-based trunk inclination, ground contact, pelvis height in physical units and unobservable rotations remain unavailable unless their prerequisites are established. A fitted or locked coordinate is not automatically an observed movement parameter.
4. **Generate through the model.** Use deterministic bounded search initially. For an eligible deviation episode, evaluate single-coordinate and declared two-coordinate changes in a small supported set, using forward kinematics to compute effects. Select parameters from the interpretation and deviation records, rather than first producing the old knee-angle proposal and adding a model check. OpenSim supplies the model and evaluations; the new search component supplies the selection logic.
5. **Make the objective explicit.** Minimize a recorded, dimensionless combination of reference discrepancy, normalized change magnitude, temporal roughness and deterioration of previously acceptable monitored parameters. Use declared scales for each term; never add degrees and meters directly. Freeze weights, bounds, noise tolerances, evaluation limits and tie rules before evaluation. Joint ranges, locks and coupling constraints are hard checks. Include a no-change candidate; improvement must exceed a predeclared numerical/noise margin. Store each term before and after and the reason for selection or withholding.
6. **Bound the claim.** Targets express proximity to this reference under experimental criteria. A lower objective does not prove a better exercise. Forward-model effects describe modeled consequences, not the cause of the observed deviation or clinical safety. Single proposals are evaluated separately; do not display several independently accepted changes as one jointly validated correction.

Parameters used only for alignment are a separate contract from parameters used for feedback. The first implementation may share knee signals, but the benchmark must expose cases where DTW hides a real amplitude difference or maps an absent phase. Numerical gates and sensitivity ranges are resolved and recorded in S3.1, S3.5, S3.9 and S3.12; this document does not invent validated anatomical or clinical thresholds.

## Data contracts and reuse

All new records carry a schema/revision, source hashes, case/person/model/route IDs, original frame/time mapping, units, validity, quality reasons and protocol identity. Missing/unsupported values are explicit. Separate raw estimator confidence, IK residuals, parameter stability and alignment quality; they are not interchangeable probabilities.

| Record | Required content | Existing code to reuse or adapt |
| --- | --- | --- |
| Alignment | Source observation-feature identities, method, full path, original-frame brackets/weights, quality diagnostics and failure reason. | `alignment.py`, `dtw.py`; add `correspondence.py` to apply a path to another supported representation without falsifying source hashes. |
| Interpretation | Native coordinates, semantic parameter trajectories, segment relationships, support masks, constraint state, residuals and person-model identity. | `movement.py`, `opensim_model.py`, `opensim_ik.py`, `normalized_ik.py`; new `interpretation.py` and `parameter_registry.py`. |
| Deviation | Supported parameter, episode, paired source values, reference criterion, magnitude, duration and reliability reasons. | New `deviations.py`; retain `corrections.py` as the S2 baseline. |
| Proposal and evaluation | Proposed parameter changes, affected original frames, predicted landmarks/parameters, objective terms, constraints, alternatives, rank and disposition. | New `model_proposals.py`; adapt forward replay and checks from `validation.py` without changing the frozen S2 policy. |
| Explanation | Claim-to-evidence links for observation, interpretation, proposed change, predicted effect, selection reason and limitations. | New `explanation.py`; reuse deterministic bilingual rendering patterns from `feedback.py`. |
| Run and replay | Protocol, all case outcomes, immutable artifact references and actual stage ordering. | New `s3_pipeline.py`; versioned adapters in `viewer.py` and `viewer_assets/`. |

Paths name proposed boundaries, not existing implementations. Reuse verified functionality where practical; do not copy S2 validators and silently weaken them. Comparing native parameters across people requires the same model family and semantic conventions. Across K1/K2, compare explicitly mapped semantic quantities, not coordinate-array indices.

## Instructions for the implementing AI

Implementation began on 14 November 2026 under the author's autonomous execution request. AI-DLC rejected its suggested plan-selection command, and no active workflow was initialized. Implementation used the task specification and one implementation commit per task, with parallel work explicitly authorized.

Work from English, synchronize Polish, preserve unrelated edits and exclude `papers/` from all reads and checks. Use one task-sized commit per completed task when implementation is authorized. Record changed paths, commands, results and artifact links under Evidence, then update both statuses. Keep tests focused on numerical meaning, provenance and failure behavior. Do not require new author recordings, expert availability, an LLM service or new model training to implement this stage.

Each task records its status and verification evidence below. Dependencies refer to this stage unless an S2 ID is explicit. The frozen evaluation retains negative and unavailable results.

## Atomic implementation tasks

### S3.1. Separate the S3 protocol from the S2 baseline

- **Status** Implemented. **Depends on** S2.26 artifacts, including recorded partial acceptance.
- **Task** Add a versioned S3 protocol schema containing alignment, parameter, quality, criterion, search and evaluation policies; preserve the original S2 protocol hashes.
- **Output** `configs/s3/` schema/defaults, baseline artifact inventory and decision register; distinguish draft settings from the later frozen evaluation protocol.
- **Check** S3 changes cannot modify S2 outputs or reuse an incompatible cache; incomplete numerical policies prevent a frozen evaluation run.
- **Evidence** Added the draft protocol, decision register and read-only S2.26 inventory in `configs/s3/`. `python -m pytest tests/test_s3_protocol.py` passed and `verify_baseline` confirmed Partial and all three hashes.

### S3.2. Define serializable stage records

- **Status** Implemented. **Depends on** S3.1.
- **Task** Implement the contracts above with source identity, validity and failure states.
- **Output** Record schemas/validators and tiny valid/invalid fixtures.
- **Check** Round trips preserve meaning; mismatched people, units, sources and frame indices fail explicitly.
- **Evidence** Added `s3_records.py` with versioned JSON envelopes, source and unit checks, and original timing. Five tests in `tests/test_s3_records.py` passed.

### S3.3. Extract alignment features from observations

- **Status** Implemented. **Depends on** S3.2, S2.9.
- **Task** Expose the existing observation-derived knee features independently of IK and feedback parameters.
- **Output** Source-linked alignment feature artifacts and cache keys.
- **Check** Extraction requires no fitted model; changing the body-model route leaves these features unchanged; amplitude differences and missing observations survive.
- **Evidence** Added `s3_alignment.py` observation-only bilateral knee extraction and a content-addressed cache. `tests/test_s3_alignment.py` verified amplitude, gaps and model independence.

### S3.4. Add DTW path-quality diagnostics

- **Status** Implemented. **Depends on** S3.3, S2.11.
- **Task** Extend the bounded DTW adapter with band-boundary use, repeated-match runs, local stretching and explicit quality-gate outcomes.
- **Output** S3 alignment records with the full path, diagnostic values, active limits and reasons.
- **Check** Endpoints and monotonicity are preserved; excessive stretching, missing observations and no admissible path are distinguishable; invalid paths cannot reach comparison.
- **Evidence** Persisted native-time paths, band and stretch diagnostics, limits and explicit failure categories in `s3_alignment.py`. S3 and baseline DTW tests passed.

### S3.5. Verify temporal correspondence independently

- **Status** Implemented. **Depends on** S3.4.
- **Task** Build known-warp tests for uniform speed, descent/ascent speed changes, pauses, missing phases, amplitude-only changes and observation gaps; compare linear and DTW.
- **Output** Temporal mapping error, rejected cases and sensitivity results; recorded choice of DTW settings using synthetic and P4 development evidence.
- **Check** Recovery is measured against the known mapping with a tolerance declared before running the benchmark; pauses with ambiguous matches are flagged, and lower angle discrepancy alone cannot pass the benchmark.
- **Evidence** `python -m motion_bulbulation.s3_benchmark` selected radius 10. The predeclared 3-sample p95 recovery check passed, the pause, missing ascent and gap were withheld, and the selected DTW accepted 1 of 33 P4 cases. See [benchmark JSON](../../../data/poc/runs/s3/alignment-benchmark.json).

### S3.6. Run alignment before comparative processing

- **Status** Implemented. **Depends on** S3.5.
- **Task** Introduce the S3 execution entry point through the alignment boundary and persist success/failure before downstream interpretation.
- **Output** Initial `s3_pipeline.py` stage runner with a restartable alignment checkpoint.
- **Check** Failed alignment prevents correction generation while retaining inspectable upstream evidence; there is no implicit linear fallback or mutation of original timestamps.
- **Evidence** `python -m motion_bulbulation.s3_pipeline` saved and reopened the alignment checkpoint. The three requested cases returned ok, unavailable and failed, respectively, with no fallback. See [summary](../../../data/poc/runs/s3/alignment-smoke/summary.json).

### S3.7. Define the biomechanical parameter registry

- **Status** Implemented. **Depends on** S3.2, S2.12.
- **Task** Describe knee and candidate hip/segment parameters with sign, units, native mapping, reference frame, dependencies, support requirements and allowed proposal groups.
- **Output** `parameter_registry.py` and a bilingual parameter dictionary separating measured, inferred, locked and unsupported values.
- **Check** Known forward-model configurations reproduce definitions; a locked ankle or unverified gravity direction cannot be presented as an observed degree of freedom.
- **Evidence** Added the bilingual definitions, units, support requirements and native mappings in `parameter_registry.py`. Forward-model checks verified K1 and K2 knee hinge and landmark-defined angles.

### S3.8. Export movement interpretations from IK

- **Status** Implemented. **Depends on** S3.6, S3.7, S2.13.
- **Task** Adapt each person's existing fit to the new interpretation record at original timestamps.
- **Output** `interpretation.py`, query/reference parameter trajectories, fit diagnostics and provenance.
- **Check** Native replay reproduces stored landmarks within declared tolerance; cached fits are reused only with matching identities; the reference never changes query calibration.
- **Evidence** `interpretation.py` verifies cached fit descriptors and model identity, then replays native coordinates at original frames. The real pair had maximum replay error 1.29e-9 model m on P1 and 5.31e-6 calibration-thigh units on P2.

### S3.9. Gate parameters by stability and support

- **Status** Implemented. **Depends on** S3.8.
- **Task** Measure sensitivity to declared observation perturbations and permitted fit initializations; combine this evidence with visibility, residuals and model lock state.
- **Output** Parameter-level support masks, stability diagnostics and predeclared acceptance thresholds, separately for each route/model.
- **Check** A low landmark residual does not rescue an unstable parameter; unsupported hip/trunk/rotation estimates are withheld with reasons rather than reported as fact.
- **Evidence** Three stability trials per fit supported both knees across 151 original frames in each of the four development routes for PM_038-r002-c17 and its reference. Maximum observed sensitivity was 2.32 degrees on P1 and 3.35 degrees on P2. See [stability evidence](../../../data/poc/s3-interpretation-evidence.json).

### S3.10. Apply one correspondence to interpreted parameters

- **Status** Implemented. **Depends on** S3.9.
- **Task** Map the observation-derived DTW path onto the original query/reference interpretation records, preserving full matches and an explicit interpolation/aggregation policy.
- **Output** `correspondence.py` and paired semantic-parameter records with both alignment-source and interpretation-source hashes.
- **Check** Unequal durations and many-to-one matches resolve to the recorded original frames; gaps remain invalid; B0/B1 or generator changes cannot silently recompute the shared path.
- **Evidence** `correspondence.py` keeps all grid matches, applies their median at each original query time and requires supported reference brackets. The focused test verified unequal durations, source links and unsupported intervals.

### S3.11. Identify supported deviation episodes

- **Status** Implemented. **Depends on** S3.10.
- **Task** Detect contiguous parameter differences above configured noise/tolerance limits over matched movement, retaining duration and original phase context.
- **Output** `deviations.py` with episode bounds and evidence, including descent/ascent episodes where supported.
- **Check** A controlled deviation outside the deepest five-frame window is found; noise, unsupported intervals and gaps do not create confident episodes.
- **Evidence** `deviations.py` detects signed contiguous discrepancies at original frames. The descent fixture passed and invalid or short intervals stayed withheld.

### S3.12. Define correction targets and objective terms

- **Status** Implemented. **Depends on** S3.11.
- **Task** Convert eligible episodes into reference-relative target criteria and a frozen, unit-normalized objective with no-change, regularization and collateral-effect terms.
- **Output** Criterion records and pure objective evaluation functions; explicit weights, scales, proposal bounds, improvement margin and search budget in the S3 configuration.
- **Check** Identical motion prefers no change; degrees/radians conversions preserve ranking; unsupported parameters and uncalibrated physical lengths cannot enter the objective.
- **Evidence** `criterion.py` evaluates dimensionless target, change, roughness and collateral terms with explicit scales and margin. Tests verified unit invariance, unsupported inputs and no change.

### S3.13. Evaluate hypothetical model changes

- **Status** Implemented. **Depends on** S3.12.
- **Task** Implement a pure evaluator for a bounded change of supported independent coordinates, including declared coupling effects through forward kinematics.
- **Output** Before/after native coordinates, landmarks, semantic parameters, objective terms and constraint results for every evaluated frame.
- **Check** Zero change reproduces the baseline; known changes reproduce expected effects; locked/range violations and unintended independent-coordinate changes are explicit failures.
- **Evidence** Native evaluation in `model_proposals.py` replayed real K1 configurations, preserved independent coordinates and detected range, lock and coupling effects.

### S3.14. Generate proposals using model evaluations

- **Status** Implemented. **Depends on** S3.13.
- **Task** Implement deterministic bounded search over supported single-coordinate and declared two-coordinate groups, retaining alternatives and their evaluated effects.
- **Output** `model_proposals.py` with selected/no-change/withheld outcomes, evaluation counts, convergence status and tie rules.
- **Check** Synthetic coupled-parameter examples demonstrate that model relationships affect selection; changing those relationships can change the selected proposal; a budget overrun is never labeled converged or accepted.
- **Evidence** The deterministic search retained all 43 candidates in a controlled experiment. Changing the synthetic coupling changed the selected group, and an exhausted budget withheld feedback.

### S3.15. Check correction continuity over its interval

- **Status** Implemented. **Depends on** S3.14.
- **Task** Apply the proposed temporal change profile to the episode and its declared boundary context, checking each original configuration and boundary transitions.
- **Output** Validated interval effects, continuity diagnostics and explicit boundary/coverage failures.
- **Check** Reject a single-frame spike and a discontinuous boundary despite acceptable individual poses; do not interpolate across missing observations or imply a validated full corrected recording.
- **Evidence** Profile checks in `model_proposals.py` verify original adjacent frames, zero boundary offsets and angular-rate limits. Spike and missing-context tests passed.

### S3.16. Prioritize and separate conflicting proposals

- **Status** Implemented. **Depends on** S3.15.
- **Task** Rank eligible proposals by the frozen objective improvement and support rules; remove duplicates and flag overlapping or incompatible changes.
- **Output** Deterministic ordered proposals with rank reasons, exclusions and alternative groups.
- **Check** A lower-ranked or withheld proposal has an auditable reason; independent proposals are not described or visualized as jointly validated.
- **Evidence** Ranking retains duplicate and overlapping candidates as separate alternatives with source and exclusion reasons. The ranking fixture passed.

### S3.17. Build explanation evidence records

- **Status** Implemented. **Depends on** S3.16.
- **Task** Connect each explanatory claim to the observation, supported interpretation, target criterion, selected change, evaluated effects and ranking decision.
- **Output** `explanation.py` with machine-readable claim/evidence pointers and uncertainty reasons.
- **Check** Missing evidence suppresses the associated claim; a rejected alternative cannot be described as the selected action; effects are attributed to model evaluation, not a proven cause of the original movement.
- **Evidence** `explanation.py` links statements to hashed artifacts and specific evidence. Tests suppress selected-action claims with missing or rejected supporting events.

### S3.18. Render concise Polish and English feedback

- **Status** Implemented. **Depends on** S3.17.
- **Task** Render deterministic wording for when/what/how much/why, predicted effects and reasons for withholding.
- **Output** Matched PL/EN text from the same explanation record, without an LLM dependency.
- **Check** Both languages preserve side, direction, interval, units and disposition; changing the evidence updates the corresponding statement; numerical tests are not presented as expert judgments.
- **Evidence** `python -m pytest tests/test_s3_proposals.py` verified the deterministic English and Polish messages, signed changes, timing and disposition.

### S3.19. Complete the local S3 command

- **Status** Implemented. **Depends on** S3.18.
- **Task** Connect interpretation, deviation, proposal and feedback stages to the S3 runner with resumable artifacts and explicit outcomes for every requested case.
- **Output** A documented CLI for one case and a selected batch, separate from the S2 command.
- **Check** A P1/K1 development pair runs end to end; rerun and restart preserve evidence; changed settings invalidate affected caches; missing data produce inspectable outcomes.
- **Evidence** `python -m motion_bulbulation run-s3 --case PM_038-r015-c18 --case PM_038-r002-c17 --method dtw --method linear --output data/poc/runs/s3/local-demo` produced three complete analyses and one unavailable alignment. A restart kept 55 source/evidence hashes unchanged and a missing case produced a saved failure. See [summary](../../../data/poc/runs/s3/local-demo/summary.json) and the frozen protocol in `configs/s3/evaluation.json`.

### S3.20. Export S3 runs for interactive replay

- **Status** Implemented. **Depends on** S3.19.
- **Task** Add a versioned S3 exporter and catalog entry carrying alignment, interpretation, alternatives, effects and explanation evidence.
- **Output** S3 replay schema and adapter in `viewer.py`, preserving existing S2 exports.
- **Check** Both schemas coexist in one catalog; tampered artifacts are rejected; the viewer does not invent unsupported intermediate results.
- **Evidence** The viewer catalogs S2 and S3 together and verifies S3 evidence bytes before export. The export and tampering tests in `tests/test_s3_viewer.py` passed.

### S3.21. Display the new architecture in the debugger

- **Status** Implemented. **Depends on** S3.20.
- **Task** Show DTW before biomechanical interpretation, followed by parameter differences, model-guided proposals and explanations; add matched-time/path inspection and selected-alternative effects.
- **Output** Updated `viewer_assets/` with run-specific stage ordering and direct evidence navigation.
- **Check** Browser playback follows the saved DTW path; selecting a proposal exposes its actual parameter changes and reasons; rejected/unsupported outcomes remain visible; S2 keeps its historical stage order.
- **Evidence** The S3 stage view shows saved correspondence before interpretation, including path inspection, proposed effects and withholding reasons. Python and Node tests passed and the alignment smoke replay exported two real cases.

### S3.22. Compare alignment and generation independently

- **Status** Implemented. **Depends on** S3.19.
- **Task** Run the controlled P1/K1 comparison described below on P4 development data, freezing the numerical protocol before this evaluation.
- **Output** Matched-case results for linear/DTW and legacy/model-guided generation, including no-change and failed outcomes.
- **Check** Each generator receives the same correspondence and interpretation within an alignment condition; report numerical effects and coverage separately from feedback quality; use known-warp error for temporal correspondence.
- **Evidence** `python -m motion_bulbulation.s3_evaluation compare --workers 6` completed 66 alignment conditions for 33 P4 cases. The [comparison JSON](../../../data/poc/runs/s3/evaluation/comparison.json) records both generators, source links, performance-level outcomes, costs and 3,764 verified evidence pointers.

### S3.23. Verify alternative pose routes and body models

- **Status** Implemented. **Depends on** S3.22, S2.24, S2.25.
- **Task** Apply the frozen S3 contracts to P1/K2 and P2/K1/K2 with explicit normalized diagnostics where physical scale is unresolved.
- **Output** Compatibility and support matrix, mapped semantic quantities and route-specific failure reasons.
- **Check** No normalized value is labeled meters; no semantic parameter is transferred by coordinate index; missing primary P2 calibration remains unavailable and does not become a completed S2 result.
- **Evidence** The [12-cell compatibility run](../../../data/poc/runs/s3/compatibility/compatibility.json) completed all six linear conditions and one K2 DTW condition, and recorded the five withheld DTW paths. Both P2 models retained normalized units.

### S3.24. Publish the local findings and acceptance record

- **Status** Implemented. **Depends on** S3.21, S3.22, S3.23.
- **Task** Summarize the architecture actually implemented, supported parameters, controlled comparisons, limitations and next research questions in mirrored local documentation.
- **Output** S3 results page, reproducible commands, replay examples and task evidence; no external publication.
- **Check** Every request has an outcome, unsupported capabilities are explicit, and the report distinguishes implementation verification, synthetic recovery, exploratory video findings and any independent human assessment.
- **Evidence** The [bilingual results](s3-results.md) document supported parameters, the synthetic benchmark, P4 evaluation, compatibility, reproduction commands and available replay examples. Human assessment remains separate.

## Controlled comparison and acceptance

Use a two-factor comparison on P1/K1: **linear versus DTW**, crossed with **legacy knee-rule generation versus model-guided generation**. Each alignment is computed once from the same observation-derived features; both generators consume that path and the same original-time interpretation. Keep pose, person models, references, eligible cases, validation policy for comparable actions and rendering format fixed. Report unsupported legacy/model actions separately; do not count rejected actions as successful absence of error. Retain the unchanged S2 run as historical evidence, not as a fully controlled S3 comparison. B0 remains a separately labeled representation diagnostic.

Report temporal mapping error on known warps, path quality, parameter stability, feedback coverage, withheld/rejected outcomes, predicted target improvement and collateral effects, explanation-to-evidence consistency, runtime and search-budget exhaustion. Aggregate repeated views by performance/person where appropriate. P5 has already been inspected in S2 and cannot be advertised as untouched S3 test data; any reuse is exploratory. New independent data and expert assessment are later research needs, not hidden prerequisites for implementation. Expert clarity/appropriateness ratings remain conditional on reviewer availability.

S3 technical acceptance requires an executable, traceable model-guided generator, demonstrated use of model relationships in controlled tests, verified correspondence, preserved original data, explicit support masks, faithful explanations and replay of actual S3 stages. Real videos must be processed and their outcomes reported, even if proposals are withheld. Lower discrepancy, more accepted candidates or an attractive visualization are not acceptance criteria for improved feedback quality. A completed negative experiment is valid evidence; an unimplemented component remains incomplete.

## Scope boundaries and decisions still to resolve

- **Decided:** DTW precedes comparative interpretation; biomechanics informs generation; retain existing models and both languages; preserve S2 evidence.
- **Proposed method:** deterministic bounded model-guided search, a small supported parameter registry and evidence-based templates. S3.9/S3.12/S3.14 must resolve which parameters, bounds and objective weights are defensible before evaluation.
- **Conditional:** hip and trunk interpretation, physical scale, gravity and cross-model semantics require evidence. Mark unavailable rather than inventing support.
- **Deferred:** new exercises, custom body models, force/dynamics/contact/balance reasoning, clinical claims, learned correction policies, LLM prose, coach-text conditioning, diffusion animations and a production web platform.

The [future extensions](../future-extensions.md) remain separate. Do not turn the role clarification into an unsupported claim that the current model understands movement, identifies the human cause of an error or determines the uniquely correct execution.

## Final S3 block: presentation-oriented 3D model replay

**Objective:** make the progression from image to points to biomechanical interpretation visually clear and engaging. The biomechanical stage should display an animated body model with solid segments and visible joints, with orbit, zoom and comparison to the reference. Immersion here means an engaging spatial browser view; a VR headset is not required.

S3.20–S3.21 provide diagnostic replay. S3.25–S3.29 cover body geometry, a spatial scene and presentation controls. S3.24 records the analytical milestone, and S3.29 records demonstration acceptance.

### Visual language of the representations

| Representation | What the audience sees | What should be immediately understandable |
| --- | --- | --- |
| 2D points | Video with a lightweight landmark/connection overlay and selected-joint emphasis. | Where the estimator located the body in the image. |
| 3D pose | Spatial landmark skeleton with thin segments, orbit control and auxiliary axes or grid. | How the estimator reconstructed spatial point positions. |
| Biomechanical interpretation | Lit body model with solid segments or existing bone meshes, visible joints and selected angle arcs. | How points become the structure and parameters of a body model. |
| Differences | Query/reference side by side or distinguishable overlaid bodies; selecting a parameter highlights its segment. | Which configuration differs at the matched moment and its value. |
| Correction | Original model and translucent changed model, a displacement arrow or trail, and a short effect label. | What the selected proposal changes and which modeled body parts it affects. |

Stable colors identify query, reference and correction throughout the interface; labels and distinct styles also distinguish them without color. Lighting, shading and legible segment proportions should convey depth. Camera and display scale remain comparable across representations; display transforms do not alter the data.

### Existing geometry and model fidelity

Prefer geometry associated with the selected K1/K2 model. Local `.osim` files reference assets including `r_pelvis.vtp`, `l_pelvis.vtp`, `r_femur.vtp` and `r_tibia.vtp`; the existing solver did not require these external meshes. Verify completeness, availability and usage terms during implementation. Do not assume all meshes have already been downloaded; the [K1 note](../opensim-model.md) retains the unresolved redistribution conditions.

If compatible geometry is unavailable under suitable terms, the default fallback is an attractive simplified body made of solid segment primitives driven by the existing model's transforms. This is display geometry, not a new biomechanical model. An unrelated ready-made avatar requires explicit segment mapping and checks of scale, axes and joint motion; appearance alone does not establish compatibility with the data.

### S3.25. Prepare body geometry for presentation

- **Status** Implemented. **Depends on** S3.24.
- **Task** Inventory K1/K2 geometry, verify sources and usage terms, and prepare simplified browser meshes or a solid fallback body built from original primitives.
- **Output** Asset manifest with provenance, hashes, units, axes, body associations, local transforms and scaling; a neutral-body preview. External assets remain outside Git and are included in exports only under established usage terms.
- **Check** The selected model displays at least pelvis, trunk, thighs, shanks and feet as legible solids; all used meshes have resolved provenance. A missing mesh selects the documented simplified representation instead of an invisible segment.
- **Evidence** The K1/K2 inventory found 81 distinct referenced mesh names per model and no local VTP meshes. The checked-in geometry manifest declares original pelvis, trunk, thigh, shank and foot primitives.

### S3.26. Export the model's actual segment motion

- **Status** Implemented. **Depends on** S3.25.
- **Task** Replay saved OpenSim coordinates and export body and joint-frame transforms for every original frame, including validated correction variants.
- **Output** Versioned scene record: model/geometry identity, segment transforms, local mesh attachments, person scale, axes/units, availability masks, parameters and timing correspondence; linked to the S3.20 export.
- **Check** Control points reconstructed from scene transforms match native forward kinematics within declared tolerance, including left/right identity, knee translations and scaling. Do not apply person scaling twice. Unobserved or locked parts of the full body retain explicit assumption status, and P2 retains its normalized units.
- **Evidence** `s3_scene.py` exported 81 query and 71 reference original native frames plus selected correction intervals. Tests verified left/right controls, knee translation and replay within 1e-5 model units.

### S3.27. Build the spatial biomechanics renderer

- **Status** Implemented. **Depends on** S3.26.
- **Task** Add a local browser 3D renderer with segment animation, lighting, camera orbit/pan/zoom, front/side presets and joint or segment selection. Pin the rendering library version during implementation.
- **Output** Solid query/reference models synchronized with video and DTW; selecting a joint shows its name, parameter value and support status. The auxiliary grid denotes display coordinates, not measured ground contact.
- **Check** Two models play and orbit smoothly on the local environment; target at least 30 FPS over 10 seconds at a 1280×720 viewport, recording device, settings, median and 95th-percentile frame time. Reduce geometry detail under load. Seeking displays the saved frame state; missing WebGL or geometry leaves functional diagnostic replay with an explanatory state.
- **Evidence** The local WebGL renderer ships as `articulated-solids-1` in `s3_spatial.js` without a third-party library. It renders both fitted models and supports orbit, pan, zoom, joint selection, camera presets, adaptive detail and diagnostic fallback.

### S3.28. Add presentation mode and clear correction effects

- **Status** Implemented. **Depends on** S3.27.
- **Task** Add fullscreen presentation mode with stage navigation, large synchronized views, query/reference/overlay and before/after switching, and selected-parameter emphasis. Retain access to diagnostic mode.
- **Output** Visually distinct video/2D-point, 3D-skeleton and solid biomechanical model views; angle arcs, highlighted segments and recorded effects of the selected correction. Diagnostic points additionally preserve mode, camera, layers and selected parameter.
- **Check** Representation switches preserve the selected time and synchronization. Changed bodies appear only in the evaluated interval for the selected accepted proposal; rejected alternatives remain available as explicit diagnostics. The full body distinguishes inferred parameters from assumptions and does not imply measured forces or muscle activation. Presentation mode neither reruns inference nor requires external services.
- **Evidence** The browser demonstration exercised stage switching, fullscreen, overlay, before/after and restoring the frame, selected alternative, joint, layers and camera. Changes appear only on saved evaluated frames.

### S3.29. Verify and prepare a repeatable demonstration

- **Status** Implemented. **Depends on** S3.28.
- **Task** Prepare a local demonstration set from existing saved results and verify appearance, controls, data fidelity and session restoration; update documentation and the final S3 acceptance record.
- **Output** Video-to-correction walkthrough, saved demonstration points, representation comparison images, a short animation recording and playback measurements. Include actual available correction and missing/rejected examples; label synthetic cases separately.
- **Check** In the browser, exercise the full sequence, orbit and joint selection, pause/seeking, temporal correspondence, before/after, fullscreen and saved-session restoration. Same-moment images distinguish 2D points, the 3D skeleton and solid body through visual structure, not only color. Check legibility at laptop and fullscreen presentation sizes; WebGL failures, missing data and unavailable assets have handled states. After asset preparation, the package works locally without network access and preserves S2/S3 replay compatibility.
- **Evidence** The [browser measurement](../../../data/poc/s3-demonstration/playback-measurements.json) records a 10 s Chrome run with 144 animation callbacks/s at 1280 × 720, and 27 query/24 reference source-frame updates/s. The walkthrough verified seeking, orbit, selected corrections, fullscreen, state restoration and the WebGL fallback. See the [demonstration](s3-results.md#spatial-demonstration).

This extension displays recorded movement and model-computed effects. It requires neither avatar training nor diffusion, and presentation appeal does not substitute for evaluation of analytical correctness.
