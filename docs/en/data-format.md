# Sample format audit

[Polski](../pl/data-format.md)

S2.3 implements `audit-data` in `src/motion_bulbulation/data_audit.py`. It reads the source sample without changing it, verifies every downloaded file against the local manifest, scans all video frames, checks the six 30 FPS joint arrays and compares the 40 selected annotations with the original table.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc audit-data
.venv/Scripts/python.exe -m pytest -q
```

The machine-readable result is `data/poc/audit.json`. Exit code 0 means the integrity checks passed, with semantic warnings still possible; code 1 means audited data errors, and code 2 means invalid configuration or an unreadable audit prerequisite. An output path inside the source dataset is rejected.

## Observed result

All 20 manifest files match their byte counts and SHA-256 values. The four videos decode at 30 FPS. All six 30 FPS arrays have the expected 26 joints and finite values. All 40 annotations match the source selection: 27 correct and 13 incorrect. Their boundaries fit both possible indexing bases.

| Recording | Video frames, each camera | Joint frames, each array | Annotation range |
| --- | ---: | ---: | --- |
| PM_038 | 2474 | 2475 | 130 through 2350 |
| PM_043 | 3464 | 3464 | 335 through 3340 |

The PM_038 difference is confirmed by decoding, not only container metadata. Its location is unknown, so the importer must not trim or shift trajectories silently. The audit does not score held-out movement or tune parameters using participant 5.

## Semantics and restrictions

The [release v1 description](https://zenodo.org/records/13305826) establishes 30 FPS annotations, 26 skeletal joints, pixel projections and camera identities. `joints_names.txt` supplies joint order. `Segmentation.txt` describes the first and last frame of each repetition, supporting an inclusive last frame, but does not state whether numbering starts at zero or one.

For initial video-only diagnostics, the explicit experimental convention is to decode `first_frame` through `last_frame` as zero-based inclusive indices. Reject a boundary outside the actual decoded count. This convention is not a verified source indexing or synchronization claim; reference-to-video errors remain unavailable until that ambiguity is resolved.

The source describes upstream motion capture in virtual centimeters. Stored 3D coordinates span approximately -0.8 to 1.8, with head heights around 1.5, suggesting an undocumented conversion before export. Do not label the stored arrays as centimeters or meters without further evidence. Y appears vertical from joint ordering, but global axis directions and handedness remain unverified.

The fourth 3D component is exactly one in both inspected arrays. This is consistent with homogeneous coordinates, but the source does not explain it. Preserve the component; do not treat it as confidence. Native-coordinate, unit-invariant geometric diagnostics can be developed separately with an explicit assumption, without claiming metric reference evaluation.

The `c17` and `c18` filenames identify cameras and the second video is stored in portrait orientation. Pixel projection alignment, including the Camera18 transpose, still needs an overlay check before 2D reference metrics. Projected points outside a frame are retained as observations, not silently clamped or classified as corrupt.

The audit therefore reports `passed_with_warnings` and `reference_metrics_ready: false`. Missing files, modified bytes, invalid arrays and out-of-range annotations are errors; unresolved semantics are separate warnings. Automated regression checks cover corruption, missing metadata, invalid shapes, nonfinite coordinates, frame bounds and source-directory protection.
