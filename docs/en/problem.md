# Research problem

[Polski](../pl/problem.md)

## Context and objective

In video-based analysis of human movement, the research problem is to identify differences from a reference performance that warrant correction and explain the proposed adjustments. This thesis aims to assess how a biomechanical model affects the appropriateness and justification of guidance generated from recordings of human movement.

The proposed use case involves both the person exercising and their coach. The coach provides a reference recording and assigns the exercise. The person records their own performance and receives feedback between sessions. See the [functional concept](concept.md) for the wider product scenario.

## Research question

How does adding a biomechanical model to video-based exercise comparison affect the appropriateness of suggested corrections, the clarity of the feedback, and the faithfulness of explanations to the basis for the system's decisions?

## Proposed comparison

Compare feedback on the same pairs of exercise videos from two variants, one based on estimated pose alone and one that also uses a biomechanical model. Inverse kinematics is one candidate for estimating joint motion within that model. Keep the input videos and feedback format comparable so differences can be linked to the biomechanical layer.

| Criterion | Question for the evaluation | Candidate assessment |
| --- | --- | --- |
| Appropriateness | Does the suggestion address a deviation that warrants a correction? | Compare suggested corrections with an independent expert assessment, including examples of acceptable variation. |
| Faithfulness | Does the explanation show why the system selected this correction? | Compare the explanation with the record of observations and criteria actually used to select the correction. |
| Clarity | Does the suggestion clearly tell the person when and what to change? | Ask an expert to rate how clearly the suggestion identifies the relevant phase, body part, and adjustment to make. |

Expert review is a candidate method for assessing the appropriateness of the corrections and the clarity of the feedback. Its use depends on the availability of reviewers. The connection to explainable AI concerns the basis for a specific system decision. For example, if the system suggests changing squat depth, the explanation should identify the observation and criterion that led to that suggestion. The NIST report provides a reference for this faithfulness criterion. [NISTIR 8312, Section 2.3](https://doi.org/10.6028/NIST.IR.8312)

## Open decisions

The intended role of biomechanics is now specified in [S3](development/s3-model-guided-feedback.md): interpret movement through supported joint/segment parameters and use those relationships to help generate and explain corrections after temporal correspondence is established. The numerical method was tested on development cases. Independent assessment of the guidance remains open. [S3 results](development/s3-results.md)

- Identify expert reviewers and define a rubric for appropriateness and clarity.
- Select exercises and recordings for which an expert can distinguish a deviation that warrants correction from acceptable variation.
- Select supported biomechanical parameters and correction-search criteria, and freeze the shared conditions for comparing generators.
