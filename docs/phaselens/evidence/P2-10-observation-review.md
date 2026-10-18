# P2-10 — Visual review of real side-view observations

On 2026-10-18, the reviewer inspected the locally generated overlay contact
sheets for the **entire time span** of both engineering recordings: one
preview at about every original-source second, from 0 to 34 s for the
reference and from 0 to 19 s for the execution. The 3 Hz model observations
and source-frame mapping cover 103 and 60 frames respectively. Local sheets:

- `.artifacts/phaselens/runs/p2-reference-gate/overlay-contact-sheet.png`
- `.artifacts/phaselens/runs/p2-execution-gate/overlay-contact-sheet.png`

The source files' rights are limited to an internal noncommercial engineering
smoke test, so no extracted human-image thumbnails are committed here. The
contact sheets can be regenerated through the [CLI guide](../observation-extraction.md).

| Source interval | What was actually visible | Observation finding |
| --- | --- | --- |
| Reference 0–5 s | Side-view person descends and returns upright; GUI counter reaches one. | Skeleton generally follows head, trunk, arms and legs through the first full cycle. Far-side facial landmarks intermittently disappear. |
| Reference 7–12 s | Another descent and rise; counter reaches two. | A second completed cycle is visible; near/far limbs overlap in the side view. |
| Reference 13–34 s | Several further cycles; GUI counter reaches five by the end. | One selected person persists; no observed identity swap or missing-person frame. The contact-sheet resolution and existing GUI pose lines limit a fine left/right audit. |
| Execution 0–6 s | One person lowers from standing into a squat. | Skeleton follows the visible outline; lower-leg and arm landmarks overlap across sides. |
| Execution 7–19 s | Person remains low and does not return to standing in this file; GUI counter stays at zero. | **No completed repetition.** This pair can verify ingestion, but cannot supply a full reference/execution repetition comparison without abstention or a new complete execution. |

The source videos themselves are screen recordings of an earlier analysis
application. Text such as “Knees Behind Toes”, “Heels Off Ground” and
“Excessive Spine Flexion”, the rep counter and pre-existing colored lines are
**upstream GUI output**, not expert truth or PhaseLens labels. They can also
obscure a precise visual audit of our own cyan/yellow overlay. The observer
did not detect a visible person switch. The raw quality log has 11 reference
and 4 execution long low-score joint runs, dominated by the far-side eye/ear;
execution also has one right-elbow run. There were no `no_person` or
`out_of_frame` states in either full run. No geometric landmark ground truth
exists for a numerical pose-error claim.

Both available videos are side views and apparently show the same person.
**Front view, changed body proportions, multiple people, severe full-body
occlusion, cross-view matching and an independently filmed challenging pose
were not available or tested on real footage.** Overlap of near/far limbs in
the squat and the prolonged bent position are the available difficult cases.
Deterministic reflection/missingness fixtures test code behavior, not those
unavailable real conditions. This is an observation review, not a judgment of
exercise correctness.
