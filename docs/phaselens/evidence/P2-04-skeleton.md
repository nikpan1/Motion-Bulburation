# P2-04 — Named skeleton verification

The [COCO-17 skeleton specification](../skeleton.md),
[generated labeled diagram](../coco17-skeleton.svg),
and `src/phaselens/skeleton.py` specify the order, parent links, six broad
regions, side labels, unsupported landmarks and virtual midpoints. Diagram
generation is reproducible with `.venv/bin/python scripts/export_coco_skeleton.py`
after installing the package as documented for Plan 2.

`test_mapping_missingness_reflection_and_joint_order` places left wrist at
20% image width and right wrist at 80%, then verifies named indices and the
explicit reflection/relabel operation. It sets left ankle score below the
0.30 threshold and checks that both position and visibility are `null`,
without shifting the following right-ankle slot. A 16-landmark output is
rejected. The real overlay contact sheets listed in
[P2-10](P2-10-observation-review.md) use the same edge and name table.

The actual videos are both from a side view, with overlapping limbs. Thus
there is no independent anatomical ground truth for a left/right identity
audit in those frames; the deterministic reflection test checks the mapping
contract, while cross-view anatomical accuracy remains untested.
