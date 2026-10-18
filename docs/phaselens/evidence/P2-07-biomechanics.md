# P2-07 — Generic projected-pose checks

`consistency_report` measures each common-skeleton edge's projected length
median and coefficient of variation, plus median and 95th-percentile per-step
landmark speed in normalized image fractions per second. No threshold names
an exercise, and these diagnostics do not classify form. Projection and
perspective can change edge lengths even when physical limb lengths are
constant. The outputs are explicitly labeled `2d_projected_image_fraction`.

Optional `correction_preview` applies a confidence-weighted three-frame
temporal smoother to an observed middle point only when both neighboring
points exist. Its displacement is capped at 0.01 image fraction per joint;
`correction.json` stores every displacement and the corrected view while
`pose.json` preserves the raw view. It is **disabled** in the default
configuration for primary analysis and can be enabled for an ablation.
No claim is made that smoothing reduces uncertainty or enforces true 3D
biomechanics.

Tests inject a 0.10 image-fraction isolated wrist spike: the optional
preview moves it toward baseline but leaves more than 0.08 of the spike.
That is a documented preservation/noise-removal failure case for the capped
smoother. A sustained 0.10 wrist deviation also remains greater than 0.08
after correction, while the disabled output equals raw input exactly.
These tests demonstrate why the preview must not replace the raw observation
or be assumed to improve technique comparison. No motion-capture truth is
available for the engineering videos.
