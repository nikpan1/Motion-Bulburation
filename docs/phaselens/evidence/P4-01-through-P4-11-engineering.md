# Plan 4 engineering evidence and research boundary

**Date:** 2026-10-18. **Status:** partial engineering implementation; Plan 4 research and integration gate open. The two available real recordings may be used for an internal noncommercial engineering smoke test, but the [access audit](../data-access-audit.md) does not clear them for model training. They are derived from one source and lack expert labels. No exercise-independent training, threshold calibration, clinical assessment, or held-out real study was performed.

## P4-01 — frozen objective and budget

[Learning method](../learning-method.md) and [`dual-head-synthetic.json`](../../../configs/training/dual-head-synthetic.json) specify the model, tensors, losses, invariances, 9,801-parameter budget, source-group split, selection criterion, and P3 classical comparator. The phase contrastive loss should tolerate a global tempo warp; the masked reference-conditioned movement loss should retain injected local differences. Exercise identity is absent from the model input. **P4-01 complete.**

## P4-02 to P4-06 — available implementation, missing real study

The synthetic generator produces 72 training pairs from 12 source groups and 24 validation pairs from four disjoint groups. It labels 46/12 local-positive pairs, has zero real pairs, zero expert labels, and zero locked test pairs. `data-audit.json` reports no source leakage, non-monotone timestamps, or fully hidden positive labels. The generator's targets are self-produced abstract signals, so this is not a real-motion subset. **P4-02 remains open.**

The dual-head network uses masked 2D positions, 16-dimensional phase and movement tokens, symmetric phase correspondence cross-entropy, and a region-local reference-conditioned movement scorer. A conventional DTW over phase tokens drives inference. Three model seeds used identical generated pairs (data seed `20261018`). The table is validation on procedural signals, not a generalization claim:

| Model seed | Untrained phase MAE (s) | Selected phase MAE (s) | Selected movement BCE | Best epoch | Weight SHA-256 |
|---|---:|---:|---:|---:|---|
| 20261018 | 0.2167 | 0.1317 | 0.2842 | 3 | `c883c4dda7d56ec1e72cba227ac8597fbb2e3288d11f13203e14a87079474fd1` |
| 20261019 | 0.1395 | 0.1266 | 0.2998 | 1 | `0b8213666c77c7cf8610be92b98d62b0fefe20c0b804fa457cbc5e3c41c0dedc` |
| 20261020 | 0.2386 | 0.2875 | 0.2978 | 1 | `11bfe441c67e692964132769c24a95388edc3f1d8dc02ed9fd9a73c4be11712c` |

The third seed worsened after training. This is a failure of seed stability, not evidence to discard that run. The phase curves and per-run history remain in [the learning plot](../figures/P4-03-learning-curves.svg) and ignored `.artifacts/phaselens/learning/p4-model-seed-*/`. The first seed's validation mean sigmoid score for generator-positive cells was 0.1576 versus 0.1219 for generator-negative cells; these are uncalibrated outputs, not probabilities of a faulty exercise. The Python tests cover finite losses/gradients, deterministic source isolation and masked inputs. There is not yet a real-motion phase label, task-relevance label, batch-padding experiment, or calibrated operating point. **P4-03, P4-04 and P4-06 remain open.**

The frozen first-seed weights were loaded by hash and run on the actual P2 engineering pair. The learned path had 19 matched cells with original source-frame indices, timestamps and raw regional logits. The incomplete repetition abstained with zero path cells. The output explicitly says `feedback_release_status: blocked_uncalibrated_real_domain`, contains no movement events or user feedback, and marks `research_test_eligible: false`. The learned DTW path does not yet preserve P3's explicit unmatched-state diagnostics. **P4-05 remains open.** The full P3 comparator remains [available](P3-12-baseline-gate.md).

## P4-07 — structured observational evidence

`render-evidence` converts a hash-verified **P3 comparator** into records with pair, region, source intervals/frames, observation type, magnitude/units, support, coverage where defined, unknown significance and empirical-only stability. Controlled Polish templates generate statements solely from those records. A one-frame unmatched interval is reported as one source frame; its duration cannot be inferred from one sample and its local coverage is `null`. The real engineering P3 comparator yields two such records and two linked observational sentences. A test changes the signed timing source: a stale hash rejects rendering, and removing the event plus updating its hash removes the sentence. An incomplete result yields no statements. This renderer is not yet connected to real-domain validated learned events, and no expert has judged significance. **P4-07 remains open for the Plan 4 learned-feedback claim.**

## P4-08 and P4-09 — intervention diagnostic, not a corrective instruction

For each of 12 generator-positive validation pairs, a reference-derived edit replaced one abstract channel in the generator-marked time window. An equal-magnitude random-direction edit in that same channel/window, a different-channel edit, and unchanged input were controls. We measured target-region raw-logit reduction using both the original path and a newly aligned path. The unchanged control had exactly zero fixed-path effect. Reference-derived effects beat the matched random control in 11/12 cases; the mean fixed-path reduction was 0.1370 raw-logit units versus −0.0196 for the control. Mean re-aligned reduction was 0.1513, but the mean old/new path Jaccard was only 0.5944; alignment changed materially. The counterexample was `procedural-source-0012`, pair 0: reference-derived 0.0975 versus random 0.1108. The [plot](../figures/P4-08-interventions.svg) retains all 12 cases.

Swapping the reference and using a wrong interval changed the raw score in all 12 cases. Randomizing model parameters shrank the mean reference-derived reduction to 0.00017, yet it still beat the control in 12/12 cases; a win count alone therefore cannot establish model-specific faithfulness. Maximum edit-boundary jump increased by 0.0069 arbitrary units for the reference-derived edit and 0.0343 for the random control, so the control is less smooth. The generator is not physically biomechanical, and these interventions are not human corrections. **P4-08 and P4-09 remain open pending plausible real-motion interventions and independent expert review.**

## P4-10 and P4-11 — decision

Three model seeds and the P3 baseline exist, but the same real held-out validation partition, single-head variant, required ablations and calibrated feedback comparisons do not. No research candidate is selected. The first-seed artifact is an explicitly limited engineering diagnostic whose weights and training configuration are hash-checked at reload. **P4-10 and P4-11 remain open.** The [thesis chapter draft](../thesis/05-learning-and-explanations.md) states this boundary.

## Reproduction

From the repository root with `.venv` installed with `.[dev,learning]` and the P2/P3 local artifacts available:

```bash
for seed in 20261018 20261019 20261020; do
  .venv/bin/python -m phaselens train --config configs/training/dual-head-synthetic.json --model-seed "$seed" --out ".artifacts/phaselens/learning/reproduce-seed-$seed"
done
.venv/bin/python -m phaselens explain-check --model .artifacts/phaselens/learning/reproduce-seed-20261018 --config configs/training/dual-head-synthetic.json --out .artifacts/phaselens/learning/reproduce-interventions
.venv/bin/python -m phaselens compare --pair configs/pairs/engineering-derived-two-videos.json --method learned --model .artifacts/phaselens/learning/reproduce-seed-20261018 --training-config configs/training/dual-head-synthetic.json --out .artifacts/phaselens/learning/reproduce-real-diagnostic
.venv/bin/python -m phaselens render-evidence --run .artifacts/phaselens/comparisons/p3-constrained-cli --out .artifacts/phaselens/learning/reproduce-evidence
.venv/bin/python -m pytest tests/models tests/evidence tests/interventions
```

The raw runs contain `history.json`, `pair-digests.json`, `data-audit.json`, `model-card.json`, `run-manifest.json`, interventions and per-pair controls. Configured real pair paths must match the user's local P2 artifacts; no third-party video or weight file is committed.
