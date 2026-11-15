# S4. Explanations users can understand and act on

[Polski](../../pl/development/s4-user-explanations.md)

| Field | Value |
| --- | --- |
| Status | Partial · [S4 results](s4-results.md) |
| Objective | Help a person reviewing a squat recording identify what to try, when to try it and why the system suggests it, while understanding what the result can establish. |
| Starting point | [S3 implementation](s3-model-guided-feedback.md), [S3 results](s3-results.md) and the current Motion Lab export of `full-body-replay`. |
| Scope | Squat and knee feedback supported by existing S3 evidence, deterministic Polish and English explanations, and the Motion Lab feedback panel. |
| Deliverables | A pinned S3 baseline, a new explanation contract and panel, automated evidence and replay checks, a user evaluation protocol and findings, and a decision on whether to make S4 the default. |

## What the current solution communicates

S3 links the matched interval, supported angles, evaluated model change and selection to saved records. Motion Lab shows the explanation above the clips and can jump both clips to the matched moment. This makes it possible to verify the explanation. The 13,422 checks reported for P4 tested consistency with evidence; they did not measure whether someone understood or could use the cue.

The active export for `PM_038-r018-c18` (P1/K1, linear) contains three selected cues and seven alternatives in one selector. The first explanation starts with elapsed time and two means before telling the user what to try. The peak 12° change in the model is phrased as something to aim for while moving. The alternatives refer to a suggestion “above”, even though the panel shows one interval at a time. DTW for the same pair could not establish a usable match and has no explanation artifact; the viewer can expose raw diagnostic codes in its place. In the separate P2/K2 replay, the first cue concerns the other knee; it comes from a separate route and model, so the two results do not establish which cue is correct.

## Proposed result

- **What and when:** Open with one short cue from the highest ranked eligible S3 proposal. Use the person's own left or right side and a supported phase or the saved elapsed interval. Show the other selected cues on request, separately, with a note that they were assessed separately. Keep duplicates and overlapping alternatives in diagnostics.
- **Why and what to check:** Say what the model estimated in the matched part of the two clips, and how the simulated change affected that comparison. Link directly to the saved interval on both clips, with a highlighted segment, a matched still and replay on demand. Use repetition time in the label; keep source frame indices in diagnostics. Preserve original-speed playback by default.
- **Evidence and limits:** Put the query, reference and predicted values, the peak modeled adjustment, the selection reason and links to source claims in expandable details. Distinguish a peak in a modeled coordinate from an average comparison angle. Verify “closer to the reference” from the relevant saved measurements; if only the composite objective improved, explain that distinction in details. Reference proximity and model checks do not establish proper technique, a cause of the difference or a guarantee about what will happen.
- **When there is no cue:** Distinguish a valid comparison with no qualifying interval, a tested change with insufficient improvement, evidence that was withheld, and a comparison that could not be made. Explain the cause in plain language and offer a relevant next step only when supported. For example, “We couldn’t match the same part of the movement in these clips closely enough to suggest a change.” A processing error gets its own message. Keep raw codes in diagnostics; never switch alignment methods silently.
- **When variants differ:** If two recorded variants are explicitly compared, show meaningful differences in availability, side or direction and keep the evidence attached to each. A missing comparison means stability could not be checked across variants. Keep the active variant visible and avoid an unsupported confidence score or a combined cue.

Example based on the first selected episode in the current replay:

> Try bending your left knee a little less near the lowest point of this squat. **Show the matched part (1.53 to 2.53 s).**
>
> The model estimated more bend in your left knee than in the matched part of the reference. In the simulation, the adjustment brought the estimated bend closer to the reference.

The details would show the three estimated means (77.7° in the recording, 49.4° in the reference and 66.3° in the simulation), the separate 12° peak model change, and the evidence for picking this cue. The phase label refers to an interval containing the bottom on the recorded phase map. If a phase is ambiguous or unavailable, show the interval and omit the phase label.

## Steps

| ID | Status | Action | Depends on | Expected output | Completion criterion | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| S4.1 | Done | Freeze the S3 baseline and build a case set for evaluation. | S3 | Manifest under `configs/s4/` with the S3 renderer, viewer, original clips and evidence hashes; separate development and evaluation cases. | Reproduce the baseline from saved evidence. Cover left and right, both directions, a short interval, an uncertain phase, multiple cues, no qualifying interval, insufficient improvement, unavailable alignment, missing evidence, processing error and variant disagreement. Label synthetic cases separately. | [Baseline](../../../configs/s4/baseline.json) |
| S4.2 | Done | Specify the bilingual message contract and evaluation rubric. | S4.1 | Status and reason mapping, cue and details examples, expected answers and frozen study protocol under `configs/s4/` and the paired documentation. | Every supported state has a user facing outcome and a source requirement. Examples cover navigation, what was estimated versus simulated, how to read a missing cue, and wording to avoid. Freeze measures and thresholds before evaluation. | [Baseline and study rubric](../../../configs/s4/baseline.json) |
| S4.3 | Done | Generate versioned structured explanations from saved S3 records. | S4.2 | S4 artifacts under `data/poc/runs/s4/` with localized cue, rationale, scope, diagnostics, stable episode IDs and claim links. | Regenerate deterministically without running pose estimation, fitting or search. Verify source hashes and references; missing or inconsistent required evidence produces no actionable cue. Audit both languages, with no unsupported claims, wrong sides or wrong directions. | [Cue records](../../../data/poc/runs/s4/PM_038-r018-c18/) |
| S4.4 | Done | Integrate the feedback panel with the saved replay. | S4.3 | Primary cue, interval controls, extra cues, expandable evidence and localized no-cue states in Motion Lab. | A browser walkthrough verifies the saved interval and both matched clip positions, including when the clips differ in timing. If alignment is unavailable, hide navigation to a matched moment. Verify keyboard operation, narrow layout, locale fallback, variant and episode changes, and backward compatibility of S3 exports and saved replay links. | [Browser check](../../../data/poc/runs/s4/browser-check.json) |
| S4.5 | Partial | Compare comprehension for S3 and S4 and review whether cues fit the clips. | S4.4 | Responses and scoring under `data/poc/runs/s4/`, plus an independent assessment of cue appropriateness. | Compare the same clips and source records, reverse the order across readers and rotate cases so a reader never sees both versions of a case. Two independent reviewers with experience teaching or analyzing squats assess the cue against the clip, record disagreements and adjudicate critical issues. Report denominators, uncertainty and recurrent errors. | [S4 results](s4-results.md) |
| S4.6 | Done | Publish results and decide whether S4 should become the default. | S4.5 | Paired `s4-results.md` reports and a documented rollout decision. | Apply the frozen criteria below. Publish failed, unavailable and inconclusive outcomes separately. Keep S4 optional while a quality criterion remains unmet or human evidence is missing. | [S4 results](s4-results.md) |

## How to tell whether it improved

Run a small Polish pilot with a target of 24 adults who record or review their own exercise. Use matched sets of selected and no-cue scenes and a counterbalanced comparison of the two panels. Ask open questions before showing the answer key or technical details. Score a selected scene as understood only if the reader can restate the anatomical side, direction, relevant phase or interval, and reference-relative reason. Score no-cue scenes separately: can the reader explain why the system did not suggest a change, without inferring that it endorsed the movement? Measure time to locate the correct clip segment, perceived usefulness and whether readers mistake a modeled estimate for a requirement or guarantee. English explanations undergo bilingual parity review; report usability by language if an English pilot is also run.

Proposed release criteria, to be frozen in S4.2:

- **Evidence and replay:** All required claims and interval links resolve in both languages on the frozen cases, with zero wrong side, direction or interval and no actionable cue when required evidence is missing. No unresolved critical issues in the independent review, including an instruction reviewers judge unusable for the shown interval or an unsupported technique claim.
- **Comprehension:** At least 80% of S4 selected-scene responses are complete, with a gain of at least 20 percentage points over S3. At least 80% of S4 no-cue responses identify the reason correctly. Report raw counts and intervals that account for repeated answers from the same reader. If the pilot is missing or too uncertain to support the rollout, report the result as inconclusive.
- **Calibration:** At most 10% of S4 responses interpret the result as a universal rule, evidence of correct technique or a guaranteed outcome, and the rate does not increase against S3. Time to locate the segment and perceived usefulness are secondary outcomes.

The comparison measures the combined effect of the new copy and panel on comprehension. It does not measure changes in exercise technique. P4 is development footage and P5 was inspected in S2. A broader claim about new recordings requires a separately collected evaluation set. Keep alignment, pose estimation, models and proposal ranking frozen for this comparison; record any evidence failures that need upstream work in the results. A new generator, additional exercises, an LLM and a larger 3D redesign are outside S4.
