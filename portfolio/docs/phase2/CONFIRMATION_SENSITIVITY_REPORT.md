# Confirmation Sensitivity Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

{
  "status": "post-confirmation exploratory sensitivity; no model reselection",
  "reviewer_overlap_with_fitting_reviews": 1226,
  "reviewer_overlap_with_any_phase1": 1857,
  "subgroup_comparisons": [
    {
      "subgroup": "no_reviewer_overlap_with_model_fitting",
      "clusters": 832,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.6616956365680617,
      "macro_f1_b": 0.6109606660996448,
      "a_ci95": [
        0.6400962858652306,
        0.6833871173774453
      ],
      "b_ci95": [
        0.5901158218109481,
        0.6307118190812498
      ],
      "paired_difference": 0.05073497046841691,
      "difference_ci95": [
        0.026233406414768172,
        0.07689057749460503
      ],
      "centered_bootstrap_p": 0.000999000999000999
    },
    {
      "subgroup": "no_reviewer_overlap_with_any_phase1",
      "clusters": 743,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.6696349197250117,
      "macro_f1_b": 0.613755770112728,
      "a_ci95": [
        0.6437949366845771,
        0.6955805468168994
      ],
      "b_ci95": [
        0.5908130946681006,
        0.6366206589130475
      ],
      "paired_difference": 0.055879149612283685,
      "difference_ci95": [
        0.029603842958265993,
        0.0843299790273472
      ],
      "centered_bootstrap_p": 0.000999000999000999
    },
    {
      "subgroup": "short_reviews",
      "clusters": 659,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.6863003435893461,
      "macro_f1_b": 0.6235957540802368,
      "a_ci95": [
        0.649277760249873,
        0.7217832933758735
      ],
      "b_ci95": [
        0.5875385179852953,
        0.6600618539025331
      ],
      "paired_difference": 0.06270458950910929,
      "difference_ci95": [
        0.024653067616879083,
        0.09884658051813103
      ],
      "centered_bootstrap_p": 0.002997002997002997
    },
    {
      "subgroup": "medium_reviews",
      "clusters": 725,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.6576626286347736,
      "macro_f1_b": 0.6065572113498381,
      "a_ci95": [
        0.631278294279586,
        0.6856870638346615
      ],
      "b_ci95": [
        0.58311570566087,
        0.630137899430779
      ],
      "paired_difference": 0.05110541728493556,
      "difference_ci95": [
        0.026012738287478795,
        0.08037893039610776
      ],
      "centered_bootstrap_p": 0.000999000999000999
    },
    {
      "subgroup": "long_reviews",
      "clusters": 359,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.593749839498951,
      "macro_f1_b": 0.552606667214329,
      "a_ci95": [
        0.5568009597351649,
        0.6340241581652395
      ],
      "b_ci95": [
        0.5215053299514841,
        0.5879336791775077
      ],
      "paired_difference": 0.04114317228462194,
      "difference_ci95": [
        0.004025303843733874,
        0.08155351721532869
      ],
      "centered_bootstrap_p": 0.03696303696303696
    },
    {
      "subgroup": "explicit_rating",
      "clusters": 123,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.46701493187061943,
      "macro_f1_b": 0.4625744625744626,
      "a_ci95": [
        0.3927208265621345,
        0.5374952430828315
      ],
      "b_ci95": [
        0.40703407245597617,
        0.5112059532102635
      ],
      "paired_difference": 0.004440469296156824,
      "difference_ci95": [
        -0.05156805841776137,
        0.0666896919667427
      ],
      "centered_bootstrap_p": 0.8801198801198801
    },
    {
      "subgroup": "no_explicit_rating",
      "clusters": 956,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.6675955084106852,
      "macro_f1_b": 0.6124334564897066,
      "a_ci95": [
        0.6480265985084592,
        0.6853331868731429
      ],
      "b_ci95": [
        0.5933608657106149,
        0.6308747175168284
      ],
      "paired_difference": 0.05516205192097856,
      "difference_ci95": [
        0.03292619042560199,
        0.07630122449003643
      ],
      "centered_bootstrap_p": 0.000999000999000999
    }
  ],
  "time_block_difference_ci95": [
    0.045640760505769595,
    0.059733633177955436
  ],
  "time_blocks": 4,
  "classwise_descriptive_risk": [
    {
      "requested_descriptive_coverage": 0.5,
      "true_star_proxy_class": 0,
      "class_reviews": 1071,
      "retained_reviews": 201,
      "class_coverage": 0.1876750700280112,
      "retained_error": 0.07960199004975124
    },
    {
      "requested_descriptive_coverage": 0.5,
      "true_star_proxy_class": 1,
      "class_reviews": 322,
      "retained_reviews": 44,
      "class_coverage": 0.13664596273291926,
      "retained_error": 1.0
    },
    {
      "requested_descriptive_coverage": 0.5,
      "true_star_proxy_class": 2,
      "class_reviews": 2606,
      "retained_reviews": 1755,
      "class_coverage": 0.6734458940905602,
      "retained_error": 0.002279202279202279
    },
    {
      "requested_descriptive_coverage": 0.8,
      "true_star_proxy_class": 0,
      "class_reviews": 1071,
      "retained_reviews": 729,
      "class_coverage": 0.680672268907563,
      "retained_error": 0.13991769547325103
    },
    {
      "requested_descriptive_coverage": 0.8,
      "true_star_proxy_class": 1,
      "class_reviews": 322,
      "retained_reviews": 177,
      "class_coverage": 0.5496894409937888,
      "retained_error": 0.8192090395480226
    },
    {
      "requested_descriptive_coverage": 0.8,
      "true_star_proxy_class": 2,
      "class_reviews": 2606,
      "retained_reviews": 2294,
      "class_coverage": 0.8802762854950115,
      "retained_error": 0.02702702702702703
    },
    {
      "requested_descriptive_coverage": 1.0,
      "true_star_proxy_class": 0,
      "class_reviews": 1071,
      "retained_reviews": 1071,
      "class_coverage": 1.0,
      "retained_error": 0.25583566760037346
    },
    {
      "requested_descriptive_coverage": 1.0,
      "true_star_proxy_class": 1,
      "class_reviews": 322,
      "retained_reviews": 322,
      "class_coverage": 1.0,
      "retained_error": 0.6956521739130435
    },
    {
      "requested_descriptive_coverage": 1.0,
      "true_star_proxy_class": 2,
      "class_reviews": 2606,
      "retained_reviews": 2606,
      "class_coverage": 1.0,
      "retained_error": 0.0844205679201842
    }
  ],
  "limitations": "Only four quarters; time-block interval is discrete and weakly identified. Subgroup intervals unadjusted exploratory. Descriptive rank-based coverage is not a threshold chosen for deployment. Same reviewer may visit multiple businesses, so restaurant disjointness does not imply reviewer disjointness."
}