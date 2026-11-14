# Deterministic feedback

[Polski](../pl/feedback.md)

S2.17 adds `render_feedback(bundle, variant, validation=None)` and `export_feedback` in `feedback.py`. Templates produce English and Polish text from recorded five-frame measurements. There is no language-model call or generated clinical explanation. Every item links its candidate/rule, original rank, phase, exact measurements, collection hash and JSON evidence pointer. B2 additionally links the validation hash and corresponding result.

## Outcomes

| Status | Display as suggestion | Meaning |
| --- | --- | --- |
| `proposed` | Yes | B0/B1 deviation from the selected reference; model validation was not applied to this proposal. |
| `accepted_by_model` | Yes | The recorded B2 checks passed for every original configuration and the mean change. |
| `rejected` | No | The recorded model check did not retain the proposal. |
| `withheld` | No | Evidence is insufficient, or native realization is ambiguous/unsupported. |
| `within_tolerance` | No | The measured difference is within the recorded experimental tolerance. |

Renderers use `display_as_suggestion` to separate suggestions from diagnostics. B2 inspects per-frame outcomes, so an aggregate rejection caused by ambiguous realization becomes withheld feedback rather than an anatomical-impossibility claim. Accepted IDs, original ranks, candidate contents and source hashes must match exactly. A contradictory accepted frame or changed measurement is rejected before text generation.

The direction and magnitude come from the signed reference-minus-observed mean. Numbers are rounded only for display: angles to one decimal place and modeled displacement to three decimal places in meters. Exact values remain in the record. Polish text uses a decimal comma. Single-side phase selection has a separate explicit note.

B2 feedback exposes recorded landmark displacement and shared-feature effects. Model acceptance covers the declared checks; contact, balance, forces, individual limits, clinical appropriateness and combined proposals remain outside those checks as stated in the validation source. Each proposal was evaluated separately. Feedback describes comparison with a selected recording and does not establish exercise correctness.

## Execution and evidence

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-17/B2 render-feedback --variant B2 --candidates data/poc/runs/s2-15/B1/tolerance-10/candidates.json --validation data/poc/runs/s2-16/validation.json
```

For B0 or B1, select that variant and its S2.15 candidate collection, without `--validation`. Each export writes `feedback.json`, `feedback.en.txt` and `feedback.pl.txt`. Real outputs for all three variants are under `data/poc/runs/s2-17/`, with `summary.json` linking the runs.

The actual B2 right-knee text reports 84.4 degrees observed, 56.9 degrees in the reference and a proposed decrease of 27.5 degrees. Its largest recorded modeled landmark shift is 0.182 m; the left-side proposal records 0.155 m. Both are marked `accepted_by_model`, with unsupported checks displayed separately.

All 162 tests passed on the local host. The 14 feedback checks cover numeric values, units and signs, source mismatches, accepted IDs/ranks, non-actionable rejected/ambiguous outcomes, insufficient evidence versus measured tolerance, single-side notes and both language exports. Synthetic fixtures remain explicitly identified in their source records.
