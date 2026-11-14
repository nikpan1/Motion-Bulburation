# Proof-of-concept results

**Continue with a separately specified research experiment.** Traceable computation exposes integration limits but does not establish better feedback quality. Primary S2 acceptance remains Partial because metric P2 model cells lack independent physical calibration. The separately labeled normalized diagnostic is useful evidence, not a retroactive change to that criterion. See the [final matrix](variant-matrix.md).

## Component findings

[E1, pose routes](pose-comparison.md), completed all 33 development query views and four reference views with both estimators. P1/P2 knee-angle agreement was 8.497 degrees under the declared common mask and performance-macro aggregation. P2 had greater observed coverage in this sample; that fact does not establish greater accuracy. Provisional reference diagnostics do not select a winner.

[E2, body models](model-comparison.md), held P1 observations and all comparison rules fixed. Both models fitted 2665/2901 query frames without computed constraint failures. Their shared knee features differed by 0.163532 degrees on average. K1 produced 40 candidates and K2 38; all passed their own B2. The difference came from an invalid phase window selected by K2 in one case, not rejection by model constraints. E2 did not demonstrate a selective benefit from this validation layer.

## Final combined matrix

The [frozen matrix](variant-matrix.md) records all 670 primary outcomes across 33 DEV and 34 held-out views: 354 complete, 24 failed and 292 unavailable. Of these, 268 unavailable cells require missing P2 physical calibration; 24 P1-B2 cells depend on failed B1 comparisons. A separate 268-cell normalized P2 diagnostic completed, retaining its nonmetric scope. Two participants supply 38 performances, not 67 independent trials.

Both P1 models reconstruct 2665/2901 DEV and 2316/3250 held-out query frames; normalized P2 reconstructs all these frames under its separately declared unit and residual cutoff. All computed reconstruction constraints pass. P1 B2 accepts 40/40 and 38/38 DEV proposals for K1/K2, and 32/32 held-out proposals for each model. Normalized P2 accepts 51/55 DEV and 54/54 held-out proposals for each model. The four DEV filters per model are numerical assembly guards, not demonstrated anatomical impossibility. No anatomical selectivity or improvement in feedback quality has been demonstrated.

The next experiment can ask whether explicitly normalized biomechanical geometry suffices for angular feedback, without presuming physical anthropometry is required for that research objective. Separately assess contact/coupled effects and feedback quality. A hypothesis, not a general conclusion, is that constraining the reference with the same model family limits extra selectivity from joint-range checks alone. Future changes must use a new declared protocol; the evaluated held-out participant cannot remain an untouched test subject for retuning.

All 67 case outcomes survived public CLI verification unchanged; 272 host tests and the independent artifact audit passed. Detailed coverage, unit-separated residuals, failure reasons, calibration provenance and bilingual review links are in the matrix document.

## Historical S2.20 baseline

The following measurements predate E1/E2 and the final matrix. They are reproducible snapshots, not the complete current experiment.

## Scope and reproduction

This analysis covers **33 development view-cases from 18 physical performances of one participant, PM_038/P4**, with P1 MediaPipe Full, K1 Rajagopal2016 and the fixed input-derived R1. Views of the same performance are not independent trials or participants. Four reference view-cases are counted separately and deduplicated; three excluded cases are metadata outcomes. At this baseline stage the held-out participant had not yet been evaluated. The [frozen protocol](../../configs/comparison.json) uses A0 linear alignment with 101 progress samples, a 10° proposal threshold and five consecutive original frames around the deepest phase.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation summarize-results --batch-dir data/poc/runs/s2-19 --output-dir data/poc/runs/s2-20
.venv/Scripts/python.exe -m pytest -q
```

All numbers below are derived from [results.json](../../data/poc/runs/s2-20/results.json). Its `input_artifacts_sha256` records every consumed JSON artifact, and `cases` links each comparison to its report descriptor and fit diagnostics. The summarizer checks cache hashes, frozen model/protocol identity, source features and exact regeneration of alignment, candidates and bilingual feedback. Missing results from a failed stage remain unavailable; missing or changed evidence claimed complete raises an error.

## Runtime and data availability

The first **mixed-cache** batch took **474.74 s**: 31/66 pose calls and 31/66 IK calls were cache hits, while all 31 B2 validation calls were new. The identical warm batch took **69.77 s**, with 66/66 pose, 66/66 IK and 31/31 validation cache hits. These are observed local runtimes, not controlled performance benchmarks. Cached artifacts retain their original inference/solver timings, which are not counted as new execution time. Sources: `runtime`, the [first summary](../../data/poc/runs/s2-19/history/summary-001.json) and [warm summary](../../data/poc/runs/s2-19/summary.json).

All 33 scored queries have B0 reports. B1 and B2 each have 31 complete pipelines and two explicit failures. A complete pipeline may withhold feedback. Query coverage uses **2,901 original view-frames** as its denominator; repeated reference frames are excluded. Sources: `case_outcomes`, `feature_coverage_queries`, `reconstruction`.

| Query feature | B0 valid frames | B1 valid frames |
| --- | ---: | ---: |
| Left knee flexion | 2,901 / 2,901 | 2,665 / 2,901 |
| Right knee flexion | 2,795 / 2,901 | 2,665 / 2,901 |
| Trunk inclination | 0 / 2,901 | 0 / 2,901 |

Trunk inclination remains unavailable because the upward axis is unverified. Reconstruction accepts 2,665 frames; 56 have invalid input observations and 180 belong to two whole-case preparation failures below the fixed 80% input coverage requirement. This is a loss of available geometric observations relative to B0, not evidence that the remaining measurements are more accurate. The four unique references contribute a separate 284/284 accepted frames.

## Reconstruction and declared model checks

Across 21,320 finite query joint-center distances, RMS distance to the visual observations is **0.03342 native m**, and the largest individual distance is **0.11434 native m**. The four unique references have RMS **0.03282 native m** across 2,272 distances. RMS is the square root of the mean squared joint-center distances, pooled over computed frames. The single-marker maximum is not the per-frame RMS used by the solver's acceptance rule. These values describe fitting in the estimator's declared coordinate scale, not physical measurement accuracy or error against motion capture. R1 scaling is estimated and remains unvalidated. Source: `reconstruction` and the linked native fit caches.

All **2,665 computed query frames** and **284 reference frames** pass the recorded range, lock and coupling checks. No recorded range or lock violations occur; maximum coupling residual is 0 rad. Uncomputed frames do not count as passing. Local body geometry is unchanged in all 33 query and four reference records. Placeholder ranges for dependent patellar coordinates are omitted; their coupling is checked instead. These are model constraints, not measured individual anatomical limits.

B2 accepted **40 individual proposals**, covering **200 original-frame evaluations**; all 200 pass the recorded proposal constraint checks. No proposal was filtered out in this development sample. The largest recorded coupled landmark movement is **0.314879 native m**, at the left ankle in `PM_038-r009-c17`, original frame 980, candidate `1dadb5d806f933f30717e2c8`. See `validation.maximum_landmark_effect` and its [actual validation record](../../data/poc/runs/s2-19/cases/PM_038-r009-c17/B2/validation.json). Ground contact, balance, dynamics, clinical suitability and combined application of proposals were not checked. Acceptance therefore cannot establish that applying the adjustment is appropriate.

## Proposal and feedback changes

Candidates are matched by case and side, because their content-derived IDs change between B0 and B1. Across the 31 comparable cases, **37 side pairs** match: 26 have a smaller absolute reference deviation and 11 a larger one after reconstruction; none is numerically unchanged. No matched direction reverses, 14 side-pair ranks change, and 11 side pairs use a different original phase window. Two sides appear only in B0 and three only in B1. The two failed B1 cases are unavailable comparisons, not filtered proposals. Source: `candidate_changes` and `cases[].candidate_changes`.

| Feedback record status | B0, 33 cases | B1, 31 cases | B2, 31 cases |
| --- | ---: | ---: | ---: |
| Proposed / accepted by declared model checks | 41 | 40 | 40 |
| Withheld | 7 | 5 | 5 |
| Within tolerance | 13 | 12 | 12 |

These are record counts, not case counts; a case can have two side-specific records or one whole-phase withholding record. Different denominators make a smaller withheld count unsuitable as a quality comparison. B2 preserves all 40 B1 proposals and their ranks in this sample. It contributes traceable checks, but there is no observed filtering benefit here. Source: `feedback_statuses`, `validation`.

All **175 feedback records**, comprising **350 PL/EN texts**, exactly match regenerated evidence; zero mismatches were found. This checks text-to-measurement consistency, not clarity, usefulness or correction correctness. No expert evaluation has been performed. Source: `text_evidence`.

## Concrete cases

- **Smaller and larger deviation in the same phase:** [PM_038-r002-c17](../../data/poc/runs/s2-19/cases/PM_038-r002-c17/report/report.en.html), frames 240-244. The right-knee proposal changes from −29.529° in B0 to −27.514° in B1, while the left changes from −22.891° to −23.360°. These illustrate opposite numerical changes, not established improvement and degradation of advice. Both B1 proposals pass B2.
- **Unchanged decision:** [PM_038-r012-c17](../../data/poc/runs/s2-19/cases/PM_038-r012-c17/report/report.en.html) has two within-tolerance records in all three variants and no actionable proposal.
- **Withheld phase:** [PM_038-r002-c18](../../data/poc/runs/s2-19/cases/PM_038-r002-c18/report/report.en.html) has no suggestion because observations at the selected deepest phase are unreliable. B2 preserves that withholding; it is not an anatomical rejection.
- **Loss of the reconstruction route:** `PM_038-r003-c18` and `PM_038-r010-c18` have input coverage of 68/90 and 62/90 frames respectively, below 80%. Their B1 preparation fails and B2 is unavailable; B0 remains inspectable. See their entries in `cases` and the linked fit diagnostics.

## Shared features versus native reference trajectories

Validated ground-truth metrics remain **null**. Source synchronization, units and anatomical mapping have not been established. A separate, explicitly provisional diagnostic compares the same query's video-derived knee flexion with its stored native reference trajectory, not with the trainer/reference repetition used to generate suggestions.

The diagnostic assumes the same zero-based inclusive original-frame slice, resamples each series to 101 normalized-progress samples without bridging gaps, and uses the intersection of valid B0, B1 and native observations for each knee. Thus both variants use the same **6,094 feature-samples**. Native angles are computed from hip-knee-ankle geometry; their angular definition does not require a length conversion, but the anatomical correspondence and actual temporal synchronization remain assumptions.

| Provisional native-angle discrepancy | B0 | B1 |
| --- | ---: | ---: |
| MAE | 11.763° | 10.428° |
| RMSE | 13.819° | 12.338° |

Sources: `provisional_native_angle_comparison`, per-case `provisional_native_angles` and the separately labeled `data/poc/runs/s2-19/reference-diagnostic/` records. The smaller numbers do not establish improved accuracy or better suggestions, and were not used for calibration, threshold selection or model selection. The common validity mask also excludes the two failed reconstructions, so it cannot represent their missing outputs as successful measurements.

## Next research decisions

1. Declare a new experiment to assess whether explicit normalized biomechanical geometry suffices for angular feedback. Physical anthropometry is not automatically required for that objective; it remains missing for the current primary metric protocol. Keep the current primary status Partial and diagnostics separate.
2. Use independent expert assessment to test correction relevance, clarity and justification. Candidate counts, residuals and constraint acceptance do not measure these outcomes. Preserve numerical failures, ambiguous realizations and missing evidence as separate categories.
3. Investigate observation quality, temporal/anatomical correspondence and contact-aware feasibility with a new protocol. Do not tune thresholds using the completed held-out results or infer safe combined corrections from individual checks.

Historical baseline verification: 196 host tests passed at S2.20. Current verification is reported in [variant-matrix.md](variant-matrix.md).
