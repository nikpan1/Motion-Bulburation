# Biomechanically Informed and Explainable Human Pose Estimation Using Computer Vision

Nikodem Panknin · Collegium Da Vinci · Poznań, 2026

Research proposal

## Abstract

This thesis examines how to give people actionable, explainable feedback on exercise technique by comparing a recording of their performance with a correct demonstration. Human pose estimation makes it possible to describe differences in body position during movement. The research problem is to determine which differences matter for the task and how to justify a proposed change.

The study aims to assess how biomechanical knowledge affects the appropriateness of corrective feedback and the ability to explain it. Each recommendation should identify a body region, a moment in the exercise and a direction of change. Its rationale should refer to observable movement characteristics and explain the expected effect.

Independent assessors will evaluate recommendations for the same pairs of recordings. The comparison will account for how often feedback is given, unnecessary advice on correct repetitions and cases in which the available footage is insufficient for assessment. The study will examine the fidelity of explanations and their comprehensibility separately.

The intended contribution is to identify conditions under which biomechanics helps formulate and justify an appropriate recommendation. The quality of the recordings and the availability of independent judgments will limit the scope of the conclusions.

### Keywords
Human pose estimation, computer vision, biomechanics, corrective movement feedback, explainability.

## Introduction

### From an observation to a recommendation
A recording lets a person revisit a moment that is difficult to observe while exercising. A comparison with a demonstration may reveal differences in limb position or the range of joint flexion. The practical question is what to do next. The person needs to know which part of the movement to change, when and in which direction.

Suppose knee flexion at the bottom of a squat is smaller than in the demonstration. Whether this warrants a correction depends on the purpose of the exercise, hip position and trunk inclination. It also matters whether the two camera views show these body regions at comparable moments.

### Limits of video evidence
People performing the same exercise may differ in body proportions and pace. They may reach similar positions at different points in time. A change in the viewing angle can make similar joint configurations appear different. Particular care is needed when a limb is briefly occluded or leaves the frame.

A reliable judgment distinguishes what the person did from what an observer can infer from the footage. The demonstration defines the goal of the exercise. It cannot provide an independent measurement of the other person's actual movement.

### Purpose and significance
The thesis examines how biomechanics affects the quality and explainability of feedback. A useful recommendation would identify a small adjustment that helps meet the task goal while preserving other aspects of the movement. The research question is whether such advice is justified and whether an assessor can identify the evidence behind it.

The following sections define appropriateness and explainability and review related work on exercise assessment and feedback. The study plan describes how to compare expert judgments, account for missing feedback and establish the limits of interpretation.

## Research question and hypotheses

### Main question
To what extent does the use of a human biomechanical model affect the quality and explainability of corrective movement feedback?

### Object of assessment
The unit of assessment is a single exercise repetition. We ask whether a correction is warranted and whether the advice identifies an appropriate body region, movement phase and direction of change. More than one recommendation may be acceptable.

Appropriateness concerns agreement with an independent judgment of the need for and nature of a correction. Fidelity concerns whether the observations cited in the explanation were the actual basis for the recommendation. Comprehensibility concerns whether the reader can identify the reason for the change and the relevant moment in their own words.

### Working hypotheses
H1. At comparable proportions of repetitions receiving advice, experts will judge recommendations informed by biomechanics appropriate more frequently than recommendations based solely on observed differences.

H2. Among recommendations accepted by experts, biomechanical information increases the proportion of cases in which readers correctly identify the relevant movement feature and moment.

An earlier study proposal suggested a ten percentage point improvement for each hypothesis and 25% coverage for H1. These proposed thresholds require justification before the study. They do not represent measured outcomes.

### Evidence against the hypotheses
A lack of benefit at comparable coverage or a lower rating would challenge the expected improvement. If too few cases are comparable, the findings should be reported as inconclusive.

## Related work

### Describing a movement difference
Fieraru and colleagues [1] study feedback that a person can interpret during exercise training. Zhao and colleagues [2] also consider what the movement might look like after a proposed correction. These studies motivate a distinction between recognising a difference and identifying an appropriate way to reduce it.

A squat illustrates the distinction. Smaller knee flexion is an observation. Judging whether a recommendation is justified requires knowledge of the exercise goal and whether the difference interferes with that goal.

### Explanations and comprehension
Ashutosh and colleagues [3] examine actionable feedback from video. A central question here is how the evidence visible in a recording relates to the action requested of the reader. A clear sentence may refer to the wrong moment. Conversely, an accurate observation may be difficult to understand. These errors require separate assessments.

### What the available evidence can establish
Work on measuring human movement from video [4] illustrates the importance of an independent reference. The datasets considered for this study include REHAB24-6 [5] and Fit3D [6]. KIMORE [7] provides a point of comparison for distinguishing exercise performance from broader clinical assessment.

A label indicating whether a repetition is correct cannot establish whether a particular recommendation is appropriate. Independent judgments about the problem and the acceptable changes are needed.

### Position of this study
The question is how biomechanical information affects the appropriateness and explainability of advice for the same recordings. This selection of related work motivates the question but does not establish a claim of novelty.

## Feedback evaluation plan

### Material and sampling
The proposed pilot covers squats and standing right arm abduction. The earlier plan allowed for up to 120 repetitions from ten participants, with six attempts per exercise per person. The actual sample will depend on availability and suitability. The relevant movements must be visible in the selected recordings.

All views and repetitions of an individual should remain together when partitioning the material. People whose recordings informed the assessment criteria should be excluded from the final evaluation of those criteria.

### Independent assessment
Two raters first view each pair of recordings independently. They indicate whether a correction is needed and identify the body region, movement phase and acceptable directions of change. Several changes may be acceptable. Raters may also indicate that the evidence is insufficient.

The raters then receive recommendations in a uniform format and random order without being told their origin. Both the initial judgments and the outcomes of adjudication should be retained. For the decision to recommend a change, report percentage agreement and Cohen’s kappa. Rater availability remains to be confirmed.

### Measures
Precision is the proportion of issued recommendations judged appropriate. Coverage is the proportion of eligible repetitions receiving a recommendation. When no advice is issued, coverage is zero and precision is undefined. Unnecessary recommendations for correct repetitions should be counted separately.

Fidelity is assessed by checking the observations cited in the explanation against the underlying evidence. Comprehension is evaluated in a separate task where readers identify the feature and moment that justify the adjustment.

### Interpretation
Report results by participant and exercise, including counts, denominators and uncertainty. The original proposal specified 25% coverage for the main comparison and 50% and 75% for supplementary analyses. A comparison is unavailable if the corresponding level cannot be reached for every participant in both conditions. Retain the difficult cases in the report.

## References

[1] [M. Fieraru, M. Zanfir, S. C. Pirlea, V. Olaru and C. Sminchisescu. AIFit: Automatic 3D Human-Interpretable Feedback Models for Fitness Training. CVPR, pp. 9919–9928, 2021.](https://openaccess.thecvf.com/content/CVPR2021/html/Fieraru_AIFit_Automatic_3D_Human-Interpretable_Feedback_Models_for_Fitness_Training_CVPR_2021_paper.html)

[2] [Z. Zhao et al. 3D Pose Based Feedback for Physical Exercises. ACCV, pp. 1316–1332, 2022.](https://arxiv.org/abs/2208.03257)

[3] [K. Ashutosh, T. Nagarajan, G. Pavlakos, K. Kitani and K. Grauman. ExpertAF: Expert Actionable Feedback from Video. CVPR, pp. 13582–13594, 2025.](https://vision.cs.utexas.edu/projects/ExpertAF/)

[4] [S. D. Uhlrich et al. OpenCap: Human movement dynamics from smartphone videos. PLOS Computational Biology 19(10), e1011462, 2023.](https://doi.org/10.1371/journal.pcbi.1011462)

[5] [A. Černek et al. REHAB24-6: A multi-modal dataset of physical rehabilitation exercises. Zenodo, 2024.](https://doi.org/10.5281/zenodo.13305826)

[6] [M. Fieraru et al. Fit3D dataset. AIFit, 2021.](https://fit3d.imar.ro/)

[7] [M. Capecci et al. The KIMORE Dataset: KInematic Assessment of MOvement and Clinical Scores for Remote Monitoring of Physical REhabilitation. IEEE Transactions on Neural Systems and Rehabilitation Engineering, 2019.](https://doi.org/10.1109/TNSRE.2019.2923060)
