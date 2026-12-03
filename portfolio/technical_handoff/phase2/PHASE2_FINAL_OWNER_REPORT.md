# YelpLens Phase 2 owner handoff

Status: **partial advanced study; implemented release pushed and verified**. Owner-only local evidence. AI-assisted; unpublished and not peer reviewed.

## 1. Repository and privacy

https://github.com/bmcraghuram/yelplens-research

Verified private; main branch updated without force push. GitHub connector used because local Git metadata is read-only/unborn. Matching local checkout HEAD is not claimed.

## 2. Verified release commit

fa80a80bb84a28fc5a10a1f4fa48d085604f2208

Parent: 450c7a93c5f50651201f572dddc814d418bdb12e. All104 remote blob hashes match the local release manifest. No restricted artifact path is present.

## 3. Source and actual cohorts

Source lines:6,990,280. Eligible Arizona restaurant reviews before quality screening:267,036; quality retained:266,383. Main:29,992 reviews, 520 restaurants, 11 raw city labels. Additional confirmation:3,999 reviews, 964 disjoint restaurants, 13 raw city labels. City spelling variants remain separate. No new source download or main-cohort expansion.

## 4. Exact splits

| split | unseen | n | minimum | maximum |
| --- | --- | --- | --- | --- |
| calibration | False | 2727 | 2020-01-01 01:11:06 | 2020-12-31 23:33:38 |
| calibration | True | 617 | 2020-01-01 02:09:31 | 2020-12-31 19:52:14 |
| development | False | 3928 | 2019-01-01 00:09:02 | 2019-12-31 23:36:29 |
| development | True | 866 | 2019-01-01 22:30:01 | 2019-12-31 16:55:28 |
| test | False | 3003 | 2021-01-01 02:03:37 | 2021-12-31 23:43:05 |
| test | True | 814 | 2021-01-01 01:48:07 | 2021-12-31 03:14:05 |
| train | False | 14819 | 2015-01-01 00:06:58 | 2018-12-31 22:59:06 |
| train | True | 3218 | 2015-01-01 13:51:39 | 2018-12-31 23:42:14 |

Adaptation uses nested1,000/3,000 from training,450 development and600 calibration reviews. Confirmation uses2021-01-01 02:42:54 through2021-12-31 23:55:10, with no Phase1 business/review overlap. This is same-era new-restaurant confirmation, not a new future period.

## 5. Models actually executed

Phase1 preserved: majority, VADER, TF-IDF Logistic/SVM/Naive Bayes, character Logistic, frozen MiniLM Logistic/SVM/MLP and lexical-contextual fusion; LDA, NMF and contextual K-means+c-TF-IDF. Phase2: cached MiniLM with Logistic, SVM, MLP, frozen Adam head, partial sixth-block adaptation and rank-four Q/V LoRA, nested sizes and seeds21/42/123 (36 controlled trials). Interrupted random-head development pilot retained. Period-specific NMF and PCA+sklearn HDBSCAN executed. Business learners Ridge, Elastic Net and histogram boosting tuned chronologically. E5/BGE/Nomic candidate weights and full BERTopic did not execute.

## 6. Actual confirmation results

| model | n | macro_f1 | balanced_accuracy | per_class_f1 | nll | brier | ece | inference_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linear_1000_123 | 3999 | 0.604975 | 0.603721 | [0.7873134328358209, 0.12244897959183673, 0.9051629439765654] | 0.446416 | 0.241503 | 0.013483 | 0.084813 |
| svm_1000_123 | 3999 | 0.564113 | 0.584780 | [0.7828467153284672, 0.006172839506172839, 0.9033199562203575] | 0.456100 | 0.246085 | 0.018672 | 0.035938 |
| mlp_1000_123 | 3999 | 0.634978 | 0.633996 | [0.7651764705882353, 0.24496124031007752, 0.8947972456006121] | 0.501909 | 0.275276 | 0.009649 | 0.043309 |
| frozen_torch_1000_123 | 3999 | 0.606422 | 0.604262 | [0.7876520112254444, 0.12658227848101267, 0.905032021957914] | 0.446679 | 0.241720 | 0.013498 | 37.387265 |
| partial_1000_123 | 3999 | 0.657678 | 0.654697 | [0.783677482792527, 0.28488372093023256, 0.9044730856709629] | 0.463327 | 0.255140 | 0.014122 | 36.112268 |

{
  "clusters": 964,
  "replicates": 1000,
  "seed": 42,
  "macro_f1_a": 0.6576780964645742,
  "macro_f1_b": 0.6049751188014078,
  "a_ci95": [
    0.6392969471735357,
    0.6751768559623481
  ],
  "b_ci95": [
    0.5881423719459616,
    0.6221914071865683
  ],
  "paired_difference": 0.05270297766316645,
  "difference_ci95": [
    0.03122772332969511,
    0.07215565972480675
  ],
  "centered_bootstrap_p": 0.000999000999000999
}

## 7. Runtime and memory

| name | training_n | seed | development_macro_f1 | seconds | optimization_steps | best_epoch |
| --- | --- | --- | --- | --- | --- | --- |
| linear_1000_21 | 1000 | 21 | 0.641626 | 0.085198 | 0 | None |
| svm_1000_21 | 1000 | 21 | 0.650233 | 0.134939 | 0 | None |
| mlp_1000_21 | 1000 | 21 | 0.678916 | 0.592913 | 0 | None |
| frozen_torch_1000_21 | 1000 | 21 | 0.641626 | 10.868973 | 125 | 0 |
| partial_1000_21 | 1000 | 21 | 0.641626 | 18.420117 | 125 | 0 |
| lora_1000_21 | 1000 | 21 | 0.652433 | 39.561070 | 375 | 3 |
| linear_1000_42 | 1000 | 42 | 0.641626 | 0.069338 | 0 | None |
| svm_1000_42 | 1000 | 42 | 0.650233 | 0.134297 | 0 | None |
| mlp_1000_42 | 1000 | 42 | 0.687641 | 0.580358 | 0 | None |
| frozen_torch_1000_42 | 1000 | 42 | 0.641626 | 8.437426 | 125 | 0 |
| partial_1000_42 | 1000 | 42 | 0.683948 | 66.610091 | 375 | 3 |
| lora_1000_42 | 1000 | 42 | 0.655716 | 41.120553 | 375 | 3 |
| linear_1000_123 | 1000 | 123 | 0.641626 | 0.069448 | 0 | None |
| svm_1000_123 | 1000 | 123 | 0.650233 | 0.147465 | 0 | None |
| mlp_1000_123 | 1000 | 123 | 0.664228 | 0.582310 | 0 | None |
| frozen_torch_1000_123 | 1000 | 123 | 0.643533 | 17.186250 | 250 | 1 |
| partial_1000_123 | 1000 | 123 | 0.703854 | 54.947621 | 375 | 3 |
| lora_1000_123 | 1000 | 123 | 0.652538 | 28.050477 | 250 | 1 |
| linear_3000_21 | 3000 | 21 | 0.625170 | 0.106347 | 0 | None |
| svm_3000_21 | 3000 | 21 | 0.627479 | 0.498923 | 0 | None |
| mlp_3000_21 | 3000 | 21 | 0.664191 | 1.607424 | 0 | None |
| frozen_torch_3000_21 | 3000 | 21 | 0.625170 | 18.977234 | 375 | 0 |
| partial_3000_21 | 3000 | 21 | 0.699526 | 146.978432 | 1125 | 2 |
| lora_3000_21 | 3000 | 21 | 0.625170 | 33.379867 | 375 | 0 |
| linear_3000_42 | 3000 | 42 | 0.625170 | 0.143516 | 0 | None |
| svm_3000_42 | 3000 | 42 | 0.627479 | 0.633022 | 0 | None |
| mlp_3000_42 | 3000 | 42 | 0.660600 | 1.624632 | 0 | None |
| frozen_torch_3000_42 | 3000 | 42 | 0.625170 | 18.743489 | 375 | 0 |
| partial_3000_42 | 3000 | 42 | 0.685497 | 146.816141 | 1125 | 2 |
| lora_3000_42 | 3000 | 42 | 0.625170 | 32.148892 | 375 | 0 |
| linear_3000_123 | 3000 | 123 | 0.625170 | 0.125328 | 0 | None |
| svm_3000_123 | 3000 | 123 | 0.627479 | 0.472528 | 0 | None |
| mlp_3000_123 | 3000 | 123 | 0.651062 | 1.619199 | 0 | None |
| frozen_torch_3000_123 | 3000 | 123 | 0.625170 | 19.125729 | 375 | 0 |
| partial_3000_123 | 3000 | 123 | 0.656991 | 147.660204 | 1125 | 2 |
| lora_3000_123 | 3000 | 123 | 0.625170 | 32.016480 | 375 | 0 |

Sampled maximum process RSS across Phase2 profile events:1.132 GiB. This is sampled process memory, not true peak or total laptop memory. Two CPU threads were configured. Trial head-training seconds exclude shared first-five-layer prefix-cache cost; inference timings include method-specific loading/calibration work and are not total pipeline latency. Prefix events remain in runs/resources.jsonl. No GPU or paid API used.

## 8. Confidence intervals and practical effects

A: {"clusters": 964, "replicates": 1000, "seed": 42, "macro_f1_a": 0.6576780964645742, "macro_f1_b": 0.6049751188014078, "a_ci95": [0.6392969471735357, 0.6751768559623481], "b_ci95": [0.5881423719459616, 0.6221914071865683], "paired_difference": 0.05270297766316645, "difference_ci95": [0.03122772332969511, 0.07215565972480675], "centered_bootstrap_p": 0.000999000999000999}

Matched-cost B: {"clusters": 284, "replicates": 1000, "seed": 42, "macro_f1_a": 0.6438784778850535, "macro_f1_b": 0.6466809265997279, "a_ci95": [0.6225459279314525, 0.6647551123685039], "b_ci95": [0.625153842396993, 0.6691787205377316], "paired_difference": -0.002802448714674388, "difference_ci95": [-0.007686005184168751, 0.0001939104426833231], "centered_bootstrap_p": 0.13086913086913088}

C: {"model": "nlp_drift", "baseline": "historical_average", "minimum_origin_reviews": 5, "mae_a_minus_b": 0.0037016107372327273, "cluster_ci95": [-0.005118977709824492, 0.012792796275132324], "restaurants": 110, "replicates": 1000}

Intervals use1,000 restaurant-cluster replicates. Primary A requires≥0.02 improvement and positive interval. C requires≥5% relative MAE reduction and negative interval. Time-block sensitivity uses only four quarters and is weakly identified: [0.045640760505769595, 0.059733633177955436]

## 9. Topic findings

| old | new | accepted_of_8 |
| --- | --- | --- |
| 2018 | 2019 | 6 |
| 2019 | 2020 | 5 |
| 2020 | 2021 | 4 |

Rejected matches are permitted; they are not proof of genuinely emerging concerns. Shared vocabulary is retrospective. Persistent-business and rating-standardized prevalence controls are available. Density baseline: {"name": "PCA plus sklearn HDBSCAN; NOT full BERTopic", "development_training_reviews": 3000, "clusters": 2, "outlier_proportion": 0.717, "assignment_coverage": 0.283}. Coherence/stability do not establish semantic correctness.

## 10. Drift detector findings

Monthly semantic-centroid, topic-JS, RFF-MMD, confidence-PSI, predictive uncertainty, composite and component ablations were evaluated, plus a fixed-reference Page-Hinkley-style statistic. Diagnostic perturbations resample real reviews and do not represent natural events. Some stable-window false-alert rates are high; thresholds do not automatically transfer to different batch sizes. No concept-drift ground truth is established.

## 11. Adaptive policy findings

| policy | macro_f1 | worst_quarter_f1 | labels | updates | triggers | recalibrations |
| --- | --- | --- | --- | --- | --- | --- |
| composite_budget1 | 0.643878 | 0.632146 | 471 | 1 | 1 | 1 |
| composite_budget2 | 0.643878 | 0.632146 | 471 | 1 | 1 | 1 |
| frozen_budget0 | 0.644447 | 0.632146 | 0 | 0 | 0 | 0 |
| periodic_budget1 | 0.646909 | 0.631369 | 482 | 1 | 2 | 1 |
| periodic_budget2 | 0.649191 | 0.639875 | 953 | 2 | 2 | 2 |
| rolling_budget1 | 0.597611 | 0.565929 | 482 | 1 | 2 | 1 |
| rolling_budget2 | 0.598744 | 0.565929 | 953 | 2 | 2 | 2 |
| semantic_budget1 | 0.644447 | 0.632146 | 0 | 0 | 0 | 0 |
| semantic_budget2 | 0.644447 | 0.632146 | 0 | 0 | 0 | 0 |
| uncertainty_recalibrate_budget1 | 0.644447 | 0.632146 | 0 | 0 | 0 | 0 |
| uncertainty_recalibrate_budget2 | 0.644447 | 0.632146 | 0 | 0 | 0 | 0 |

A retrospective realized-cost sensitivity matches471 labels and one update for composite and periodic policies. Its paired interval crosses zero and does not establish the required improvement. Zero-trigger policies are retained. Update decisions enforce one completed month of proxy-label delay.

## 12. Business predictive impact

| model | eligible_rows | evaluated_rows | restaurants | mae | rmse | alerts | resolved_alerts | unresolved_alerts | alert_precision | precision_lower_bound | precision_upper_bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| historical_average | 254 | 248 | 110 | 0.151239 | 0.211077 | 40 | 38 | 2 | 0.736842 | 0.700000 | 0.750000 |
| rolling_average | 254 | 248 | 110 | 0.154388 | 0.218619 | 40 | 37 | 3 | 0.702703 | 0.650000 | 0.725000 |
| seasonal_naive | 254 | 248 | 110 | 0.182118 | 0.270644 | 40 | 39 | 1 | 0.641026 | 0.625000 | 0.650000 |
| history | 254 | 248 | 110 | 0.150277 | 0.209047 | 40 | 38 | 2 | 0.710526 | 0.675000 | 0.725000 |
| topics | 254 | 248 | 110 | 0.152142 | 0.212713 | 40 | 37 | 3 | 0.729730 | 0.675000 | 0.750000 |
| contextual_sentiment | 254 | 248 | 110 | 0.151133 | 0.210849 | 40 | 38 | 2 | 0.710526 | 0.675000 | 0.725000 |
| nlp_uncertainty | 254 | 248 | 110 | 0.154257 | 0.215229 | 40 | 37 | 3 | 0.729730 | 0.675000 | 0.750000 |
| nlp_drift | 254 | 248 | 110 | 0.154940 | 0.216035 | 40 | 37 | 3 | 0.729730 | 0.675000 | 0.750000 |

Primary NLP+drift relative MAE reduction:-0.024475. Improvement criterion met:False. Evaluation uses254 historically eligible business-quarters,248 observed future targets and110 restaurants. Alert lists are chosen before future availability is known; unresolved outcomes are not topped up. See QA_CORRECTIONS.md for the corrected alert-selection issue. MAE conclusions did not change. No revenue, cost-saving or deployed benefit is claimed.

## 13. Supported hypotheses

| investigation | endpoint | effect | ci95 | status |
| --- | --- | --- | --- | --- |
| A | adapted minus frozen confirmation macro-F1 | 0.052703 | [0.03122772332969511, 0.07215565972480675] | supported |

The same-era adaptation effect remains positive in exploratory subgroups without reviewer overlap; those intervals are unadjusted and do not replace the primary result.

## 14. Unsupported and inconclusive hypotheses

| investigation | endpoint | effect | ci95 | status |
| --- | --- | --- | --- | --- |
| B | realized-cost matched composite minus periodic macro-F1 | -0.002802 | [-0.007686005184168751, 0.0001939104426833231] | inconclusive; practical improvement not established |
| C | NLP+drift minus historical-average MAE | 0.003702 | [-0.005118977709824492, 0.012792796275132324] | unsupported at prespecified practical and interval criteria |

Failure to establish benefit does not prove no NLP method can help. Additional encoder-family robustness cannot be assessed while weights are unavailable.

## 15. Independent verification

Status:passed. 18 Phase2 prediction-metric checks; all100 snapshotted Phase1 files unchanged. Exact future-calendar outcomes, historical eligibility, train-target timestamps, confirmation membership, no business overlap, proxy-label delays, model-selection hashes and paired intervals independently checked. Independent installed-package checkpoint loading reproduced three real-review argmax predictions. Semantic validity and absent human labels are not established by arithmetic checks.

## 16. Exact testing and execution outcomes

Development suite: {"tests": 43, "failures": 0, "errors": 0, "skipped": 0, "passed": 43}

Independent reconstructed package: {"tests": 43, "failures": 0, "errors": 0, "skipped": 0, "passed": 43}

Final logs:43 passed,10 warnings in each environment; no final failed/skipped tests. Browser:40 desktop/mobile routes,13 numerical table rows, three filters, two blinded annotation forms; no JavaScript errors. Initial failed annotation assertion and stale-server browser attempt are preserved in earlier logs. Model/NMF optimizer caps are disclosed. Notebook:6 actually executed code cells; manuscript:10 actual pages, unpublished. Full BERTopic and extra encoders are blocked rather than counted as passed tests.

## 17. Research limitations

Star labels are noisy proxies; three-star sentiment is difficult. A is conditional on development-selected model/seed, maximum128 wordpieces and float16 cached prefix states. Confirmation shares era/geography and has some reviewer overlap. B/C reuse the previously inspected historical era and are exploratory. Four quarters limit time dependence inference. Restaurant sampling, platform selection, changing composition and missing outcomes limit generalization. Topics lack independent human semantic validation. No pandemic causality, algorithmic novelty, publication/acceptance or owner unaided authorship is claimed.

## 18. Remaining manual tasks and dashboard

Extra encoder acquisition requires a compatible authorized network route. Full BERTopic requires compatible UMAP/HDBSCAN/BERTopic dependencies. Two independent human annotators must complete the local180-review packet before any human-validation claim. The owner must inspect the methods and terms before external empirical disclosure.

Launch from <PROJECT_ROOT>:
```powershell
.\.venv\Scripts\python.exe -m yelplens.cli dashboard
```
Open http://127.0.0.1:8501. Annotation: /phase2/annotation?annotator=A or B. CLI resume: python -m yelplens.phase2 all. Never use annotations generated by software fixtures as research evidence.

## 19. Owner contribution verification checklist

- [ ] Independently reproduce a metric and one forecast target.
- [ ] Explain chronological, business and reviewer overlap limitations.
- [ ] Explain adaptation gradients, LoRA and why epoch zero was allowed.
- [ ] Explain topic alignment, covariate drift and concept-drift distinctions.
- [ ] Explain calibration, minority-class risk and restaurant-cluster inference.
- [ ] Inspect the corrected alert population and negative business finding.
- [ ] Complete real human annotations if claiming them.
- [ ] Distinguish the original team project from AI-assisted extension.
- [ ] Confirm permitted disclosure before using empirical results externally.

## 20. Resume and SOP wording

After personal verification, resume: “Extended an academic Yelp review project with AI-assisted, CPU-based temporal NLP experiments, restaurant-aware evaluation, uncertainty analysis and retrospective restaurant-outcome backtesting.”

SOP: “I investigated when contextual adaptation and uncertainty signals improve restaurant-review analysis, including cases where NLP features do not add predictive value beyond historical ratings. This strengthened my interest in robust evaluation under distribution shift.”

Do not claim unaided implementation, expert annotations, deployment gains or publication. Numerical disclosures require applicable permission. The private release contains code, tests, prospective methodology and reconstruction instructions only. Restricted empirical summaries, text, identifiers, embeddings, predictions, checkpoints and figures remain local; private visibility is not permission to redistribute them.