# Computer Vision–Based Human Pose Estimation with Biomechanical Modeling and Explainable Feedback

*Master’s thesis proposal*

## Abstract

This thesis focuses on analyzing human movement from video recordings and generating feedback on how to correct exercise performance. Estimating the positions of body keypoints alone cannot explain why a correction is recommended or ensure that it respects anatomical constraints.

The aim is to determine to what extent a human biomechanical model affects the quality and explainability of movement correction feedback. The work is motivated by the need for clear feedback based on measurable criteria, both for people performing exercises and for specialists assessing their performance.

The proposed system will compare a user’s recording with a reference recording. The scope includes 2D and 3D pose estimation, reconstruction of joint configurations, temporal alignment, and the generation, explanation, and visualization of corrections. The prototype will combine YOLO26 Pose and MotionBERT with a biomechanical model, inverse kinematics, and dynamic time warping (DTW). Corrections will be generated using kinematic differences and numerical optimization, then checked against the model’s constraints. Each explanation will link the proposed change to the detected deviation and its predicted effect on the movement parameters being assessed.

The experiment will compare a variant without a biomechanical model with one that includes biomechanical reconstruction and validation. The evaluation will measure kinematic errors, the frequency of constraint violations, the appropriateness of corrections, and how faithfully explanations reflect the system’s behavior. No empirical results are available at the proposal stage. The expected outcomes are a prototype and a quantitative assessment of how the biomechanical model affects the generated feedback. The intended contribution is a method that gives each proposed correction a measurable rationale and checks it against the constraints of a human body model.

## Research question

**To what extent does using a human biomechanical model affect the quality and explainability of movement correction feedback generated from video recordings?**

## System workflow

The system will accept two independent recordings of the same exercise: the user’s performance and a reference performance. After reconstructing both movements and aligning them in time, it will identify the most significant differences and present the proposed corrections in text and visual form.

![A user video and a reference video enter the movement analysis system, which outputs illustrated correction suggestions.](koncepcja-pracy/images/dzialanie.png)

*Figure 1. Proposed workflow, from comparing two recordings to producing structured feedback. Source: illustration supplied by the author of the proposal. The original labels are in Polish.*

The two example messages in the illustration are: (1) “Straighten your torso and avoid leaning too far back”; and (2) “Move your front foot forward to reduce knee flexion.”

### Reading the workflow

- **Input:** The recordings may differ in speed, duration, viewing angle, and the body proportions of the people performing the exercise.
- **Processing:** Reconstruct each movement separately, express both in a common representation, and align corresponding phases of the exercise.
- **Output:** A short list of prioritized corrections, each specifying the body part, movement phase, direction of change, and rationale.

### Example feedback structure

*Movement phase:* Bottom position of the lunge. *Observation:* The torso leans farther back than in the aligned reference. *Suggestion:* Reduce the backward lean. *Rationale:* The change reduces the measured angular difference while respecting the specified joint constraints. *Visualization:* Highlight the relevant body segment and compare the movement before and after the correction.

> The illustration shows the intended interface. Its example messages have yet to be evaluated. Similarity to a reference performance alone does not establish whether an exercise was performed correctly.

## System architecture

The same modules will process the two recordings separately in stages 2 and 3. The core variant defines the planned implementation; the extended components are optional. [Figure 2](#architecture-diagram) shows the complete architecture.

### 1. Data input

- **Data:** A reference recording and a recording of the user performing the same type of exercise.
- **Preparation:** Select the person to analyze, check the frame rate, identify individual repetitions, and flag missing or low-confidence observations.
- **Output:** Two frame sequences with timestamps and an identifier for the person being analyzed.

### 2. 2D and 3D pose estimation

- **YOLO26 Pose:** Detect 2D body keypoints and assign confidence scores. Standard models use the 17 COCO keypoints [1].
- **MotionBERT:** Reconstruct a sequence of 3D poses from 2D observations [2]. Integration requires an explicit mapping between keypoint layouts, normalization, and handling of missing observations.
- **Output:** 3D keypoint trajectories for both recordings. Coordinate systems, orientation, scale, and joint definitions must be consistent before comparison.

### 3. Biomechanical reconstruction

- **Body model:** Body segments, proportions, degrees of freedom, and joint ranges of motion. Anthropometric parameters will be fitted separately for each person.
- **Core variant:** Use OpenSim Inverse Kinematics to estimate generalized coordinates, including joint angles [3, 4]. Estimated 3D keypoints must be mapped to corresponding points on the model, and fitting error weights must be selected.
- **Extended variant:** Use a custom inverse kinematics (IK) solver with joint constraints, observation weights based on confidence, and temporal regularization.
- **Output and reuse of R1:** Joint configuration trajectories, a calibrated body model, and a solver configuration. The same component will be reused to validate candidate corrections.

### 4. Motion alignment

- **Method:** Use DTW or Soft-DTW [5] to match corresponding movement phases even when the two people move at different speeds.
- **Representation:** Use comparable joint angles and normalized movement features. Establish the anatomical keypoint mapping before temporal alignment.
- **Output:** A mapping between times in the user and reference recordings. Constrain the alignment path to avoid masking important performance errors.

### 5. Correction engine

- **Discrepancy analysis:** Identify differences in trajectories, angles, and joint configurations, and determine which movement phases they occur in.
- **Core variant:** Generate candidates from movement differences using IK and numerical optimization. Seek small adjustments that reduce selected discrepancies.
- **Extended variant:** Use a graph builder to represent joints and their connections over time, and a spatiotemporal graph neural network (ST-GNN) to predict corrections. ST-GCN architectures inform the movement representation [6]; correction prediction will require a dedicated training objective and supervision data.
- **Biomechanical validation:** Reuse R1 from stage 3 with the user’s fitted parameters. Reject or adjust candidates that violate joint ranges of motion, the model’s structural constraints, or the assumed contact conditions.
- **Reranking:** Evaluate candidates using multiple criteria: reduction in the discrepancy from the reference, magnitude of the adjustment, smoothness, uncertainty, and compliance with constraints. Planned tools include SciPy or CasADi [7, 8].
- **Refinement in the extended variant:** Further optimize the candidates proposed by the network, then validate them again.
- **Impact analysis:** Compare evaluation criteria before and after each correction and assess the effect of omitting that correction. Evaluate joint effects when corrections are interdependent.
- **Output:** A ranked list of corrections with their timing, predicted change in quality metrics, validation status, and confidence.

### 6. Explainable feedback engine

- **Fact extraction:** Identify the body part, exercise phase, detected discrepancy, direction and magnitude of the proposed change, and its predicted effect.
- **Prioritization:** Present a small number of the most important changes and omit conflicting or low-confidence suggestions.
- **Feedback formulation:** Generate structured messages from computed results. An optional large language model (LLM) may improve the wording while preserving the underlying facts.
- **Visualization:** Compare the original and corrected movements, highlighting the joints involved and the direction of each change. MotionFix [9] will be considered as a reference or optional component for 3D motion editing. Visualization and biomechanical validation will be handled separately.
- **Explainability:** Trace each recommendation to a detected discrepancy, an optimization criterion, and a check against the model’s constraints.

> The proposed validation checks kinematic consistency and compliance with the specified constraints. Inverse kinematics alone does not estimate joint loads or establish the clinical appropriateness of a correction.

## Planned dataset: REHAB24-6

The study will use *REHAB24-6: A multi-modal dataset of physical rehabilitation exercises*, available on Zenodo [10] and described in a publication evaluating pose estimation methods [11]. The dataset allows video-based reconstructions to be compared with reference motion measurements.

| Feature | Description from the dataset documentation [10] |
| --- | --- |
| Participants | 10 people: 6 men and 4 women, aged 25–50. |
| Exercises | 6 types: arm abduction, V–W arm movements, push-ups with hands supported on a table, leg abduction, lunges, and squats. |
| Recordings | 65 recording sessions; 184,825 frames at 30 fps; RGB video from two cameras. |
| Reference data | 3D positions of 41 markers and 26 joints, together with their 2D projections. |
| Annotations | 1,072 repetitions with start and end times, a binary correctness label, direction of movement, and lighting conditions. |
| Equipment | 2 RGB cameras and 16 synchronized motion capture cameras. |
| Access | Version v1, August 28, 2024; DOI: [10.5281/zenodo.13305826](https://doi.org/10.5281/zenodo.13305826). |

*Table 1. Characteristics of the planned dataset.*

### Planned use

- **Video input:** The main experiment will use a single RGB view. The second camera will make it possible to assess the effect of viewing angle separately.
- **Reference measurements:** Use 3D trajectories to measure estimation errors. Define a common representation for keypoints and angles before comparing them with estimates from YOLO26, MotionBERT, and IK.
- **Reference selection:** Use correctly performed repetitions of the same exercise as candidate references. Determine the reference selection and body proportion normalization rules using training or validation data.
- **Data split:** Use leave-one-subject-out (LOSO) cross-validation. Keep all views and repetitions from each participant in the same split.

### Limitations and additional annotations

Binary correctness labels do not specify the direction or magnitude of a needed correction. An expert will annotate a subset for feedback evaluation, identifying the location of each error, the appropriate change, and its priority. Algorithmically aligned movement pairs may provide weak supervision for the ST-GNN, but independent evaluation will still be needed. The small number of participants limits how widely the results can be generalized.

> The authors make the dataset available for noncommercial research by academic or nonprofit organizations and require citation of the specified publication [10].

## Evaluation plan and expected contribution

### Comparative experiment

The experiment will assess the effect of biomechanical modeling while keeping the inputs, pose estimators, reference selection rules, and temporal alignment procedure the same. The planned ablation variants are:

1. **B0: No biomechanical model.** Compare normalized trajectories and geometrically calculated angles. Generate corrections without IK or body model constraints.
2. **B1: Reconstruction with a biomechanical model.** Replace the geometric representation with joint configurations obtained from the model and IK. Skip the additional validation of candidate corrections.
3. **B2: Full core variant.** Apply IK reconstruction, candidate validation, reranking, and correction impact analysis.
4. **B3: Optional extended variant.** Use the ST-GNN to generate candidates, then apply the same validation and optimization as in B2.

Comparing B0 with B1 and B1 with B2 will help isolate the effects of reconstruction and validation, respectively. To assess presentation, the study will use the same corrections and compare a message stating the proposed change with one that also provides a measurable rationale.

### Evaluation criteria

- **Reconstruction:** Mean per-joint position error (MPJPE) for the joints shared by the representations, using a common coordinate system and scale, and errors in selected joint angles. Report results after an additional similarity alignment separately.
- **Compliance with the model:** Percentage of frames and corrections that violate predefined ranges of motion, variability in segment lengths, and trajectory smoothness.
- **Appropriateness of corrections:** Agreement with expert judgments about body part, phase, direction, and priority. Reduction in selected discrepancies will be reported as a separate metric.
- **Explainability:** Clarity and usefulness as judged by recipients, and faithfulness as assessed by linking the explanation to the computed features and the correction’s predicted effect.
- **Computational cost and coverage:** Processing time and the proportion of cases in which the system withholds a recommendation because of low confidence.

### Reporting

Report results separately by exercise, participant, and camera view. Exclude the test participant’s data from hyperparameter selection. Estimate uncertainty in the differences between variants while accounting for the grouping of observations by participant. Establishing whether higher similarity scores translate into better exercise performance would require a study with users.

### Expected outcomes

The expected outcomes are a prototype, a comparative evaluation procedure, and an assessment of which biomechanical components, if any, improve the appropriateness and rationale of the corrections. The direction and magnitude of the effect remain open questions.

## Architecture diagram

![Six stages of the movement analysis system, from video input to explainable feedback, with a shared biomechanical model and inverse kinematics solver.](koncepcja-pracy/images/architektura.png)

*Figure 2. System architecture, including the core variant, optional extensions, and the shared R1 component for reconstruction and validation. Source: illustration supplied by the author of the proposal. The original labels are in Polish.*

The solid arrows show data flow, the dashed arrows indicate the extended variant, and the dotted arrows indicate reuse of R1. The six stages are data input, pose estimation, biomechanical reconstruction, motion alignment, correction generation, and explainable feedback. See [System architecture](#system-architecture) for the English description of each component and the two variants.

> Reusing R1 means using the same body model definition, constraint definitions, and solver, with anthropometric parameters fitted to each person.

## References

1. Ultralytics. *Pose Estimation with Ultralytics YOLO*. Documentation for YOLO26 Pose models. <https://docs.ultralytics.com/tasks/pose/>. Accessed October 25, 2026.
2. Zhu W., Ma X., Liu Z., Liu L., Wu W., Wang Y. *MotionBERT: A Unified Perspective on Learning Human Motion Representations*. Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 2023. Project website: <https://motionbert.github.io/>.
3. Seth A., Hicks J.L., Uchida T.K., et al. *OpenSim: Simulating musculoskeletal dynamics and neuromuscular control to study human and animal movement*. PLOS Computational Biology, 14(7), e1006223, 2018. <https://doi.org/10.1371/journal.pcbi.1006223>.
4. Hicks J. *How Inverse Kinematics Works*. OpenSim Documentation, 2018. <https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090047>. Accessed October 25, 2026.
5. Cuturi M., Blondel M. *Soft-DTW: a Differentiable Loss Function for Time-Series*. Proceedings of the 34th International Conference on Machine Learning, PMLR 70, pp. 894–903, 2017. <https://proceedings.mlr.press/v70/cuturi17a.html>.
6. Yan S., Xiong Y., Lin D. *Spatial Temporal Graph Convolutional Networks for Skeleton-Based Action Recognition*. Proceedings of the AAAI Conference on Artificial Intelligence, 32(1), 2018. <https://doi.org/10.1609/aaai.v32i1.12328>.
7. Virtanen P., Gommers R., Oliphant T.E., et al. *SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python*. Nature Methods, 17, pp. 261–272, 2020. <https://doi.org/10.1038/s41592-019-0686-2>.
8. Andersson J.A.E., Gillis J., Horn G., Rawlings J.B., Diehl M. *CasADi – A software framework for nonlinear optimization and optimal control*. Mathematical Programming Computation, 11(1), pp. 1–36, 2019. <https://doi.org/10.1007/s12532-018-0139-4>.
9. Athanasiou N., Cseke A., Diomataris M., Black M.J., Varol G. *MotionFix: Text-Driven 3D Human Motion Editing*. SIGGRAPH Asia 2024 Conference Papers, 2024. Project website: <https://motionfix.is.tue.mpg.de/>.
10. Černek A., Sedmidubsky J., Budikova P., Jánošová M., Katzer L., Procházka M. *REHAB24-6: A multi-modal dataset of physical rehabilitation exercises*. Dataset, version v1, Zenodo, 2024. <https://doi.org/10.5281/zenodo.13305826>.
11. Černek A., Sedmidubsky J., Budikova P. *REHAB24-6: Physical Therapy Dataset for Analyzing Pose Estimation Methods*. In: *Similarity Search and Applications. SISAP 2024*, Lecture Notes in Computer Science, vol. 15268, pp. 18–33, Springer, 2025 (published online October 25, 2024). <https://doi.org/10.1007/978-3-031-75823-2_2>.

## Abstract breakdown

### 1. Context and problem

The thesis concerns video-based analysis of human movement and assessment of exercise performance. Estimating body keypoints alone leaves two questions unanswered: why a correction is appropriate and whether it respects anatomical constraints.

### 2. Aim

The aim is to determine how much a human biomechanical model affects the quality and explainability of movement correction feedback.

### 3. Motivation

People performing exercises and specialists assessing them need clear feedback grounded in measurable criteria.

### 4. Scope

The work compares the user and reference recordings through 2D and 3D pose estimation, joint configuration reconstruction, and temporal alignment. It also covers generating, explaining, and visualizing corrections.

### 5. Method

The planned prototype combines YOLO26 Pose, MotionBERT, a biomechanical model, inverse kinematics, DTW, and numerical optimization. The experiment compares a variant without the biomechanical model with one that uses it for reconstruction and validation.

### 6. Research material

The study will analyze recordings of user and reference exercise performances, as well as movement parameters reconstructed from those recordings. The proposal specifies REHAB24-6 as the planned dataset; the abstract does not name it.

### 7. Results

No empirical results are available at the proposal stage. The expected outputs are a prototype and a quantitative assessment of the model’s effect on kinematic errors, constraint violations, correction appropriateness, and the faithfulness of explanations.

### 8. Conclusion or contribution

The intended contribution is a method that provides a measurable rationale for proposed movement corrections and checks them against human body model constraints. The experiment will establish whether and to what extent the biomechanical model improves the quality and explainability of the feedback.
