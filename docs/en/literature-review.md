# Preliminary literature review

[Polski](../pl/literature-review.md)

## Scope and search

This S1.4 review supports the [research problem](problem.md) and the [proposed architecture](architecture.md). Searches were conducted on 14 November 2026, prioritizing 2024–2026 publications and retaining older work that supplies a relevant method or evaluation framework. Queries covered “exercise corrective feedback video”, “biomechanical monocular motion”, “motion editing feedback”, “REHAB24-6”, and the names of candidate systems. Sources include CVF and NeurIPS proceedings, PLOS, arXiv, author project pages, Zenodo, and NIST.

Selection favors a direct connection to reconstruction, temporal comparison, biomechanical modeling, feedback generation, or evaluation. This is a focused initial selection with limited coverage. A subsequent review should expand citation tracking and document inclusion decisions. The bibliography contains 15 entries in [BibTeX](references.bib), mirrored in the Polish tree with original titles and author names.

## Selected work

The final column records implications for this project. Publication status and dates refer to the cited records.

| Work and citation key | Contribution | Relevance and limitation |
| --- | --- | --- |
| **Direct joint angle extraction**, 2026 preprint. `kardolus2026angles` | Derives joint angles from body-model rotation matrices using a calibration table. | Provides an alternative to an IK fitting stage. Its angle validation motivates a reconstruction comparison, while corrective feedback remains to be evaluated. [Paper](https://arxiv.org/abs/2607.17639) |
| **OpenCap Monocular**, 2026 preprint. `gilon2026opencap` | Refines monocular pose estimates and computes biomechanical kinematics, with further methods for kinetics. | A close candidate for the proposed biomechanical branch. Validation covers walking, squatting, and sit-to-stand. Results concern movement estimation. [Paper](https://arxiv.org/abs/2603.24733) |
| **MonoMSK**, 2025 preprint, revised June 2026. `koleini2025monomsk` | Combines learned inverse models with forward kinematics and dynamics in a musculoskeletal representation. | Illustrates a more integrated biomechanical approach. Its training and simulation complexity would need feasibility analysis before adoption. [Paper](https://arxiv.org/abs/2511.19326) |
| **CrossTrainer**, NeurIPS 2025. `ashutosh2025crosstrainer` | Learns skill attributes to transfer assessment and actionable commentary across sports. | Relevant to selecting feedback concepts. Transfer performance leaves the biomechanical contribution and justification faithfulness open. [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/file/eafca59fcbabb555fdb5373e2f34385e-Paper-Conference.pdf) |
| **ExpertAF**, CVPR 2025. `ashutosh2025expertaf` | Uses video, body pose, and expert commentary to produce actionable feedback and visual demonstrations. | A close reference for feedback outputs and evaluation. Adapting its supervision to exercise-specific correction criteria needs investigation. [Author project](https://vision.cs.utexas.edu/projects/ExpertAF/) |
| **MotionFix**, SIGGRAPH Asia 2024. `athanasiou2024motionfix` | Provides source-motion, target-motion, and edit-text triplets and a conditional motion-editing model. | Could inform visualization of a proposed change. The supplied edit text specifies the modification, so selecting a justified correction remains a separate task. [Author project](https://motionfix.is.tue.mpg.de/) |
| **WHAM**, CVPR 2024. `shin2024wham` | Recovers global human motion using video, keypoints, camera motion, and contact-aware refinement. | Candidate reconstruction component with attention to world coordinates and foot contact. Reconstruction benchmarks do not directly assess exercise feedback. [Paper](https://openaccess.thecvf.com/content/CVPR2024/papers/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.pdf) |
| **REHAB24-6**, dataset v1, August 2024. `cernek2024rehabdata` | Provides synchronized RGB and motion-capture data, repetition boundaries, and binary correctness labels. | Useful for reconstruction and repetition-level evaluation. Direction, magnitude, and justification of corrections require further annotation. [Dataset](https://zenodo.org/records/13305826) |
| **OpenCap**, PLOS Computational Biology 2023. `uhlrich2023opencap` | Combines pose estimation, biomechanical models, and simulation using two or more smartphones. | Demonstrates an implemented vision-to-biomechanics workflow. Its multi-camera setup differs from the proposed independent single-view recordings. [Article](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) |
| **MotionBERT**, ICCV 2023. `zhu2023motionbert` | Learns motion representations by reconstructing 3D movement from noisy or partial 2D observations. | Candidate temporal 3D reconstruction component. Integration requires agreement on skeleton definitions and coordinates. [Proceedings](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html) |
| **PoseFix**, ICCV 2023. `delmas2023posefix` | Connects pairs of static 3D poses with corrective language and supports pose editing and text generation. | Useful for turning pose differences into instructions. Temporal exercise reasoning would need additional design. [Proceedings](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html) |
| **NISTIR 8312**, 2021 technical report. `phillips2021xai` | Defines principles for explanations, including faithfulness to the system's reasons. | Supports the evaluation of why a particular correction was selected. Expert judgments of clarity address a separate evaluation question. [Report](https://doi.org/10.6028/NIST.IR.8312) |
| **OpenSim**, PLOS Computational Biology 2018. `seth2018opensim` | Supplies musculoskeletal models and tools for movement simulation and analysis. | Candidate infrastructure for a biomechanical branch. Model selection, scaling, and mapping from vision landmarks need explicit design. [Article](https://doi.org/10.1371/journal.pcbi.1006223) |
| **Soft-DTW**, ICML 2017. `cuturi2017softdtw` | Provides a differentiable formulation of temporal alignment between sequences. | Candidate for matching movement phases despite pace differences. The allowed alignment must preserve deviations relevant to correction. [Proceedings](https://proceedings.mlr.press/v70/cuturi17a.html) |

## Synthesis and implications for S1.3

The selected work supports two complementary directions. OpenCap, OpenCap Monocular, and MonoMSK connect visual estimates to a biomechanical representation. PoseFix, ExpertAF, and CrossTrainer connect movement representations to corrective language. MotionFix adds an example of editing an existing movement from a specified instruction. The project's comparison should examine how information passed between these stages affects the feedback.

The following are design conclusions from this preliminary review.

1. **Keep the pose estimator shared across variants.** Changing both the visual estimator and biomechanical stage would make the source of any improvement difficult to identify.
2. **Treat IK as one candidate.** Direct angle extraction provides a relevant comparison. Distinguish improvements from anatomical representation, fitting, and validation of candidate corrections.
3. **Make temporal alignment inspectable.** Store which frames or phases were matched and examine whether alignment hides a timing error.
4. **Keep a record behind each suggestion.** Store the observation, criterion, selected adjustment, and model checks before generating its text. This enables an explicit faithfulness check.
5. **Plan annotations around the outcome.** REHAB24-6 can support pose and correctness evaluation, while proposed corrections need independent judgments about their location, direction, and rationale.

The research opportunity is a controlled evaluation of how a biomechanical layer changes the appropriateness and justification of feedback. The selected papers establish relevant components, but this review has not established that the exact comparison is novel. A broader review must test that claim, particularly against recent biomechanics-informed coaching work.

## Source verification

Authors, titles, dates, and publication status were checked against primary records linked above. Conference years are used for MotionBERT, WHAM, and ExpertAF despite earlier arXiv submissions. REHAB24-6 is cited as the specific 2024 dataset release. The accompanying paper, `cernek2025rehab`, uses the publisher's recommended year 2025 and records its first online publication on 25 October 2024. Its abstract also describes pose transformation for evaluating different skeleton definitions. [Publisher record](https://link.springer.com/chapter/10.1007/978-3-031-75823-2_2)

Method summaries were checked in accessible paper text for WHAM, PoseFix, ExpertAF, CrossTrainer, OpenCap, OpenCap Monocular, MonoMSK, direct angle extraction, OpenSim, and NIST. MotionBERT and Soft-DTW summaries rely on proceedings abstracts, MotionFix on its author project description, and REHAB24-6 on the dataset record. Reported numerical performance was deliberately omitted because protocols differ. No experiment was reproduced.

The three entries explicitly labeled preprints retain that status in the bibliography. The selected 2026 papers were available before the search date. Bibliographic metadata verification and access to a method description establish support for the narrow summaries above, while transfer to this project's exercises remains an experimental question.
