# P2-06 — Missingness and observation quality

`configs/observation.yaml` sets the minimum landmark score to 0.30 and
the maximum *preview-only* interpolation gap to 0.25 s. Every joint slot has
one of `observed`, `low_score`, `out_of_frame` or `no_person` in
`quality.json`; a missing canonical coordinate and visibility are `null`.
Raw model scores remain in `raw-detections.json` and are expressly
uncalibrated. There is no inferred geometric-accuracy probability.

| Real full run | Observed slots | Low-score slots | Other missing states | Long missing runs |
| --- | ---: | ---: | ---: | ---: |
| Reference, 103×17 | 1,567/1,751 (89.5%) | 184 | 0 | 11 |
| Execution, 60×17 | 900/1,020 (88.2%) | 120 | 0 | 4 |

Long runs are dominated by the far-side right eye/ear in the side view;
the execution also has a right-elbow run. For example, the execution's right
eye is unavailable from 2.366667 to 19.0 s, spanning 51 samples. The
actual state is `low_score`, not an independently labeled occlusion. We
cannot distinguish true occlusion from detector uncertainty or an obscured
face using these scores alone. `long_missing_runs` stores the affected joint,
source interval, frame count and bounding observation gap.

`interpolation.json` is a separate display/analysis preview, never the
primary `PoseSequence`; it fills only internally bracketed gaps with
observed endpoints no more than 0.25 s apart. At the real 3 Hz sample rate,
adjacent samples are about 0.333 s apart, so no actual gap qualifies. This
conservative bound is an engineering policy, not an empirically calibrated
optimal threshold; the current development set has no expert labels.
Tests inject short and long missing runs and separate out-of-frame from
no-person states. A long unknown interval cannot turn into a zero residual
or a claim of “no difference” in a later comparison stage.
