# Initial data

[Polski](../pl/data.md)

## Dataset

REHAB24-6 is the initial dataset for developing and checking the analysis pipeline. It supplies exercise videos, reference joint positions, repetition boundaries, and binary correctness labels. Its 10 participants perform six types of exercise. Use is limited to noncommercial academic or nonprofit research and requires citation of the associated publication. [Dataset and terms](https://zenodo.org/records/13305826)

The sample uses release v1, DOI `10.5281/zenodo.13305826`. Citation entries for the dataset and companion paper are available as `cernek2024rehabdata` and `cernek2025rehab` in the [bibliography](references.bib).

## Local sample

The initial selection is two squat recordings, `PM_038` and `PM_043`, for participants 4 and 5. Together they contain 40 annotated repetitions, with 27 labeled correct and 13 incorrect. Both camera views and the corresponding 2D and 3D joint files are stored under `data/rehab24-6/`. The local sample occupies approximately 133 MB.

- `videos/` contains the selected original MP4 files.
- `2d_joints/` and `3d_joints/` contain matching reference trajectories.
- `Segmentation.csv` contains the full annotation table.
- `sample-segmentation.csv` selects annotations for the two recordings.
- `Segmentation.txt`, `joints_names.txt`, and `marker_names.txt` describe the original fields and point labels.
- `manifest.json` records source URLs, archive members, sizes, and SHA-256 checksums.

Files were retrieved from the original archives using HTTP byte ranges. ZIP CRC checks verified the extracted members, and the small source files were checked against the publisher's MD5 checksums. Local dataset files are excluded from Git.

## Intended use

Start by inspecting repetitions, matching video frames to joint trajectories, and checking the pose-estimation and comparison components. Use `mocap_erroneous` and extra-person annotations when selecting cases. The provider defines frame annotations for 30 FPS recordings.

Use the `30fps.npy` files with the videos and repetition annotations. Both 30 FPS and 120 FPS trajectory files are present. The inspected 30 FPS arrays have shapes `(frames, 26, 2)` for 2D and `(frames, 26, 4)` for 3D. Resolve the meaning of the fourth stored 3D value before implementing an importer.

The sample is a starting point for development. [S2](development/s2-poc.md) reserves participant 4 for development and participant 5 for held-out evaluation, with all views from one person in the same partition. S2 uses pretrained models without training them on this sample. Reference selection and exclusions follow the [autonomous execution rules](development/autonomous-execution.md). Reference joint positions can support reconstruction evaluation. Learning or evaluating specific corrective instructions requires annotations of the proposed change and its justification.

## Full download

The full dataset is approximately 5.7 GB compressed. For video analysis with joint references, start with `videos.zip` (about 2.7 GB) and `3d_joints.zip` (about 551 MB), then add other files as needed. Store full archives in `data/rehab24-6/archives/`. [Download page](https://zenodo.org/records/13305826)
