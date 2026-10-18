# P1-03 evidence — related work review

**Review date:** 2026-10-18 UTC  
**Output:** [Implementation comparison matrix](../related-work-matrix.md)  
**Acceptance assessment:** Met for a literature-to-implementation matrix; unresolved full MV-EQA access is recorded explicitly, so no faithful MV-EQA baseline or specific novelty priority is claimed.

## Inspection trail

- Started from the repository's [S01–S05 source registry](../../biopose_porownanie_cwiczen/06_fazy_i_roznice/research/zrodla.json) and the [concept report](../../biopose_porownanie_cwiczen/06_fazy_i_roznice/raport/raport.md).
- Queried the web for exact paper titles, “MV-EQA”/“MF-DTW”/“SMVA” with code and GitHub, and official TCC/CARL/soft-DTW implementations. Opened the official [AIFit project](https://fit3d.imar.ro/home), [Fit3D code page](https://fit3d.imar.ro/code), [Fit3D legal terms](https://fit3d.imar.ro/legal), [TCC implementation](https://github.com/google-research/google-research/blob/master/tcc/README.md) and [license](https://github.com/google-research/google-research/blob/master/LICENSE), [CARL author repository](https://github.com/minghchen/CARL_code), [soft-DTW PMLR paper](https://proceedings.mlr.press/v70/cuturi17a.html) and [author repository](https://github.com/mblondel/soft-dtw), and [FitAQA v2 record](https://arxiv.org/abs/2608.08736) plus [author-linked dataset card](https://huggingface.co/datasets/Kelly0510/FitAQA).
- The [MV-EQA publisher record](https://www.sciencedirect.com/science/article/pii/S0952197626011875) was discoverable in the search index with abstract/introduction and section snippets. Direct opening returned HTTP 403. The publisher's [abstract page](https://www.sciencedirect.com/science/article/abs/pii/S0952197626011875) advertises organization access. Exact-title/module/author searches did not establish an official code URL. **Search absence is not proof that code is unavailable.** The abstract's unspecific “code is available at link” cannot be resolved or license-checked from accessible material.
- The CVF paper pages for AIFit/TCC/CARL returned HTTP 403 on direct opening. Where accessible, official project and author-repository descriptions were used instead. This limits claims about full-paper algorithm details.
- Initial `git ls-remote` calls failed because the shell could not connect to its proxy at port 8080. Repeating with the execution tool's authorized network permission succeeded. The checked heads were TCC `3ef52111c1fabc301880818f5a547570e926a76b`, CARL `c574312969c35963fc0050a5b5dbd3e4aa590318`, soft-DTW `1774bcd007acf22dfdb2a596944186d56ac434a6`, and Fit3D tools `f18b308a7b681713cd6f83e7d18ee08dbb68e5ab`. Raw README/license files at those revisions were inspected through `raw.githubusercontent.com`. No clone, local run, checkpoint, or code-level reproduction was verified.

## Source-to-decision checks

| Source | Verified here | Implication |
| --- | --- | --- |
| AIFit project + Fit3D code/terms | Trainer-standard 3D localized feedback already exists; public code page is for dataset tools, and data/software terms restrict use. | No claim that pairwise grounded feedback or a “statistical coach” is new; no measured AIFit baseline yet. |
| MV-EQA publisher-indexed text | 2D SMVA, MF-DTW, online visual scoring, offline LLM comments, Mixamo3D training snippet; full method and code remain unverified. | Closest competitor stays in the review and an explicit full-access task blocks a faithful baseline and narrow novelty declaration. |
| TCC official code README | Self-supervised correspondence representation; warns against trivial frame-position learning. | Candidate embedding baseline only after reproducible setup. |
| CARL author code/README | MIT-licensed source, legacy Python/PyTorch/CUDA and external weights/data. | Candidate embedding baseline; code license does not license the data/weights. |
| soft-DTW PMLR + author repository | Differentiable alignment loss and BSD-2-Clause source. | Component comparator; timing preservation must be measured separately. |
| FitAQA arXiv v2 + dataset card | Adjacent 2026 evidence-grounding/quality benchmark exists. | Generic error taxonomy/temporal grounding is not a new task claim; benchmark compatibility and asset rights need review. |

**Checkpoint action for integrator:** P1-03 may be marked complete because its acceptance criterion requires documenting unresolved access, not securing paywalled content. Preserve the open dependency in the execution log and revisit before any MV-EQA result or final novelty statement.
