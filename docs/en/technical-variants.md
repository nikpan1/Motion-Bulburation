# Technical variants and comparison plan

[Polski](../pl/technical-variants.md)

The [S3 implementation](development/s3-results.md) uses observation-derived DTW before comparative interpretation, explicit biomechanical parameters, and model-guided generation with traceable predicted effects. P1/P2 and K1/K2 remain reusable components. The diagram and B0/B1/B2 comparison below retain the S2 experimental design; S3 introduces separate contracts and a controlled alignment/generator comparison without rewriting S2 results.

## Status and decision

This is the technical specification for the [architecture](architecture.md) and [S2 implementation plan](development/s2-poc.md). It defines the comparison of available pretrained pose estimators and existing biomechanical models, first independently and then in complete pipelines. A custom kinematic model remains a later option justified by observed limitations. The local implementation now includes both pose routes and both OpenSim models; exact assets, environments and checksums are recorded in the component documentation. Actual findings are reported in [PoC results](poc-results.md), [pose-route comparison](pose-comparison.md) and [body-model comparison](model-comparison.md). The specification below records the intended experiments; a listed variant alone does not establish that its calibration or evaluation succeeded. Sources were checked on 14 November 2026.

## Relationship to the author's concept

The author authorized a read-only review of `papers/concept/main.tex` and its bibliography for this task. The concept already specifies YOLO26 Pose followed by MotionBERT, OpenSim IK as the initial reconstruction method, and reuse of the person-specific model and solver configuration as component R1 during correction validation. We retain these ideas. The concept does not select a particular `.osim` model; the candidates below make that choice testable.

We also retain temporal alignment, measured differences, candidate corrections and evidence-based explanations. We first implement a deterministic correction rule, then consider numerical optimization. The concept's custom IK, ST-GNN, learned motion editing and optional LLM remain later experiments. S2 separates reconstruction, validation and ranking changes so that their effects can be attributed.

## Pipeline and interchangeable components

Run the same selected pipeline independently on the reference video and the user's video. Scale the body model separately for each person.

```mermaid
flowchart TD
    V["Video and selected repetition"] --> MP["P1: MediaPipe Full"]
    V --> Y["P2: YOLO26s Pose, 2D"]
    Y --> MB["COCO to H36M adapter and MotionBERT, 3D"]
    MP --> O["Observation adapter: names, frames, units, confidence"]
    MB --> O
    O --> B0["B0: geometric features"]
    O --> R["R1: person-specific scaling and OpenSim IK"]
    K["K1: Rajagopal2016.osim\nK2: RajagopalLaiUhlrich2023.osim\nK3: Gait2392, later"] --> R
    R --> Q["Joint coordinates, fitted landmarks and residuals"]
    Q --> B1["B1: shared geometric features from fitted landmarks"]
    B0 --> A["A0: linear alignment / A1: constrained DTW"]
    B1 --> A
    A --> C["C0: correction rule / C1: later optimization"]
    C --> B2["B2: validate proposed change using R1 model and constraints"]
    R --> B2
    C --> F["B0/B1: feedback without extra model validation"]
    B2 --> F
    F --> H["Evidence records, plots and HTML report"]
```

R1 contains the actual biomechanical model, its person-specific parameters, landmark mapping and fitting configuration. OpenSim executes the model and IK. SciPy, if used later for correction optimization, supplies an optimizer rather than a body model.

## Pose estimators and 3D reconstruction

| ID | Concrete assets | Role and interface | Experiment |
| --- | --- | --- | --- |
| P1 | MediaPipe Pose Landmarker Full, `pose_landmarker_full.task` | Video to 33 image landmarks and estimated 3D landmarks; preserve both outputs and timestamps. | First video adapter and baseline. |
| P1-L / P1-H | `pose_landmarker_lite.task` / `pose_landmarker_heavy.task` | Alternative model sizes within the same API. | Later speed/quality comparison. |
| P2 | Ultralytics `yolo26s-pose.pt` plus MotionBERT checkpoint directory `FT_MB_lite_MB_ft_h36m_global_lite` | YOLO produces 17 COCO points in 2D; MotionBERT supplies the 3D lifting stage. | Second complete pose route. |
| P2-N | `yolo26n-pose.pt` with the same MotionBERT checkpoint | Change only the 2D detector size. | Later cost comparison. |
| P3 | AlphaPose Fast Pose trained on Halpe plus the same MotionBERT checkpoint | The front end used in MotionBERT's documented inference example. | Diagnostic alternative if the custom YOLO mapping is problematic. |

Asset and interface sources: [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker), [YOLO Pose](https://docs.ultralytics.com/tasks/pose), [MotionBERT inference](https://github.com/Walter0807/MotionBERT/blob/main/docs/inference.md), [MotionBERT input convention](https://github.com/Walter0807/MotionBERT).

P2 requires our own COCO-to-H36M adapter, explicit construction of missing points, confidence handling and input normalization. Record which points are observed and which are derived. Validate the checkpoint's output scale, axes, root convention, temporal windowing and boundary treatment before feeding IK. Do not label YOLO alone as a 3D estimator.

MediaPipe's estimated world landmarks use a hip-centered coordinate system. This does not establish the ground plane or camera-to-world calibration for our recordings. Preserve its native output and any later transformations separately. [MediaPipe coordinate definitions](https://github.com/google-ai-edge/mediapipe/blob/master/docs/solutions/pose.md)

Compare P1 and P2 as complete pose routes. Their difference includes 3D reconstruction. An isolated 2D comparison uses their shared image landmarks against the dataset's 2D reference. A later comparison holding MotionBERT fixed can test detector adapters, but also measures the effect of their different landmark mappings.

## Existing biomechanical models

| ID | Concrete model file | Intended experiment |
| --- | --- | --- |
| K1 | `Models/Rajagopal/Rajagopal2016.osim` | Initial full-body model and baseline for model integration. |
| K2 | `Models/Rajagopal/RajagopalLaiUhlrich2023.osim` | Related model with modifications for high knee/hip flexion; priority alternative for squats. |
| K3 | `Models/Gait2392_Simbody/gait2392_millard2012muscle.osim` | Later comparison with a lower-limb model and lumped torso. |

K1 and K2 are distributed in the [official Rajagopal model package](https://github.com/opensim-org/opensim-models/blob/master/Models/Rajagopal/README.txt). K2 also changes muscle properties; S2 uses kinematics, so such changes alone need not affect its results. The [Gait2392 files](https://github.com/opensim-org/opensim-models/tree/master/Models/Gait2392_Simbody) provide K3. Its documented limitations at high knee flexion make it an exploratory comparator. [OpenSim model catalog](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090607/Musculoskeletal+Models)

For every file, inventory bodies, joints, coordinate names, ranges, locked coordinates and coupling constraints from the acquired revision. Evaluate shared lower-limb/trunk outputs first. A model with more degrees of freedom may be less identifiable from sparse visual landmarks. Do not select a winner from its name or number of muscles.

## R1: integrating the model and reusing it

1. **Model import.** Load the exact `.osim` asset through OpenSim and record its hash, revision and dependencies. Create an explicit coordinate inventory and a forward-evaluation command. Test a known pose before video fitting.
2. **Observation mapping.** Define model locations corresponding to visual landmarks, with body attachment, local offsets or a documented joint-center construction. A visual hip point is not automatically a motion-capture skin marker. Store a mapping per estimator and model, plus a common observation subset for controlled comparisons.
3. **Coordinate preparation.** Resolve units, axes, handedness and root translation. Use a documented root-relative analysis if absolute translation is unavailable. Mark gravity-dependent features and ground-contact checks unavailable until their reference frame is established.
4. **Person-specific scaling.** Use OpenSim scaling with documented segment scale factors or suitable calibration observations. Estimate proportions from a designated input calibration interval or explicit measurements, then keep them fixed across repetitions. Record any calibration insufficiency. OpenSim supports measurement-based and manual scaling. [Scaling documentation](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089158/How+Scaling+Works)
5. **Inverse kinematics.** Prepare observation trajectories, for example `.trc`, and IK tasks, then run OpenSim `InverseKinematicsTool`. Its weighted marker-fitting objective estimates generalized coordinates. Preserve coordinates, reconstructed observation locations, residuals and failures. [IK documentation](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090047/How+Inverse+Kinematics+Works)
6. **Constraint verification.** Inspect and test actual locking, clamping and coupling behavior in the selected API. A range stored in a file is not evidence that every operation enforces it. Independently validate the resulting coordinates and log violations. [Coordinate controls](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53089256/Coordinate+Controls+and+Poses)
7. **Reuse during correction validation.** Keep the same scaled model, observation mapping and declared constraints for that person. Apply the candidate change, realize a consistent model configuration and recalculate landmarks/features. Save the requested change, realized change, constraint results and predicted feature difference. If projection or IK changes the candidate, treat it as a revised candidate requiring validation again.

Begin with fixed, documented weights on reliable observations and an explicit missing-data rule. Per-frame confidence weighting or temporal regularization requires a separately verified solver implementation; it is not assumed to be a standard IK-tool option. Sparse points may leave axial rotations unconstrained. Lock or exclude unsupported coordinates under a recorded assumption and report them as unmeasured.

S2 evaluates kinematic consistency. Muscle forces, joint loads, contact forces and clinical effects are outside this experiment. A successful fit or a permitted angle is not an independent judgment of exercise correctness.

## Common representations and artifacts

| Record | Required content |
| --- | --- |
| `ObservationSequence` | Case/person/view IDs, original frame indices and timestamps, native and mapped points, units, axes, dimensionality, confidence/visibility, valid mask, derived-point flags, estimator/checkpoint identity. |
| `PersonModel` | Model file/hash, scale factors and their source, landmark mapping, free/locked coordinates, constraints, calibration interval, solver settings. |
| `Reconstruction` | Model coordinates with units, fitted landmarks, per-landmark residuals, convergence/failure mask and constraint outcomes. |
| `FeatureSequence` | Named feature definitions, units, frame of reference, validity, source and original time mapping. |
| `CorrectionCandidate` | Rule, side, phase, observed/reference values, proposed coordinate/feature change, uncertainty, validation and before/after measurements. |
| `RunManifest` | Input hashes, split, selected references, configuration, code/library revisions, asset hashes, hardware, timings and artifact locations. |

Compute the primary shared knee-angle feature by the same geometric formula on raw landmarks for B0 and reconstructed landmarks for B1/B2. Store native OpenSim joint coordinates separately. A three-point knee angle and a model's generalized coordinate are not interchangeable without a demonstrated conversion. Define trunk inclination only when the reference axis is available.

Use `data/poc/models/` for acquired assets and `data/poc/runs/<run_id>/` for artifacts. Cache pose estimates independently of model fitting. Fitting cache keys include observations, model hash, scaling, mapping and solver settings. Report uncached stage timings separately from cached rerun wall time. Separate worker processes/environments may be used for incompatible dependencies, exchanging these records through files. The initial application remains a local Python CLI with OpenCV decoding, NumPy features and Plotly/HTML reporting.

## Alignment, corrections and feedback variants

| ID | Implementation | Controlled comparison |
| --- | --- | --- |
| A0 | Linear resampling onto repetition progress | Alignment baseline, retaining original duration. |
| A1 | `tslearn.metrics.dtw_path`, Sakoe-Chiba constraint | Change only alignment; freeze feature scaling and radius on development data. |
| C0 | Deterministic knee-flexion deviation rule | Initial candidate generator shared by B1/B2. |
| C1 | Later numerical search, e.g. SciPy constrained optimization | Search for a small change reducing a defined discrepancy; keep the body model fixed. |
| F0 | Deterministic text templates and evidence-linked plots | Same wording rules for all primary variants. |

[DTW implementation](https://tslearn.readthedocs.io/en/stable/gen_modules/metrics/tslearn.metrics.dtw_path.html). C1 is an integration proposal, not a pretrained correction model. Its objective, weights and feasible set must be specified before implementation. Soft-DTW, CasADi and learned corrections from the original concept remain separate later experiments rather than simultaneous changes to B2.

For B2, validate the same candidate set as B1. A knee adjustment can change other segment positions; record those effects. Add foot-contact or trajectory-continuity checks only with explicit definitions and observable inputs. Report unsupported checks as not evaluated. Keep ranking fixed in the primary B1/B2 comparison; test reranking separately.

## Component experiments and complete-pipeline experiments

| Experiment | Change | Hold fixed | Evidence |
| --- | --- | --- | --- |
| E1 | P1 versus P2 | Cases, reference point definitions and evaluation transforms | 2D/3D landmark errors, shared-angle error, missingness and runtime. |
| E2 | K1 versus K2 | Cached observations, common landmark subset, scaling policy, IK settings where comparable | Reconstruction errors, coverage, constraint behavior and runtime. |
| E3 | A0 versus A1 | Pose route, body-model variant, features and correction rule | Paths, phase correspondence, generated candidates. |
| E4 | B0, B1, B2 | Pose route, selected body model for B1/B2, criteria, alignment and presentation | Effect of reconstruction, then additional candidate validation. |
| E5 | Complete combinations of P1/P2 and K1/K2 | Frozen dataset protocol, A and C settings | End-to-end quality proxies, coverage, latency and interactions. |

Run component checks on development cases as their inputs become available; establish one working video-to-report pipeline with K1. Compare K2 against cached observations, then freeze the primary alignment before the final E4 comparisons. E5 uses two B0 configurations, one per pose route, and eight B1/B2 configurations, one per pose/model/biomechanics combination: ten unique configurations. Do not duplicate B0 for each unused model. Differences between two complete pipelines do not by themselves isolate the cause of improvement.

The [sample protocol](data.md) reserves participant 4 for development and participant 5 for the held-out check. Keep all views of each person together. Freeze all selection rules and tuning before held-out comparisons. Input-only person calibration is allowed under that frozen rule; reference motion-capture trajectories must not silently provide calibration or missing coordinates to a video-only run. Any such diagnostic uses a separately labeled configuration.

Report 3D point errors only after documenting joint semantics, scale and allowed alignment. If metric scale remains unresolved, report normalized errors and angular features rather than millimeter accuracy. Keep similarity-aligned results separate. Report angle errors, IK residuals and excluded cases independently; small fitting residuals do not prove anatomical accuracy. Compare correction coverage and direction changes, and distinguish model admissibility from correctness. The current labels describe whole repetitions and cannot validate individual suggestions. Two participants support a feasibility study, not broad superiority claims.

## Execution order and decision gates

The first 20 S2 steps describe one complete pipeline. S2.21 through S2.26 cover the second pose route, second existing model, component comparisons and the complete matrix. Their feasibility checks can run early according to the updated dependency graph and [autonomy rules](development/autonomous-execution.md). All implementations use the same record contracts. Each candidate progresses through `documented`, `assets acquired`, `smoke test passed`, `adapter verified`, and `compared`; initially all are only `documented`.

Before promotion, record the source and actual asset hash, applicable usage terms, environment, minimal command, output and measured runtime. Never substitute a different model silently. A missing checkpoint or failed installation is a recorded blocker for that candidate. A comparison row without a successful run remains unavailable.

Consider a custom model only after documenting a limitation of existing models, the proposed change and how to test it against the best working baseline. Keep recent integrated approaches from the [literature review](literature-review.md) as a later comparison track with their own input and calibration requirements.

Coach-provided descriptions and diffusion-based stick-figure correction animations are recorded separately as [possible extensions beyond the MVP](future-extensions.md).
