# Plan 10 — Local Release, Evaluation, and Thesis Update

**Status:** Not started.  
**Depends on:** P9-12 for the application; frozen Plan 7 data/baselines and Plan 8 artifacts for the research conditions that are actually available.  
**Final deliverable:** A reproducible local comparison playground, measured results, actual application demonstration and an updated evidence-based thesis.  
**Indicative effort:** Two to three active weeks; additional human review is scheduled separately when required.

## Outcome and completion boundaries

Deliver a usable release on the user's workstation and honestly report the real-data research result. The required application supports choosing different recordings, selecting a reference/execution pair and intervals, running available methods and inspecting comparison evidence. It is an offline local playground; real-time webcam processing, mobile apps, medical recommendations and public multiuser hosting remain separate work.

Use the [shared protocol](README.md) and [execution log](EXECUTION_LOG.md). Track two explicit outcomes: **application release readiness** and **research evidence readiness**. A classical-method playground can be delivered while a learned candidate or human study is unavailable. Do not call the original P4/P5 research gates complete in that situation. If an applicable required study is blocked, deliver the application and record the plan as partially complete rather than hiding the missing evidence or withholding the working app.

## Release acceptance scenario

From the local installation guide, start the application with one documented command. Select two authorized videos from the library or import new ones, mark one complete repetition per video, choose a method and compare. Show progress, then side-by-side playback, correct pose overlays, phase-linked and natural-time modes, region/time results and evidence navigation. Select a different recording or method, reuse valid cached observations, reopen a previous run and export a readable report. Repeat with incomplete/occluded material and demonstrate a meaningful non-success state. This scenario is the core product acceptance test.

## Checkpoints

- [ ] **P10-01 — Freeze the release candidate and evaluation scope.**

  Pin code, dependency versions, observation profiles, data snapshot, partitions, candidate weights, inference thresholds and eligible output types. Record which research conditions have enough independent labeled data and which remain unavailable. Define correctness and performance acceptance before final measurement.

  **Acceptance:** Application and experiment configurations are identifiable and reproducible. The evaluation scope cannot be silently expanded using development clips presented as test data. A baseline-default release is an explicit supported decision.

  **Evidence:** Release/evaluation manifest and test-eligibility table.

- [ ] **P10-02 — Run end-to-end functional acceptance.**

  Execute the release scenario with several real pairs and a synthetic regression. Cover import, selection, crop, cached/fresh analysis, method switching, history, export, cancellation and restart. Use browser automation for deterministic mechanics and manual inspection for visual alignment.

  **Acceptance:** Every core user action has a successful verified result or an expected actionable failure state. API/CLI equivalence and source-frame seeking remain correct. No screenshot mockup substitutes for a running application.

  **Evidence:** End-to-end test report, screenshots and source-linked navigation examples.

- [ ] **P10-03 — Execute the eligible locked real-data comparison.**

  Run the frozen classical and eligible learned methods on the genuinely held-out conditions. Keep predictions and labels separate until evaluation. Reuse identical observations, intervals and metrics across methods. Include actual reference reuse and pretraining-overlap limitations.

  **Acceptance:** New-person, new-family, combined and view-shift results are reported only where the split supports them. Final labels never tune weights/thresholds. If no eligible locked study exists, leave this checkpoint open, publish the limitation and continue application release tasks.

  **Evidence:** Test manifests, per-pair predictions, label version and machine-readable result tables.

- [ ] **P10-04 — Analyze research outcomes and failure cases.**

  Evaluate phase correspondence, movement event localization, timing detection, false observations per repetition, coverage/abstention and intervention effects. Use paired comparisons and uncertainty at appropriate independent person/session/source clusters, not independent frames. Separate representation errors from pose/view errors and label uncertainty.

  **Acceptance:** Answer the original research questions at the level supported by available data. Preserve the 20% relative false-observation / 5-percentage-point sensitivity target only under its frozen definition, including the zero-baseline case. Negative/inconclusive results and failed seeds remain visible. Without P10-03, label analysis as development-only and do not close the final-study criterion.

  **Evidence:** Analysis scripts, tables/figures, failure taxonomy and `docs/phaselens/evidence/P10-04-research-results.md`.

- [ ] **P10-05 — Measure performance on the RTX workstation.**

  Benchmark decode, pose extraction, feature/alignment computation, evidence generation and end-to-end time separately. Include cold start, warm run, cached pair reuse, import/proxy generation, UI responsiveness, peak VRAM/RAM and storage. Use fixed representative durations/resolutions and report the actual sample count.

  **Acceptance:** Results include hardware, OS, versions, observation frequency, precision and cache status. Report seconds and compute-time/video-duration ratio with a clear definition; an offline throughput above video rate is not a causal live-feedback claim. Any OOM or input limit is reproducible and visible in the app.

  **Evidence:** `docs/phaselens/evidence/P10-05-local-performance.md` and raw benchmark JSON/CSV.

- [ ] **P10-06 — Exercise data-quality and recovery failure modes.**

  Cover corrupt/unsupported files, no detected person, multiple people, severe occlusion, incomplete/wrong-task material, incompatible views, missing model files, stale hashes, disk-full conditions and worker termination. Prioritize actual supported failure contracts; do not invent a reliable wrong-task classifier if none exists.

  **Acceptance:** The app remains responsive and does not replace missing evidence with a perfect score. A retry cannot unknowingly reuse invalid outputs. Explicit manual task/view compatibility metadata is used where automatic detection is unvalidated. Protect original imported sources during recovery/cleanup.

  **Evidence:** Failure matrix, reproducible recovery steps and meaningful regression tests for any fixes.

- [ ] **P10-07 — Review usability and output interpretation.**

  Conduct an actual user walkthrough of the release scenario. Where available, obtain a small consented formative pilot with several users and independent domain review of a frozen feedback slice. Separate ease-of-use observations from expert correctness judgments and clinical efficacy.

  **Acceptance:** At minimum, a real user can select different recordings, understand timing versus movement differences and recognize insufficient evidence without developer intervention. Record actual tasks, observations and changes. Expert/participant studies not performed remain explicitly unavailable and cannot close the original P5-06/P5-07 criteria.

  **Evidence:** De-identified walkthrough/pilot report, reviewer provenance and issue-resolution record. Do not fabricate a participant study from AI browser tests.

- [ ] **P10-08 — Verify a fresh installation and artifact migration.**

  Install from a clean checkout/new environment on the supported local platform. Use documented authorized assets or user-owned examples and the frozen model package. Test relocation of the artifact root, database initialization/migration, host browser access and graceful CPU fallback where supported.

  **Acceptance:** No hidden cloud workspace path or preexisting cache is necessary. The built frontend works without a Vite dev server. Instructions distinguish install-time downloads from offline operation. Existing user catalog/history survives supported upgrades, or a tested migration/export path exists.

  **Evidence:** Fresh-install transcript, version inventory, actual launch command and migration test.

- [ ] **P10-09 — Assemble the local release package and guide.**

  Package code, built/frontend build instructions, local launcher, environment constraints, example profile, schemas, model/data cards, failure-state guide and sample result bundles. Keep private media/unauthorized weights outside the repository. Document permitted acquisition/import and model licensing, including any detector redistribution restrictions.

  **Acceptance:** The user can install, launch, select media, compare, inspect, export and manage storage using the guide. A missing trained candidate still yields a working baseline app with explicit method availability. Do not add accounts, cloud deployment or a heavy infrastructure stack to satisfy this local release.

  **Evidence:** `docs/phaselens/playground/README.md`, release checklist and package/checksum manifest.

- [ ] **P10-10 — Record an actual playground demonstration.**

  Capture the running app selecting different video pairs, showing phase-linked playback, method comparison, an evidence jump and an insufficient-observation case. Use recordings explicitly permitted for sharing; otherwise keep the real-data screen capture local and publish a permitted fallback with its data type labeled.

  **Acceptance:** The recording demonstrates software interaction and outputs from real run IDs. It is distinct from the earlier explanatory synthetic animation. Store duration, resolution, media/source permissions and provenance; both the app and its launch instructions are still required deliverables.

  **Evidence:** Demo MP4, readable walkthrough and a provenance summary under `docs/phaselens/visualization/` where publication is permitted.

- [ ] **P10-11 — Update the thesis and project documentation from actual results.**

  Revise `docs/phaselens/thesis/latex/`, its compiled PDF, the Markdown/HTML abstract, current-status pages and figures. Replace obsolete synthetic-only status statements only where real evidence now exists. Add real-data methods/results, hardware measurements and the actual application architecture.

  **Acceptance:** Numerical claims trace to frozen artifacts, research gaps remain explicit and citations are verified. Regenerate HTML/PDF and inspect layout/links. Preserve the historical results with dates rather than rewriting the old synthetic experiment as a real study. Review original P4/P5 checkpoints individually.

  **Evidence:** Updated thesis, abstract, evidence crosswalk and successful documentation/build checks.

- [ ] **P10-12 — Deliver and report application/research readiness separately.**

  Repeat the acceptance scenario from the release guide, verify that the final app exposes all available recordings/methods and summarize outstanding research criteria. Record completed commands, artifacts and limitations, then commit coherent changes.

  **Acceptance:** The local playground is delivered with a working start command, video selection, comparison visualization, history and export. All required application checks have evidence. The plan is marked fully completed only when its research and human-evidence criteria are also met; otherwise leave relevant checkboxes open and report a delivered application with pending research. Do not withhold the usable release solely because a study is pending.

  **Evidence:** `docs/phaselens/evidence/P10-12-local-release-gate.md` with application status, research status, exact reproduction steps and remaining work.

## Final handoff

The final user-facing report links to the launch instructions, actual app demonstration, benchmark results and updated thesis. State which methods are enabled and why. Measured lack of a learned improvement is acceptable; silently treating unvalidated scores as exercise-quality advice is not. Continue research independently of normal use of the local observational playground.
