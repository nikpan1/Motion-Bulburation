# PhaseLens Plan 3 — offline comparison baselines

The Plan 3 comparator accepts two **verified Plan 2 pose-run directories**, each linked to a pinned RGB video, and an explicit one-repetition interval. It returns one shared temporal correspondence, raw region–time residuals, separate source-second timing, empirical ambiguity diagnostics, and source-frame pairs. It does not decide whether a difference is clinically wrong or safe.

## Reproduce the engineering run

For a **synthetic-only replay** requiring no participant video or pose-model weights, use `configs/evaluation/plan3-synthetic-only.json` with the same `evaluate` command and a fresh `--out` directory. This runs all 24 synthetic method–case rows and records `real_engineering_rows: []`; it does not change the versioned full engineering protocol or its published matrix.

```bash
.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-synthetic-only.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/synthetic-only-replay
```

Install the local package and observation dependencies as in [observation extraction](observation-extraction.md). Retrieve the authorized source recordings through [the data audit](data-access-audit.md); they are ignored by Git. With the pinned Plan 2 model already available, run from the repository root:

```bash
.venv/bin/python scripts/make_plan3_engineering_pair.py
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/plan3-derived-complete-cycles/reference_cycle.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/p3-derived-reference
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/plan3-derived-complete-cycles/execution_cycle.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/p3-derived-execution
.venv/bin/python -m phaselens compare --pair configs/pairs/engineering-derived-two-videos.json --method constrained-dtw --out .artifacts/phaselens/comparisons/p3-constrained-cli
.venv/bin/python -m phaselens compare --pair configs/pairs/engineering-incomplete.json --method constrained-dtw --out .artifacts/phaselens/comparisons/p3-incomplete-cli
.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-development.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/p3-development-v10
.venv/bin/python scripts/verify_plan3_gate.py --evaluation .artifacts/phaselens/evaluation/p3-development-v10
```

Use fresh output paths if the ignored local directories already exist. `extract` requires the pinned pose model; this page does not license or distribute its weights. `compare` exits nonzero for a legitimate `insufficient_observation` state; read `comparison.json` and `run-manifest.json` instead of treating its exit code as a detector verdict. The derived clips are **two files from one recording and apparently one person**. Their timestamps restart at zero, with parent offsets 0 and 6 seconds in `derivation.json`. They are suitable only for the technical two-video gate. The original two-file pair in `engineering-incomplete.json` is deliberately abstained because its execution does not finish a repetition.

## Interfaces and interpretation

`configs/comparison-baselines.json` freezes the shared engineering configuration: 60% minimum joint coverage, 0.25 global phase band, 0.003 skip cost, 25% maximum unmatched share, and 0.12 movement residual threshold. No feature standardization is fitted. Position and bone-direction coordinates use the P2 normalized image frame; velocities divide by original source seconds. Synthetic fixture channels retain arbitrary normalized units and are never described as observed anatomy. Hidden joints and unsupported interpolation return `null`, not zero evidence. Pair configurations pin the two input video SHA-256 digests; P2 success-file digests and pose/video provenance are checked before comparison.

Linear resampling compares normalized elapsed time and interpolates only between supported observed endpoints at most 0.60 s apart. Conventional DTW minimizes a global full-endpoint cost matrix with deterministic predecessor priority diagonal, up, left; a many-to-one match remains visible in `trace.json` and is aggregated by mean execution time only for a summary mapping. Constrained DTW permits match, skip-reference, and skip-execution states within its phase band, then applies coverage and unmatched limits. It can abstain on non-monotone or under-observed material. Every region uses **the same path**; a separate path per limb would conceal inter-limb coordination differences.

The local cost averages squared observed joint-position distances, adds `0.015 × (1 − joint coverage)`, plus `0.002 ×` mean squared bone-direction distance and `0.0005 ×` mean squared velocity distance when those features exist. A match below 60% joint coverage has no cost and cannot be accepted by constrained DTW. Residual events use mean Euclidean position distance per anatomical region (or a P1 synthetic channel), require at least two adjacent reference samples above 0.12, and retain per-row support. That threshold was selected on three synthetic validation seeds using the Plan 1 rule; it is **not calibrated on expert-labeled video**. Event `confidence` is a coverage proxy, not a correctness probability. Task relevance remains `unknown`.

`alignment.json` and `movement-events.json` conform to the Plan 1 contracts. `residual-map.json` preserves unthresholded values and masks; `trace.json` preserves path cells and unmatched indices; `frame-pairs.csv` gives source frame indices and original source seconds; `timing.json` preserves total observed duration, quartile intervals, holds and unmatched spans; `ambiguity.json` includes deterministic-perturbation alternatives and a repeated-pose diagnostic. A `success.json` exists only on an `ok` comparison. A reviewed incomplete repetition has `insufficient_observation`, an empty event list, and no timing assertion. Malformed input yields `diagnostic.json` without valid comparison artifacts.

The offline comparator consumes completed sequences. Neither path steps nor the ratios in `timing.json` are instantaneous physical speed. The detected holds are an uncalibrated landmark-speed diagnostic. A hold, duration or residual difference may be expected, irrelevant or essential depending on the prescribed exercise; this code never applies an exercise-specific rule.

## Synthetic development evidence

The reproducible matrix uses the eight P1 abstract fixtures at seed `20261018`; threshold selection uses separate seeds `20261019`–`20261021`. The real rows have no expert movement or timing labels and remain a separate table. The matrix checksum is `62d2e4bf04851adb5319b0d0d67889d565bb0a465fcfbfbd09af92646726a627`; raw-file checksums, including all deterministic real-video trace and frame-pair files, are inside its ignored `matrix.json`. Derivation/source hashes are recorded in [the gate](evidence/P3-12-baseline-gate.md).

| Method | Tempo-only false movement observations / repetition (2 cases) | Local region–time IoU ≥0.30 recall (1 case) | Timing hits / 4 labeled cases | Correspondence MAE over 7 defined cases |
| --- | ---: | ---: | ---: | ---: |
| Linear resampling | 1.0 | 0.0 | 2/4 | 0.2174 s |
| Conventional DTW | 0.0 | 0.0 | 2/4 | 0.1203 s |
| Constrained DTW | 0.0 | 0.0 | 4/4 | 0.1047 s |

The local case produces **one event in the correct right-upper-limb region for each method**, but the emitted interval `[2.2, 2.466667]` s covers only 0.267 of the generator interval `[1.8, 2.8]` s by temporal IoU, below the frozen 0.30 criterion. This is a negative localization result, not a success relabeled after inspection. A separate controlled check compresses the local-deviation execution to 70% duration and still emits one correct-region DTW event while reporting the 0.7 duration ratio. It establishes mechanical survival under that time scaling, not adequate event localization or real-world sensitivity. DTW suppresses the two resampling false events on the start-offset nuisance case. Conventional DTW misses the omitted-phase timing criterion and can force bad material into a full path; constrained DTW marks four reference and four execution samples unmatched. Constrained DTW has worse correspondence MAE than ordinary DTW on that omission (`0.1526` versus `0.0880` s), while it abstains on the wrong-order case where conventional DTW emits two movement events. The real derived complete-cycle runs emit zero movement events for all methods; constrained DTW emits two unmatched timing notices with **unknown correctness**. The original incomplete pair abstains for all three.

The [constraint ablation](evidence/P3-01-through-P3-11-baselines.md) shows that a very high skip cost forces wrong-order material into matches: six movement events appear instead of an abstention. Removing the coverage gate makes a single matching joint among four yield zero cost, demonstrating why masks alone are insufficient. Widening the band had no effect on the four chosen synthetic cases; the 0.25 value is therefore an engineering boundary, not an empirically optimal hyperparameter. These observations require independent expert-labeled data before any research claim.

## Visual evidence

All figures are generated from synthetic P1 inputs by `scripts/plot_plan3_figures.py` and contain no participant frames. They can be regenerated with `--evaluation .artifacts/phaselens/evaluation/p3-development-v10`.

![Masked position and velocity around synthetic occlusion](figures/P3-01-masked-features.svg)

![Linear resampling on a start-offset case](figures/P3-02-resampling.svg)

![DTW on a start-offset case](figures/P3-03-dtw.svg)

![Constrained alignment and unmatched segments](figures/P3-04-unmatched.svg)

![Region-time residual heatmap](figures/P3-06-residual-heatmap.svg)

![Source-second timing comparison](figures/P3-07-timing.svg)

![Alternative paths for repeated poses](figures/P3-08-alternative-paths.svg)

![Empirical stability versus known synthetic correspondence error](figures/P3-08-stability-vs-error.svg)
