# Final matrix: primary routes and normalized diagnostics

[Polski](../pl/variant-matrix.md)

The frozen S2.26 experiment covers 67 scored views: 33 development views from participant P4 and 34 held-out views from P5. It requests ten primary configurations per view, giving 670 primary outcomes, plus four separately labeled normalized diagnostics per view, giving 268 diagnostic outcomes. Four P4 reference views are reused; nine excluded views remain metadata outcomes. Views are not independent participants or performances.

The ten primary configurations are P1-B0, P2-B0, and P1/P2 × K1/K2 × B1/B2. Primary P2 model cells remain unavailable because independent physical scale calibration is missing. Running the normalized diagnostics does not complete these cells. S2.26 and the full S2 acceptance therefore remain **Partial**, even when all executable routes have recorded outcomes.

## Frozen policy and calibration

The final protocol hash is `fefba99ae2b080251cd604c0012b2e3884d35cde684667f9c07b294fc9236d26`. It was saved before any P5 inference, calibration or evaluation. It pins pose assets/options, OpenSim/NumPy versions, native model hashes, input-only calibration, 101-sample linear alignment, the 10-degree discrepancy threshold, five original phase frames, deterministic ranking and unchanged numerical validation tolerances. No correctness labels or motion-capture trajectories select calibration or tune these settings.

Calibration chooses eligible visual case IDs in lexical order, then the first consecutive 15-frame window with all eight canonical observations and positive thigh lengths. The resulting model stays fixed across that person's repetitions/views. Each role uses its own person model: P5 queries continue to use the manifest-selected P4 reference videos and P4 reference models.

| Person and route | Selected visual recording | Original calibration frames |
| --- | --- | --- |
| P4, P1 | PM_038-r001-c17 | 130..144 |
| P4, P2 | PM_038-r001-c17 | 130..144 |
| P5, P1 | PM_043-r007-c17 | 1521..1535 |
| P5, P2 | PM_043-r001-c18 | 335..349 |

Six earlier P5/P1 Camera18 recordings lacked a fully valid consecutive window. Their recorded input-validity failures explain the later calibration selection. Representative overlay inspection of P1/P2 at P5 r001-c18 frame 335 and r007-c17 frame 1521 confirmed the intended exercising person and frame labels; this is visual QA, not quantitative accuracy.

## Explicit nonmetric diagnostic

P2 diagnostics define one length unit as the median bilateral thigh length from the fixed person-calibration window. The generic model is uniformly scaled so its neutral median thigh is one numerical unit. This preserves its native proportions, joint translations, ranges and couplings. The diagnostic uses a fixed residual cutoff of 0.25 calibration-thigh units, an experimental default, not a physical or clinical standard.

OpenSim internally labels its numerical length convention as meters; the diagnostic deliberately interprets those numerical coordinates as normalized model units. Public diagnostics, coupled effects and feedback use `normalized_units` or `calibration_thigh_unit_not_meter`. They do not claim participant meters. Native reconstructed positions are transformed back through the fixed repetition orientation and person normalization into the original MotionBERT frame, retaining `model_normalized`, `motionbert_native`, `angular_diagnostic_only` and exact observation/model provenance. The primary meter-only IK guard remains unchanged.

B2 validates the same B1 candidate IDs and ranking separately within each route/model. A numerical assembly change, an ambiguous realization, an unachieved bounded-search target and missing phase evidence are distinct outcomes. No tolerance is relaxed to increase acceptance. Ground contact, balance, dynamics, combined corrections and expert judgments remain untested.

P1 residuals use the estimator's unvalidated native meter scale. P2 diagnostic residuals use calibration-thigh units, so their numerical RMS values and acceptance cutoffs cannot be compared directly with P1 as measurement errors. Greater reconstruction coverage does not establish greater pose accuracy or feedback quality.

## Observed results

All 670 primary cells have outcomes: **354 complete, 24 failed and 292 unavailable**. The unavailable group comprises 268 P2 metric cells and 24 downstream P1-B2 cells whose B1 comparison failed. All **268 normalized diagnostic cells completed**. Both B0 routes completed all 67 views.

| Model route | Complete B1/B2 views, DEV | Complete B1/B2 views, held out | DEV B2 accepted / proposed | Held-out B2 accepted / proposed |
| --- | ---: | ---: | ---: | ---: |
| P1-K1 | 31/33 each | 24/34 each | 40/40 | 32/32 |
| P1-K2 | 31/33 each | 24/34 each | 38/38 | 32/32 |
| P2-K1 normalized | 33/33 each | 34/34 each | 51/55 | 54/54 |
| P2-K2 normalized | 33/33 each | 34/34 each | 51/55 | 54/54 |

Primary P1-B1 failures concern two DEV views and ten held-out Camera18 views, all below the frozen input-coverage gate. Their B2 outcomes remain unavailable, not rejected proposals. Normalized DEV B2 filters four proposals per model because assembly changes another independent coordinate beyond the existing numerical tolerance. K1 records 16 such frame failures and K2 20 across their five-frame proposals. These are unvalidated numerical realizations, not evidence of anatomical impossibility. No proposed correction in this experiment was shown anatomically infeasible.

| Query reconstruction | DEV accepted / frames | Held-out accepted / frames | DEV marker RMS | Held-out marker RMS | Length unit |
| --- | ---: | ---: | ---: | ---: | --- |
| P1-K1 | 2665/2901 | 2316/3250 | 0.033419 | 0.033291 | Unvalidated native m |
| P1-K2 | 2665/2901 | 2316/3250 | 0.033306 | 0.033145 | Unvalidated native m |
| P2-K1 normalized | 2901/2901 | 3250/3250 | 0.104615 | 0.116252 | Calibration thigh |
| P2-K2 normalized | 2901/2901 | 3250/3250 | 0.104395 | 0.114894 | Calibration thigh |

RMS pools finite joint-center distances, not motion-capture errors. All computed reconstruction frames pass recorded range, lock and coupling checks; uncomputed frames do not count as passing. Four unique P4 reference views contribute a separate 284/284 accepted frames per route/model, reused across both partitions. Their RMS values are 0.032818/0.032626 native m for K1/K2 under P1 and 0.098823/0.098677 calibration-thigh units under normalized P2. Two participants contribute 38 distinct scored performances represented by 67 views.

Range-only B2 showed no anatomical selectivity here. A follow-up hypothesis is that reference B1 already comes from the same constrained model family, limiting the extra selectivity of joint ranges alone. This is not a general result. Contact, coupled landmark effects, combined actions and independently assessed feedback quality remain separate questions.

## Execution and artifacts

The first mixed-cache run took 2878.79 s. Public CLI verification took 18.22 s and retained all 67 case outcomes exactly. These are observed execution and verification times, not a controlled cache benchmark: aggregation and index presentation were completed during the first run while the numerical protocol remained fixed. The [first-run summary](../../data/poc/runs/s2-26/first-run-summary.json) preserves original execution.

All 272 host tests passed. An [independent artifact audit](../../data/poc/runs/s2-26/independent-audit.json) passed 1244 feature-recomputation checks, 976 role-specific person-model checks, 244 exact B1/B2 bundle checks and 62 historical DEV candidate-evidence comparisons. These are verification operations, not counts of unique files. Both indices were visually inspected at 1800×1400; [index QA](../../data/poc/runs/s2-26/index-qa.json) verified all 691 local links per language. These checks establish traceability and execution consistency, not movement or feedback quality.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-26 run-matrix
```

The runner freezes the protocol before inference, reuses verified development observations and fit caches, and records independent case/variant failures. P2 directly owns its bounded GPU subprocess; it is not wrapped in a second timeout that could orphan it. Native case workers have a 600-second limit. A 10 GiB free-space floor prevents further heavy writes. Complete means evidence was produced, not full fit coverage or correct movement.

The bilingual `index.en.html` / `index.pl.html` under `data/poc/runs/s2-26/` links each complete cell to feedback and each case to its full outcome. `protocol.json`, `calibration.json`, `poses/`, `cases/`, `summary.json` and the preserved first-run summary provide the evidence trail. Verification checks artifact hashes and regenerates alignments, candidates and bilingual feedback. Fit coverage, residual units and computed constraint outcomes are reported separately by partition, route, model and role. Changed cached evidence is retained separately before recording an integrity failure.

Local entry points: [English index](../../data/poc/runs/s2-26/index.en.html), [summary](../../data/poc/runs/s2-26/summary.json), [frozen protocol](../../data/poc/runs/s2-26/protocol.json), [calibration attempts](../../data/poc/runs/s2-26/calibration.json). Matrix alignment JSON omits the earlier E2 `controlled_comparison` wrapper, so cross-experiment alignment hashes and derived candidate IDs differ. Historical comparisons retain exact feature hashes, measurements, sample brackets, phase and ranking; B1/B2 inside the matrix share the exact same bundle.
