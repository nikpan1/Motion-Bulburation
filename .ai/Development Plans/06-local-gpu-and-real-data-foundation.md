# Plan 6 — Local GPU Environment and Real-Data Foundation

**Status:** Not started.  
**Planning date:** 2026-10-19.  
**Depends on:** Existing P1–P3 engineering implementation; local workstation access. P4-12 is not required to start this plan.  
**Unlocks:** [Plan 7](07-real-video-observations-and-benchmark.md); catalog and job-service groundwork in Plan 9.  
**Indicative effort:** One to two active weeks, plus recording and external-access time.

## Outcome

Make PhaseLens reproducibly runnable on the user's NVIDIA RTX 4070 Ti SUPER and establish a catalog of actual, authorized reference/execution recordings. Deliver a working local environment, a measured GPU path, and a pilot dataset with provenance. GPU availability enables computation; it does not supply recording rights, independent people, or human labels.

Use the [shared checkpoint protocol](README.md) and append real execution evidence to [EXECUTION_LOG.md](EXECUTION_LOG.md). All twelve checkpoints start unchecked. Proposed commands and files below are implementation targets, not existing features.

## Starting point and decisions

Reuse `src/phaselens/`, the current CLI, observation contracts, data audit and provenance utilities. The existing pose configuration selects CPU, YOLO11n-pose, and 3 Hz sampling. Existing `train` accepts only procedural data; do not enable real training by silently relabeling those signals. Keep the existing media-specific restrictions in the [data audit](../../docs/phaselens/data-access-audit.md).

Target a single local machine: Linux, or Windows with WSL2 and NVIDIA GPU support. Determine the actual OS before installing. WSL2 is the preferred Windows execution environment for the Python/FFmpeg worker; native Windows support is optional and must be tested before being claimed. Place an active WSL checkout and caches on the Linux filesystem for predictable I/O; document explicit import from Windows folders. The browser remains usable on the host.

The named GPU normally has 16 GB VRAM; confirm the installed device, driver, available memory, system RAM and disk. Start with a training target of at most 12 GB allocated VRAM, leaving headroom for the desktop and pose extraction. Serialize GPU jobs initially. This is a budget to measure, not a claim about achieved speed. CPU decode and DTW may dominate latency.

Keep private video, SQLite databases, annotations containing identities, pose caches and weights outside Git. Use one configurable artifact root, default `.artifacts/phaselens/`, with stable subdirectories for `media`, `catalog`, `annotations`, `cache`, `models`, `runs`, and `exports`. Exportable metadata must not contain absolute private paths or personal names by default.

## Pilot and expanded dataset targets

The initial engineering pilot should aim for 24–48 complete repetition clips, at least three exercise families and more than one recording session. Use multiple people if available. A one-person pilot can demonstrate the application, but cannot satisfy unseen-person evaluation. Record actual counts and availability rather than inventing participants.

For the later thesis benchmark, a planning example is eight people × six exercise families × two sessions × three repetitions = 288 repetitions, before quality exclusions. A full source video may contain several repetitions, so distinguish source files, repetitions and generated pairs. Pair combinatorics do not increase the number of independent observations. Revise the collection target against annotation effort and the frozen evaluation question before collection; the example is not a statistical power calculation or a mandatory claim of sufficiency.

## Checkpoints

- [ ] **P6-01 — Audit the workstation and freeze the supported environment.**

  Inspect OS, `nvidia-smi`, driver, GPU memory, Python, FFmpeg/FFprobe, RAM and free storage. Select a compatible PyTorch CUDA wheel using its current supported installation matrix; distinguish wheel CUDA runtime from a separately installed toolkit. Record whether WSL GPU and host browser access work.

  **Acceptance:** A versioned environment decision names the tested platform and an explicit fallback. No CPU-only PyTorch installation is mistaken for CUDA support. Missing GPU access has a concrete diagnosis while documentation/catalog work can proceed.

  **Evidence:** `docs/phaselens/evidence/P6-01-local-environment.md`, sanitized command outputs and hardware inventory.

- [ ] **P6-02 — Provide repeatable installation and a diagnostic command.**

  Add pinned GPU installation instructions or constraints without overwriting `requirements-observation-cpu.txt`. Implement a proposed `phaselens doctor` command reporting dependencies, writable storage, FFmpeg, Torch/CUDA and selected device, without downloading models or contacting external services implicitly.

  **Acceptance:** A fresh virtual environment imports the package, runs existing synthetic smoke checks and performs a real CUDA tensor operation. The documented installer does not accidentally replace the selected GPU wheel with CPU Torch. Record install commands and versions, including observation-backend compatibility.

  **Evidence:** Local setup guide, diagnostic output, constraints/lock artifacts and clean-install log.

- [ ] **P6-03 — Enable explicit GPU inference and training device selection.**

  Audit hardcoded CPU tensors and backend configuration. Add device and precision settings through the existing configuration interfaces, including CPU fallback. Create a separate local GPU observation profile; preserve the pinned CPU experiment for regression comparison.

  **Acceptance:** One authorized clip is extracted on CUDA and CPU. Both preserve source-frame/time mapping and contract validity; pose values are compared with declared tolerances, not byte equality. The training diagnostic uses the requested device, and unsupported precision fails clearly.

  **Evidence:** GPU/CPU extraction manifests, measured wall time and peak VRAM, device-selection checks.

- [ ] **P6-04 — Establish local storage and a stable media catalog.**

  Define stable asset IDs, checksums, source/derivation links, anonymous subject and session IDs, exercise-family IDs, viewpoint, role, permissions and storage-relative paths. Choose SQLite for local mutable catalog/job metadata and versioned JSON schemas for portable manifests. Implement a CLI import path that later supports Plan 9 without duplicating catalog logic.

  **Acceptance:** Importing identical bytes deduplicates predictably; a changed file never silently reuses an old ID. Unicode/spaced filenames work. Large files, database files and personal data remain ignored. A copied artifact root resolves assets without editing every pair definition.

  **Evidence:** Catalog schema, import example, duplicate/change handling and ignore-rule inspection.

- [ ] **P6-05 — Resolve actual recording sources and usage permissions.**

  Prefer user-owned recordings with explicit participant permission, or a dataset whose media terms cover the intended local training/evaluation. Track internal analysis, model training, frame publication and redistribution separately. Do not infer media permissions from a code repository license. Keep existing smoke clips in their existing restricted role.

  **Acceptance:** Every pilot asset has a documented source and permitted uses. Assets lacking training permission can still be cataloged for authorized viewing but cannot enter a training manifest. No AI-generated consent or expert rating is recorded as human evidence.

  **Evidence:** De-identified data card and rights audit; private supporting records stored locally with IDs.

- [ ] **P6-06 — Define and execute a practical recording protocol.**

  Write a short capture guide: full body visible, fixed camera, consistent view within a comparison, complete repetitions, a brief neutral pose, original frame rate and minimal editing. Include ordinary tempo variation, pauses and naturally occurring visible differences. Ask no participant to enact an unsafe movement. Record task instructions and who selected a reference.

  **Acceptance:** Real pilot clips exist and decode. A selected reference is described as a task demonstration, not universal anatomical perfection. Completion intervals and view compatibility are reviewed. Document collection shortfalls without substituting synthetic clips for real ones.

  **Evidence:** Capture protocol, pilot inventory and contact sheets available only where publication is permitted.

- [ ] **P6-07 — Implement data-purpose and leakage checks for local assets.**

  Extend existing audit rules to the catalog and derived repetitions. Link copies, crops, tempo edits and transcodes to their parent origin. Freeze development/train/validation/test policies before generating pairs; record participants, sessions, families and reference reuse.

  **Acceptance:** A deliberately leaked derived clip and an asset without training rights are rejected from a proposed training manifest. Development experimentation does not touch locked-test labels. Pretraining overlap of the frozen pose estimator is recorded as unknown where appropriate.

  **Evidence:** Split-policy version, audit output and meaningful rejection cases.

- [ ] **P6-08 — Materialize the real engineering pilot.**

  Import pilot videos, verify byte hashes and full decode, identify source-time repetition intervals and select provisional compatible pairs. Separate original media from optional viewing proxies. Record unusable clips and exclusions without silently changing the target population.

  **Acceptance:** At least two independently recorded complete executions can be selected against a suitable reference. All pilot counts are reported by source, person, session and family. The broader target may be unmet, but its missing dimensions remain explicit and cannot be used for generalization claims.

  **Evidence:** Private pilot manifest, de-identified counts, pair IDs, completion review and exclusion table.

- [ ] **P6-09 — Measure the single-GPU resource budget.**

  Run short inference and synthetic-training pilots on the actual workstation. Measure cold/warm elapsed time, CUDA allocation/reservation and peak, CPU/RAM and disk growth. Decide batch/window limits using measurements; begin with one GPU task at a time and explicit cancellation boundaries.

  **Acceptance:** The chosen default fits the measured budget, or a tested reduced configuration does. OOM is actionable and does not publish partial success. A throughput claim includes clip duration, resolution, sampling frequency, precision and whether model loading was included.

  **Evidence:** Hardware-bound resource table and local GPU profile.

- [ ] **P6-10 — Provide a portable local run profile.**

  Configure artifact root, device, precision, cache limits and worker concurrency in a user-local override. Version the schema and a nonpersonal example. Document that browser uploads copy files into the artifact store; browser code cannot enumerate arbitrary host directories.

  **Acceptance:** The same sample profile works after changing the artifact root. Configuration errors show which setting is invalid. Default runtime binds to loopback and does not require cloud accounts. Separate runtime configuration from frozen experiment configuration.

  **Evidence:** Example local profile, configuration documentation and relocation check.

- [ ] **P6-11 — Produce the local onboarding runbook.**

  Document environment setup, authorized media import, catalog audit, GPU extraction, CPU fallback and troubleshooting. Include Windows/WSL path guidance only for tested paths. Keep commands executable and identify optional model downloads and their hashes.

  **Acceptance:** A clean local environment can run one synthetic regression and one real extraction from the instructions without hidden workspace paths. Record the exact scope of clean-install verification.

  **Evidence:** `docs/phaselens/local-setup.md`, actual run transcript and setup limitations.

- [ ] **P6-12 — Pass the local-data integration gate.**

  From a fresh environment and documented asset store, import the pilot, audit it and extract at least one reference/execution pair on the target GPU. Confirm no private media or weights are staged in Git.

  **Acceptance:** P6-01–P6-11 have evidence; the real pilot and GPU path are usable by Plan 7. No unseen-person/family or clinical claim is inferred. Unavailable expert labels do not block the engineering gate; unavailable real assets or a nonworking claimed GPU path do.

  **Evidence:** `docs/phaselens/evidence/P6-12-local-data-gate.md` with artifact IDs and remaining research gaps.

## Handoff

Plan 7 receives the tested environment, relocatable catalog, permitted recordings, source-time intervals and GPU profile. Plan 9 may use the catalog interfaces early. Reconcile P1/P2 evidence only where the new work actually satisfies or changes an older criterion; do not mark P4 complete because real files now exist.
