# P2-05 — Coordinate and scale checks

The [coordinate convention](../coordinate-conventions.md) distinguishes
source-time seconds, display pixels, primary unit-interval image x/y and
optional root-relative projected torso units. No output is labeled meters or
physical 3D. The primary pose remains unchanged after optional normalization;
`normalization.json` stores the one clip-wide median torso scale and the
per-frame hip roots for inversion. It does not align each body's rotation or
divide by its maximal movement excursion.

In `test_stable_scale_translation_scale_invariant_and_reversible`, a known
translation plus 0.7 image scaling changes the median torso scale by 0.7 and
leaves the corresponding root-relative coordinates equal within pytest's
approximate floating-point tolerance. `project_back` recovers each original
joint. The two real full runs report `normalization.available=true`; frames
without both hips remain `null` in that optional view. The raw image-normalized
sequence, mapping, display dimensions and source-time crop are retained in
their run bundles.

These are coordinate tests, not evidence that different camera viewpoints
or different bodies become clinically comparable.
