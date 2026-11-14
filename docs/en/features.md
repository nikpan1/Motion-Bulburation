# Shared movement features

[Polski](../pl/features.md)

S2.9 implements `features.py`. `extract_features(MovementRecord)` returns a `FeatureRecord` containing `[frames, features]` values, validity masks, failure reasons, original frame indices and timestamps, source identity and the source record's semantic hash. JSON stores missing values as `null`; `save`, `load`, `to_dict`, `from_dict` and `feature_index` support subsequent alignment steps.

## Definitions and limits

- `left_knee_flexion` and `right_knee_flexion`: 180 degrees minus the hip-knee-ankle interior angle, using canonical 3D joints. A straight configuration is 0 degrees and a right angle is 90 degrees. These unsigned geometric angles do not distinguish hyperextension and are not native anatomical model coordinates.
- `trunk_inclination`: angle between the hip-midpoint to shoulder-midpoint vector and an explicitly verified upward axis. Supply movement metadata `up_axis: {"vector": [0, 1, 0], "verified": true, "source": "verification evidence"}` only when that axis is established in the record's coordinates. Native MediaPipe outputs currently have no verified upward axis, so trunk inclination is withheld.
- Invalid observations, missing joints, degenerate segments and an unverified upward axis have separate reasons. No smoothing, interpolation across gaps or threshold-based correctness judgment occurs here. Image projections are rejected as inputs to these 3D features.
- Translation and uniform scale leave the angular features unchanged. Native reference coordinates remain diagnostic, with their original uncertainty metadata preserved; calculating an angle does not verify synchronization, anatomical mappings or metric units.

## Execution and evidence

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-9/PM_038-r002-c17 extract-features --movement data/poc/pose/2e83ccca9c195dc6db176bb7cc1979786cdfa5a65bf446a340d03f168d23c20c/world.json
.venv/Scripts/python.exe -m pytest -q
```

The cached query `PM_038-r002-c17` produced 80 valid observations per knee; reference `PM_038-r001-c17` produced 71. All trunk observations are withheld with `up_axis_unverified`. Artifacts are `data/poc/runs/s2-9/<case>/features.json` and `summary.json` in the parent directory. No new inference was needed.

All 67 tests passed, including known angles, translation/scale invariance, invalid and degenerate observations, missing joints, verified-axis behavior, serialization, malformed records and source-overwrite prevention. These checks verify feature computation, not the correctness of an exercise or a proposed correction.
