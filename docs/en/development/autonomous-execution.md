# S2 autonomy audit and execution rules

[Polski](../../pl/development/autonomous-execution.md)

## Current execution override

The author authorized autonomous sequential subagent implementation, local testing and one commit per task. The requested AI-DLC startup currently fails because the installed engine rejects its own suggested plan-selection command. Preserve this limitation explicitly while continuing the authorized implementation. Data integrity, verification and honest-status rules remain applicable.

## Conclusion and scope

All 26 [S2 tasks](s2-poc.md) can be attempted without the author's ongoing participation. None requires the author to record an exercise, choose examples manually, supply expert labels or approve each implementation detail. Successful completion still depends on usable assets, interpretable data, working integrations and the actual workflow permissions. An unattended run may produce a useful partial result rather than complete every comparison.

The author requested an autonomy audit on 14 November 2026 and wants AI to work while they are away. Treat routine, reversible implementation and experimental setup choices within S2 as delegated. This document prepares future execution; it does not start implementation or certify that AI-DLC has been configured for unattended operation. Keep the thesis objective, two-participant sample and [deferred extensions](../future-extensions.md) unchanged.

## Readiness observed during the audit

| Item | Observation | Consequence |
| --- | --- | --- |
| Workflow | `aidlc engine status`: no active AI-DLC workflow. | No effective run-specific autonomy settings can yet be confirmed. |
| Project settings | `aidlc.settings.json` selects the balanced model preset only. | It does not establish an unattended workflow. |
| Python/tools | Default Python 3.14.8; uv 0.11.17 is available. | Select a supported interpreter per component after checking package requirements; do not force every component into the default Python. |
| GPU | `nvidia-smi`: RTX 4070 Ti SUPER, 16376 MiB VRAM. | Local GPU experiments are plausible; framework inference and memory use remain untested. |
| Disk | Approximately 41.4 GiB free on C:. | Use bounded downloads and caches; recheck before large writes. |
| Data | The local sample manifest exists. | S2.3 must still verify files, checksums and semantics. |
| Host inspection | CIM queries for system memory and graphics were unavailable in this session. | Use measured smoke-test behavior; do not infer total RAM or certify capacity. |

These are point-in-time observations, not completed S2 checks. No model installation, inference or OpenSim integration was performed for this audit.

## Task-by-task participation audit

“AI” means no planned human decision. “Conditional” means external access or evidence may be missing; it does not mean that the author must solve the technical problem.

| Task | Participation | AI decision or verification | If it cannot proceed |
| --- | --- | --- | --- |
| S2.1 | AI | Choose isolated environments, CLI/config layout and supported interpreter versions. | Preserve other environments; record install/permission failure and continue documentation or independent checks allowed by the workflow. |
| S2.2 | Conditional | Acquire P1, check its terms, run and time official inference. | Retry a documented compatible environment; leave P1 unavailable and investigate P2 independently. |
| S2.3 | Conditional | Audit metadata and source documentation, including the fourth 3D value. | Quarantine unresolved fields/metrics; keep verified video and annotation work available. Never guess units or frame indexing. |
| S2.4 | AI | Apply the deterministic split, reference and person-selection rules below. | Exclude ambiguous cases with reasons; report an empty usable set instead of inventing a reference. |
| S2.5 | AI | Decode frames and verify boundaries/timestamps. | Try an alternate local decoder within the same contract; mark corrupt inputs unavailable. |
| S2.6 | AI | Define the schema and validate synthetic records independently of dataset interpretation. | Reject unsupported units/frames in real imports; schema development can continue. |
| S2.7 | Conditional | Resolve point definitions and camera identity before importing reference trajectories. | Disable affected reference metrics; do not inject reference data into video inference. |
| S2.8 | AI | Map P1 output and inspect overlays itself. | Reject ambiguous person tracking or insufficient observations; do not ask the author to label each case. |
| S2.9 | AI | Implement knee-angle geometry and optional trunk inclination, verified synthetically. | Withhold features whose reference axis or landmarks are unavailable. |
| S2.10 | AI | Implement normalized-progress alignment and original-time mapping. | Report invalid or incomplete repetitions. |
| S2.11 | AI | Implement bounded DTW and test the declared missing-data policy. | Keep A0 usable when A1 has no valid path. |
| S2.12 | Conditional | Load K1, inspect coordinates/constraints and build the model-location adapter. | Record OpenSim or asset blockers; B0 and independent pose work remain possible. |
| S2.13 | Conditional | Select and record input-only scaling, observable coordinates and IK weights. | Report unsupported calibration or non-identifiability; keep synthetic/reference diagnostics separately labeled. |
| S2.14 | AI | Freeze primary alignment and comparison settings using development evidence. | Preserve A0 as the primary baseline when DTW has no demonstrated benefit. |
| S2.15 | AI | Use an explicitly experimental discrepancy threshold and a defined deepest phase. | Return no suggestion when evidence is insufficient; no expert consultation is required to implement this rule. |
| S2.16 | AI | Translate the feature change into the model, check realized effects and constraints. | Reject or withhold an unrealizable/ambiguous candidate; do not silently clip it into acceptance. |
| S2.17 | AI | Write bilingual templates and verify every statement against its evidence record. | Display unavailable/withheld status instead of unsupported reasons. |
| S2.18 | AI | Inspect the HTML report and image/plot correspondence itself. | Save a render failure; retain machine-readable results. Do not mark visual verification complete if it was not performed. |
| S2.19 | AI | Run supported variants, isolate case failures and use bounded retries. | Record missing variants explicitly; continue other ready cases where the workflow permits. |
| S2.20 | AI | Write an evidence-based development report and recommendation. | Produce a partial report even if this step's prerequisites are blocked; that report does not mark the step complete. |
| S2.21 | Conditional | Acquire and smoke-test YOLO/MotionBERT independently of the first pipeline. | Use an official accessible mirror of the same asset when verifiable; record login/license/download blockers. |
| S2.22 | AI | Implement and test P2 mapping and temporal handling. | Preserve native results; withhold unsupported 3D output rather than mislabeling 2D as 3D. |
| S2.23 | Conditional | Import K2 through the same adapter and document model differences. | Leave K2 unavailable without blocking K1; defer real comparison to S2.25. |
| S2.24 | AI | Compare verified shared observations and report coverage. | Separate missing metrics from failed estimators; do not claim a comparison ran without both inputs. |
| S2.25 | AI | Compare K1/K2 using unchanged observations and feature definitions. | Record model-specific failures and unmeasured effects; do not substitute a custom model. |
| S2.26 | AI | Freeze the complete configuration, evaluate held-out cases and summarize the matrix. | Report incomplete cells and retain incomplete status for missing required routes. No human selection of the winning model is needed to write the report. |

## Defaults for delegated decisions

These are reproducible PoC defaults, not scientific or clinical standards. AI may revise them using development or synthetic evidence, with the reason and before/after configuration recorded before held-out evaluation.

1. **Environments and assets.** Use project-local environments or dedicated component environments and file-based adapters. Inspect current official requirements before choosing versions; pin successful combinations. Use local inference and public assets whose terms permit the intended research. No paid services or full-dataset expansion is needed for S2.
2. **Input selection.** Participant 4 is development, participant 5 held out. Use the earliest eligible correct repetition of participant 4, ordered by recording ID and start frame, as the reference for a compatible exercise/view. Eligibility requires verified indexing, usable visibility and no applicable erroneous-motion annotation. Select using development evidence only. Exclude the reference performance and its other view from scored development queries; a self-comparison is only a smoke test. Record why any candidate was skipped.
3. **Person selection.** AI may inspect frames and set a reproducible ROI/track itself. Ambiguous identity is an exclusion, not a reason to request manual labeling from the absent author. The same target and cases must be used across pose variants; model-specific failures remain in coverage statistics.
4. **Observation quality.** Start with each estimator's documented inference defaults. Preserve its native confidence/visibility meanings; do not equate numeric scores across estimators. Initially require valid hip, knee and ankle observations for each scored side, at least 80% valid frames per repetition and valid frames around its deepest phase. Do not interpolate across missing data in the initial comparison. Record exclusions and test sensitivity on development data.
5. **Features and phase.** Define geometric knee flexion as 180 degrees minus the hip-knee-ankle interior angle. Locate the deepest phase by the maximum mean valid knee flexion, averaging over a centered five-frame window without crossing missing observations; use a declared single-side fallback if only one side is valid. Store the original frame mapping. Keep trunk inclination optional until an appropriate reference axis is verified.
6. **Alignment and threshold.** Use A0 with 101 progress samples as the initial primary alignment. Test A1 on that grid with Sakoe-Chiba radii 5, 10 and 15, recording path changes and coverage. Do not select DTW merely because it lowers the discrepancy being assessed. Keep A0 unless synthetic and development checks support a documented change. Start the knee-discrepancy rule at 10 degrees with 5/10/15-degree sensitivity results. These values describe experimental differences from the reference, not acceptable human joint ranges.
7. **Scaling and IK.** Derive a fixed person-specific scale from verified input observations, using the first eligible calibration interval and robust segment estimates under a documented mapping. Never request new author recordings or anthropometric measurements for S2. If metric scale is unresolved, a declared normalized diagnostic may proceed, but it must not claim metric reconstruction or complete a missing primary calibration. Use model-provided structural definitions; do not invent anatomical bounds. Record assumptions for unobservable coordinates and independently test constraint behavior.
8. **Feedback.** Describe measured differences and the modeled effect of a proposed adjustment. Do not state that the exercise is incorrect solely because it differs from the reference. Expert ratings and participant studies are outside S2 completion; mark correction appropriateness as unvalidated where independent evidence is absent.
9. **Budget and recovery.** As operational defaults, allow at most two retries of the same failed operation after a concrete diagnostic change, limit each external install/download operation to 30 minutes, and preserve at least 10 GiB free disk. Use a 15 GiB soft cap for additional environments, assets and outputs; if projected usage exceeds it, record a resource blocker rather than expanding silently. Derive inference timeouts from a smoke test and save them before batch execution. Reuse task-owned caches and avoid deleting source data or unrelated environments.
10. **Scope.** Routine reversible choices do not need repeated questions. Access to a private asset, personal credentials, a paid service, new data collection or a change to the research objective is outside these defaults. Keep such decisions in a deferred list while progressing on genuinely independent work. The current planning request does not authorize publication or external communication.

## Dependencies and useful progress under failure

The numbered steps describe outputs, not a requirement to execute every item strictly in numeric order. The dependency fields are authoritative for a task's completion. The audit removes unnecessary ordering constraints and adds missing data dependencies:

- S2.6 and S2.9 can be developed with synthetic records before reference/video adapters work.
- S2.12 can inspect OpenSim independently of successful video reconstruction. S2.13 still requires actual visual observations and shared features.
- S2.15, S2.17 and S2.18 can establish B0 feedback/reporting before B2 exists. B2 integration must be verified in S2.19.
- S2.21 can test the second pose route after the project skeleton exists. S2.22 does not require a working P1 adapter.
- S2.23 imports the second model independently of first-pipeline completion. Its real fitting comparison belongs to S2.25.
- S2.24 explicitly requires both visual adapters and reference data, rather than relying on a long accidental chain of dependencies.

Choose a ready task using the actual workflow routing. When a task is blocked, preserve its error and continue only work that routing allows. A paused AI-DLC Unit can stop the whole workflow even if this task graph has another ready branch; do not bypass the workflow to exploit the graph. Synthetic outputs are test fixtures, never substitutes for a real inference acceptance check. Keep `Blocked` and `Done` distinct, with partial artifacts linked under Evidence.

## AI-DLC and permission readiness

The [AI-DLC skill](../../../.agents/skills/aidlc/SKILL.md) remains the implementation entry point. The audit checked the local `poc` scope and [stage protocol](../../../.codex/aidlc-common/protocols/stage-protocol.md): the scope enables summary confirmation, learnings and the walking skeleton while disabling code-plan approval. The protocol states that autonomous Construction does not waive enabled summary, plan or skeleton approvals. `guard-policy off` also does not remove human-presence requirements. Scope defaults are not proof of the effective settings of a future run.

Before leaving an implementation run unattended, AI must use the supported lifecycle controls to establish the intended S2 scope and delegated decisions, inspect the effective settings, and identify any remaining mandatory human checkpoint. Use the author's existing S2 autonomy instruction where it authorizes the action rather than asking them to repeat it. Do not fabricate a gate answer, edit workflow receipts or claim that this Markdown file disables a checkpoint. If an unavoidable human gate remains, report the exact gate and required action before claiming readiness. Host/tool approvals are a separate layer and may still block an operation.

The readiness check should also acquire and smoke-test required assets, verify the input manifest and run a small save-and-resume test. Inspect S2.2, S2.12 and S2.21 early to expose integration blockers before a long run. This audit did not change lifecycle settings or certify uninterrupted execution. After these checks, report readiness separately for the baseline pipeline, the full comparison matrix and workflow continuation.

## Handoff and completion evidence

During implementation maintain `data/poc/progress.json` with step status, selected configuration, artifact paths, failure reason and next action. Keep a short mirrored human-readable execution note in this development directory. Update it after each completed step and before any stop. Record decisions as AI-selected defaults, not as personal approvals from the author.

At return, the author should receive completed steps, reproducible commands, reports, blocked comparisons and only decisions that remain outside the delegated scope. A later scientific discussion may revise thresholds, interpretations or the thesis direction; it is not a prerequisite for implementing and reporting this exploratory PoC.
