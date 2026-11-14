# Possible extensions beyond the MVP

[Polski](../pl/future-extensions.md)

These ideas are recorded for later consideration. They are outside the current MVP and [S2 plan](development/s2-poc.md), with no implementation commitment, schedule or selected models. We can revisit them after evaluating the basic pipeline.

## EXT1. Reference video supplemented with coach instructions

Alongside the reference recording, the coach could provide a description of the intended execution and the aspects requiring particular attention, for example: “Pay special attention to the position of the knees and the pace of the descent.” The input could be written text or, later, a spoken comment converted to text.

The system would interpret these instructions as additional context for selecting movement features, assessing deviations and prioritizing feedback. The report would indicate which suggestions relate to the coach's instructions and which observations support them. Instructions that are ambiguous or cannot be assessed from the recording would be identified explicitly.

This extension would enter the pipeline when exercise criteria are defined and affect comparison and feedback selection. A later experiment could compare the same recordings with and without the coach's description, checking whether the feedback better reflects the intended focus without losing its measurement-based justification.

## EXT2. Generated stick-figure animation of a correction

Alongside a textual suggestion, the system could show a short stick-figure animation comparing the observed movement with a proposed corrected movement. This develops the optional movement-editing idea in the author's original concept.

One possible approach is a diffusion model conditioned on the reconstructed movement and the selected correction. It would propose a modified motion sequence, which would then be rendered as a stick figure. The intended change should be visible while unrelated parts of the movement remain as similar as possible.

This extension would follow correction selection. The generated sequence would be checked against the selected correction and the same biomechanical model before presentation, and labeled as a generated proposal. Generation alone would not establish that the movement is correct. Model selection and conditioning details remain open; the existing [literature review](literature-review.md) provides a starting point for later investigation.

A later experiment could compare this presentation with simpler visualization of the same correction, checking faithfulness to the proposed change and whether the animation adds useful information. No generative model is required for the current MVP.
