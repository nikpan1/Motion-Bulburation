# Computer Vision-Based Human Pose Estimation with Biomechanical Modeling and Explainable Feedback

Master's thesis repository investigating how a biomechanical human model affects the quality and explainability of movement correction feedback generated from video.

The research scope, system architecture, dataset, and evaluation plan are defined in [docs/concept.md](docs/concept.md). Read it before making implementation or experiment decisions.

## Current status

The previous prototype has been removed from the working tree. The repository currently contains the thesis concept, project instructions, and AI-DLC configuration; the new implementation and experimental evaluation have not yet been completed. There is no runnable application or measured result to report.

## Planned implementation

Build the data pipeline and the three core experimental variants:

- **B0:** Geometric comparison and corrections without a biomechanical model.
- **B1:** Biomechanical reconstruction with inverse kinematics, without additional validation of correction candidates.
- **B2:** Biomechanical reconstruction, candidate validation, reranking, and correction impact analysis.

Use the same input data, pose estimators, reference-selection rules, and temporal alignment procedure across variants, with leave-one-subject-out evaluation. ST-GNN and LLM-based wording are optional extensions.

Compliance with the model's kinematic constraints does not establish safety or clinical appropriateness.

## Project guidance

- [AGENTS.md](AGENTS.md): repository instructions and research requirements.
- [docs/concept.md](docs/concept.md): authoritative thesis proposal.
- `aidlc/`: AI-DLC project memory and development records.
