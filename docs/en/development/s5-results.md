# S5 results

[Polski](../../pl/development/s5-results.md)

Open [Motion Lab](http://127.0.0.1:8772/) on the project machine and select the archived **Przysiad · przebieg analizy** run to review the original results below. It contains four recording pairs and nine conditions. The [latest Motion Lab walkthrough](stabilized-phase-replay.md) adds the pose stabilization step and the diffusion test status.

## Walkthrough

1. Choose a recording pair and analysis variant. The nine steps show the original clips, 2D observations, 3D pose, time correspondence, OpenSim fitting, knee-angle differences, assessed changes, the evidence behind the cue, and the standalone result.
2. At **Różnice**, look at the aligned knee angle profiles and choose a side. At **Wyjaśnienia**, select **Pokaż porównaną chwilę** to stop both original clips at the exact saved match. Open **Dane i źródła** to see the measurements, rationale for selecting the proposal and source artifacts.
3. At **Wynik**, compare the same recording under different variants, switch the result language, or copy the text. Open **Zobacz symulację przed i po** for synchronized original and corrected reconstructions on the same evaluated time interval. The text and animation refer to the same saved proposal and the animation uses its verified OpenSim replay.

The build verifies the frozen source runs, shared protocol and original clips. Large frame-by-frame logs for unselected alternatives remain linked as full evidence. The exported cases range from 7.7 to 16.1 MB. The previous single-variant export for `r018-c18` was 70.6 MB.

## Quality review

The [bilingual review results](s4-results.md) cover phrase choice, matched phase, model comparison and negative outcomes. S5 copies a short instruction plus its reason without timestamps, angles or scores. It withholds a standalone cue if only the composite score improves and mean bend does not move closer to the reference. The nine saved conditions contain five texts with a cue and OpenSim replay, three results with a failed time match and one completed comparison with no eligible interval. The conditions all use existing P4 development footage.

For a useful contrast in Motion Lab, use `r018-c18` to compare left and right cue results for the same recording. In `r015-c18`, change linear to DTW to see a successfully completed comparison without an eligible change. Compare that with DTW on `r018-c18`, where time matching failed. No alternate algorithm runs automatically when a match fails.

The [Chrome walkthrough](../../../tests/s5_browser_demo.cjs) exercised every stage, all four clips, exact paired seek from the keyboard, localized outcomes, the angle chart, animation, saved links and a 390 px layout. [Browser evidence](../../../data/poc/runs/s5/browser/verification.json) includes the outputs for all nine conditions. [Simulation view](../../../data/poc/runs/s5/browser/10-model-simulation.png)

## Diffusion experiment

The published DNO pose-edit example ran on the local RTX 4070 Ti SUPER. The pinned EMA checkpoint took 252.5 s for one trial with 800 iterations, with 1.01 GiB of peak PyTorch allocation. The head target at frame 90 reached 0.600001 for a target of 0.6. The decoded sequence produced readable before and after renders, and the other joints changed perceptibly in that frame. [Official DNO implementation](https://github.com/korrawe/Diffusion-Noise-Optimization/tree/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc) · [Run record](../../../data/poc/runs/s5/dno/demo-04/reproduction.json)

The project squat failed conversion checks before inference. Converting the original track to HumanML3D's 20 Hz representation and back changed the left-knee angle by up to 6.98° against a frozen 2° bound. Refitting the converted points to the original OpenSim model increased the maximum left-knee error to 10.66°. The original 90-frame native replay reproduced the saved landmarks exactly, and the control refit with the reduced set of stations already introduced up to 3.10° of left-knee error. The tested conversion therefore cannot support a diffusion animation of this cue. [Conversion](../../../data/poc/runs/s5/dno/r018-conversion/conversion.json) · [OpenSim refit](../../../data/poc/runs/s5/dno/r018-conversion/native-refit.json)

A separate deterministic residual transfer matched the saved left-knee change inside the interval within 1.24° but carried up to 1.34° of change outside it. It was run without diffusion. The demonstration shows the already evaluated OpenSim effect for all five selected conditions. [Residual transfer probe](../../../data/poc/runs/s5/dno/r018-conversion/residual-probe.json)

The stabilized P1/K1 phase DTW proposal for `r018-c18` was checked again. The raw geometric knee-angle test met its thresholds. The p95 displacement after conversion reached 3.99 cm against a 2 cm limit, and the selected right-knee flexion error after refitting in OpenSim reached 4.91° against a 2° limit. The result withholds a diffusion edit for this squat. The **Animacja dyfuzyjna (DNO)** section can play the separate jumping demo before and after the edit, alongside the status for the current proposal. [Recorded checks](../../../configs/s5/diffusion.json) · [Stabilized refit](../../../data/poc/runs/s5/dno/r018-stabilized-conversion/native-refit.json)

The local checkpoint is `data/poc/runs/s5/dno/checkpoint/DNO/model000500000_avg.pt`. The export includes the test video when its local copy matches the recorded SHA-256. The repository tracks the experiment metadata and export code. Weight files, generated videos and recordings are local data.

## Reproduce locally

Run from the repository root with the saved S3 runs and Rehab24-6 clips available.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation build-demo
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/motion-lab --port 8772
```

For the browser checks, keep the viewer running and use Chrome DevTools port 9342 with a separate local Chrome profile, then run `node tests/s5_browser_demo.cjs`. The [S4 baseline configuration](../../../configs/s4/baseline.json) declares all cases used by the [S5 demo configuration](../../../configs/s5/demo.json). The isolated [DNO run instructions](../../../data/poc/runs/s5/dno/README.md) record dependency and checkpoint details.
