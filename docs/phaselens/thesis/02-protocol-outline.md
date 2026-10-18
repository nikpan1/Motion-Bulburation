# Thesis draft — Chapters 3–6: Methods and validation outline

**Status:** prespecified methods outline, not a claim that RGB experiments or expert reviews have occurred. Use with [the scope](../poc-scope.md), [experiment charter](../experiment-protocol.md), [annotation guide](../annotation-guide.md), and [metric specification](../metrics.md). Methods that change after validation are versioned; the locked test is not recycled as a design set.

## 3. Data, provenance and observation units

The experimental unit is one reference/execution pair for the same intended exercise task, with one completed repetition on each side. Inputs have original timestamps, crop bounds, source identifiers and rights/provenance metadata. A manually selected crop is allowed for the first PoC; a future automatic segmentation module is a separate research question. Engineering begins with a locally accessible real RGB pair (Plan 1 P1-05), then a wider authorized corpus and human annotation where permissions allow. Controlled synthetic fixtures provide exact transformations for unit/regression tests, never a substitute for human relevance judgments.

For each video, an adapter returns a versioned pose sequence with skeleton definition, joint order, coordinate frame, unit, timestamp, visibility and representation type. Unknown depth or an occluded joint is represented as unavailable, not as a confident value of zero. Pose normalizations may remove camera translation and body scale when justified, but the raw timestamps and provenance are preserved. A same-view 2D engineering baseline is explicitly restricted to that domain; any cross-view hypothesis requires a camera-aware 3D representation or validated alternate view-invariant method.

Dataset splitting groups every view, crop, derived repetition and synthetic edit of a source recording. Separate reports consider unseen people, unseen exercise families, and both. Reference video is supplied at test inference as task context; expert labels on test references remain unavailable for tuning. A pre-trained pose model's unknown exposure to source videos is acknowledged. The split manifest and audit serve as executable provenance; an insufficient number of independent groups downgrades results to engineering evidence.

## 4. Pipeline and model candidates

The implementable path is:

```text
authorized RGB pair + optional crop
  -> decode and validate original timestamps
  -> pose observation with masks, skeleton map and coordinate metadata
  -> normalize and check observation quality
  -> phase features and a shared monotone reference/execution correspondence
  -> movement difference head + separate timing difference head
  -> region/time candidate selection and evidence verification
  -> versioned JSON result + paired playback + run manifest
```

**Baselines.** Compare equal-clock or linearly resampled pose distance, then DTW on the same observed features and visibility masks. These are genuine measured baselines only when run on the same eligible pairs and operating points as the proposed system. The historical synthetic DTW pilot is a regression reference, not a baseline result on RGB. A representation-learning baseline can use existing temporal cycle-consistency or contrastive ideas if its training data and weights are controlled. Close published exercise-assessment systems are compared numerically only if their implementation and permitted evaluation conditions can actually be reproduced.

**Proposed candidate.** A shared phase encoder supplies features to a monotone alignment path; a movement branch compares corresponding body-region trajectories while a timing branch inspects path slope, holds, omissions and order constraints. A common path avoids explaining each limb by a different temporal alignment that might hide poor coordination. A model can learn sequence features and relevance weights across task families, but exercise names do not dispatch rule tables. Soft alignment may be used during learning; inference may use a discrete path if empirically justified. Candidate losses include phase consistency, movement contrast, masked reconstruction and path regularization. Their weights and architecture are selected on validation, with an ablation for each substantive component.

**Abstention.** Visibility, pose confidence, contradictory units, wrong-task evidence or multiple plausible alignments can prevent a specific claim. `insufficient_observation`, `ambiguous_alignment` and `unsupported_input` are valid distinct results; decoding or program errors are technical failures. Coverage, failure causes and performance on eligible cases are reported together. A result status of `ok` describes evidence availability, not movement correctness.

## 5. Annotation and measurements

Independent observers mark phase anchors, temporal events, body-region intervals, missing visibility and observed differences from randomized pairs while blinded to model outputs and perturbation identity. Qualified experts later see a versioned task instruction and separately rate the relevance of those observed differences. A subset is independently double-labeled; raw disagreement is retained before adjudication. The [annotation guide](../annotation-guide.md) specifies roles, positive/negative/ambiguous cases and a pilot budget. Recruitment, identifiable video processing and any clinical context require the applicable institutional and data-use permissions. A pending annotation plan is never presented as an expert-approved finding.

The primary localization measure is one-to-one matching of region–time events within eligible repetitions, summarized as F1 with explicit handling of duplicate predictions and no-positive cases. Secondary measures are false observations per repetition on negative/tempo-only pairs, phase correspondence anchor error, timing-event recall, abstention coverage and latency after clip completion. Exact thresholds and missing-data denominators are delegated to the frozen [metric specification](../metrics.md) and its executable configuration. Thresholds are selected on validation, then held fixed for locked test. Pooled and scenario-specific estimates are reported; uncertainty uses clustering by people and exercise families where sample size permits.

For RQ3, the model's highest-ranked evidence segment is replaced with a reference-consistent candidate of equal temporal support. Alignment and assessment are rerun. The resulting change in the target score is compared with random segments matched for duration and visibility. This measures whether the model relies on the highlighted pixels/poses under that intervention. It does not prove that changing a patient's movement would cause a clinical improvement. The exact replacement operator and possible distribution shift are documented, with sensitivity analysis using more than one intervention construction if feasible.

## 6. Claim-to-evidence map

| Intended claim or question | Required material | Deciding metric / comparison | Responsible future checkpoint |
|---|---|---|---|
| The software can process the stated inputs and return auditable statuses | Authorized real RGB engineering pair, versioned contract fixtures | Decode/contract tests, source timestamp trace, failure-state examples | P1-04/05/10; P2-01–12; P5 integration |
| Tempo-only nuisance creates fewer false movement observations (H1/RQ1) | Controlled tempo cases and human-labeled negatives, held-out family/person pairs | False observations per eligible repetition vs linear resampling and DTW at locked operating point; local-event recall guardrail | P1-07/08/09; P3 baselines; P4 learning; P5 locked evaluation |
| Local movement differences remain localized (H1/RQ1) | Known synthetic perturbations plus independently observed human events | Region–time F1 and movement-event recall, per scenario | P1-07/08/09; P3; P4; P5 |
| Timing differences are retained (H2/RQ2) | Shortened-hold, omission, order and cadence-constrained cases | Timing-event recall against movement-only and timing-head ablation | P1-07/08/09; P3; P4; P5 |
| Explanations reflect model reliance (H3/RQ3) | Source-traceable paired segments and controlled replacements | Intervention score change relative to matched random segments after realignment; stability | P4 evidence and ablation; P5 evaluation |
| Transfer/abstention limits are known (H4/RQ4) | Group-separated new-person/new-family/combined subsets; camera and occlusion strata | Localization, timing, failure and coverage by stratum; pretraining overlap audit | P1-05/06/08; P2 uncertainty; P5 evaluation |
| Differences prioritized as relevant to a supplied goal | Task instructions and independently qualified expert review | Agreement, calibrated relevance and disagreement analysis | P1-08 protocol; P4 rating integration; P5 human evaluation |
| A medical safety or therapeutic efficacy claim | Separate clinical design, authorization and outcomes | **Outside this thesis PoC**; no proxy is accepted | No PhaseLens checkpoint implies it |

The proposed 20%/5-percentage-point RQ1 target is **not** an observed outcome. A lower baseline false-observation rate of zero has no meaningful relative improvement percentage; report absolute differences and enforce no increased false observations for that slice. The thesis must present negative and inconclusive outcomes under the same table, not delete failed baselines or abstained cases.

## Reproducibility and threats to validity

Every run should identify code revision, dependency environment, data and split versions, input hashes, seed, model hash, configuration hash and whether inputs are synthetic or real. Storage separates small metadata from ignored RGB recordings and model weights. Reproduction instructions disclose which inputs require authorization. Technical latency is measured on identified hardware. A failure to reproduce a source method is documented as a literature/access limit, not called a comparison result.

Key threats include noisy monocular pose, camera and anthropometric confounding, temporal annotation ambiguity, selection bias in trainer references, correlated clips from the same person, incomplete exercise-family diversity, expert disagreement, possible pretraining overlap, and intervention artifacts outside the training distribution. The study measures these where feasible and narrows claims where it cannot. No camera-only resemblance metric can certify correct or safe exercise technique without task context and appropriate outcome validation.
