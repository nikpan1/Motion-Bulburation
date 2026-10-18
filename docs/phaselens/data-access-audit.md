# Engineering data access and split audit

Status on 2026-10-18: **one local, decodable RGB smoke-test pair** is present in ignored artifact storage. It is suitable for ingestion, provenance, and abstention checks. It is **not** a curated expert reference, a benchmark, a clinical label, or a basis for any measured thesis claim.

## Selected pair and rights boundary

The upstream [Squat Analyser repository](https://github.com/rohanx01/Squat-Analysis-Model/tree/49db5ea81034f22b9d46df6123098e0e80b81c34) includes [`Results/correct_results.mp4`](https://github.com/rohanx01/Squat-Analysis-Model/blob/49db5ea81034f22b9d46df6123098e0e80b81c34/Results/correct_results.mp4) and [`Results/incorrect_results.mp4`](https://github.com/rohanx01/Squat-Analysis-Model/blob/49db5ea81034f22b9d46df6123098e0e80b81c34/Results/incorrect_results.mp4). The [README](https://github.com/rohanx01/Squat-Analysis-Model/blob/49db5ea81034f22b9d46df6123098e0e80b81c34/README.md) calls these sample videos and says that the **project** is under the [MIT License](https://github.com/rohanx01/Squat-Analysis-Model/blob/49db5ea81034f22b9d46df6123098e0e80b81c34/LICENSE), copyright Rohan Kumar 2024. This is the documented basis for a local engineering use. The upstream does **not** separately establish authorship, the subject's consent, or media-specific license scope. Therefore, keep the files local and limit them to internal, noncommercial PoC engineering. Before using them for model training, publication of frames, redistribution, or a product, obtain media-specific rights or replace them with expressly licensed recordings.

The videos show a person performing a bodyweight squat in roughly side view, captured through the upstream analyzer's display. They include window chrome, captions and pose overlays. The filenames are upstream *labels*, not independently verified expert ratings. The clips appear to show the same person and location; because source continuity and session identity are unverified, the manifest conservatively assigns both to one origin/session leakage group and one `development` split. The exact one-repetition intervals require later review; the full videos are used only for ingestion smoke tests and are not presented as completed-repetition research samples.

| Manifest asset | Pair role for engineering | Dimensions, rate, duration | SHA-256 |
|---|---|---|---|
| `rohan_correct_result_video` | provisional reference | 526×956, 30 fps, 34.066667 s | `6462bf4e22f81a481267c9329aa25ea6c7872c1a6ab9be7dc6a7e388ad001d7f` |
| `rohan_incorrect_result_video` | provisional execution | 506×968, 30 fps, 19.8 s | `8888f825ddd06254a9e091a2c1c6441bfac3a01d62204761d67245c23814840d` |

The full machine-readable catalog is [`configs/data/development.yaml`](../../configs/data/development.yaml). It uses JSON syntax, which is valid YAML 1.2, so the foundational audit needs no YAML dependency.

## Reacquisition and verification

From the repository root on a machine with network access and `git` and `ffmpeg` installed:

```bash
git clone https://github.com/rohanx01/Squat-Analysis-Model.git .artifacts/phaselens/upstream/squat-analysis-model
git -C .artifacts/phaselens/upstream/squat-analysis-model checkout --detach 49db5ea81034f22b9d46df6123098e0e80b81c34
mkdir -p .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea
cp .artifacts/phaselens/upstream/squat-analysis-model/Results/correct_results.mp4 .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/
cp .artifacts/phaselens/upstream/squat-analysis-model/Results/incorrect_results.mp4 .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/
sha256sum .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/*.mp4
python -m phaselens data audit --manifest configs/data/development.yaml
```

The last command audits metadata and leakage boundaries; it does not replace a byte or decode check. To check both hashes against the manifest and decode one frame from each video:

```bash
python -c 'from phaselens.data_audit import audit_media; print(audit_media("configs/data/development.yaml"))'
ffmpeg -hide_banner -loglevel error -ss 2 -i .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/correct_results.mp4 -frames:v 1 -f null -
ffmpeg -hide_banner -loglevel error -ss 2 -i .artifacts/phaselens/media/rohanx01-squat-analysis-model-49db5ea/incorrect_results.mp4 -frames:v 1 -f null -
```

`audit_media` checks bytes and path containment but deliberately does not make an expert or semantic video judgment. The `ffmpeg` invocations decoded one frame with exit code 0 on 2026-10-18; the frames were also visually inspected. `.artifacts/` is ignored by Git. No third-party video is committed.

## Partition policy and current limits

`development`, `train`, and `validation` are separate subject groups. All views, crops, derived clips and synthetic edits of an origin recording stay in one split; a subject/session pair also stays in one split. `locked_test_new_person` has subjects absent from the base splits; `locked_test_new_exercise_family` has exercise families absent from the base splits; `locked_test_combined` has both absent. Same-family new-person and same-person new-family cases are permitted so the axes can be tested separately. Locked-test reference videos are inference inputs, while their annotations are withheld from threshold tuning and model selection.

The two current assets are only in `development`. The train, validation and locked-test partitions are empty. Therefore `audit_manifest` returns `ok: true` for leakage but `ready: false` for a research evaluation. Future dataset selection must add multiple people and exercise families, source/camera/consent metadata, independently annotated reference/execution pairs, and a locked test. The pretrained pose model has not yet been selected, so overlap with its pretraining corpus is **unknown**; “unseen during PhaseLens fine-tuning” must never be rewritten as “never seen by the model.”

The [MIT OpenCourseWare weight-training video page](https://ocw.mit.edu/courses/pe-720-weight-training-spring-2006/pages/video/) offers squat recordings from three views under the [OCW CC BY-NC-SA 4.0 terms](https://ocw.mit.edu/pages/privacy-and-terms-of-use/). It was considered because the course's license is explicit, but its video files are served from `archive.org`, which returned HTTP 403 under this environment's network policy. No MIT footage was downloaded or included. OCW's terms include special restrictions for AI training and commercial use, so it is not a blanket product-data source.
