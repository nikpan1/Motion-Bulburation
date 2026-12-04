# Detailed thesis concept and class materials

Prepared on 27 November 2026 from `../new-concept/main.pdf` and primary research sources. The previous architecture was treated as a proposal to reconsider. The repository POC was not used as evidence of validity or as an implementation requirement. This directory contains research plans, not experimental results.

| Deliverable | Language | Contents |
| --- | --- | --- |
| `analysis.pdf` | Polish | Extended analysis, four architecture alternatives, data contracts, objective functions, trade-offs, experiment design and bibliography. |
| `algorithms.pdf` | Polish | Twenty core methods with their position, inputs, outputs, initial parameters and conditional alternatives. |
| `introduction.pdf` | English | Two-page thesis introduction. |
| `introduction-references.pdf` | English | References for the introduction, separate from its requested prose length. |
| `defense.pptx` | Polish | Editable defense deck: 16 main slides and 6 appendix slides, with speaker notes. |
| `defense.pdf` | Polish | PDF copy of the defense deck. |
| `speaker-notes.txt` | Polish | Speaking guidance, approximate timing and completion instructions. |

## Architecture decision

The proposed starting point is B, a modular kinematic model with inverse kinematics, constrained local corrections and forward-kinematics validation. A is the required geometric control. C changes the reconstruction formulation and is conditional on the pilot. D learns correction proposals and requires appropriate supervision or a teacher plus independent evaluation. These are design recommendations rather than measured rankings.

The analysis explicitly separates reference similarity, task correctness, model feasibility and clinical safety. It also distinguishes reconstructing the observed movement from generating a proposed movement change. OpenCap Monocular is discussed as related work, so the planned contribution focuses on correction selection, faithful explanations and controlled evaluation rather than claiming novelty for monocular biomechanical reconstruction itself.

## Presentation status

Slides 13, 14 and 16 reserve space for actual results, a demonstration/error case and final conclusions. The supervisor and defense date on slide 1 are also pending. Replace these fields only after the corresponding information exists. The main sequence is designed for approximately 14-15 minutes once results are available; appendix slides are for discussion. All tables and diagrams are editable native objects.

## Sources and editing

Edit `analysis.tex`, `algorithms.tex` and `introduction-body.tex`. `preamble.tex` supplies the shared document style. `references.tex` contains the full research bibliography. The introduction uses local citation numbers [1]-[4], documented in `introduction-references.tex`; replace them with the thesis bibliography commands when integrating the chapter.

Run `build-pdfs.ps1` with a working MiKTeX installation. It compiles each document three times in the repository's ignored build directory and copies the final PDFs here. No other paper directory is read by this script.

For the editable deck, run `build-presentation.mjs` using the bundled Node runtime. Set `CODEX_PRIMARY_RUNTIME_ROOT` to its `dependencies` directory and `PRESENTATIONS_SKILL_DIR` to the installed presentation tooling directory. The builder uses the Windows Arial fonts, creates slide previews in `build/new-concept-detailed/slides`, and validates the PPTX before copying it here. The finalizer uses a fresh staging filename for each revision. On Windows workspaces that prohibit hard links, the local wrapper uses an exclusive copy for publication while preserving all validation and content-hash checks.

The source PDF remains unchanged. No model checkpoints, complete datasets or movement experiments were downloaded or run for these deliverables. Pilot settings, annotation budgets and architectural choices are proposals that require validation.
