# S3 local results

[Polski](../../pl/development/s3-results.md)

S3 aligns observations, compares independently fitted OpenSim parameters at the saved correspondence, and searches bounded native changes. It records the effect of each evaluated change and generates Polish and English explanations from the saved evidence. The [S3 task record](s3-model-guided-feedback.md) links implementation and verification for each component.

## Reproduce locally

The commands use the original video sample and verified S2.26 pose, calibration and fit artifacts. Run them from the repository root with the project Python environment.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation.s3_benchmark
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --protocol configs/s3/draft.json --case PM_038-r015-c18 --case PM_038-r002-c17 --method dtw --method linear --output data/poc/runs/s3/local-demo
.venv/Scripts/python.exe -m motion_bulbulation.s3_evaluation compare --workers 6
.venv/Scripts/python.exe -m motion_bulbulation.s3_evaluation compatibility --case PM_038-r002-c17 --case PM_038-r015-c18 --workers 3
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s3/local-demo --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer --port 8769
```

The [frozen evaluation configuration](../../../configs/s3/evaluation.json) governs the P4 comparison. Protocol, source hashes, original frames, failure states and outputs are recorded in the respective run directories. The cached replay of the two demo cases verified 55 unchanged source and evidence digests. Generated data remain local.

## Temporal correspondence

The synthetic benchmark fixes the known phase map before comparing estimators. On a change in descent and ascent speeds, p95 mapping error was 7.59 grid samples for linear alignment and 0.45 for DTW at radius 10. At uniform relative speed, both were within numerical precision. DTW withheld the ambiguous pause, missing ascent, amplitude-only change and observation gap. The amplitude-only trial is a documented limitation of using knee angles to estimate correspondence.

On the 33 P4 pairs, the declared gates accepted 0, 1 and 0 with radii 5, 10 and 15 respectively. Repeated matches and local stretching most often triggered withholding. These videos lack known frame-to-frame time correspondence, so the counts describe availability under fixed gates. The selected radius remained 10 for the frozen evaluation. [Benchmark results](../../../data/poc/runs/s3/alignment-benchmark.json)

## Model parameters

The supported angular quantities are bilateral native knee flexion and the angle inferred from the model hip, knee and ankle centers. The two measures use separate definitions. The search evaluates angular effects with explicit normalized target and regularization terms, keeps every evaluated alternative and withholds an unstable input, missing boundary context or exhausted budget. The controlled synthetic coupling test changed the selected coordinate group when the model relationship changed. Each accepted effect is evaluated individually.

For the P4 stability specimen PM_038-r002-c17 and its reference, 151 frames across both roles passed the specified three stability trials per route and model. The maximum observed change was 2.32 degrees across P1 and 3.35 degrees across P2. Hips, trunk, floor-relative height and axial rotation remained unavailable as feedback parameters. [Stability evidence](../../../data/poc/s3-interpretation-evidence.json)

## Controlled comparison

The frozen P1/K1 evaluation includes 33 cases grouped into 18 performances. Both generators received the same saved correspondence and original-time interpretation within each condition. The five-frame rule uses the supported knee angle from modeled joint centers. Its candidate is first mapped back to a bounded native motion and then checked with the same native constraints and continuity policy as model-guided candidates.

| Alignment and generator | Selected cases | No change | Withheld | Unavailable |
| --- | ---: | ---: | ---: | ---: |
| Linear, five-frame rule | 2 | 5 | 24 | 2 |
| Linear, model-guided | 29 | 0 | 2 | 2 |
| DTW, five-frame rule | 0 | 1 | 0 | 32 |
| DTW, model-guided | 0 | 0 | 1 | 32 |

Linear alignment completed 31 pairs. Two lacked reproducible query fits. The one available DTW pair produced no action in either generator. Among performances with selected linear actions, mean objective reduction was 0.90 for the five-frame rule (2 performances) and 3.12 for model-guided generation (16 performances). These means summarize different selected groups under the frozen numerical objective.

The linear five-frame rule evaluated 683 changed states plus 266 baseline replays in 5.87 s. Model-guided generation evaluated 158,256 changed states plus 4,278 baseline replays in 908.58 s, summed across processing workers. No episode exhausted its budget. All 3,764 evidence pointers resolved across 1,474 explanation claims and 79 selected actions. [Full factorial outcomes](../../../data/poc/runs/s3/evaluation/comparison.json)

## Route and model compatibility

The two-case compatibility run requested both alignments for P1/K2, P2/K1 and P2/K2. All six linear analyses completed with supported knees and selected at least one proposal. P1/K2 accepted DTW for PM_038-r015-c18 and withheld a proposal in that condition. The remaining five DTW comparisons were unavailable. P2 positions and residuals use fixed calibration-thigh units. Its physical calibration remains unavailable. [Compatibility results](../../../data/poc/runs/s3/compatibility/compatibility.json)

## Interpretation of results

The results establish technical operation, known-warp recovery for the declared synthetic cases, and model-computed reference proximity on P4. P4 was used for development and P5 was inspected in S2. No independent assessment of feedback appropriateness, clarity or clinical safety was conducted. The low DTW availability and the observability of parameters beyond the knees remain open research questions.

For a real example in Motion Lab, select PM_038-r015-c18 under P1/K1 and linear alignment. Two separate right-knee proposals have evaluated effects. The DTW view of the same pair shows an available alignment with no eligible deviation episode. PM_038-r002-c17 shows a withheld DTW path with the gate reasons retained. [Demo run](../../../data/poc/runs/s3/local-demo/summary.json)

## Spatial demonstration

The browser walkthrough exercises all eight S3 stages, orbit and zoom, joint selection, the saved DTW mapping, before/after, fullscreen, and restoration of a saved return URL. An explicit context loss verifies diagnostic fallback. The run made no external page requests. [Walkthrough script](../../../tests/s3_browser_demo.cjs)

At 1280 × 720 on Windows with Chrome, Ryzen 7 7800X3D and RTX 4070 Ti SUPER, the 10-second run recorded about 144 animation callbacks/s. Callback intervals had a median of 6.9 ms and p95 of 7.0 ms. WebGL submission took 0.2 ms median and 0.3 ms p95 with adaptive detail active. Changes of displayed source frames averaged 27/s for the query and 24/s for the DTW reference. Callback rate exceeded the 30 FPS target. Unique source-frame updates averaged below 30/s, and no separate GPU presentation metric was captured. [Playback measurements](../../../data/poc/s3-demonstration/playback-measurements.json)

Use the [video and 2D overlay](../../../data/poc/s3-demonstration/01-video-and-2d.png), [spatial skeleton](../../../data/poc/s3-demonstration/02-spatial-estimate.png), [saved correspondence](../../../data/poc/s3-demonstration/03-saved-correspondence.png), [solid models](../../../data/poc/s3-demonstration/04-solid-models-and-joint.png) and [neutral geometry](../../../data/poc/s3-demonstration/05-neutral-body.png) to walk through the intermediate representations. The [evaluated correction](../../../data/poc/s3-demonstration/06-evaluated-correction.png), [short recording](../../../data/poc/s3-demonstration/recorded-model-effect.webm) and [saved correction point](../../../data/poc/s3-demonstration/correction-point.json) show one selected change. The [withheld case](../../../data/poc/s3-demonstration/07-withheld-alignment.png) and [saved withheld point](../../../data/poc/s3-demonstration/withheld-point.json) show an unavailable DTW comparison. Saved points carry the local server address used by the walkthrough.

The Python suite passed with OpenSim loaded before pytest to avoid an intermittent Windows DLL load failure. The JavaScript unit tests and the browser walkthrough passed independently.

```powershell
.venv/Scripts/python.exe -c 'import opensim, pytest; raise SystemExit(pytest.main(["--basetemp", "data/poc/s3-final-preload"]))'
node --test tests/viewer.test.cjs
```

## Full-body follow-up and playback

New S3 analyses use `configs/s3/full-body.json`. The original P4 factorial comparison retains `configs/s3/evaluation.json` and its original model fit. Full-body reconstruction uses original video pose observations and the same fixed person calibrations.

The updated player uses the original playback rate of both recordings by default. Choose **Wspólna faza ruchu** to synchronize the recordings by the saved alignment. In **Wyjaśnienia**, the text, selected interval and source links appear above the clips. **Pokaż porównaną chwilę** pauses both videos and seeks to the saved correspondence.

The new local example uses non-overlapping repetitions PM_038-r018-c18 and PM_038-r011-c18. Both clips were decoded at 30 frames/s. The dataset marks the complete repetitions differently. That annotation describes each whole repetition. [Interactive replay guide](../interactive-viewer.md)

The full-body fit uses bilateral shoulder, elbow and wrist observations, and P1 hand and foot landmarks, in addition to the original torso and leg points. In this P1/K1 pair, 90 query and 71 reference frames were fit and replayed. The two elbows in the query had support in 88/90 and 90/90 frames. The reference right elbow had support in 64/71 frames and the right wrist in 49/71. The renderer distinguishes fitted, partially supported and assumed articulation. K1/K2 lack independent head and finger joints. Forearm roll, the missing P2 hand and foot angles, and the uncalibrated absolute trajectory remain assumptions or unavailable. The fitted upper body is displayed and reported. The existing proposal policy generates knee corrections. [Full-body fit evidence](../../../data/poc/runs/s3/full-body-fit-evidence.json)

The updated bilingual text gives time relative to the repetition, side, direction, the largest modeled adjustment and the predicted mean. An automated audit regenerated the text from the frozen P4 proposal evidence and passed 13,422 checks across 66 conditions. Separate checks read the actual full-body explanation files. A qualitative review of six P4 examples and two full-body examples found that alignment can change whether a suggestion appears and pose estimation can change which knee is selected. Independent evaluation of usefulness remains open. [P4 content audit](../../../data/poc/runs/s3/explanation-content-audit.json) · [Example review](../../../data/poc/runs/s3/explanation-editorial-review.json)

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-s3 --case PM_038-r018-c18 --method linear --method dtw --output data/poc/runs/s3/full-body-replay
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s3/full-body-replay --case PM_038-r018-c18 --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer --port 8769
.venv/Scripts/python.exe -m motion_bulbulation.s3_explanation_audit --rerender
```
