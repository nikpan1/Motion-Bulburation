# PhaseLens annotation guide, version 1

**Purpose:** create independent observational labels and expert task-relevance judgments for paired exercise repetitions. **Status:** prospective protocol; no human annotations have been collected by writing this guide. The JSON Schemas are [`observation-v1`](../../configs/annotations/observation-v1.schema.json) and [`expert-review-v1`](../../configs/annotations/expert-review-v1.schema.json).

## Roles and permitted claims

| Role | Can label | Cannot infer from the clip alone |
|---|---|---|
| Trained movement observer | Source-time phase anchors, visibly changed regions and intervals, motion/timing/order/omission differences, visibility and uncertainty | Whether a difference violates this patient's prescription, causes harm, or requires a therapeutic change |
| Qualified trainer/physiotherapist in a separately documented task context | Relevance of a *specific observed difference* to the supplied task instruction; optional practical wording within their competence | Universal medical safety from similarity or a diagnosis without the appropriate clinical process |
| Synthetic fixture generator | Exact injected transformation, affected signal/channel and programmed intervals | Human-observed significance or expert agreement |

Observer records and expert records use different schemas and provenance values. A synthetic transformation is stored as generator truth, never backfilled as a human label. Expert review references observer `difference_id` rather than overwriting its observation. A recommendation is a separate, attributable expert action; PhaseLens's automatic output in this stage is an evidence-backed *observation*.

## Prepare each pair

The coordinator verifies source and permitted use, creates random `pair_id`s, supplies the same intended exercise task and a clip of **one** complete repetition per side, and records two source asset IDs and clip hashes privately. An observer sees the two videos, playback controls, original timestamps, and no system predictions, model confidence, method identity, perturbation condition, prior labels or subject identity beyond what is visible. The title or instruction is withheld at this stage where practical, because task relevance is rated in a second stage. If task identity is genuinely uncertain, record `unsupported_input` or `uncertain`, not an invented movement error.

The expert sees the pair, the instruction with its version and intended cadence if any, and an anonymized observation to rate. The expert does not see model outputs or the other expert's rating before submitting. For a fair observed-difference comparison, give all reviewers the same synchronized clips and original timestamps. Blinding is imperfect when a perturbation is visually obvious; record this limitation.

Use **seconds in each original source video**, not frame indices or a warped timeline. Intervals are half-open `[start_s, end_s)` and must be within the supplied crop. `null` indicates no matching interval on that side for a genuine omission; it is not a 0-second interval. An omission without a defensible nonzero execution interval cannot enter the region–time F1 denominator and must be counted separately under the [metric protocol](metrics.md). Assign a region from `whole_body`, `head_neck`, `torso`, `left_arm`, `right_arm`, `left_leg`, `right_leg` or `other`; use `other` only with a note. Left/right refer to the **person in the video**, not the viewer. A mirrored recording must be flagged in pair metadata before labeling and not silently swapped.

## Label in this order

1. **Usability and visibility.** Choose `ok`, `insufficient_observation`, `ambiguous_alignment`, or `unsupported_input`. Mark per-side intervals where a region is visible, partly occluded or unobservable. A technical file/decode failure is reported to the coordinator, not interpreted as an exercise result. If too little of the relevant region is visible, do not guess a difference; record `insufficient_observation` and the reason.
2. **Phase anchors.** Mark repetition start and end and any visually supported direction change or hold start/end on *each* video. Pair anchors only where correspondence is defensible. Use ordinal indices to distinguish repeated poses. Do not force a unique pairing when a repeated posture makes several plausible; use `ambiguous_alignment` and list the plausible anchor or interval alternatives in notes. If a phase is genuinely omitted, one side may be `null` with a reason.
3. **Temporal events.** Mark a pause/hold, acceleration/deceleration, cadence change, order inversion, or omitted phase with source intervals on both sides where possible. Global speed change is a timing observation even if it is later rated task-irrelevant. A change in timing must not be silently consumed by elastic alignment.
4. **Local observed differences.** For each distinct region and source interval, create a stable `difference_id`, `kind` (`movement`, `timing`, `order`, `omission`, `uncertain`), affected regions, evidence note, and observation confidence (`high`, `medium`, `low`). If only the reference segment exists because the user omits it, set the execution interval to `null`. If a difference cannot be localized or may be camera/pose-estimation artifact, use `uncertain`, describe the competing explanations, and leave significance for the expert. **No difference** means an empty `differences` array, not a fabricated zero-score event.
5. **Expert task relevance, separately.** A qualified reviewer receives the task instruction and rates each `difference_id` as `consequential`, `not_consequential`, or `uncertain`, explaining the judgment and relevant context. The reviewer may flag an observation as unsupported by video. A global tempo difference could be irrelevant in a free-tempo drill and consequential in a prescribed four-second hold; the observation is the same, the instruction changes its relevance. An expert may suggest wording within their role, but clinical recommendation requires its own validated use context.

The schemas define record shape; the coordinator additionally validates crop bounds, interval order, referenced IDs, labeler role, and asset hashes against the dataset manifest. Body-region terms are an evaluation vocabulary, not exercise-specific rules. Do not infer 3D depth or physical units from monocular image coordinates when they are unavailable.

## Worked cases

| Case | What is visible | Observer record | Expert record |
|---|---|---|---|
| **Positive local movement difference** | The demonstrator's right arm rises throughout the matched middle phase; the participant's right arm stays lower with a clear view | `movement`, `right_arm`, matched middle-phase source intervals, high confidence; timing event absent unless separately observed | Consequential only if the task instruction makes arm elevation relevant; otherwise possibly not consequential |
| **Negative event case** | Same trajectory and approximate phase order in both clips; camera and region are visible | `ok`, anchors present, `differences: []`. Do not invent an event to fill a form. | No per-event review; may give a global “no rated difference in observed regions”, never “safe technique” |
| **Tempo-only ambiguity** | Participant is uniformly slower; instruction does not specify cadence | `timing` global change, no local movement event after defensible phase pairing | `not_consequential` for free-tempo task, `consequential` if documented cadence is integral; otherwise `uncertain` |
| **Occluded or repeated-pose ambiguity** | Wrist disappears behind torso in the alleged deviation or two similar poses permit alternative alignments | Visibility `unobservable` or `ambiguous_alignment`; do not force a right-arm error; record alternatives and low/uncertain confidence | `uncertain` or unable to rate, not a corrective instruction |
| **Omitted hold** | Reference visibly pauses; execution proceeds without a pause | `omission`/`timing`, reference hold interval present, execution interval `null` when no corresponding phase exists | Depends on documented task purpose and cadence |

`uncertain significance` is an expert relevance category, whereas `uncertain` observation means the visual evidence itself is unclear. Keep these uncertainties separate in exports and analysis.

## Disagreement, adjudication and quality checks

Before any reconciliation, retain both reviewers' records, timestamp/version, role, and blinding details. At least **20 of the first 80 pilot pairs** are double-labeled by independent observers, stratified to include positives, negatives, occlusions and tempo changes; at least **20 of the 40 expert-reviewed pairs** are double-rated by qualified experts. This is a feasibility/clarity check, not a powered inter-rater study. Report agreement on status and region, temporal overlap of matched intervals, and ordinal/nominal relevance agreement with a confusion matrix; report raw proportions alongside any kappa because prevalence and small samples make kappa unstable. A coordinator adjudicates disagreements only **after** the independent records are saved and never erases them. Unresolved disputes remain `uncertain`.

Quality gates: asset/crop identifiers agree with the manifest; intervals are bounded and half-open; phase order is chronological on each side except explicit order-change labels; every rated `difference_id` exists; labels with unobservable regions cannot be high-confidence movement observations; no `ok` case has a hidden full-clip occlusion; and blinded reviewers did not see system predictions. A failed gate sends the record back for correction with a revision trail.

## Practical pilot budget and authorization

The proposed **80-pair pilot** has one six-minute observer pass per pair (8 h), 20 second passes (2 h), one eight-minute expert pass on 40 selected pairs (5.3 h), 20 second expert passes (2.7 h), 20 six-minute adjudication passes (2 h), and four hours of calibration/training: approximately **24 h direct work**, reserve **30 h** with administration and rework. These are planning estimates, not completed annotations. Expand or reduce the sample based on measured annotation time and whether new-person/new-family strata can be populated; 80 convenience pairs cannot prove broad generality.

Any newly recorded people require the applicable institutional ethics review/authorization, recording and analysis consent, retention/deletion plan, and a lawful basis for sensitive video processing. Existing datasets require compliance with license and access conditions. Store identifiable RGB data in access-controlled, ignored artifact storage; keep versioned labels pseudonymous and suppress examples that cannot be shared. Clinical/patient recruitment requires separate oversight. Do not ask anyone to perform potentially harmful faults to create positive cases; controlled digital perturbations can provide distinct engineering fixtures.

The next operational step is a small calibration set, a timed dry run by human observers, and schema/wording revision **before** locked-test annotation. This guide does not imply that human review has happened.
