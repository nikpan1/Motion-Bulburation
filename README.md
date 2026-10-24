# Pose feedback prototype

Runnable, dependency-free implementation of the first thesis concept. It compares two ways to explain a difference between a reference motion and a user motion:

- **A / angle baseline:** report the largest reliable joint-angle difference.
- **B / constrained correction:** search small changes to one joint angle, preserve segment lengths, enforce configured angle limits, and rank the candidates by residual error and edit size.

The current input is JSON containing 2D or 3D joint coordinates and confidence values. It deliberately keeps video pose extraction behind an adapter boundary. The MMPose/MotionBERT packages and model weights could not be downloaded in this environment, so video inference is not part of the runnable prototype yet.

## Run

Requires Python 3.10 or newer and only the standard library.

```powershell
python -m pose_feedback.cli compare examples/reference.json examples/user.json --output report.json
```

The JSON schema is shown in `examples/reference.json`. `parents` describes the articulated tree. Each angle has `[proximal, joint, distal]` keypoints, a correction limit in degrees, and the root of the subtree that rotates during the IK-style correction.

The report contains the DTW alignment, A and B feedback, confidence, joint-angle evidence, before/after objective values, and the proposed skeleton frame. It is an analysis prototype. A proposed pose is not a safety recommendation or a clinically validated correction.

## Implementation notes

- DTW aligns motions with different durations.
- Angles are computed from coordinates in 2D or 3D.
- Unreliable/missing keypoints are omitted; the system abstains if no usable angle remains.
- B rotates the distal subtree around the measured joint, preserves bone lengths, rejects candidates beyond the configured joint range, and includes a local continuity penalty in its candidate score.
- Correction is local to the most informative aligned frame in this version. Temporal smoothing and dataset-level scoring remain future work.
- Coordinates and the confidence attached to every joint must use the same units and conventions in both sequences.

## MMPose/MotionBERT status

The design document identifies MMPose's `human3d` inferencer as the video front end. This checkout does not vendor third-party source, checkpoints, or datasets. To integrate it, create a separate compatible Python environment (the current host Python is 3.14), run the official MMPose/MotionBERT inference, map its joint order to the JSON schema, and save the model/config/checkpoint versions in the experiment manifest. Keep model weights outside Git.
