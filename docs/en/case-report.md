# Static case report

[Polski](../pl/case-report.md)

`src/motion_bulbulation/report.py` exports portable English and Polish HTML, original PNG frames, inline SVG feature plots and local JSON evidence. No server or external service is needed. Suggestions reuse the verified feedback text exactly; rejected, withheld and within-tolerance outcomes have a separate section. Missing variants explicitly say they are not included.

## Run

Save the following descriptor as `data/poc/runs/s2-18-input.json`. Paths resolve relative to the descriptor, and the output directory must not contain input artifacts.

```json
{
  "schema_version": 1,
  "case_id": "PM_038-r002-c17",
  "variants": {
    "B0": {
      "query_features": "s2-14/B0-query-features.json",
      "reference_features": "s2-14/B0-reference-features.json",
      "alignment": "s2-14/B0-linear.json",
      "protocol": "s2-14/protocol.json",
      "candidates": "s2-15/B0/tolerance-10/candidates.json",
      "feedback": "s2-17/B0/feedback.json"
    }
  }
}
```

```powershell
.venv/Scripts/python.exe -m motion_bulbulation export-report --report-descriptor data/poc/runs/s2-18-input.json --output-dir data/poc/runs/s2-18
.venv/Scripts/python.exe -m pytest -q
```

Open `data/poc/runs/s2-18/report.en.html` or `report.pl.html`. Keep the adjacent `images/` and `evidence/` directories when moving the report. The public Python API is `export_report(dataset_root, manifest_path, descriptor_path, output, *, allow_held_out=False)`. Optional B1 and B2 entries use the same keys with their actual artifacts; B2 additionally requires `validation`. B2 uses unchanged B1 features and candidates. Real B1/B2 report integration belongs to S2.19.

## Evidence and limits

The exporter verifies the manifest-selected reference, video provenance, original frame/time bounds, regenerated alignment, candidates and feedback before exporting. Reference trajectories are rejected by this video-report route so they cannot be mislabeled as video estimates. HTML escapes supplied text, all rendered links stay local, plots break at invalid observations and frame gaps, and entirely unavailable features show their reason and coverage.

The real B0 report shows query frames 240-244; center frame 242 is at 8.066667 s. Its reference brackets are 166/167 at 5.533333/5.566667 s, with right weight 0.329114 and interpolated time 5.544304 s. Images retain their original aspect ratio and depict recorded movement, not a simulated correction. Plots show each recording's normalized elapsed time; the separate moment table records correspondence. Cases without candidates use actual start/middle/end alignment pairs and label the nearest original query frame separately from the grid time.

`data/poc/runs/s2-18/verification.json` records 32 resolved links per language and 11 PNGs checked pixel-for-pixel against fresh decoding. Both complete pages, including the evidence footer, were rendered in headless local Edge with an isolated `data/poc/edge-s2-18` profile and visually inspected in `report.en.png` and `report.pl.png`. The full suite passed 182 tests on the host; the sandbox attempt encountered the existing OpenSim DLL load failure. Twenty report checks cover source mismatch, manifest selection, escaping, filtering, local links, exact frames and plot gaps.

These outputs remain exploratory reference-deviation evidence. They do not establish exercise correctness, correction appropriateness or motion-capture synchronization.
