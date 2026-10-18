# P1-11 evidence — introduction and methodology outline

**Date:** 2026-10-18. **Status:** draft acceptance criteria met; the thesis and measured RGB results remain future work.

- [Introduction draft](../thesis/01-introduction.md) develops the problem, motivation, four questions, hypotheses, contribution boundary, related-work positioning and eight-chapter map. It labels the existing RMSE/phase-MAE numbers as **synthetic arbitrary-unit alignment measurements**, not RGB or clinical findings.
- [Methodology outline](../thesis/02-protocol-outline.md) specifies source-aware data/pose contracts, group splits, baseline and proposed pipelines, annotation roles, metrics, abstention and intervention testing. Its claim-to-evidence table maps each intended claim to required data, metric and responsible P1–P5 checkpoint. The medical safety/efficacy row is explicitly outside the PoC.
- Both drafts state why closeness to a single reference cannot establish exercise correctness or safety: task intent, individual anatomy, camera, occlusion and expert/clinical context are independent factors.

**Verification performed:** local relative-link check over Plan 1 protocol/thesis drafts reported `missing_links []`; `git diff --check` exited 0. Literature detail, experimental results and final thesis prose will be updated only as their evidence becomes available.
