# Time alignment

[Polski](../pl/alignment.md)

S2.10 implements A0 in `alignment.py`. `resample_features(record, samples=101)` maps the interval between the first and last timestamps to progress 0 through 1. `align_linear(query, reference, samples=101)` compares equal progress samples. Differences are signed **query minus reference**, in degrees, with features matched by name.

Every sample retains its source time, fractional original frame position, bounding original frame indices, source row indices and interpolation weight. The original timestamps, frame indices, duration between endpoint timestamps, source identity and feature-record hash remain in the output. This duration is the timestamp span, not frame count divided by FPS.

An exact sample uses its original observation. Interpolation requires two valid observations in consecutive original frames. Missing observations and missing frame indices are never bridged. Invalid values remain `null` with a reason. An entirely unavailable optional feature, such as trunk inclination, does not invalidate usable knees. Fewer than two source frames, invalid grid sizes or no jointly valid observations produce an explicit error.

The reusable `paired_differences(query_resampled, reference_resampled, pairs)` function accepts grid-index pairs and also serves bounded DTW. Its diagnostics include valid-pair counts, coverage and angular RMSE. These describe discrepancy from the selected recording, not exercise correctness.

## Execution and evidence

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-10 align-linear --query-features data/poc/runs/s2-9/PM_038-r002-c17/features.json --reference-features data/poc/runs/s2-9/PM_038-r001-c17/features.json
.venv/Scripts/python.exe -m pytest -q
```

The actual pair produced `data/poc/runs/s2-10/alignment.json` with 101 valid pairs per knee. Left/right knee RMSE was 16.809/18.143 degrees. Query and reference timestamp spans remain 2.633/2.333 seconds; trunk inclination remains unavailable.

All 80 tests passed. Checks include zero self-discrepancy, a uniformly threefold time-stretched copy, signed differences, feature-name matching, endpoint/interpolation mapping, missing observations and frames, insufficient input and serialization.

## Bounded DTW

S2.11 adds `align_dtw(query, reference, samples=101, radius=10)` in `dtw.py`. The Sakoe-Chiba band requires `abs(query_index - reference_index) <= radius`. Paths connect both endpoints through steps `(1,1)`, `(1,0)` or `(0,1)`. Equal accumulated costs prefer diagonal, then vertical, then horizontal predecessors, making results deterministic.

The local cost is the mean squared difference of both knee-flexion features. This set is fixed for the whole path; optional trunk values do not enter the cost. The API permits an explicitly recorded single-knee selection, but never silently drops a missing cost feature. At least 80% of original and resampled observations must contain all selected features. That preliminary threshold does not guarantee a path: complete correspondence cannot jump an invalid native row or missing original frame, even when a coarse grid hides the gap. Insufficient coverage and impossible paths raise `DtwFailure` with a code and details. The CLI saves failed outcomes without scores and returns exit code 1.

The result retains the same source mappings and paired features as A0, plus grid pairs, matched original frame positions/times, band parameters, path length, cost and coverage. Primary alignment selection remains deferred to S2.14; minimizing the discrepancy itself is not evidence of better correspondence.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-11/radius-10 align-dtw --query-features data/poc/runs/s2-9/PM_038-r002-c17/features.json --reference-features data/poc/runs/s2-9/PM_038-r001-c17/features.json --radius 10
```

The same development pair was run with radii 5, 10 and 15. Artifacts are `data/poc/runs/s2-11/radius-<radius>/alignment.json` and the parent `summary.json`.

| Alignment | Path pairs | Largest grid shift | Left/right knee RMSE, degrees |
| --- | ---: | ---: | ---: |
| A0 linear | 101 | 0 | 16.809 / 18.143 |
| A1 radius 5 | 126 | 5 | 11.895 / 12.924 |
| A1 radius 10 | 136 | 10 | 8.904 / 9.728 |
| A1 radius 15 | 143 | 15 | 6.761 / 7.842 |

Every DTW result reaches its band limit. These differences show sensitivity to the allowed warp, not proof of improved feedback. All 95 tests passed, including identity, a known nonlinear time warp, monotonic/bounded paths, deterministic ties, explicit single-feature selection, insufficient coverage, impossible paths and native gaps hidden by a coarser grid.
