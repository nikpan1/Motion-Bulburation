# AI Information Log

This log records key project findings shared by AI with the user.

## [2026-11-13 22:49] Initial setup findings

- The LaTeX sample compiled in two pdfLaTeX passes, and the default `latexmk` workflow requires Perl.
- The citation check caught missing and duplicate keys, an incorrect publication year, and a claim contradicted by its source.

## [2026-11-13 23:19] Project introduction

- The proposed README introduction defines Motion-Bulbulation as a research prototype that compares exercise videos and evaluates how biomechanical modeling affects the quality and explainability of corrective feedback.
- The evaluation needs to distinguish differences that warrant a correction from acceptable variation between people performing the same exercise.

## [2026-11-14 11:34] Corrective feedback evaluation

- The proposed study distinguishes correction appropriateness, faithfulness to the system's analysis, and comprehensibility for the intended reader.

## [2026-11-14 11:45] Expert evaluation

- The current study design uses expert ratings of correction appropriateness and feedback clarity and checks explanation faithfulness against the system's analysis.

## [2026-11-14 11:54] Scope of explainability

- The NIST report informs whether an explanation faithfully conveys the basis for a recommendation, while experts separately assess feedback clarity.

## [2026-11-14 12:25] Architecture and literature findings

- The proposed comparison isolates biomechanical reconstruction and correction validation through three analysis variants.
- The preliminary review includes recent monocular biomechanics preprints and actionable feedback methods while leaving the novelty of the exact research comparison open.

## [2026-11-14 12:35] REHAB24-6 starting data

- The local sample contains two participants, four videos, and 40 repetitions with 27 correct and 13 incorrect labels, occupying approximately 133 MB.

## [2026-11-14 13:10] Biomechanical model clarification

- The proposed S2 biomechanical layer is an unspecified custom kinematic model fitted with SciPy, while the OpenSim Rajagopal model is a concrete alternative requiring adaptation and evaluation.

## [2026-11-14 13:22] Existing-model comparison strategy

- The author chose existing pose and biomechanical models as the initial experimental basis, with custom kinematics deferred until comparisons reveal a concrete need.
- The authorized LaTeX review confirmed that the original concept already used OpenSim IK and reused its person-specific model for correction validation.
- The planned comparison separates pose routes, biomechanical models and complete pipelines while retaining common feature definitions and independent evaluation targets.

## [2026-11-14 13:35] Extensions deferred beyond the MVP

- The author proposed adding descriptive coach instructions to reference videos and exploring diffusion-based stick-figure visualizations of corrections, with detailed investigation deferred.

## [2026-11-14 13:45] Unattended execution readiness

- The S2 audit found no planned requirement for author recordings or expert participation, but asset access, data interpretation, model integration and mandatory workflow approvals can still block completion.
- Local inspection found no active AI-DLC workflow, a default Python 3.14.8 interpreter, an RTX 4070 Ti SUPER with approximately 16 GiB VRAM and approximately 41 GiB free disk.
- Autonomous Construction does not itself remove all AI-DLC human checkpoints, so uninterrupted execution remains unverified until an actual startup readiness check.

## [2026-11-14 14:11] Autonomous startup refusal

- AI-DLC refused plan selection without a subsequent human answer despite the author's explicit autonomous-work instruction, while its diagnostic reported zero problems and one advisory instruction-block warning.

## [2026-11-14 14:37] Reference data limitations

- All sample files pass integrity checks, but PM_038 has one fewer video frame than reference samples and stored 3D units and indexing remain unresolved.

## [2026-11-14 15:13] Native biomechanical model behavior

- OpenSim loads the existing Rajagopal model with coupled patellar coordinates and angle-dependent knee translations, so rigid body geometry does not imply constant distances between every chosen joint center.

## [2026-11-14 15:39] MotionBERT coordinate-scale preflight

- Official wild-inference code exports normalized or image-scaled coordinates, so the later P2 adapter must preserve native scale and cannot label those outputs as meters without a justified conversion.

## [2026-11-14 16:04] Candidate validation scope

- Both development candidates satisfy checked joint constraints, but isolated knee adjustments displace model landmarks by up to about 0.182 m, so ground contact and combined application remain unvalidated.

## [2026-11-14 16:46] Batch reconstruction coverage

- A real development case retains geometric feedback while reconstructed comparisons are unavailable because no jointly valid feature observations remain.

## [2026-11-14 17:02] Alternative component availability

- Required alternative pose and body-model assets are available locally with checksums, and the isolated PyTorch environment successfully executes GPU operations.

## [2026-11-14 17:05] Development-wide correction side effects

- Full development aggregation found a model-accepted correction moving the left ankle by about 0.315 native meters, reinforcing the need to evaluate ground contact before claiming practical correction quality.

## [2026-11-14 17:36] Alternative body model structure

- The second native OpenSim model loads with the same body, coordinate and coupling counts but changes several movement ranges and knee observation offsets.

## [2026-11-14 17:47] Nonmetric biomechanical feasibility

- A separate input-only normalized P2 probe fitted all frames of one development pair with both body models, while primary metric calibration remains unavailable and some exploratory corrections fail the unchanged numerical realization tolerance.

## [2026-11-14 17:52] Pose-route agreement

- Both pose routes produced development outputs, with approximately 8.5 degrees of performance-macro knee-angle disagreement on their common valid observations; this measures agreement rather than accuracy.

## [2026-11-14 18:08] Body-model comparison outcome

- The second body model produces two fewer development candidates because its selected phase intersects missing observations, while both models accept every candidate that reaches their declared validation checks.

## [2026-11-14 18:27] Final experiment protocol

- The full matrix protocol was frozen before held-out inference, with separate person models and explicitly nonmetric diagnostics that do not replace missing physical calibration.

## [2026-11-14 19:15] Full matrix findings

- Every requested case and variant has an outcome; primary P2 metric reconstruction remains unavailable, while normalized diagnostics execute and their development filters reflect numerical assembly checks rather than demonstrated correction quality.

## [2026-11-14 19:42] Replayable debugging interface

- The interactive viewer exposes all 67 saved comparisons and their intermediate representations, while keeping missing metric calibration and corrections limited to recorded evaluation frames explicit.

## [2026-11-14 20:21] Alignment and feedback architecture

- The displayed matrix uses linear normalized-time alignment, five-frame knee-deviation rules, bounded native-model correction validation and deterministic bilingual feedback templates.

## [2026-11-14 20:41] Intended role of biomechanics

- The author clarified that the biomechanical model should primarily turn point trajectories into interpretable movement parameters and relationships that support correction generation and explanations, rather than only validate previously generated corrections.

## [2026-11-14 21:00] S3 planning boundaries

- The proposed S3 plan preserves original motion timing and S2 evidence, separates temporal alignment from model-guided generation in controlled comparisons, and treats parameter observability and previously inspected evaluation data explicitly.

## [2026-11-14 21:09] Body geometry for presentation

- Local OpenSim models reference bone meshes that may support solid body replay, with simplified display geometry driven by the same model transforms as the planned fallback.

## [2026-11-14 21:45] S3 development findings

- The frozen S3 DTW policy reduced synthetic varying-tempo error from 7.59 to 0.45 grid samples at p95 and admitted one of 33 P4 video pairs.
- With linear alignment, the model-guided generator selected changes in 29 P4 cases and the five-frame rule selected changes in two cases under the frozen checks.
- The compatibility run retained normalized P2 units, and the S3 evaluation verified 3,764 links from explanation claims to evidence.
- Both the controlled comparison and the spatial demonstration describe modeled effects, while independent feedback quality remains unevaluated.

## [2026-11-14 22:16] S3 explanation and replay findings

- Both original demonstration clips decode at 30 frames per second, and phase synchronization changed the apparent playback speed.
- The P4 content audit passed 13,422 checks on regenerated bilingual explanations, while the qualitative review surfaced sensitivity to alignment and pose estimation.
- The replacement demonstration compares distinct repetitions with 90 and 71 native model frames, including observation-constrained arm motion.

## [2026-11-14 22:29] Movement cue example

- The demonstration cue for PM_038-r018-c18 uses 31 matched query frames and selects a gradual 12-degree reduction of the left knee coordinate from 43 alternatives, with the modeled mean angle changing from 77.7 to 66.3 degrees against a 49.4-degree reference mean.

## [2026-11-14 22:36] Explanation quality baseline

- The current replay lists three selected cues alongside seven alternatives for the main demonstration, and its evidence audit does not establish user comprehension.
- The same video pair has no usable DTW match, while the separate P2/K2 result prioritizes the other knee.

## [2026-11-14 23:45] Descriptive feedback and diffusion research

- FormCoach provides examples of short expert instructions for paired exercise recordings, and the CSSFL reference remains unidentified.
- The public DNO implementation provides pretrained MDM weights and supports editing selected joints and frames, while the saved squat motion requires conversion to the expected HumanML3D representation.

## [2026-11-15 00:24] MDM and MotionBERT roles in S5

- DNO adds joint targets at selected frames to an MDM diffusion model, while MotionBERT already supplies normalized 3D pose estimates in the P2 route.

## [2026-11-15 00:59] Feedback review and diffusion results

- Nine demonstration conditions from four recording pairs produced five cues, three unavailable alignments and one completed comparison without a qualifying interval.
- The same recording produced cues for different knees under P1/K1 and P2/K2, and the revised rising cue describes keeping the knee slightly more bent during the matched part of the movement.
- The DNO conversion changed the left-knee angle by up to 6.98 degrees before editing against a two-degree limit, so the demonstration uses the verified OpenSim effect.
- The local qualitative review used real footage, and the participant pilot and independent squat review remain open.

## [2026-11-15 09:42] Pose stability and phase replay

- Motion Lab defaults to source tempo, and in the main P1/K1 pair the saved linear map reaches the reference about 85 ms after its modeled knee-flexion peak while DTW is withheld.
- The proposed experiment separates confidence-weighted pose stabilization from constrained phase matching and uses the verified time map for synchronized replay.

## [2026-11-15 10:20] Stabilized replay measurements

- The browser stops the main recording pair near the bottom at 1.80 s in the attempt and 1.20 s in the reference.
- Phase DTW reduced the main pair's modeled peak timing error from 209 ms to 8 ms on the same stabilized input.
- On a retimed copy of a real squat, phase DTW reduced p95 time error from 506 ms to 75 ms after re-estimating pose.
- Across the four MediaPipe attempts, stabilization reduced median 2D frame-to-frame second differences by 74 to 77% on comparable observations.

## [2026-11-15 10:35] Stabilized squat diffusion check

- The stabilized squat still exceeded the diffusion conversion limits, with 3.99 cm of p95 landmark displacement and a 4.91-degree peak error at the selected knee after refitting.
- Motion Lab now reports the conversion outcome for the screened proposal and replays the separate diffusion test on a jump.

## [2026-11-15 17:57] Concept revision workspace

- The author authorized work in papers/new-concept for this session and selected it as the main workspace for revising the thesis concept using lessons from the pilot.


## [2026-11-15 18:09] Correction engine interpretation

- The original concept leaves the correction objective unspecified, while the pilot model search enumerates bounded joint changes and ranks their modeled effects by reference error, change size, change rate, and deterioration of monitored parameters.
- A lower correction objective demonstrates improvement against declared model criteria, not independently established exercise correctness.


## [2026-11-15 18:10] ST-GNN correction proposal design

- A proposed ST-GNN extension would predict joint-change trajectories from paired motion graphs and retain model validation, while the cited ST-GCN supplies an action-recognition architecture rather than a trained correction generator.
- Training a correction predictor requires correction targets or an explicit optimization objective; binary correctness labels alone do not specify joint-level changes.


## [2026-11-15 18:20] Revised concept scope

- The concept now distinguishes basic and extended module variants from optional text input, MDM visualization, and LLM wording, with biomechanical validation reusing the model from stage 4.
- PoseMamba-L retains a 2D detector upstream, and improved precision is an experimental objective rather than an assumed result.


## [2026-11-15 18:25] Concept presentation preference

- The author prefers separate lines for subpoints and an architecture diagram resembling the original detailed panel design, prioritizing readability over the lowest possible page count.


## [2026-11-15 18:34] Thesis abstract scope

- The thesis concept centers on evaluating the effect of biomechanical reconstruction and correction validation on recommendation quality and explainability, with experimental results still pending.


## [2026-11-15 18:37] Abstract writing assessment

- Polish university guidance expects a completed thesis abstract to report methods, results, and conclusions, while the current concept supports a prospective abstract whose final length and format depend on faculty requirements.


## [2026-11-27 21:13] Architecture and evaluation findings

- Proposed modular kinematic reconstruction and constrained correction optimization as architecture B, with geometric control A and conditional sequence-optimization C and learned-generator D alternatives.
- Distinguished reference similarity, task correctness, model feasibility and clinical safety, and designed separate evaluations of reconstruction, correction selection, explanation fidelity and abstention.
- Identified OpenCap Monocular as related reconstruction work and focused the planned contribution on correction selection, faithful explanations and independent evaluation.
- Prepared defense slides with explicit placeholders for experimental results, demonstration and final conclusions without relying on the repository POC.

## [2026-11-27 21:36] Reference movement and optional task description

- The author defines the primary goal as approaching a reference recording assumed to show a correct performance, while accounting for the meaning of the exercise.
- The architecture should support an optional verbal or structured movement description that influences correction proposals.
- Proposed translating the optional description into validated task features, priorities and constraints used during comparison, candidate generation and ranking, while retaining a reference-only operating mode.

## [2026-11-27 21:51] Required architecture boundaries and product stages

- The author requires an optional descriptive input and an extension point for optional diffusion-based output visualization.
- The architecture must support controlled evaluation with and without a biomechanical model.
- The author proposes a basic MVP requiring little model training and an extended architecture supporting a complete product.
- Proposed treating biomechanical involvement and product maturity as separate dimensions, with shared inputs, evaluation protocols and output contracts across experimental variants.
- Proposed keeping diffusion visualization downstream of validated corrections so presentation changes do not redefine the correction being evaluated.

## [2026-11-27 23:39] Refined correction architecture and evaluation

- The final design freezes numerical reference features and temporal correspondence across the geometric and model-assisted comparisons, reconstructing only the user in the primary ablation.
- The proposed MVP uses explicit sagittal squat and frontal right-arm profiles embedded in 3D, with engineering search bounds distinguished from validated anatomical or individual limits.
- MotionBERT's documented inference frontend uses AlphaPose Halpe landmarks, so the proposed COCO adapter requires qualification rather than assumed compatibility.
- Recommendation precision is evaluated at attainable common coverage with explicit zero-output handling, independently of internal reference-distance reduction.
- The final literature review includes closely related feedback systems and does not claim that corrective feedback or monocular biomechanical reconstruction is unprecedented.


## [2026-11-28 08:14] Polish thesis concept packages

- The final Polish package contains a 36-page integrated manuscript, a 17-page architecture document with eight diagrams, a two-page introduction and a 24-slide defense presentation.
- Polish files are available under papers/new-concept-final/pl and papers/new-concept-updated/pl, with the English originals preserved.


## [2026-11-28 08:46] Author-directed bilingual editorial revision

- The author reviews the Polish manuscript and requires every substantive revision to be applied to both Polish and English versions.
- The abstract must foreground biomechanics and explainability, omit optional extensions and document-status commentary, and refer to dataset samples rather than recruited participants.
- The study will use recordings from existing datasets without collecting a new video dataset.
- The introduction must cover motivation, the correction problem, the exact research question, scope and evaluation methods, and the planned thesis structure.
- The architecture description should retain diagrams and concrete algorithms while avoiding lengthy prose and premature solver equations.


## [2026-11-28 09:04] Guide-informed abstract and introduction

- The author requested abstract and introduction revisions informed by https://www.thephdpeople.com/writing-your-phd/how-to-write-a-phd-abstract/.
- The writing guide emphasizes a self-contained problem, research rationale, methods, findings and contribution, while its linked introduction guide recommends stating the research purpose early and limiting implementation detail.
- Measured findings and empirical conclusions remain necessary for the eventual completed-thesis abstract and cannot be inferred from the current research design.


## [2026-11-28 09:14] Full correction pipeline clarification

- The author requires the variant without biomechanics to perform a complete movement-analysis, correction-generation and explanation process, with biomechanics providing additional support in the comparison variant.


## [2026-11-28 10:19] Architecture comparison clarification

- The current architecture gives the geometric variant a feature-target generator and the biomechanical variant local trajectory optimisation, so their main comparison measures the combined pipeline change rather than the isolated contribution of biomechanics.
- The latest abstract-only revision did not redesign the correction backend; a stronger shared correction engine remains a design point for discussion under the author's full-baseline requirement.

## [2026-12-13 11:58] Research focus

- The study compares the quality and explainability of corrections generated with and without a biomechanical model on the same video pairs.

## [2026-12-13 12:01] Reference video sources

- Users can choose a reference recording provided by the platform or their physiotherapist.

## [2026-12-13 21:31] Exercise comparison outcomes

- The application distinguishes a suggested correction, no need for a correction within the assessed scope and insufficient evidence to assess the movement.

## [2026-12-13 21:32] Feedback language

- The author wants feedback to sound like a coach speaking directly to the person exercising, without technical references to a movement template.


## [2026-12-21 00:21] Earlier thesis history

- The original ai-concept-masters commits are reachable from master with their identities preserved and no project file changes from the merge.
- The phd workspace has no Git metadata at its root or in the inspected subdirectories, so importing its original commits requires another history source.
- The history merge extends master and can be published with a normal push.

## [2026-12-21 00:25] Reconstructed first thesis attempt

- At the author's request, the phd snapshot is represented by twenty explicitly synthetic commits with assigned dates from May through July 2026 and randomized times.
- The archive preserves eighty-seven source files while excluding ignored generated files and tool session data.
- Both earlier attempts are reachable from master, and the original ai-concept-masters commits remain unchanged.
