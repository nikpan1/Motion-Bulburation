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
