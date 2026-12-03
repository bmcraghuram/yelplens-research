# YelpLens: bounded adaptation and retrospective decision support

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

## Abstract

Selected before confirmation: partial_1000_123. Matched frozen head: linear_1000_123. Difference 0.052703, restaurant-cluster 95% interval [0.03122772332969511, 0.07215565972480675], 1,000 replicates over 964 restaurants. Prespecified primary success: True. The business comparison reports prespecified success and paired effects rather than assumed incremental value. The full requested encoder/topic comparison remains blocked.

## Introduction and research motivation

YelpLens studies how restaurant review representations, confidence and concerns behave under temporal change. Distributional differences are separated from changes in the conditional prediction task.

## Related work

Established VADER, TF-IDF, Sentence-BERT, LDA/NMF, c-TF-IDF, temperature scaling, JS divergence and MMD are used. Bibliographic provenance is preserved in references.bib and the Phase1 literature review. The extension makes no algorithmic novelty claim.

## Research questions and hypotheses

Selected before confirmation: partial_1000_123. Matched frozen head: linear_1000_123. Difference 0.052703, restaurant-cluster 95% interval [0.03122772332969511, 0.07215565972480675], 1,000 replicates over 964 restaurants. Prespecified primary success: True.

| investigation | endpoint | effect | ci95 | status | scope |
| --- | --- | --- | --- | --- | --- |
| A | adapted minus frozen confirmation macro-F1 | 0.052703 | [0.03122772332969511, 0.07215565972480675] | supported | same-era disjoint businesses; conditional on development-selected seed/model |
| B | realized-cost matched composite minus periodic macro-F1 | -0.002802 | [-0.007686005184168751, 0.0001939104426833231] | inconclusive; practical improvement not established | exploratory cost-matched sensitivity; previously inspected 2021 and few quarters |
| C | NLP+drift minus historical-average MAE | 0.003702 | [-0.005118977709824492, 0.012792796275132324] | unsupported at prespecified practical and interval criteria | exploratory; future-observed restaurants, no revenue claim |

Paired restaurant-cluster percentile intervals retain all repeated reviews or quarters of sampled restaurants. Seed results are not independent observations. The confirmation A contrast is the single prespecified primary contrast; other heads are descriptive. Monitoring matched comparisons use Holm correction. Business feature-group/support intervals are exploratory unadjusted intervals, not confirmatory significance claims. Multiple future quarters share businesses. Finite calendar blocks limit time-dependence inference; monthly/quarterly trajectories are supplied, but no well-powered time-block confirmation is established.


Four-quarter block-resampling sensitivity interval: [0.045640760505769595, 0.059733633177955436]. This is discrete and poorly powered with only four quarters. Reviewer-overlap/length/explicit-rating subgroup estimates are exploratory:
| subgroup | clusters | macro_f1_a | macro_f1_b | paired_difference | difference_ci95 |
| --- | --- | --- | --- | --- | --- |
| no_reviewer_overlap_with_model_fitting | 832 | 0.661696 | 0.610961 | 0.050735 | [0.026233406414768172, 0.07689057749460503] |
| no_reviewer_overlap_with_any_phase1 | 743 | 0.669635 | 0.613756 | 0.055879 | [0.029603842958265993, 0.0843299790273472] |
| short_reviews | 659 | 0.686300 | 0.623596 | 0.062705 | [0.024653067616879083, 0.09884658051813103] |
| medium_reviews | 725 | 0.657663 | 0.606557 | 0.051105 | [0.026012738287478795, 0.08037893039610776] |
| long_reviews | 359 | 0.593750 | 0.552607 | 0.041143 | [0.004025303843733874, 0.08155351721532869] |
| explicit_rating | 123 | 0.467015 | 0.462574 | 0.004440 | [-0.05156805841776137, 0.0666896919667427] |
| no_explicit_rating | 956 | 0.667596 | 0.612433 | 0.055162 | [0.03292619042560199, 0.07630122449003643] |


## Dataset and sampling

Main cohort 29992 reviews, 520 restaurants, 11 raw city labels. Confirmation: 3999 reviews, 964 disjoint restaurants, 2021-01-01 02:42:54 through 2021-12-31 23:55:10. Exact source hashes and attrition remain in data_manifest.json and the original data card.

## Experimental design and methodology

Training2015–18; development2019; calibration2020; evaluation2021. Adaptation uses nested1,000/3,000 reviews,450 development and600 calibration reviews, maximum128 wordpieces. Original full models use their preserved protocol. Maincohort split sizes:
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


## Contextual benchmark and controlled adaptation

Selected before confirmation: partial_1000_123. Matched frozen head: linear_1000_123. Difference 0.052703, restaurant-cluster 95% interval [0.03122772332969511, 0.07215565972480675], 1,000 replicates over 964 restaurants. Prespecified primary success: True.

| model | n | macro_f1 | balanced_accuracy | per_class_f1 | nll | brier | ece | inference_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linear_1000_123 | 3999 | 0.604975 | 0.603721 | [0.7873134328358209, 0.12244897959183673, 0.9051629439765654] | 0.446416 | 0.241503 | 0.013483 | 0.084813 |
| svm_1000_123 | 3999 | 0.564113 | 0.584780 | [0.7828467153284672, 0.006172839506172839, 0.9033199562203575] | 0.456100 | 0.246085 | 0.018672 | 0.035938 |
| mlp_1000_123 | 3999 | 0.634978 | 0.633996 | [0.7651764705882353, 0.24496124031007752, 0.8947972456006121] | 0.501909 | 0.275276 | 0.009649 | 0.043309 |
| frozen_torch_1000_123 | 3999 | 0.606422 | 0.604262 | [0.7876520112254444, 0.12658227848101267, 0.905032021957914] | 0.446679 | 0.241720 | 0.013498 | 37.387265 |
| partial_1000_123 | 3999 | 0.657678 | 0.654697 | [0.783677482792527, 0.28488372093023256, 0.9044730856709629] | 0.463327 | 0.255140 | 0.014122 | 36.112268 |

This supports bounded last-layer adaptation against the matched small-training frozen head on different restaurants in the same 2021 era. It does not establish a newer encoder advantage, future-era robustness, or superiority to the full-training Phase1 fusion model. The seed and model were selected using development data; intervals describe test-restaurant sampling conditional on that selection.

| name | training_n | seed | development_macro_f1 | trainable_parameters | optimization_steps | best_epoch | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| linear_1000_21 | 1000 | 21 | 0.641626 | 1155 | 0 | None | 0.085198 |
| svm_1000_21 | 1000 | 21 | 0.650233 | 1155 | 0 | None | 0.134939 |
| mlp_1000_21 | 1000 | 21 | 0.678916 | 24768 | 0 | None | 0.592913 |
| frozen_torch_1000_21 | 1000 | 21 | 0.641626 | 1155 | 125 | 0 | 10.868973 |
| partial_1000_21 | 1000 | 21 | 0.641626 | 1775619 | 125 | 0 | 18.420117 |
| lora_1000_21 | 1000 | 21 | 0.652433 | 7299 | 375 | 3 | 39.561070 |
| linear_1000_42 | 1000 | 42 | 0.641626 | 1155 | 0 | None | 0.069338 |
| svm_1000_42 | 1000 | 42 | 0.650233 | 1155 | 0 | None | 0.134297 |
| mlp_1000_42 | 1000 | 42 | 0.687641 | 24768 | 0 | None | 0.580358 |
| frozen_torch_1000_42 | 1000 | 42 | 0.641626 | 1155 | 125 | 0 | 8.437426 |
| partial_1000_42 | 1000 | 42 | 0.683948 | 1775619 | 375 | 3 | 66.610091 |
| lora_1000_42 | 1000 | 42 | 0.655716 | 7299 | 375 | 3 | 41.120553 |
| linear_1000_123 | 1000 | 123 | 0.641626 | 1155 | 0 | None | 0.069448 |
| svm_1000_123 | 1000 | 123 | 0.650233 | 1155 | 0 | None | 0.147465 |
| mlp_1000_123 | 1000 | 123 | 0.664228 | 24768 | 0 | None | 0.582310 |
| frozen_torch_1000_123 | 1000 | 123 | 0.643533 | 1155 | 250 | 1 | 17.186250 |
| partial_1000_123 | 1000 | 123 | 0.703854 | 1775619 | 375 | 3 | 54.947621 |
| lora_1000_123 | 1000 | 123 | 0.652538 | 7299 | 250 | 1 | 28.050477 |
| linear_3000_21 | 3000 | 21 | 0.625170 | 1155 | 0 | None | 0.106347 |
| svm_3000_21 | 3000 | 21 | 0.627479 | 1155 | 0 | None | 0.498923 |
| mlp_3000_21 | 3000 | 21 | 0.664191 | 24768 | 0 | None | 1.607424 |
| frozen_torch_3000_21 | 3000 | 21 | 0.625170 | 1155 | 375 | 0 | 18.977234 |
| partial_3000_21 | 3000 | 21 | 0.699526 | 1775619 | 1125 | 2 | 146.978432 |
| lora_3000_21 | 3000 | 21 | 0.625170 | 7299 | 375 | 0 | 33.379867 |
| linear_3000_42 | 3000 | 42 | 0.625170 | 1155 | 0 | None | 0.143516 |
| svm_3000_42 | 3000 | 42 | 0.627479 | 1155 | 0 | None | 0.633022 |
| mlp_3000_42 | 3000 | 42 | 0.660600 | 24768 | 0 | None | 1.624632 |
| frozen_torch_3000_42 | 3000 | 42 | 0.625170 | 1155 | 375 | 0 | 18.743489 |
| partial_3000_42 | 3000 | 42 | 0.685497 | 1775619 | 1125 | 2 | 146.816141 |
| lora_3000_42 | 3000 | 42 | 0.625170 | 7299 | 375 | 0 | 32.148892 |
| linear_3000_123 | 3000 | 123 | 0.625170 | 1155 | 0 | None | 0.125328 |
| svm_3000_123 | 3000 | 123 | 0.627479 | 1155 | 0 | None | 0.472528 |
| mlp_3000_123 | 3000 | 123 | 0.651062 | 24768 | 0 | None | 1.619199 |
| frozen_torch_3000_123 | 3000 | 123 | 0.625170 | 1155 | 375 | 0 | 19.125729 |
| partial_3000_123 | 3000 | 123 | 0.656991 | 1775619 | 1125 | 2 | 147.660204 |
| lora_3000_123 | 3000 | 123 | 0.625170 | 7299 | 375 | 0 | 32.016480 |

Training cost excludes shared cached first-five-layer inference. Inference cost includes method-specific final-layer/calibration work and, for neural methods, cached-development-state loading. These are not total end-to-end latency estimates. Cached float16 prefix states are used identically in controlled comparisons. Three epochs do not establish convergence. MLP parameter entries in the original frozen trial log count weight matrices only; biases are excluded, unlike neural adaptation counts.


## Temporal topics and semantic drift

Full BERTopic is blocked by the absent compatible external HDBSCAN wheel; the attempted offline installation log is retained. Existing LDA, NMF and contextual K-means+c-TF-IDF are preserved. The extra PCA+sklearn HDBSCAN density baseline is not BERTopic.

{
  "name": "PCA plus sklearn HDBSCAN; NOT full BERTopic",
  "development_training_reviews": 3000,
  "clusters": 2,
  "outlier_proportion": 0.717,
  "assignment_coverage": 0.283
}

| old_period | new_period | old | new | combined_similarity | word_cosine | semantic_cosine | margin_to_next | accepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | 2019 | 0 | 5 | 0.952488 | 0.906841 | 0.998136 | 0.345494 | True |
| 2018 | 2019 | 1 | 1 | 0.984134 | 0.970425 | 0.997842 | 0.374750 | True |
| 2018 | 2019 | 2 | 4 | 0.964792 | 0.942816 | 0.986768 | 0.469720 | True |
| 2018 | 2019 | 3 | 0 | 0.842972 | 0.695028 | 0.990916 | 0.000000 | False |
| 2018 | 2019 | 4 | 6 | 0.982778 | 0.967159 | 0.998397 | 0.366967 | True |
| 2018 | 2019 | 5 | 7 | 0.972426 | 0.947648 | 0.997205 | 0.403427 | True |
| 2018 | 2019 | 6 | 3 | 0.981183 | 0.966194 | 0.996171 | 0.463059 | True |
| 2018 | 2019 | 7 | 2 | 0.571235 | 0.205153 | 0.937318 | 0.000000 | False |
| 2019 | 2020 | 0 | 0 | 0.937362 | 0.880588 | 0.994136 | 0.327926 | True |
| 2019 | 2020 | 1 | 1 | 0.959695 | 0.927798 | 0.991592 | 0.369750 | True |
| 2019 | 2020 | 2 | 2 | 0.897735 | 0.809416 | 0.986054 | 0.255827 | True |
| 2019 | 2020 | 3 | 3 | 0.974119 | 0.955507 | 0.992730 | 0.477454 | True |
| 2019 | 2020 | 4 | 5 | 0.559592 | 0.255445 | 0.863740 | 0.000000 | False |
| 2019 | 2020 | 5 | 6 | 0.699647 | 0.434425 | 0.964868 | -0.048391 | False |
| 2019 | 2020 | 6 | 7 | 0.931369 | 0.866464 | 0.996274 | 0.373981 | True |
| 2019 | 2020 | 7 | 4 | 0.444303 | 0.054977 | 0.833628 | -0.068919 | False |
| 2020 | 2021 | 0 | 6 | 0.649076 | 0.344118 | 0.954034 | 0.000000 | False |
| 2020 | 2021 | 1 | 1 | 0.974564 | 0.952390 | 0.996739 | 0.364283 | True |
| 2020 | 2021 | 2 | 2 | 0.846856 | 0.705575 | 0.988137 | 0.263572 | False |
| 2020 | 2021 | 3 | 3 | 0.972073 | 0.949502 | 0.994643 | 0.481576 | True |
| 2020 | 2021 | 4 | 5 | 0.959236 | 0.921999 | 0.996473 | 0.421196 | True |
| 2020 | 2021 | 5 | 4 | 0.873914 | 0.754789 | 0.993039 | 0.309026 | False |
| 2020 | 2021 | 6 | 7 | 0.638678 | 0.324809 | 0.952547 | 0.023848 | False |
| 2020 | 2021 | 7 | 0 | 0.922292 | 0.847863 | 0.996721 | 0.183665 | True |

Rejection threshold 0.8957125625918647 was calibrated on split-half2018 topic alignment. Vocabulary shared across historical periods is explicitly retrospective. Period NMF uses seeds21/42/123 and five review-bootstrap refits per year; these refits do not establish restaurant-cluster topic-model uncertainty. Common-reference prevalence uses1,000 restaurant resamples; persistent-restaurant and rating-composition sensitivities are supplied separately. Hungarian split/merge edges are candidate interpretations, not verified semantic events.

Alignment margins/seed and5 bootstrap fits quantify instability, not human semantic truth. Split/merge edges are candidate similarities, not verified semantic events. Combined period vocabulary is retrospective and never used for predictive confirmation. Period-specific bootstrap resamples reviews; primary prevalence intervals cluster restaurants. Full BERTopic separately blocked by missing native hdbscan wheel.

Year 2018; reviews 5315
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | place, love, best, amazing, tucson, staff, food, friendly, ve, delicious | 816 | 0.068627 |
| 1 | order, time, minutes, food, came, table, took, got, server, service | 1158 | 0.589810 |
| 2 | ramen, spicy, broth, tonkotsu, noodles, bowl, raijin, miso, garlic, worth | 255 | 0.094118 |
| 3 | good, chicken, really, sauce, like, pretty, rice, pork, flavor, nice | 1323 | 0.176115 |
| 4 | great, service, food, atmosphere, friendly, nice, excellent, fun, good, dinner | 708 | 0.064972 |
| 5 | burger, fries, burgers, cheese, onion, like, rings, bacon, just, good | 358 | 0.229050 |
| 6 | pizza, crust, salad, cheese, slice, delivery, pizzas, wings, salads, bread | 231 | 0.225108 |
| 7 | breakfast, eggs, coffee, pancake, benedict, delicious, pancakes, snickerdoodle, bacon, toast | 466 | 0.066524 |


Year 2019; reviews 4794
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | good, really, food, nice, place, pretty, service, little, price, clean | 427 | 0.112412 |
| 1 | time, order, minutes, food, wait, table, came, just, said, asked | 1134 | 0.604938 |
| 2 | chicken, ordered, sauce, rice, sandwich, delicious, cheese, meat, salad, pork | 823 | 0.240583 |
| 3 | pizza, crust, cheese, best, pepperoni, salad, brooklyn, slice, pizzas, sauce | 243 | 0.205761 |
| 4 | ramen, noodles, broth, spicy, noodle, bowl, garlic, tonkotsu, pork, udon | 214 | 0.149533 |
| 5 | place, amazing, best, friendly, staff, love, breakfast, delicious, tucson, ve | 1140 | 0.050000 |
| 6 | great, food, service, atmosphere, excellent, awesome, prices, recommend, customer, drinks | 548 | 0.047445 |
| 7 | burger, fries, burgers, like, cooked, cheese, patty, veggie, zinburger, robin | 265 | 0.230189 |


Year 2020; reviews 3344
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | good, really, fries, burger, food, nice, pretty, like, got, just | 355 | 0.152113 |
| 1 | order, time, minutes, food, got, ordered, just, said, wait, came | 910 | 0.615385 |
| 2 | chicken, noodles, soup, delicious, rice, spicy, beef, pork, sauce, ordered | 524 | 0.141221 |
| 3 | pizza, crust, fiamme, slice, brooklyn, cheese, pepperoni, dough, pizzas, toppings | 149 | 0.228188 |
| 4 | tacos, taco, asada, carne, salsa, fish, mexican, chips, al, meat | 224 | 0.258929 |
| 5 | best, tucson, ve, love, place, ramen, favorite, town, amazing, bbq | 400 | 0.065000 |
| 6 | breakfast, burrito, burritos, coffee, delicious, wait, chorizo, line, barrio, morning | 254 | 0.086614 |
| 7 | great, food, service, recommend, amazing, place, highly, friendly, staff, delicious | 528 | 0.045455 |


Year 2021; reviews 3817
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | great, service, food, atmosphere, good, excellent, awesome, customer, come, place | 355 | 0.033803 |
| 1 | order, minutes, time, wait, food, asked, just, told, said, table | 942 | 0.664544 |
| 2 | good, chicken, really, got, sauce, rice, like, salad, beef, ordered | 622 | 0.212219 |
| 3 | pizza, crust, pepperoni, pizzas, detroit, cheese, sauce, salad, toppings, slice | 174 | 0.270115 |
| 4 | amazing, love, place, best, tucson, ve, recommend, favorite, highly, breakfast | 602 | 0.054817 |
| 5 | tacos, taco, salsa, chips, asada, carne, burrito, pastor, salsas, street | 284 | 0.200704 |
| 6 | burger, fries, burgers, cheese, sweet, try, menu, potato, ordered, onion | 217 | 0.262673 |
| 7 | staff, friendly, delicious, nice, super, food, definitely, helpful, menu, clean | 621 | 0.074074 |


Thresholds use2020, normalization uses2019, reference uses2018; evaluation uses2021. Composite weights are fixed equally after development standardization. Semantic, topic, uncertainty, RFF-MMD, confidence PSI and a fixed-reference Page-Hinkley-style cumulative statistic are monitored. Three component-removal ablations are retained.

| detector | size | stable_false_alert_fraction | detection_rate | delay_batches |
| --- | --- | --- | --- | --- |
| composite | 50 | 1.000000 | 1.000000 | 0.000000 |
| composite | 200 | 0.733333 | 1.000000 | 0.000000 |
| semantic | 50 | 1.000000 | 1.000000 | 0.000000 |
| semantic | 200 | 0.200000 | 1.000000 | 0.000000 |
| topic | 50 | 0.966667 | 1.000000 | 0.000000 |
| topic | 200 | 0.866667 | 1.000000 | 0.000000 |
| uncertainty | 50 | 0.500000 | 1.000000 | 0.000000 |
| uncertainty | 200 | 0.533333 | 1.000000 | 0.000000 |
| without_semantic | 50 | 0.966667 | 1.000000 | 0.000000 |
| without_semantic | 200 | 0.933333 | 1.000000 | 0.000000 |
| without_topic | 50 | 1.000000 | 1.000000 | 0.000000 |
| without_topic | 200 | 0.500000 | 1.000000 | 0.000000 |
| without_uncertainty | 50 | 1.000000 | 1.000000 | 0.000000 |
| without_uncertainty | 200 | 0.566667 | 1.000000 | 0.000000 |

Stable-window false alerts are substantial in some diagnostics, especially at small sample sizes. Monthly thresholds do not automatically transfer to different batch sizes. Diagnostic negative-rating enrichment samples actual reviews, and does not demonstrate naturally occurring concept drift. Historical future-error correlations are observational and exploratory; no known natural-event ground truth establishes detector sensitivity.


## Uncertainty and selective prediction

Calibration uses only dedicated calibration data. Confirmation risk curves are descriptive rather than threshold-selection evidence. Three-star proxy reliability remains problematic. Confidence is not a guarantee of textual sentiment correctness.

## Adaptive model updating

| policy | n | macro_f1 | worst_quarter_f1 | ece | labels | updates | triggers | recalibrations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| composite_budget1 | 3003 | 0.643878 | 0.632146 | 0.010200 | 471 | 1 | 1 | 1 |
| composite_budget2 | 3003 | 0.643878 | 0.632146 | 0.010200 | 471 | 1 | 1 | 1 |
| frozen_budget0 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| periodic_budget1 | 3003 | 0.646909 | 0.631369 | 0.017486 | 482 | 1 | 2 | 1 |
| periodic_budget2 | 3003 | 0.649191 | 0.639875 | 0.010950 | 953 | 2 | 2 | 2 |
| rolling_budget1 | 3003 | 0.597611 | 0.565929 | 0.023919 | 482 | 1 | 2 | 1 |
| rolling_budget2 | 3003 | 0.598744 | 0.565929 | 0.011686 | 953 | 2 | 2 | 2 |
| semantic_budget1 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| semantic_budget2 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| uncertainty_recalibrate_budget1 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| uncertainty_recalibrate_budget2 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |

| a | b | realized_labels | realized_updates | paired_difference | difference_ci95 | holm_p |
| --- | --- | --- | --- | --- | --- | --- |
| semantic_budget1 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |
| semantic_budget2 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |
| uncertainty_recalibrate_budget1 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |
| uncertainty_recalibrate_budget2 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |

The table records actual trigger counts and update/label costs. Unequal realized budgets cannot establish equal-cost superiority. Zero-update contrasts provide no evidence of effective adaptation. Recent-only retraining can lose historical signal. Inspect paired contrasts and practical effect thresholds rather than ranking point estimates alone. A one-completed-month processing delay applies to observed star proxies; these are not human-acquired sentiment labels. Four evaluation quarters severely limit time-block inference.


Realized-cost matched control:
| labels_each | updates_each | paired_difference | difference_ci95 | centered_bootstrap_p |
| --- | --- | --- | --- | --- |
| 471 | 1 | -0.002802 | [-0.007686005184168751, 0.0001939104426833231] | 0.130869 |

Retrospectively matches realized composite label/update costs; schedule remains fixed Q2/Q4 and earliest allowed update is used. Equal costs do not imply identical label dates or label composition. Thresholds are unchanged; no policy is selected on these outcomes. CI is exploratory and unadjusted.


## Business predictive impact

| model | eligible_rows | evaluated_rows | restaurants | future_outcome_coverage | mae | rmse | alert_precision | false_positive_rate | ranking_spearman |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| historical_average | 254 | 248 | 110 | 0.976378 | 0.151239 | 0.211077 | 0.736842 | 0.052356 | 0.546824 |
| rolling_average | 254 | 248 | 110 | 0.976378 | 0.154388 | 0.218619 | 0.702703 | 0.057592 | 0.537543 |
| seasonal_naive | 254 | 248 | 110 | 0.976378 | 0.182118 | 0.270644 | 0.641026 | 0.073298 | 0.406299 |
| history | 254 | 248 | 110 | 0.976378 | 0.150277 | 0.209047 | 0.710526 | 0.057592 | 0.557913 |
| topics | 254 | 248 | 110 | 0.976378 | 0.152142 | 0.212713 | 0.729730 | 0.052356 | 0.535036 |
| contextual_sentiment | 254 | 248 | 110 | 0.976378 | 0.151133 | 0.210849 | 0.710526 | 0.057592 | 0.557086 |
| nlp_uncertainty | 254 | 248 | 110 | 0.976378 | 0.154257 | 0.215229 | 0.729730 | 0.052356 | 0.527320 |
| nlp_drift | 254 | 248 | 110 | 0.976378 | 0.154940 | 0.216035 | 0.729730 | 0.052356 | 0.525223 |

| model | baseline | mae_a_minus_b | cluster_ci95 |
| --- | --- | --- | --- |
| history | historical_average | -0.000962 | [-0.007720913276949871, 0.005676956043781603] |
| topics | historical_average | 0.000904 | [-0.00772280312736003, 0.009968018053718492] |
| topics | history | 0.001866 | [-0.002948062805116932, 0.0065278597385279484] |
| contextual_sentiment | historical_average | -0.000106 | [-0.008167849904143766, 0.00744476719759916] |
| contextual_sentiment | history | 0.000856 | [-0.00193910548876767, 0.0035972159913088696] |
| nlp_uncertainty | historical_average | 0.003018 | [-0.00586303950384958, 0.011708705865242119] |
| nlp_uncertainty | history | 0.003980 | [-0.0007603836046536319, 0.009077988944261097] |
| nlp_drift | historical_average | 0.003702 | [-0.005118977709824492, 0.012792796275132324] |
| nlp_drift | history | 0.004664 | [-7.501699489894529e-05, 0.009791950718513113] |

Primary relative MAE reduction: -0.024475; success: False. The success flag applies the prespecified practical effect and interval criteria. Negative reduction means higher error.

Current-quarter support≥5 determines primary eligibility, without a future support requirement. Additional minimum supports3/10, future-observed supports1/5/10, category and historical-size subgroups, and alert thresholds0.3/0.4/0.5 are retained. Models are selected on2020 target quarters and backtested on2021 target quarters. At each origin only targets available through that origin are used. The historical average includes sampled2015-to-origin reviews. Outcomes are next-calendar-quarter proportions, not population-wide or revenue measures. Sparse future quarters are noisy. Error evaluation remains conditional on future outcome availability and sample composition. All signals are retrospective, not deployed benefits.


## Statistical analysis and ablations

Selected before confirmation: partial_1000_123. Matched frozen head: linear_1000_123. Difference 0.052703, restaurant-cluster 95% interval [0.03122772332969511, 0.07215565972480675], 1,000 replicates over 964 restaurants. Prespecified primary success: True.

| investigation | endpoint | effect | ci95 | status | scope |
| --- | --- | --- | --- | --- | --- |
| A | adapted minus frozen confirmation macro-F1 | 0.052703 | [0.03122772332969511, 0.07215565972480675] | supported | same-era disjoint businesses; conditional on development-selected seed/model |
| B | realized-cost matched composite minus periodic macro-F1 | -0.002802 | [-0.007686005184168751, 0.0001939104426833231] | inconclusive; practical improvement not established | exploratory cost-matched sensitivity; previously inspected 2021 and few quarters |
| C | NLP+drift minus historical-average MAE | 0.003702 | [-0.005118977709824492, 0.012792796275132324] | unsupported at prespecified practical and interval criteria | exploratory; future-observed restaurants, no revenue claim |

Paired restaurant-cluster percentile intervals retain all repeated reviews or quarters of sampled restaurants. Seed results are not independent observations. The confirmation A contrast is the single prespecified primary contrast; other heads are descriptive. Monitoring matched comparisons use Holm correction. Business feature-group/support intervals are exploratory unadjusted intervals, not confirmatory significance claims. Multiple future quarters share businesses. Finite calendar blocks limit time-dependence inference; monthly/quarterly trajectories are supplied, but no well-powered time-block confirmation is established.


Four-quarter block-resampling sensitivity interval: [0.045640760505769595, 0.059733633177955436]. This is discrete and poorly powered with only four quarters. Reviewer-overlap/length/explicit-rating subgroup estimates are exploratory:
| subgroup | clusters | macro_f1_a | macro_f1_b | paired_difference | difference_ci95 |
| --- | --- | --- | --- | --- | --- |
| no_reviewer_overlap_with_model_fitting | 832 | 0.661696 | 0.610961 | 0.050735 | [0.026233406414768172, 0.07689057749460503] |
| no_reviewer_overlap_with_any_phase1 | 743 | 0.669635 | 0.613756 | 0.055879 | [0.029603842958265993, 0.0843299790273472] |
| short_reviews | 659 | 0.686300 | 0.623596 | 0.062705 | [0.024653067616879083, 0.09884658051813103] |
| medium_reviews | 725 | 0.657663 | 0.606557 | 0.051105 | [0.026012738287478795, 0.08037893039610776] |
| long_reviews | 359 | 0.593750 | 0.552607 | 0.041143 | [0.004025303843733874, 0.08155351721532869] |
| explicit_rating | 123 | 0.467015 | 0.462574 | 0.004440 | [-0.05156805841776137, 0.0666896919667427] |
| no_explicit_rating | 956 | 0.667596 | 0.612433 | 0.055162 | [0.03292619042560199, 0.07630122449003643] |

Component-removal drift policies, feature-group business comparisons, support thresholds, seeds and nested training sizes are retained in local evidence.

## Failure analysis and human validation

The blinded180-review study is prepared but not annotated. See failure-analysis report. No AI labels are passed off as human labels.

## Limitations, ethics and privacy

Two additional contextual encoders and full BERTopic remain blocked; therefore the requested complete advanced benchmark is partial. Network sockets deny model acquisition, and no compatible external HDBSCAN wheel is locally available. No access restriction was bypassed.

The source is an unlabeled snapshot throughJanuary2022, with Tucson-area concentration. Raw city spelling variants remain distinct. Rating-derived sentiment proxies are noisy, particularly three-star reviews. Cached pretrained-data overlap is not fully knowable. Review sampling, business selection, survivorship, review writing and platform participation can affect observed shifts. Main2021 is already inspected, so B/C are exploratory. A confirmation excludes Phase1 restaurants and reviews but shares era/geography, and does not screen all reviewer overlap as an independent sampling unit. Restaurant-cluster intervals do not address all cross-restaurant reviewer or calendar dependence. Topic coherence, matching and labels lack independent human validation. Small dev data and selected seeds can overfit model selection. Limited epochs and optimizer warnings preclude full-convergence claims. No expert annotation, deployment, revenue effect, algorithmic novelty, pandemic causality or PhD admission outcome is established.


## Reproducibility

Independent numerical verification passed. Tests and browser status are recorded separately and must be checked before release. Research evidence, text, identifiers, models and embeddings stay local. Permitted implementation, tests, prospective protocol and reconstruction instructions may be released privately after scanning.

## Conclusions and future work

Primary success flags and paired intervals above determine whether adaptation or business features meet the prespecified criteria; negative and inconclusive findings remain part of the evidence. Future work requires a genuinely newer temporal dataset, accessible encoder comparisons and independent human validation, subject to license and hardware constraints.

## Contribution and authorship

AI assistance covers new code, experiment orchestration, numerical verification and drafting. Historical notebook contributions remain attributed to the original team, as recorded in the original audit. The owner supplied authorized data access and project direction. No independent human annotations have been created. Do not claim unaided authorship or personal verification before completing the checklist.

- [ ] Reproduce at least one prediction metric manually.
- [ ] Explain chronological and business-disjoint splits and their limits.
- [ ] Inspect model selection before confirmation.
- [ ] Understand TF-IDF, pooled transformer representations, Logistic/SVM, last-layer gradients and LoRA rank.
- [ ] Explain NMF versus LDA, clustering, c-TF-IDF, and why the density baseline is not BERTopic.
- [ ] Derive JS divergence, kernel MMD, calibration temperature and selective coverage.
- [ ] Reconstruct a next-quarter forecast without future features.
- [ ] Explain restaurant bootstrap and observational limitations.
- [ ] Inspect local records for privacy and review applicable dissemination terms.
- [ ] Arrange real independent annotators if claiming human validation.

Safe resume wording after owner verification: “Extended an academic Yelp review project with AI-assisted, CPU-based temporal NLP experiments, restaurant-aware evaluation, uncertainty analysis and retrospective restaurant-outcome backtesting.” Numerical claims require permission and evidence context. SOP wording: “I investigated when contextual adaptation and uncertainty signals improve restaurant-review analysis, while examining cases where NLP features fail to add predictive value beyond historical ratings.”
