# Plan 9 — Local Video Comparison Playground

**Status:** Not started.  
**Depends on:** Plan 6 catalog/local profile and Plan 7 comparison bundles. Plan 8 is required only for enabled learned-model outputs.  
**Unlocks:** Final application verification, benchmarking and delivery in Plan 10.  
**Indicative effort:** Two to four active weeks.

## Outcome

Deliver the application the user can actually explore: choose a reference and execution from a local video library, select repetition intervals and comparison methods, run the pipeline, and inspect synchronized video, pose overlays, region/time differences and evidence. Switching videos and methods should be a normal workflow, not require editing JSON paths.

Use the [shared checkpoint protocol](README.md) and [execution log](EXECUTION_LOG.md). This plan can start when the classical comparison path is ready; absence of a validated learned model must not prevent the promised baseline playground. Do not mark the original P4/P5 research gates passed merely because the UI works.

## Concrete architecture

- **Frontend:** React + TypeScript + Vite in `apps/playground/`, with a responsive desktop-first layout and simple component styling. Avoid a separate numerical comparison implementation in JavaScript.
- **Local API:** FastAPI/Uvicorn wrapping the Python services, with Pydantic request/response schemas. Use shared internal application services for CLI/API equivalence.
- **State/storage:** SQLite catalog and job metadata under the configured artifact root; immutable comparison bundles on disk. Existing data contracts remain the source of analytical truth.
- **Execution:** one bounded background worker process owning GPU work initially. Persist job state; HTTP handlers stay responsive. Extract/cache each source independently before pair comparison.
- **Media:** ID-scoped endpoints with HTTP range support and optional FFmpeg-generated viewing proxies. No arbitrary path endpoint. A local import directory is configured outside the browser; browser uploads stream into the artifact store.
- **Distribution:** a built frontend served by the local API for ordinary use; a separate Vite dev server only for development. A proposed `phaselens playground` command binds to `127.0.0.1` and prints the URL. No cloud account or public deployment is required.

Suggested API surface to implement and document: `/api/assets`, asset media/thumbnail/metadata endpoints, `/api/pairs`, `/api/jobs`, job status/cancel endpoints, `/api/runs/{id}`, `/api/methods`, and export endpoints. These are targets, not claims of existing routes. Store jobs as queued/running/cancel-requested/cancelled/succeeded/failed; comparison abstention or blocked feedback lives inside a successfully computed result rather than being conflated with a worker exception.

## The user journey and visual layout

The opening view has a video library with thumbnails, duration, viewpoint and simple filters. The user assigns cards to **Reference** and **Execution**, previews each recording, selects one repetition using source-time in/out handles, chooses an available method, and presses **Compare**. The analysis view places two videos side by side, a shared phase cursor below them, a region–time difference map, a separate timing panel and up to two selected evidence observations. A history drawer permits reopening a run or comparing methods on the same pair.

Use Polish interface copy initially. Core controls include play/pause, frame/observation stepping, independent source-time mode, phase-linked mode, playback speed, pose-overlay toggle, source timestamps, method selector and clicking a heatmap cell/event to seek evidence. Explain uncertainty in ordinary language. Technical hashes belong in an expandable provenance panel and exports, not in the primary exercise-review flow. Do not display a universal “exercise correctness percentage.”

## Checkpoints

- [ ] **P9-01 — Freeze the application contract and wireframe.**

  Define screens, user actions, API payloads and capabilities from the existing catalog/comparison schema. Produce a clickable or rendered wireframe covering library, pair setup, results and failure/abstention. Identify source versus proxy versus observation timestamps explicitly.

  **Acceptance:** Every intended UI element has an existing or planned backend field and an owner. A baseline result can populate the screen without inventing model probabilities. Learned methods show real availability from the capability card.

  **Evidence:** App architecture note, route/schema contract and wireframe in `docs/phaselens/playground/`.

- [ ] **P9-02 — Implement the shared analysis service and local API.**

  Wrap import, extraction/cache, comparison and evidence rendering behind callable services. Let the CLI and API use those services. Use asset IDs plus reviewed source intervals, method/config IDs and optional model IDs in requests; reject unknown combinations early.

  **Acceptance:** The same frozen pair/config through CLI and API yields semantically equivalent numerical results and source mappings, excluding run IDs/timestamps. Exceptions, missing assets and unsupported input produce structured errors without exposing private filesystem details.

  **Evidence:** API contract tests on a real authorized pair and a deterministic synthetic case.

- [ ] **P9-03 — Implement a bounded, persistent job lifecycle.**

  Add a worker process, a small queue, progress stages and persisted status. Separate CPU media preparation, GPU extraction and pair comparison. Add cancellation checks between bounded work units, atomic result publication and restart recovery for orphaned jobs.

  **Acceptance:** UI polling/SSE stays responsive during extraction. Cancelling/restarting never publishes partial results as success. Duplicate requests reuse an identical completed run or queue a documented new run. GPU concurrency defaults to one; test OOM and missing-model failures.

  **Evidence:** Job lifecycle/restart demonstration and resource measurements.

- [ ] **P9-04 — Build the media library and import workflow.**

  Support catalog browsing, thumbnails, metadata, filters, preview and assignment to reference/execution. Provide browser file upload plus configured-folder import. Stream uploads to bounded temporary files, validate decode/size/duration and register a content hash. Keep library use offline after setup.

  **Acceptance:** A user can import two new videos and choose them without changing code/config files. Duplicate imports behave predictably; unsupported/corrupt media explains the next action. Deleting a catalog item or its stored copy has an explicit scope and never silently deletes an unrelated original file.

  **Evidence:** Browser walkthrough with Unicode filenames, duplicate and corrupt media cases.

- [ ] **P9-05 — Build repetition selection and comparison setup.**

  Add previews and source-time in/out handles with completeness and view-compatibility metadata. Show selected method/model and estimated work only where measured. Persist a reusable pair definition. Manual interval selection is sufficient for this release.

  **Acceptance:** Short/invalid/out-of-bounds intervals are caught before analysis. The displayed interval maps exactly to the backend request. Reopening a saved pair restores selections and detects source/config changes rather than reusing stale results.

  **Evidence:** Saved pair examples and browser/backend interval agreement checks.

- [ ] **P9-06 — Implement correct media serving and pose overlays.**

  Serve local videos by asset ID with byte ranges so seeking works without downloading the entire file. Build supported browser proxies when required. Draw overlays using display geometry, letterboxing, rotation and source/proxy mapping; render missing points as missing.

  **Acceptance:** Portrait, landscape, rotated and variable-frame-rate examples show aligned overlays. A source crop or proxy does not shift event times. Any browser seek tolerance is measured and documented; do not promise frame accuracy from `currentTime` alone.

  **Evidence:** Overlay screenshots, known-frame checks and media endpoint tests.

- [ ] **P9-07 — Implement phase-linked playback and independent time mode.**

  Drive synchronization from the stored monotone path and an explicit reference-master policy. Define many-to-one matches, unmatched spans, long gaps, pause/resume and fast seeking. Use observation/frame stepping for exact evidence navigation where ordinary browser playback is approximate.

  **Acceptance:** Known anchors map correctly in both recordings. Unmatched intervals do not acquire invented correspondence. Show both original timestamps and durations; phase-linked playback is visibly a comparison aid. Switching to independent playback restores natural timing.

  **Evidence:** Automated mapping checks and a browser recording covering speed change, hold and omission.

- [ ] **P9-08 — Add residual maps, timing results and grounded observations.**

  Render region–time residuals with units, scale legend and masks; add alignment/unmatched visualization and a separate timing panel. Clicking a cell or observation seeks its source evidence. Render controlled text directly from validated records and expose support/uncertainty on demand.

  **Acceptance:** An unobserved region is visibly distinct from zero difference. No supported event, insufficient observation, ambiguous correspondence, blocked learned feedback and technical error have different presentations. The UI adds no corrective direction absent from the record.

  **Evidence:** Screens for each state and checks that deleting/invalidating evidence removes its rendered statement.

- [ ] **P9-09 — Add method comparison, history and cache visibility.**

  Allow the same pair to run with resampling, DTW, constrained DTW and available learned candidates. Provide a compact comparison table and run-history filters. Reuse pose extraction across compatible methods; record cache hits and changed configurations.

  **Acceptance:** A method switch preserves the pair and source intervals. Results with different observation settings are labeled as different conditions. Learned diagnostic-only outputs remain clearly marked and cannot be promoted through a UI toggle. History survives a server restart.

  **Evidence:** Multi-method browser session, cache-hit measurements and capability restriction checks.

- [ ] **P9-10 — Add local export and workspace controls.**

  Export result JSON and a readable HTML summary; optionally include a locally rendered side-by-side clip when recording permissions permit. Include method/config provenance and a clear choice about copying media. Scope API file access to catalog/artifact roots, validate uploads and restrict cross-origin requests.

  **Acceptance:** A metadata-only export works without leaking private absolute paths or silently including participant video. ID/path traversal and accidental external-origin writes are rejected. Source deletion and cache cleanup are explicit, reversible where feasible, and distinguish referenced media from derived files.

  **Evidence:** Export examples, file-scope checks and workspace-management instructions.

- [ ] **P9-11 — Package the local app and verify the complete journey.**

  Build the frontend and serve it with the backend through the proposed launcher. Add installation/start/stop instructions and minimal UI keyboard/accessibility support. Test a library containing more than the demonstration pair; use at least three pair cases with distinct result states.

  **Acceptance:** One documented launch command opens the ready application on the tested workstation. A browser user imports/selects media, chooses intervals/method, starts/cancels a job, inspects evidence and exports/reopens a result. No development server is required for ordinary use.

  **Evidence:** End-to-end browser tests, manual usability notes and actual application screenshots.

- [ ] **P9-12 — Pass the playground integration gate.**

  Run the complete user journey on authorized real videos, retaining the synthetic fallback. Review synchronization, statuses, capabilities and exports against API/source evidence. Record a screen capture of the running application, with media publication permissions respected.

  **Acceptance:** P9-01–P9-11 have evidence and the user can choose different recordings and see meaningful comparison outputs. Baseline-only completion is allowed if learned output is unavailable and honestly shown; it does not satisfy the missing research study. The final release still requires Plan 10 verification.

  **Evidence:** `docs/phaselens/evidence/P9-12-playground-gate.md`, demo recording and launch instructions.

## Handoff

Plan 10 receives a usable local application, not a mockup or prerecorded animation substituted for software. Keep the current synthetic explanatory MP4 as documentation; add the new actual-application screen recording with its own provenance and permissions.
