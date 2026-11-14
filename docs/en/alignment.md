# Time alignment

[Polski](../pl/alignment.md)

S2.10 implements A0 in `alignment.py`. `resample_features(record, samples=101)` maps the interval between the first and last timestamps to progress 0 through 1. `align_linear(query, reference, samples=101)` compares equal progress samples. Differences are signed **query minus reference**, in degrees, with features matched by name.

Every sample retains its source time, fractional original frame position, bounding original frame indices, source row indices and interpolation weight. The original timestamps, frame indices, duration between endpoint timestamps, source identity and feature-record hash remain in the output. This duration is the timestamp span, not frame count divided by FPS.

An exact sample uses its original observation. Interpolation requires two valid observations in consecutive original frames. Missing observations and missing frame indices are never bridged. Invalid values remain `null` with a reason. An entirely unavailable optional feature, such as trunk inclination, does not invalidate usable knees. Fewer than two source frames, invalid grid sizes or no jointly valid observations produce an explicit error.

The reusable `paired_differences(query_resampled, reference_resampled, pairs)` function accepts grid-index pairs and will also serve bounded DTW. Its diagnostics include valid-pair counts, coverage and angular RMSE. These describe discrepancy from the selected recording, not exercise correctness.

## Execution and evidence

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-10 align-linear --query-features data/poc/runs/s2-9/PM_038-r002-c17/features.json --reference-features data/poc/runs/s2-9/PM_038-r001-c17/features.json
.venv/Scripts/python.exe -m pytest -q
```

The actual pair produced `data/poc/runs/s2-10/alignment.json` with 101 valid pairs per knee. Left/right knee RMSE was 16.809/18.143 degrees. Query and reference timestamp spans remain 2.633/2.333 seconds; trunk inclination remains unavailable.

All 80 tests passed. Checks include zero self-discrepancy, a uniformly threefold time-stretched copy, signed differences, feature-name matching, endpoint/interpolation mapping, missing observations and frames, insufficient input and serialization.
