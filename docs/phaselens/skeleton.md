# Canonical 2D skeleton and anatomical naming

![COCO-17 order and generic limbs](coco17-skeleton.svg)

The canonical `coco17-yolo11n-pose-v1` skeleton has **exactly 17 slots** in
the [code-defined order](../../src/phaselens/skeleton.py): nose (0), left/right
eye (1–2), left/right ear (3–4), left/right shoulder (5–6), elbow (7–8), wrist
(9–10), hip (11–12), knee (13–14) and ankle (15–16). This is COCO detector
order, not an exercise-specific selection. Every `PoseSequence` retains the
complete ordered list; a lost point is `null` rather than shifting later
indices. The raw estimator values and its uncalibrated scores remain separate
from the canonical masked sequence.

The parent graph connects each elbow to its shoulder, wrist to elbow, knee
to hip and ankle to knee, plus shoulder-to-hip on each side. Left/right
shoulder and hip cross-links are display edges. `head`, `trunk`, left/right
upper limb and left/right lower limb region sets are shared across tasks.
They are broad analysis regions, not clinical diagnoses or lists of
exercise-specific rules. `mirror_named_pose` applies both x-reflection and
anatomical side relabeling; automatic mirroring is **off**, so a side view
does not silently invert left/right meaning.

These predictions are **2D image landmarks**, not measured anatomical joint
centers. The hip midpoint and shoulder midpoint are *virtual points* used
only for a documented root/scale transform; they are not extra observed
joints and never occupy COCO slots. Hands beyond wrist, feet/toes beyond
ankle, spine curvature, depth, floor contact and external loads are
unsupported. This matters for squat comparison: a detected ankle does not
establish heel contact, and a shoulder landmark does not measure spinal
loading. Detection failures and out-of-frame points stay unknown.

The [overlay contact sheets](evidence/P2-10-observation-review.md) use the
same named order and edges on source frames. Named-index, missing-point and
reflection tests are in [`tests/observations`](../../tests/observations/test_backend_skeleton.py).
