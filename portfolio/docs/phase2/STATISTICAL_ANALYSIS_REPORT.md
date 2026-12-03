# Statistical Analysis Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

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
