# AI Work Log

This log tracks significant changes made to the project over time.

## [2026-11-13 22:49] Initial setup

- Defined the project scope and repository working rules in `AGENTS.md`.
- Added skills for maintaining agent instructions, checking English LaTeX, and verifying citations.

## [2026-11-13 23:22] Project description and visualizations

- Added the agreed project description to the README and AGENTS.md and embedded both concept visualizations in the README.

## [2026-11-13 23:26] Functional concept

- Documented the proposed inputs, movement comparison, and user feedback in the project concept and linked it from the README.

## [2026-11-13 23:40] Development process

- Added a draft development plan and a reusable stage template with step dependencies, deliverables, completion criteria, and evidence.

## [2026-11-13 23:45] Bilingual development plan

- Added a Polish version of the development plan and linked both language versions from the project concept.

## [2026-11-13 23:51] AI-DLC implementation guidance

- Documented how to start implementation in AI-DLC and record verification results in both versions of the development plan.

## [2026-11-14 11:26] Parallel documentation trees

- Organized documentation into matching English and Polish trees and documented how the author and AI agents keep them synchronized.

## [2026-11-14 11:34] Research problem and abstract drafts

- Drafted the research problem and abstract in both languages and documented the proposed coach and exercise participant scenario.

## [2026-11-14 11:45] Expert evaluation in the study design

- Updated the bilingual research problem and abstract to reflect the author's decision to use expert assessment.

## [2026-11-14 11:54] Research framing

- Reframed the bilingual research problem and abstract around video-based human movement analysis and clarified the role of explainability in evaluating individual corrections.

## [2026-11-14 12:07] Abstract wording and study scope

- Updated the bilingual abstract with the agreed objective and kept exercise recordings as the scope of the study in the research problem.

## [2026-11-14 12:09] Preliminary abstract and reviewer availability

- Removed the commitment to expert review from both abstracts and documented reviewer availability as an open dependency in the research plan.

## [2026-11-14 12:16] Next research planning steps

- Added matching steps for a high-level system outline and a preliminary review of literature and existing solutions.

## [2026-11-14 12:25] Preliminary architecture and literature review

- Two agents produced bilingual architecture and literature documents with a mirrored preliminary bibliography, and the development plan now links the completed initial analyses.

## [2026-11-14 12:35] Initial dataset sample

- Downloaded and checksum-verified two REHAB24-6 squat recordings with both camera views, joint trajectories, annotations, and provenance into the Git-ignored data directory.
- Added bilingual dataset documentation describing the sample and its intended development use.

## [2026-11-14 12:45] Proof-of-concept implementation plan

- Added a bilingual S2 specification with 20 implementation tasks, explicit dependencies, deliverables, verification criteria, and a final comparison of the prototype variants.

## [2026-11-14 13:06] Concrete PoC components

- Added concrete model and library candidates to both architecture documents, including input-format requirements for the alternative pose-estimation pipeline.

## [2026-11-14 13:10] Biomechanical component definition

- Clarified the custom kinematic model, fitting solver and OpenSim alternative in both architecture documents.

## [2026-11-14 13:22] Technical variants and incremental comparisons

- Added mirrored technical specifications with named pose assets, existing OpenSim model files, integration contracts, model reuse and controlled comparison protocols.
- Replaced initial custom-model construction with existing-model integration and extended the bilingual S2 plan with six incremental comparison steps.

## [2026-11-14 13:35] Future extension ideas

- Added linked bilingual notes on coach-provided instructions and generated stick-figure correction animations as optional directions outside the MVP and S2.

## [2026-11-14 13:45] Autonomous S2 planning audit

- Audited all 26 steps in mirrored execution-policy documents and specified delegated defaults, recovery limits, external blockers and handoff evidence.
- Decoupled independent model checks, feature development and B0 reporting while adding explicit integration prerequisites and correcting the dataset split documentation.

## [2026-11-14 14:11] S2 startup blocked by workflow selection

- Attempted the authorized autonomous AI-DLC startup and recorded the unresolved plan-selection gate in mirrored execution notes without marking implementation tasks complete.

## [2026-11-14 14:21] S2.1 executable foundation

- Implemented the installable CLI, validated TOML configuration and isolated Python environment, with five passing checks and a fresh-install verification.
- Recorded the author preference for direct sequential subagent execution of S2.

## [2026-11-14 14:31] MediaPipe feasibility

- Implemented and verified real MediaPipe Full inference with native landmarks, provenance and a visual overlay on the development sample.

## [2026-11-14 14:37] S2.3 dataset audit

- Implemented a read-only dataset integrity and semantics audit with explicit unresolved reference conventions and regression checks.

## [2026-11-14 14:41] S2.4 frozen experiment manifest

- Implemented deterministic participant partitions and compatible-view references with source-integrity checks and explicit exclusions.

## [2026-11-14 14:44] S2.5 repetition video reader

- Implemented checked repetition decoding with original frame indices, timestamps and verified endpoint exports.

## [2026-11-14 14:47] S2.6 common movement record

- Added source-preserving trajectory serialization and validation for coordinates, masks, timing, confidence and explicit native-unit uncertainty.

## [2026-11-14 14:51] S2.7 reference trajectory import

- Imported exact native reference slices with canonical shared joints, retained source components and quarantined unverified metrics.

## [2026-11-14 14:56] S2.8 cached video pose adapter

- Connected real repetition inference to separate movement records with explicit person selection, confidence masks and validated content-addressed caching.

## [2026-11-14 15:00] S2.9 shared geometric features

- Implemented source-linked knee flexion and verified-axis trunk features with explicit missing-data reasons and synthetic geometry checks.

## [2026-11-14 15:04] S2.10 linear time alignment

- Added normalized-progress comparisons with original frame mappings, preserved durations and no interpolation across missing observations.

## [2026-11-14 15:10] S2.11 bounded dynamic time warping

- Added reproducible bounded DTW paths, fixed knee costs and explicit failures for insufficient observations or native gaps.

## [2026-11-14 15:19] S2.12 native biomechanical model import

- Integrated the pinned Rajagopal OpenSim model, inventoried coordinates and stations, and verified forward kinematics, clamping, locks and patellar coupling.

## [2026-11-14 15:36] S2.13 native inverse kinematics

- Added fixed input-only person scaling and native OpenSim fitting with recovered synthetic coordinates, real video reconstructions, residuals and explicit invalid frames.

## [2026-11-14 15:45] S2.14 controlled comparison protocol

- Froze linear alignment and controlled B0/B1 comparisons with exact observation, timing and person-model provenance checks.

## [2026-11-14 15:54] S2.15 traceable correction candidates

- Implemented deepest-phase knee discrepancy candidates with original-frame evidence, explicit abstention and threshold sensitivity outputs.

## [2026-11-14 16:12] S2.16 biomechanical candidate validation

- Added exact R1 replay and bounded realization of five-frame corrections, preserving B1 identities and recording constraints, ambiguity and coupled effects.

## [2026-11-14 16:23] S2.17 evidence-based bilingual feedback

- Added deterministic Polish and English feedback that validates recorded numbers and preserves proposed, accepted, rejected, withheld and within-tolerance outcomes.

## [2026-11-14 16:36] S2.18 static case reports

- Implemented bilingual static reports with exact source frames, measurement plots, feedback evidence links, and verified local rendering.

## [2026-11-14 16:56] S2.19 reproducible development batch

- Implemented isolated batch execution with frozen deadlines, cached inference, separate reference diagnostics and verified reports for all development cases.

## [2026-11-14 17:10] S2.20 evidence-based development results

- Added reproducible result aggregation and bilingual findings covering reconstruction coverage, candidate changes, traceable feedback, failures and explicit validation limits.

## [2026-11-14 17:21] S2.21 real alternative pose inference

- Verified exact YOLO and MotionBERT assets in an isolated GPU environment with real-video inference, an independent official-entrypoint check, pinned dependencies and bilingual feasibility evidence.

## [2026-11-14 17:33] S2.22 cached alternative pose adapter

- Implemented traceable COCO and H36M movement records with explicit nonmetric units, missing-data handling, temporal windows and verified cached inference.

## [2026-11-14 17:39] S2.23 second native biomechanical model

- Integrated the pinned second OpenSim model with shared forward and constraint checks, explicit asset selection and a recorded comparison of coordinate ranges and observation geometry.

## [2026-11-14 17:57] S2.24 controlled pose-route comparison

- Compared both complete pose routes on all development views with common masks, explicit provisional diagnostics, performance-level aggregation and verified cached reruns.

## [2026-11-14 18:12] Body-model comparison

- Implemented and verified the controlled body-model comparison using fixed visual observations, separate person calibration and traceable candidate outcomes.

## [2026-11-14 19:15] Final variant matrix implementation

- Implemented the frozen full variant matrix with person-specific calibration, nonmetric P2 biomechanics, partitioned evidence, cached verification and mirrored final reports.

## [2026-11-14 19:42] Interactive experiment replay

- Added reusable verified run exports, a loopback video server, synchronized stage-by-stage playback, model and scope selection, correction inspection and persistent diagnostic points with bilingual documentation.

## [2026-11-14 21:00] Model-guided architecture specification

- Added mirrored S3 specifications with 24 implementation tasks and synchronized the development plan, concept, architecture, technical variants and research decisions around DTW correspondence and model-guided correction generation.

## [2026-11-14 21:09] Spatial presentation specification

- Extended the mirrored S3 plan with five tasks covering body geometry, native segment animation, spatial rendering, presentation controls and demonstration verification.

## [2026-11-14 21:45] S3 analysis and evaluation

- Implemented and verified separate S3 alignment, interpretation, model-guided correction, explanation and replay contracts while preserving the frozen S2.26 evidence.
- Evaluated both alignment methods and generators on all 33 development cases and recorded mirrored findings, compatibility checks and reproducible commands.

## [2026-11-14 21:47] S3 spatial demonstration

- Added native segment replay, a local WebGL presentation mode and a verified demonstration with saved scenes, correction effects and playback measurements.

## [2026-11-14 22:16] S3 feedback and full-body replay

- Made explanation text and phase navigation visible beside the recordings and enabled default playback at original clip speed.
- Added full-body observation fitting and segment support masks, published a clearer pair of recordings and verified the new scene and explanation in Chrome.

## [2026-11-14 22:36] User explanation plan

- Added the bilingual S4 plan for a primary cue, replay linked evidence, clear outcomes when no cue is available and a controlled comprehension pilot against S3.

## [2026-11-14 23:45] S5 optional outputs plan

- Added the bilingual S5 plan for standalone descriptive feedback and an optional DNO animation that illustrates the same saved correction.

## [2026-11-15 00:59] Evidence-backed feedback and interactive walkthrough

- Implemented bilingual S4 cues with verified paired playback, source links and separate messages for unavailable or withheld feedback.
- Built the S5 Motion Lab walkthrough with selectable recording pairs and variants, standalone text and synchronized OpenSim replay.
- Reproduced the public DNO example on the local GPU and recorded the failed conversion checks for the project squat.

## [2026-11-15 10:20] Stabilization and phase alignment

- Added confidence-weighted stabilization to P1 and P2 and regenerated the OpenSim analysis for four recording pairs.
- Added phase-aware DTW and a shared time map for biomechanical comparison, synchronized video transport and matched bottom navigation.
- Published the stabilized Motion Lab run and recorded browser, timing and trajectory checks in both languages.

## [2026-11-15 10:35] Stabilization and diffusion views

- Added an interactive stabilization step with original-time joint traces and per-frame displacement.
- Added proposal-specific diffusion validation status and playback of the separate DNO test in the result view.
- Prepared the working tree for publication with local editor files and generated assets excluded from Git.

## [2026-11-15 17:53] Concept copy

- Copied the paper concept into a separate directory for new document work.

## [2026-11-15 17:59] Empty concept abstract

- Cleared the abstract body in papers/new-concept/main.tex while preserving its heading and label for rewriting.


## [2026-11-15 18:20] Compact revised thesis concept

- Reworked papers/new-concept around stages 0-10 with basic A, extended B, and separately optional components, preserving the empty abstract and removing the redundant abstract breakdown.
- Added stabilization methods, PoseMamba-L, soft-DTW, ST-GNN correction learning requirements, optional MDM and LLM outputs, and a compact LaTeX architecture diagram.
- Rebuilt and visually checked the concept PDF, reducing it from nine pages to four with resolved citations and no overfull boxes.


## [2026-11-15 18:25] Readable concept layout and architecture figure

- Reformatted module variants and stabilization techniques as separate list items with readable spacing and deliberate page breaks.
- Replaced the compact block diagram with a full-page vector architecture figure inspired by the original, showing variant branches, optional outputs, and model reuse between stages 4 and 6.
- Compiled and visually reviewed the five-page concept while preserving its empty abstract and accepted technical scope.


## [2026-11-15 18:28] Consistent diagram variants

- Replaced abbreviated optional labels with Opcjonalnie and unified all A/B variant boxes through one shared drawing helper, then rebuilt and visually checked the PDF.


## [2026-11-15 18:30] Functional stabilization description and numbering

- Simplified stabilization to its functional purpose, added a two-sentence architecture introduction, and renumbered stages and cross-references from 1 through 11 in the text and diagram.
- Removed the unused filter citation and rebuilt and visually verified the five-page PDF.


## [2026-11-15 18:31] Descriptive shared model labels

- Replaced R1 in the current architecture diagram and caption with descriptive shared body-model and IK labels, then rebuilt and visually checked the PDF.


## [2026-11-15 18:34] Restored operation overview and author heading

- Added a vector input-output diagram showing the two-video basic workflow, optional text input, and optional diffusion visualization on the first page.
- Updated the first-page heading to the requested thesis concept title with Nikodem Panknin and visually verified the rebuilt six-page PDF.


## [2026-11-15 18:39] Research question and architecture scope

- Kept only the research question under Problem badawczy and moved the system scope and A/B/optional legend into the architecture introduction, preserving the separate operation overview.


## [2026-11-15 18:40] Author supplied abstract

- Inserted the author's three-paragraph abstract verbatim, moved the operation overview to the following page, and rebuilt the PDF with verified layout and resolved references.


## [2026-11-15 18:42] Continuous architecture pagination

- Removed forced page breaks between architecture stages and condensed the evaluation section so the text ends on page four and the architecture diagram starts on page five in the six-page PDF.


## [2026-11-15 18:44] Reordered concept sections

- Numbered the operation overview as section 3, restored the full evaluation plan below it as section 4, and moved architecture and its diagram to sections 5 and 6 while retaining six pages.


## [2026-11-15 18:46] Illustrated operation overview

- Embedded the original recording photos and correction illustrations into the vector operation overview using PDF clipping, retaining optional branches and identifying the illustrations as presentation examples.
- Rebuilt and visually checked the six-page PDF with the full evaluation plan still below the overview.


## [2026-11-15 18:48] Example feedback text

- Added the two original example correction messages beneath the output illustrations and rebuilt and visually verified the PDF.


## [2026-11-15 18:58] Thesis workflow diagram

- Added a vector thesis workflow diagram covering literature, pilot refinement, experimental design, implementation, evaluation, analysis, and final writing, with ongoing documentation throughout the process.
- Included the diagram as section 7 before the bibliography and rebuilt and visually checked the PDF.


## [2026-11-15 19:01] Iterative experiment pipeline

- Reworked the thesis plan using the author's example as a layout reference, adding trial preparation, execution, recorded evaluation, a next-trial loop, and a decision leading to final analysis.


## [2026-11-15 19:03] Unified workflow diagram styling

- Restyled the experiment plan with circular stage numbers, neutral panels, and the established teal and coral palette, preserving its workflow and checking the rendered PDF.


## [2026-11-15 19:07] Linear thesis plan

- Removed the separate data and protocol stages and the trial loop, renamed preparation to data preparation, and rebuilt the diagram as five sequential stages with matching prose.


## [2026-11-15 19:15] Polish correction engine label

- Replaced Correction engine with Silnik korekcyjny in the concept text and architecture diagram and rebuilt the PDF.


## [2026-11-15 19:22] Symmetric optional input connection

- Connected the optional movement description directly to the input block with a vertical arrow, matching the optional output placement, and rebuilt the PDF.


## [2026-11-27 21:13] Detailed thesis materials

- Created an extended architecture analysis, a concrete algorithm register, a two-page English introduction and an editable defense presentation with sources and speaker notes in papers/new-concept-detailed.
- Compiled and visually reviewed the PDFs and validated the 22-slide PPTX structure, layout, fonts and import compatibility.

## [2026-11-27 23:39] Updated and independently reviewed thesis concept packages

- Created complete first-pass materials in papers/new-concept-updated and regenerated a refined package in papers/new-concept-final after an independent fresh-context review.
- Added bilingual abstracts, an integrated English thesis manuscript, standalone chapters, eight exact architecture diagrams, a concrete algorithm register and a two-page introduction.
- Specified the landmark adapter, restricted kinematic profiles, forward kinematics, candidate policies, numerical conventions and controlled evaluation endpoints.
- Generated and visually inspected a 24-slide editable Polish defense presentation with speaker notes and explicit placeholders for unmeasured results.
- Validated presentation structure, layout, fonts and import compatibility, checked citations and PDF rendering, and documented the review decisions and remaining empirical dependencies.


## [2026-11-28 08:14] Polish thesis concept packages

- Created complete Polish counterparts of both concept packages in their pl subdirectories while preserving all original files.
- Translated chapters, diagram labels, tables, source roles and editorial documentation, and retained the intentional English abstracts and original publication titles.
- Generated twenty Polish document PDFs and supplied both editable Polish presentations with PDF previews, speaker notes and reproducible sources.
- Verified file completeness, unchanged formulas and citations, PDF layout and presentation validation, and corrected translation-related line wrapping and diagram routing.


## [2026-11-28 08:46] Author-directed bilingual editorial revision

- Rewrote both language versions of the final abstracts and introductions, preserving a two-page standalone introduction and identifying the planned results and conclusions chapters.
- Reduced each standalone architecture document from seventeen to seven pages, including six content pages with eight diagrams and one page of cited references.
- Removed detailed equations and auxiliary model contracts from the active architecture chapter, synchronized dataset wording and rebuild sources, and regenerated the integrated manuscripts.
- Validated bilingual abstract consistency, matching citations, diagram coverage, PDF compilation and layout, and generator reproducibility.


## [2026-11-28 09:04] Guide-informed abstract and introduction

- Rewrote the Polish and English abstracts around the correction problem, biomechanical contribution and controlled evaluation, with no optional extensions, citations or fabricated results.
- Reworked both introductions to establish the study rationale and exact research question earlier, clarify dataset samples and reduce implementation-level detail.
- Documented the editorial sources and outstanding results requirement outside the thesis prose, synchronized introduction formatting and regenerated standalone and integrated PDFs.


## [2026-11-28 09:14] Full correction pipeline clarification

- Replaced exactly two abstract sentences in both languages, preserved all other abstract text, and rebuilt and checked the standalone abstracts and integrated manuscripts.


## [2026-11-28 17:44] Architecture omitted from integrated thesis

- Removed the architecture chapter and architecture-specific problem and literature sections from both integrated thesis PDFs while preserving standalone documents.
- Updated the thesis roadmap, generator sources and file descriptions, rebuilt both PDFs and verified contents, numbering and citation diagnostics.


## [2026-11-29 14:55] Introduction PDF typesetting

- Typeset and verified the supplied Polish introduction PDF against the existing manuscript build, preserving the text, variant table, and references.


## [2026-11-29 14:59] Introduction matched to architecture report

- Rebuilt the introduction in the architecture report style with a compact title block, running header, and continuous pagination.

## [2026-11-29 15:03] Research hypotheses rewritten

- Removed paragraph indentation and rewrote the three hypotheses in the Polish introduction PDF.

## [2026-12-13 11:58] Concise thesis overview

- Added the thesis title, intended user feedback and research comparison to `papers/essence/README.md`.

## [2026-12-13 12:00] Polish working language

- Translated the concise overview into Polish using the existing Polish thesis title.

## [2026-12-13 12:01] Exercise feedback use case

- Replaced the project name in the Polish overview with a description of how users check their exercise technique against a reference video.

## [2026-12-13 12:02] Project overview structure

- Organized the Polish overview into five sections covering the product goal, user workflow, feedback, research question and evaluation plan.

## [2026-12-13 21:31] Product inputs and outputs

- Linked the Polish overview to a concise specification of the two recordings, three possible outcomes and a worked example.

## [2026-12-13 21:32] Conversational squat feedback

- Aligned both Polish examples around a two-second squat pause and added guidance on conversational feedback.

## [2026-12-13 21:34] Black-box acceptance scenarios

- Added five Polish acceptance scenarios with paired video descriptions, sample feedback and observable pass criteria.

## [2026-12-21 00:15] Repository skill removal

- Removed the repository-local agent instructions, AI-DLC workflow, LaTeX writing and thesis citation skills.

## [2026-12-21 00:21] Earlier thesis history import

- Created a backup branch and joined the complete ai-concept-masters history to master while preserving the current project tree.

## [2026-12-21 00:25] First thesis attempt archive

- Created a backup branch and a twenty-commit synthetic phd archive, then merged it into master without changing the current project tree.
- Verified that the final archive matches every selected source file and that both earlier histories remain reachable.
