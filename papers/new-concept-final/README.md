# Motion-Bulbulation: refined thesis concept

This is a prospective thesis manuscript and defense deck. It specifies a proposed method and evaluation protocol; it contains no invented experimental results. The preceding draft is preserved in `../new-concept-updated/`.

## Documents

| File | Content |
|---|---|
| [thesis.pdf](thesis.pdf) | Integrated English manuscript with English/Polish title and abstracts, contents, introduction, problem, literature and evaluation. Architecture chapters and sections are omitted from this manuscript; the standalone architecture remains available. |
| [overview.pdf](overview.pdf) | One-page project overview. |
| [abstracts.pdf](abstracts.pdf) | English and Polish abstracts. |
| [introduction.pdf](introduction.pdf) | Two-page English introduction. |
| [literature-review.pdf](literature-review.pdf) | Critical literature chapter with primary sources. |
| [problem-statement.pdf](problem-statement.pdf) | Product contract, research question, hypotheses and scope. |
| [architecture.pdf](architecture.pdf) | Concise architecture with eight diagrams, stage descriptions, variant comparison and algorithm register; no solver equations. |
| [diagrams.pdf](diagrams.pdf) | Eight standalone architecture and experimental diagrams. |
| [evaluation.pdf](evaluation.pdf) | Data, annotation, controlled comparisons, coverage and outcome definitions. |
| [references.pdf](references.pdf) | Bibliography of 27 primary papers, project resources and official implementation sources. |
| [defense.pptx](defense.pptx) | Editable Polish defense presentation: 20 main slides and four appendix slides, with speaker notes. |
| [defense.pdf](defense.pdf) | Presentation preview. |
| [speaker-notes.txt](speaker-notes.txt) | Polish speaking notes and source links. |
| [review-resolution.md](review-resolution.md) | Independent-review findings and their resolution. |
| [sources.json](sources.json) | Source registry with URLs, roles and verification date. |

## Architectural decision

The proposed MVP combines a qualified pretrained pose frontend, shared reference features and correspondence, a restricted articulated model, bounded IK and local constrained optimisation. G0, R1, V1 and O1 compare geometry, user reconstruction, target realisation and full correction generation. Model involvement is independent of product maturity. Descriptive input and diffusion visualisation are optional modules.

The initial model proposes restricted squat and right-arm profiles embedded in 3D. Model bounds and numerical settings require development-data qualification. A full 3D anatomical backend is an extension. The method may abstain when observations or model support are insufficient.

The architecture chapter now keeps the design decisions and data flow concise. Earlier auxiliary files `pose-interface.tex`, `feature-contract.tex`, `kinematic-contract.tex` and `candidate-policy.tex` are retained as working notes and are not included in the manuscript. The standalone architecture bibliography contains only its cited sources.

## Completion status

The manuscript chapters are ready for author editing and insertion into the thesis. This is not a completed experimental thesis or an official university-format certification. The supervisor field, actual defense date, measured results, demonstrated cases and empirical conclusions remain explicitly unfinished. The final submission also needs implementation and results/discussion chapters after the experiments.

The detector adapter, model profiles, numerical defaults and annotation protocol are design decisions requiring a pilot. Expert recruitment, annotation cost, asset-use terms and product deployment have not been confirmed. No system accuracy, clinical effectiveness or runtime advantage is asserted.

## Editable sources and rebuilding

LaTeX wrappers share `chapters/`, `figures/`, `preamble.tex` and `bibliography.tex`. The chapter files are the authoritative prose. `prepare-assets.py` regenerates wrappers, bibliography and exact TikZ figures, so edit diagram definitions there before regeneration.

1. Run `python prepare-assets.py` from this directory.
2. Run `./build-pdfs.ps1` with a working MiKTeX installation. Alternatively compile each wrapper with pdfLaTeX three times from this directory.
3. The presentation is editable directly in PowerPoint. To regenerate it, use `build-presentation.mjs` with the bundled `@oai/artifact-tool` runtime, setting `CODEX_PRIMARY_RUNTIME_ROOT` to its dependencies directory and `PRESENTATIONS_SKILL_DIR` to the installed presentation-tool directory. `finalize-presentation.mjs` validates the PPTX before publication.

Build intermediates and validation receipts are stored under the repository's `build/new-concept-final/`. The source files do not depend on the proof of concept.

## Abstract and introduction editing

The abstract foregrounds the problem, biomechanical contribution, controlled comparison and evaluation scope. The introduction establishes the rationale and research question before expanding on methods. The editorial approach follows [The PhD People abstract guide](https://www.thephdpeople.com/writing-your-phd/how-to-write-a-phd-abstract/) and its linked [introduction guide](https://www.thephdpeople.com/structuring-your-phd/how-to-write-a-phd-thesis-introduction/), reviewed on 28 November 2026. These are writing references, not scientific evidence for the method.

The current abstract covers the research design. After experiments, it must incorporate measured findings and conclusions; design statements must not be presented as completed empirical results. No result placeholders or document-status commentary are inserted into the abstract itself.
