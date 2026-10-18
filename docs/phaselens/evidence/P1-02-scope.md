# P1-02 evidence — frozen PoC boundary and research questions

**Date:** 2026-10-18. **Status:** acceptance criteria met for specification. The experiment is prospective, and no real-video performance is claimed.

- [Scope specification](../poc-scope.md) defines two authorized local one-repetition RGB inputs, optional manual crops, offline processing, source-time paired output, conditional reference use, a same-view 2D engineering boundary, and an explicit ban on exercise-name-dispatched angle tables.
- [Experiment charter](../experiment-protocol.md) states RQ1–RQ4, candidate hypotheses and negative-result interpretations, resampling and DTW comparators, group-separated evaluation, blinded annotation, source-time metrics and an amendment rule for locked tests.
- The three claim layers—observed difference, expert task relevance, recommendation—are separate. `insufficient_observation`, `ambiguous_alignment`, `unsupported_input`, and technical failure have distinct meanings; `ok` is not a safety judgment.
- The 20%/5 percentage-point target is stated as prospective and defers its executable operating point to [P1-09 metrics](../metrics.md).

**Verification performed:** a local relative-link check over the five Plan 1 protocol/thesis drafts found `missing_links []`; `git diff --check` exited 0. These checks confirm document integrity, not scientific validity. Protocol changes after this point require a dated revision before inspecting the locked test.
