# Pose stabilization and phase replay

[Polski](../../pl/development/stabilized-phase-replay.md)

Open [Motion Lab](http://127.0.0.1:8772/) and select the latest **Przysiad · stabilizacja i wyrównanie faz** run. It contains four MediaPipe recording pairs, a linear control on the main pair, and a YOLO + MotionBERT variant on that same pair. The archived S5 run is available in the run selector.

1. At **Stabilizacja pozy**, select a joint and play the clips or move by frame. The video overlays and magnified traces compare the raw and stabilized trajectory over the latest 0.33 s. A diamond marks an interpolated sample. The per-frame displacement is shown in source pixels. **Punkty 2D** and **Poza 3D** also offer separate raw and stabilized views.
2. At **Dopasowanie**, choose **DTW fazowe** and press **Pokaż dół obu przysiadów**. The shared scrubber shows elapsed source time for each clip. Automatic playback uses the alignment from this step onward. **Źródłowe tempo** plays each clip at its recorded rate.
3. **Różnice** and **Wyjaśnienia** use the same saved time map. A failed alignment stays visible with its diagnostic state and no actionable cue.

## Implementation

The [stabilization and alignment protocol](../../../configs/s3/stabilized.json) fixes the smoothing windows, gap limits and DTW settings. Each joint is smoothed in native time by a confidence-weighted local quadratic fit. An isolated jump needs both a temporal anomaly and a segment-length anomaly to be rejected. The filter fills at most two missing frames between supported observations of the same selected person, and marks the filled points. Longer gaps, missing frames and ambiguous person selection break the track.

P1 stabilizes the MediaPipe image and world outputs separately. P2 runs the pinned MotionBERT model again with the stabilized YOLO observations and then applies a shorter 3D smoothing window. Both routes refit OpenSim in original time and regenerate the comparisons, proposals and explanations.

Phase DTW uses local knee bend and motion direction plus image-relative pelvis height when both clips support it. The cost favors matching the detected near-bottom intervals. A monotone path, a progress band and 1:1, 1:2 and 2:1 aggregate steps bound changes in tempo. Angular comparison uses the fitted degrees on the original time base. After acceptance, one timestamp map drives the browser and parameter comparison. At a paused position the browser displays the closest available source frame.

## Local checks

- On a synthetic pair with known nonuniform timing and a 33° depth difference, p95 time error was 47 ms for phase DTW and 424 ms for linear alignment. The bottom error was 30 ms. The degree difference remained visible. Synthetic cases with long gaps, missing ascent or two separated bottoms were withheld.
- Re-estimating pose from the same real `r018-c18` recording and a copy with a known change of tempo gave p95 of 75 ms for phase DTW and 506 ms for linear alignment. The bottom error was 37 ms. The retimed video uses nearest source frames, with 17 ms maximum quantization at 30 fps. [Retimed clip results](../../../data/poc/runs/s5/phase-review/retimed/summary.json)
- On the main MediaPipe pair, a visual review of the original frames sampled every 100 ms placed the bottom at about 1.6 to 1.9 s in the attempt and 1.1 to 1.3 s in the reference. The phase button chooses about 1.81 s and 1.21 s inside those intervals. At the peak of the fitted mean knee flexion, the saved map differs from the reference peak by 8 ms. The linear map with the same stabilized input differs by 209 ms. The other MediaPipe cases have absolute peak differences of about 20 to 93 ms.
- Across the observed joints and shared original frames of the four MediaPipe attempts, the median second difference of 2D joint position decreased by 74 to 77% after normalization by the median length of a lower leg. The corresponding 3D decrease was about 65%. This measures frame-to-frame smoothness. Positional accuracy requires its own ground truth.

[Quantitative evidence](../../../data/poc/runs/s5/phase-review/quality.json) · [Attempt stills](../../../data/poc/runs/s5/phase-review/query-native-frames.jpg) · [Reference stills](../../../data/poc/runs/s5/phase-review/reference-native-frames.jpg) · [Browser evidence](../../../data/poc/runs/s5/phase-review/browser.json)

The reviewed footage is existing P4 development data. The manual phase ranges describe one pair at the spacing of the sampled stills. These checks establish replay behavior and provide an exploratory comparison of timing and smoothness.

## Reproduce

Run from the repository root with the saved S2 baseline, clips, models and P2 GPU environment available.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --protocol configs/s3/stabilized.json --case PM_038-r018-c18 --case PM_038-r019-c17 --case PM_038-r002-c17 --case PM_038-r015-c18 --output data/poc/runs/s3/stabilized-p1
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --protocol configs/s3/stabilized.json --case PM_038-r018-c18 --route P2 --model K2 --output data/poc/runs/s3/stabilized-p2
.venv/Scripts/python.exe -m motion_bulbulation build-demo --stabilized-run data/poc/runs/s3/stabilized-p1 --stabilized-run data/poc/runs/s3/stabilized-p2
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/motion-lab --port 8772
```

For the linear control, add a separate run for `PM_038-r018-c18` with the same protocol and `--method linear`. Include that run in the export with another `--stabilized-run` argument. With Chrome DevTools on port 9342, run `node tests/phase_browser_demo.cjs` to check the paired pause, scrubber, frame steps and original-tempo switch.
