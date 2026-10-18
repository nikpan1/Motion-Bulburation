# Observation coordinate conventions

The decoder preserves each frame's **original presentation timestamp in
seconds** and the source frame index. It applies only orthogonal display
rotation metadata before inference. The raw YOLO output is pixel x/y in the
decoded **display** image: origin top-left, x right, y down. Original encoded
width/height, display width/height and rotation remain in `metadata.json`.
The display pixel-to-encoded pixel transform is therefore reconstructible
for the supported rotations; no camera intrinsic/extrinsic calibration is
claimed. Unsupported arbitrary rotations fail instead of being silently
treated as upright.

The primary `PoseSequence` has `representation_type=normalized_2d`,
`coordinate_frame=normalized_image`, `units=unit_interval`. It divides
display pixel x by display width and y by display height. Missing joints
are `null`; their visibility is `null`. This makes resizing of the same
image observationally invariant to numerical tolerance. It does **not**
make different camera viewpoints, perspective, depth or true body scale
comparable. Per-keypoint model scores are carried as uncalibrated confidence
and are not ground-truth position-error probabilities.

An **optional, separate** root-relative view subtracts each frame's midpoint
of the two observed hip landmarks and divides by the clip's median projected
shoulder-midpoint-to-hip-midpoint distance. Units are
`median_projected_torso_units`, *not* meters. The single median scale is
fixed across the clip; the transform stores each frame's root and the scale,
so `image_point = root + scale × root_relative_point`. Frames lacking hips
remain unavailable in this view. The transform does not fit a new rotation
per frame, divide by movement excursion, or erase a local wrist or knee
change. Projection foreshortening can still affect the torso estimate.

No camera-metric, world-metric or physical 3D coordinates are produced in
Plan 2. A later 3D model would need a separate contract, coordinate frame,
units, validation and backend decision. The same-view 2D baseline is clearly
labeled as such in every run. Explicit anatomical reflection is available
in [`skeleton.py`](../../src/phaselens/skeleton.py), but it is not assumed
for arbitrary inputs. Camera rotation is **not** a tested 2D invariance.

The invariant tests use hand-derived resize and translation/scale transforms,
source frame-rate subsampling and explicit mirroring. They verify numerical
coordinate behavior only, not exercise-quality judgments.
