# E2: existing body models on fixed P1 observations

[Polski](../pl/model-comparison.md)

S2.25 compares K1 and K2 using identical cached MediaPipe P1 observations for all 33 scored development views. Four reference views give 37 unique observation records. Both query and reference hashes are frozen before fitting and verified afterwards. The runner cannot rerun pose inference. K1 uses verified S2.19 artifacts directly; K2 has independent reconstruction, candidate, validation and report artifacts. Held-out recordings and reference motion trajectories are not read by E2.

## Fixed procedure

Both models use PM_038-r001-c17, original frames 130..144, for input-only calibration: median bilateral hip-to-knee length ratio, one uniform scale per person/model. K1's scale is 0.978006630 and K2's is 0.974236734. The difference follows from their different native segment geometry under the same formula, not parameter retuning. Marker weights, coordinate locks, IK accuracy/residual criteria, shared geometric features, A0 linear alignment with 101 samples, C0 tolerance 10 degrees, five-frame phase window and ranking remain fixed. K2 retains its native ranges and observation offsets documented in [S2.23](k2-model.md).

The calibration observation hash is `89fb69b2c06a9fb8f5c284587b8931fffb90a662d557f816fbdb2d589fe3e933`. The K2 person-model hash is `929f719b5c3b3882cd9c4eae4db2507dafa2e4e47ee0f7bcac65a4d50d7d3bf9`, and its scaled model hash is `3ce276c3718ecf4146d6c73180a402210ec267c2f17851d374c2f2465eae7806`. K1's existing descriptor, model and caches remain unchanged.

The experiment compares shared geometric knee features on paired valid original frames. It does not treat native coordinates as interchangeable feature values. Within each model, B2 filters that model's exact B1 candidates without changing IDs or ranks. Across models, comparisons match case and side, retaining changed phase windows, directions, ranks and validation reasons. The existing subprocess deadline isolates each case; failures remain outcomes rather than stopping the series.

## Reproduction and evidence

The run and cached verification covered all 33 query views, representing 18 performances by one person. Both models completed B1/B2 for 31 views; PM_038-r003-c18 and PM_038-r010-c18 remained partial because input coverage prevented valid alignment. Both accepted 2665/2901 query frames and 284/284 reference frames. All computed constraint checks passed; uncomputed frames are not counted as passing.

| Descriptive result | K1 | K2 |
| --- | --- | --- |
| Query marker-distance RMS, native m | 0.03341885 | 0.03330648 |
| Reference marker-distance RMS, native m | 0.03281753 | 0.03262573 |
| Generated B1 candidates | 40 | 38 |
| B2 accepted candidates | 40 | 38 |
| Passing candidate-frame checks | 200 | 190 |

Across 5330 paired query knee values, the mean absolute K1/K2 geometric difference was 0.163532 degrees, with a maximum of 4.965753 degrees. All 38 matched candidates retained phase, direction and rank. PM_038-r008-c18 changed from two K1 candidates to withheld K2 feedback: K2 selected deepest frame 895 rather than 887, and its window 893..897 contains an invalid observation. The frozen rule does not relocate an unreliable peak. This is missing usable phase evidence, not a correction rejected by model constraints. No generated candidate in either model was rejected by B2, so E2 supplies no observed discrimination benefit from this validation layer.

The full host suite passed **263 tests**. `e2-config.json`, `summary.json` and `first-run-summary.json` under `data/poc/runs/s2-25/` preserve the frozen inputs, computed statistics, case failures and source verification. The first run took about 346 seconds after preflight; K1 evidence was reused and K2 fitted, so this is not a fair model-speed comparison.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-25 compare-body-models --batch-dir data/poc/runs/s2-19 --person-model data/poc/person-models/p4-k2-native
```

`model_comparison.run_model_comparison` freezes `e2-config.json` before native fits and refuses changed configuration/evidence on reuse. `create_person_model(..., model_id="K2")` creates K2 with the existing calibration policy; its default remains K1. Fitting reads the selected frozen R1 directory. The JSON summary links every case/model to observations, diagnostics, candidates and validation reasons; complete B1/B2 report inputs are checked against their measurements and deterministic text. K2 reports are under `data/poc/runs/s2-25/K2/cases/<case>/report/`, while K1 reports remain under S2.19.

Residuals describe agreement with fitted visual observations in unvalidated native meters. Candidate changes and smaller residuals do not establish better anatomical accuracy or feedback. Model validation does not verify ground contact, balance, clinical safety or combined corrections. Numerical assembly/constraint failures and unsupported realizations must be distinguished from unachieved bounded-search targets. P2 is outside E2 because its primary metric calibration remains unavailable.
