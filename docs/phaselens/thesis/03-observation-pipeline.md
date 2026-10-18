# Draft thesis chapter: video and pose observation method

## Input and estimator

PhaseLens receives an RGB video and optional source-time crop. FFprobe reads
all decoded frame presentation timestamps and display-rotation metadata;
FFmpeg produces RGB frames in display orientation. Sampling is a 3 Hz
crop-relative grid, selecting the first real source frame at or after each
grid point without synthesizing a new timestamp. The saved mapping retains
both the source frame index and original PTS. Thus an interval starting at
3.0 s stays anchored at 3.0 s in the result, even for variable-frame-rate
input. Unsupported or corrupt timestamps are rejected.

The present implementation uses a pinned YOLO11n-pose checkpoint through
Ultralytics 8.4.182. The local weight SHA-256 is checked before inference.
It predicts COCO-order boxes and 17 2D landmarks with model confidence
scores. It does **not** measure physical 3D joint centers. A deterministic
adapter rejects malformed outputs. Because the selected model can detect
multiple people but no appearance embedding is implemented, PhaseLens accepts
one visible subject, rejects multi-person frames or large box-center jumps,
and stops after any detection loss and reappearance rather than assuming
identity. This limits coverage but avoids a silently switched patient.

## Coordinates and anatomical scope

The canonical `PoseSequence` stores x divided by display width and y divided
by display height, with origin at top-left and axes right/down. Its units are
image fractions, not meters. All 17 slots have stable names, parent links and
broad body-region membership independent of the exercise. COCO landmarks
are surface-image estimates; heel contact, spinal loading, external force,
depth and foot/toe shape are absent. The hip and shoulder midpoints are
virtual constructs rather than newly detected joints.

An optional comparison view subtracts the per-frame hip midpoint and
divides by a single median projected shoulder-to-hip distance across the
clip. The scalar and roots are stored, allowing each point to be mapped
back to its image position. It does not rotate the body independently at
each frame or normalize by the largest exercise movement, because doing so
could erase the displacement being compared. Projected torso distance can
still change with perspective and viewpoint; results are constrained to an
uncalibrated same-view 2D engineering setting.

## Missingness and biomechanical assumptions

The adapter stores raw detector output separately from the canonical pose.
Low-score or out-of-frame landmarks become unavailable, represented by
`null`, and the reason is logged. Model confidence is not calibrated as a
probability of geometric correctness. A bounded interpolation *preview*
can fill only internal gaps bracketed by observations within 0.25 s; the
raw pose remains untouched. At 3 Hz this is deliberately too short to fill
missing samples in the current videos. Long gaps and absent far-side face
points must not be interpreted as no movement difference.

Generic consistency diagnostics describe projected segment-length variation
and landmark speed on the common skeleton. A separately stored, disabled by
default temporal-correction preview can move a low-confidence point toward
its neighbors by at most 0.01 image fraction. It preserves raw data and
records displacement. These operations do not establish biomechanical
truth, reduce epistemic uncertainty by fiat, or warrant an exercise-quality
judgment. In particular, a 2D ankle landmark cannot tell whether a heel is
off the ground. Planned later feedback must distinguish an observation
failure from a technique deviation and abstain where visibility or phase
coverage is inadequate.

## Reproducibility and empirical limits

Each extraction writes the canonical pose, raw detections, quality flags,
source mapping, optional views, visual review contact sheet, configuration
and a run manifest. The cache key includes source, interval, sampling,
configuration, model and code hashes; corrupted entries are rejected.
The engineering pair used here is side-view screen-recorded squat footage,
with overlay text from an earlier application. Filenames and GUI warnings
are not expert annotations. The “execution” recording ends in a bent posture
without a full rise. It can test observation but not a complete repetition
comparison. Research validation needs authorized diverse people/views,
expert event labels, independent splits and checks for estimator training
overlap. The measured CPU runtime is batch extraction, not live-feedback
latency; numerical timing and hardware appear in [P2-11](../evidence/P2-11-runtime.md).
