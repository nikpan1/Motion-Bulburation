# PhaseLens experiment charter, version 1

**Status:** prospective Plan 1 protocol. No RGB-model or human-study result is claimed here. **Last specified:** 2026-10-18. The locked-test partition and metric operating point must be frozen before test inspection. Deviations will be dated amendments with a reason and affected claims.

## Questions, hypotheses and comparison units

The four research questions and failure interpretations are frozen in [the scope specification](poc-scope.md). The primary analysis unit is a **reference/execution pair containing one completed repetition**. A reference may be reused as an inference input, but all clips and labels descended from one source recording remain in one partition. A pair has source-time intervals in both videos, a task identity, and provenance of its labels. Repeated predictions within a pair are not independent subjects.

The preregistered candidate for RQ1 is: at a validation-selected operating point, reduce the average number of false movement observations per tempo-only repetition by at least 20% relative to the resampling baseline, while losing at most 5 percentage points of recall on independently labeled local movement events. The proposed method must also be compared with pose-DTW. If the baseline rate is zero, the relative target is undefined; report absolute differences and confidence intervals and require the candidate also to have zero false observations for that slice. RQ2 evaluates timing-event recall, with shortened holds and omission/order cases analyzed separately. RQ3 uses intervention effect after **rerunning** alignment. RQ4 reports each domain shift and abstention coverage rather than one pooled score. These are hypotheses, not measured outcomes.

## Material and its status

1. **Existing synthetic regression reference:** The [four-channel DTW demonstrator](../biopose_porownanie_cwiczen/06_fazy_i_roznice/demo/README.md) has a measured linear-time RMSE of 0.2906 and aligned RMSE of 0.0424 on its own synthetic sample, plus phase MAE 0.0063. Values are in arbitrary signal units. This checks temporal alignment code; it is not evidence of RGB pose analysis or human feedback validity.
2. **Controlled fixtures:** A versioned generator creates nuisance-only changes and known movement/timing perturbations. Synthetic truth is stored separately from human labels. Cases include offsets, global tempo, local displacement, shortened holds, omitted phases, swapped order, occlusion and ambiguous repeated poses. Which tempo variation is acceptable depends on task metadata.
3. **Real RGB engineering pair:** Plan P1-05 supplies at least one locally openable, authorized reference/execution pair and a non-sensitive manifest. It is a smoke-test input, not by itself a benchmark. Until access, license, hashes and task match are verified, this line remains pending.
4. **Human-labeled evaluation set:** Future same-task pairs will be annotated following [the annotation guide](annotation-guide.md). Expert task relevance is a separate label. No planned recruitment count or annotation count is represented as completed collection.

## Partition and leakage policy

The four partition roles are `development`, `train`, `validation`, and `locked_test` in the versioned data manifest. Leakage keys include **source recording, subject, session, and exercise family**. Every view, crop, repetition, retargeting and synthetic edit descended from one source recording shares its partition, and all clips of one session stay together. For a new-person or combined test, test subjects cannot appear in train/validation; for a new-family or combined test, test exercise families cannot appear there. A new-person test may intentionally use a family seen in training, and a new-family test may intentionally use a person seen in training; these are distinct claims and reported separately. A pair's two inputs must satisfy the scenario's group policy. Test reference video is allowed as a **runtime condition**, while its manual phase/difference/relevance labels remain sealed until evaluation.

The locked test is reported as at least three non-interchangeable scenarios when enough authorized data exist: new people with exercise families represented in development, new exercise families with separately controlled people, and combined new people plus new exercise families. Camera condition, pose visibility, body proportions and exercise purpose are descriptive strata; a result from one frontal-camera family is not called cross-view or universal transfer. Hyperparameters, model selection, thresholds, and prompt wording are selected using development and validation only. If a new test failure motivates a change, version the method and evaluate against a **new** locked set rather than treating the same test as unseen again. The executable split manifest and audit are in `configs/data/development.yaml` and the Plan 1 data audit; unknown overlap with large pretrained models is disclosed, not equated to zero overlap.

Where sample size permits, uncertainty is estimated by clustered resampling of **people and exercise families**, with intervals reported beside point estimates. A tiny engineering set supports only smoke tests, not confidence intervals or significance. Reused references and repeated recordings from one person must not be counted as independent people.

## Methods and fair comparison

All methods receive the same reference/execution crop, timestamp and pose observations within a comparison. Report any method-specific representation requirement. Classical baselines are linear phase resampling plus a common normalized pose distance and monotone DTW on the same pose features. A stronger baseline may include an independently trained representation plus DTW. The proposed method adds learned phase/movement separation and explicit timing output. A competing published system is called a reproduced baseline only after its full method, code/weights, license, dataset and preprocessing are actually available; otherwise the [related-work matrix](related-work-matrix.md) records a conceptual comparison, not a measured one.

Calibrate all method thresholds on **validation** under the same false-observation or sensitivity operating point, then lock them. Provide the shared denominator, one-to-one region–time matching, temporal IoU threshold, duplicate treatment, empty-positive handling, correspondence error definition, timing recall and missing-observation denominators in [the metric specification](metrics.md). An omission with no defensible execution-time interval is reported separately, not invented as a zero-length localization event. Predictions with `insufficient_observation` or `ambiguous_alignment` remain visible in coverage and failure-rate reports; deleting abstentions to improve localization precision is prohibited. Do not score clinical safety from similarity alone.

### Planned ablations and controls

| Claim tested | Controlled contrast | Failure signal |
|---|---|---|
| Tempo invariance without masking movement (RQ1) | Tempo-only vs local-movement fixtures and human cases; linear, DTW and proposed models at locked thresholds | Fewer false positives only because local-event recall collapsed |
| Timing retained (RQ2) | Remove timing output; test holds/omissions/order explicitly | Similar timing recall or offset merely recoded as movement |
| Evidence faithfulness (RQ3) | Replace highlighted segment with a reference-consistent counterfactual, rerun correspondence, compare to length/visibility-matched random segments | No larger effect, unstable region/time, or gain only under fixed alignment |
| Domain transfer (RQ4) | New-person, new-family, combined, camera/occlusion strata; remove visibility treatment | Benefit limited to source people/tasks or unsupported views without abstention |

The counterfactual intervention changes a model input and demonstrates model reliance; it does not prove a biomechanical cause or therapeutic effect. A separate expert relevance analysis tests whether prioritization agrees with qualified reviewers, including disagreements and uncertain significance.

## Annotation independence and adjudication

Observers first mark visible phases, temporal events, body regions, local differences and visibility **without seeing system predictions, fixture transformation identities, model scores or the other annotator's labels**. They see randomized pair IDs and synchronized or manually navigable clips. Expert reviewers receive the task instruction and independently rate task relevance; they do not turn an observational difference into a clinical judgment without the appropriate expertise and study design. Overlap cases are drawn across positive, negative and ambiguous outcomes. Keep original independent labels, compute agreement, then store adjudication as a separate revision. Synthetic perturbation truth is never silently converted into a human observation label.

People-facing recruitment or recording requires the applicable institutional ethics/data-protection process and permission from participants; the dataset manifest records what was authorized. Restrict access to identifiable RGB video, store pseudonymous IDs in versioned analysis, and keep raw personal media out of Git. No participant, trainer, or patient data is assumed to exist at this specification stage.

## Results and decision rule

Report per-method and per-scenario paired counts, denominators, coverage, region–time event precision/recall/F1, false observations per repetition, correspondence error when anchors exist, timing-event recall, and RQ3 intervention effect with uncertainty. Include examples of both correct localization and failures, with permission to show their frames. Attribute each finding to data type: synthetic, authorized engineering, or human-evaluated.

A positive claim requires improvements on the predeclared test with valid data and comparable operating points. A negative finding, including baseline dominance, ambiguous alignment, unusable cross-view observation, or poor expert agreement, is an acceptable outcome and should be analyzed. Any review of the final system against medical safety needs a separate protocol and cannot be inferred from this charter.
