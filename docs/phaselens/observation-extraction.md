# Run the Plan 2 observation extractor

Use Python 3.12, FFmpeg/FFprobe 7.1.5 and the pinned local CPU stack. From
the repository root:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements-observation-cpu.txt
.venv/bin/python -m pip install -e '.[dev]'
mkdir -p .artifacts/phaselens/models
curl -L --fail https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n-pose.pt -o .artifacts/phaselens/models/yolo11n-pose.pt
sha256sum .artifacts/phaselens/models/yolo11n-pose.pt
```

The expected weight SHA-256 is
`869e83fcdffdc7371fa4e34cd8e51c838cc729571d1635e5141e3075e9319dc0`.
The two authorized engineering videos are acquired and verified according
to [the data-access audit](data-access-audit.md); their local paths are in
`configs/data/development.yaml`. They and the weight remain in ignored
`.artifacts/`, outside Git. Once present:

```bash
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/correct_results.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/reference
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/incorrect_results.mp4 --config configs/observation.yaml --out .artifacts/phaselens/runs/execution
.venv/bin/python -m phaselens extract --video .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/correct_results.mp4 --config configs/observation.yaml --start 0 --end 5.5 --out .artifacts/phaselens/runs/reference-rep-1
```

Each `--out` directory must be new. `--start` and `--end` are source-time
seconds, using a half-open interval; omitted bounds mean the whole video.
The 3 Hz sampling grid chooses the first actual source frame at or after
each grid point. `frame-mapping.json` provides sample index, original frame
index and original PTS. `pose.json` is the primary `PoseSequence` in
unit-interval display-image x/y, with missing joints as `null`. Other JSON
files preserve raw detections, quality flags, optional normalization and
optional correction/interpolation *previews*. The PNG is for human review,
not an accuracy metric. A successful bundle has a `success.json` digest and
an `ok` `run-manifest.json`; a failed run instead has `diagnostic.json` and
no apparently valid pose.

The first two source files are **engineering smoke material only**. The
“correct/incorrect” filenames and graphical text are not expert technique
labels. The execution file contains no completed return to standing, so a
later temporal-comparison experiment must either abstain on incomplete reps
or use a separately documented pair of complete cycles. Both recordings
are side-view, uncalibrated 2D; cross-view, depth, heel contact and clinical
claims are outside this pipeline.
