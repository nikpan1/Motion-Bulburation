# Interactive experiment replay

[Polski](../pl/interactive-viewer.md)

Motion Lab is a local, read-only debugger for saved [S2 matrix](variant-matrix.md) and [S3](development/s3-results.md) runs. It plays the query and reference repetitions side by side and exposes the intermediate evidence at each processing stage. It does not rerun inference or change experiment results.

## Open an existing run

Run from the repository root, using the existing Python environment:

```powershell
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s2-26 --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer
```

Open <http://127.0.0.1:8765/>. Keep the server running; Ctrl+C stops it. Use `--port 8766` if the default port is occupied. The export is persistent, so subsequent sessions need only `serve-viewer`. Opening `index.html` directly does not provide the HTTP access required for data and video seeking.

The initial complete export contains all 67 scored comparisons, including failed and unavailable outcomes. Use `--case PM_038-r002-c17` for a smaller export. Select a saved run, case, pose route and body model in the interface. DEV and held-out views remain labeled separately.

## Walk through a case

| Stage | Visible representation | Debugging information |
| --- | --- | --- |
| Recordings | Original query and reference videos | Source IDs, original frame indices and timestamps |
| 2D points | Animated image-coordinate skeleton overlays | Per-point values, validity and input confidence |
| 3D pose | Rotatable native skeletons, synchronized with video | Native axes, units and missing observations |
| Biomechanics | Observation and reconstruction in a common model frame | Native coordinates, units, residuals and constraint reports |
| Alignment | Clickable knee-angle curves for B0 or B1 | Stored sample pairs, mapping times, original-frame features and gaps |
| Feedback | Proposed, accepted and rejected corrections | Reasons and recorded before/target/after values in the evaluated phase |

Use the common play/pause control, speed, loop, frame buttons and timeline. Drag a skeleton to rotate both 3D views. Click a correction to jump to its evaluation window. Gray shows observations before reconstruction, teal the query, amber the reference and purple the recorded effect of one accepted correction. The inspector offers current-frame data, diagnostics and original JSON evidence with provenance.

The URL and browser storage preserve the case, stage, time, route, body model, scope, selected correction, chart representation and camera orientation. **Save diagnostic point** downloads a JSON record containing a return URL and current-frame evidence. That URL remains usable while the corresponding export is retained and the server is running at the same address.

Examples: `PM_038-r002-c17` has accepted P1 corrections and an accepted/rejected pair under normalized P2/K2. `PM_038-r003-c18` exposes failed P1 comparison coverage. These are diagnostic examples, not independent quality evaluations.

## Reuse for subsequent runs

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-matrix --output-dir data/poc/runs/next-run --viewer-dir data/poc/viewer
```

After a matrix finishes, the optional flag exports its snapshot to the same viewer. Alternatively, export an already completed matrix separately. **Refresh runs** reloads the catalog. Exporting an unchanged run is repeatable; changed summaries produce a separate snapshot and preserve previous entries. The exporter recognizes the S2 matrix and the versioned S3 run contracts.

## Storage and interpretation

The Python exporter verifies the manifest/protocol identity, source video and artifact hashes, pose/reconstruction provenance, regenerated features and completed comparison evidence. It stores per-case snapshots under `runs/`, original JSON under `evidence/`, and deduplicated source videos under `media/`. The catalog is published last. These generated files remain outside Git and can be replayed without original model inference. Run one exporter at a time for a given destination.

The standard-library server binds only to `127.0.0.1`, serves the export directory through an explicit allowlist and supports HTTP byte ranges. The frontend uses HTML, CSS, JavaScript and Canvas without external libraries or services. `viewer.py` defines the export contract, `viewer_server.py` serves it, and `viewer_assets/` implements playback and inspection.

The query video is the playback clock; the reference follows the stored alignment. Many-to-one matches use their median reference time with interpolation between query samples. Playback allows small drift before resynchronization; pause and frame stepping are preferable for inspecting exact values. Overlay lookup uses presented-frame timestamps when available, with constant-frame-rate time lookup when browser callbacks are throttled. The sample videos use the manifest's fixed frame rate. Interpolated alignment values are distinct from the original video frames actually shown.

The 3D views are diagnostic skeletons, not calibrated camera projections. P1's native metric scale remains unverified. P2's normalized biomechanics use calibration-thigh units and are explicitly separate from unavailable primary metric reconstruction. Missing data stay missing. Purple corrections appear only for one accepted candidate in its recorded evaluation frames; the interface does not synthesize a full corrected performance. Model acceptance does not establish movement or feedback quality.

Verification includes Python export/provenance/path/range tests, JavaScript alignment/frame/scope/correction tests (`node --test tests/viewer.test.cjs`), and browser checks of playback, seeking, both pose routes, both models and unavailable/rejected outcomes. Use a short pytest temporary path on Windows, for example `--basetemp data/poc/test-viewer`, to avoid long-path failures.

## S3 diagnostics and presentation

An S3 snapshot can share the catalog with S2. [Local results and reproducible commands](development/s3-results.md)

```powershell
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s3/local-demo --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer --port 8769
```

S3 shows original videos, image points, a spatial skeleton and the saved temporal correspondence before native biomechanics, deviations, proposals and explanations. In the case PM_038-r015-c18, use P1/K1 and select linear alignment to inspect a selected correction, or DTW to inspect an available path with no eligible episode. The case PM_038-r002-c17 shows a withheld DTW comparison.

The solid view uses original segment primitives attached to saved OpenSim transforms. Orbit, pan, zoom and select a joint to read its parameter and availability. The presentation controls offer side-by-side and overlay modes, fullscreen and the recorded before/after of a single selected proposal. The application keeps timing and view settings in saved diagnostic points. The grid is a display reference. Missing model frames or WebGL leave diagnostic playback available. All replay assets are served locally.

For the updated example, open PM_038-r018-c18 under P1/K1. **Wyjaśnienia** shows the selected guidance next to both videos and links to the model evidence. **Pokaż porównaną chwilę** opens the saved query and reference frames. **Źródłowe tempo** keeps both clips at their recorded speed. **Wspólna faza ruchu** uses the saved correspondence and can change the speed of the reference. The full-body scene shows fitted shoulders, elbows, wrists, torso and feet where available. Partial support and assumed poses have distinct colors. [Full-body fit and explanation audit](development/s3-results.md#full-body-follow-up-and-playback)
