# Frozen prospective protocol

```yaml
version: 1
parent_release: 0e2fe53a5ae63ca4cc6b658c00bb6227ebaaca88
status: prospective_before_phase3_confirmation_performance
threads: 2
memory_budget_gib: 3
seeds: [21, 42, 123]
bootstrap_replicates: 1000
new_confirmation:
  target: 4000
  minimum_target: 3000
  year: 2021
  salt: phase3-disjoint-confirmation-v1
  exclude_businesses: all actual prior cohorts plus original600 business selection
  seal: labels and stars stored separately; no evaluation until selection hash is frozen
  fallback: if insufficient new businesses/reviews, report retrospective exploratory evaluation
models:
  required: [sentence-transformers/all-MiniLM-L6-v2, intfloat/e5-small-v2, BAAI/bge-small-en-v1.5]
  optional: none unless access and development CPU profiling justify one
  max_length: 128
  frozen_head_main_max_length: 256
  batch_size: 16
  pilot_reviews: 1000
  nested_training: [1000, 3000]
  full_training: reuse original14819 training reviews only if CPU pilot supports
chronology:
  train: 2015-01-01 through2018-12-31
  development: 2019
  calibration: 2020
  previously_inspected_evaluation: 2021 main and phase2 confirmation, exploratory only
  model_selection: development only; choose methods by mean across seeds, not the best seed
primary_questions:
  RQ1:
    endpoint: family-specific partial minus frozen macroF1 on the same new restaurants
    practical_difference: 0.02
    support: positive clusterCI and difference>=0.02 in at least two available encoder families
    blocker_rule: cannot establish cross-family replication using MiniLM alone
  RQ2:
    endpoint: three-star proxy F1 of development-selected method minus ordinary frozen Logistic
    practical_class1_difference: 0.03
    maximum_macro_f1_loss: 0.01
    maximum_other_class_f1_loss: 0.02
    support: class1 clusterCI lower>0 plus all practical constraints
  RQ3:
    endpoint: BERTopic assignment coverage and stability on development-selected topic parameters
    coverage_target: 0.50
    reference_outlier_rate: preserve prior density baseline rather than treating it as unseen
    support: improved coverage with diversity>=0.5 and matched semantic seed stability>=0.7
    caveat: interpretability remains unvalidated without actual human ratings
  RQ4:
    endpoint: calibrated selective error relative to full coverage
    coverage_target: 0.80
    minimum_true_class1_coverage: 0.50
    practical_error_reduction: 0.02
    thresholds: calibration data only; never new confirmation outcomes
neutral:
  frozen_methods: [ordinary_logistic, weighted_logistic, ordinary_mlp, weighted_cross_entropy, focal_loss, balanced_batches, ordinal_logistic, lexical_contextual_fusion]
  contextual_features: reuse main cached256 MiniLM; new encoder features only if available
  mlp_hidden: 64
  max_epochs: 50
  early_stopping_patience: 5
  focal_gamma: 2.0
  training_weights: inverse training class frequency; validation and prevalence remain natural
  adaptation: reuse existing unweighted MiniLM trials; bounded weighted/focal partial adaptation only if profiled CPU supports
  comparisons: matched data and features within each length; never mix128 and256 representations silently
uncertainty:
  methods: [maximum_probability, entropy, top_two_margin, class_prototype_distance]
  calibration: temperature scaling on dedicated2020 calibration examples
  threshold: fixed calibration80percent coverage, with class1-coverage constraint checked there
  reporting: overall and classwise coverage/error; no final-cohort threshold adjustment
topics:
  max_training_reviews: 3000
  seeds: [21, 42, 123]
  bootstrap_refits: 5
  development_parameters: {n_neighbors: [10, 30], min_cluster_size: [20, 50], min_samples: [5]}
  choose: development coverage/stability/diversity criteria; no final-cohort topic tuning
  temporal: retrospective fixed-reference and period-specific models with rejected Hungarian matching
business:
  scope: bounded exploratory sensitivity; reuse saved Phase2 panel and forecasts
  main_features: improved raw sentiment probabilities, topic-negative interactions, shrinkage
  development_outcome_year: 2020
  evaluation_outcome_year: 2021
  min_origin_support: [3, 5, 10]
  primary_support: 5
  learners: ridge only
  ridge_alpha: [10, 100]
  shrinkage_pseudocount: [5, 20]
  horizons: next quarter primary; two-quarter aggregation exploratory if coverage supports
  eligibility: historical only; no future-availability alert selection
  success: ">=5percent relativeMAE improvement and clusterCI upper<0 vs strongest historical model"
statistics:
  paired: identical reviews or business-quarter outcomes
  dependence: restaurant cluster; four-quarter block sensitivity is exploratory and weakly powered
  multiplicity: Holm across available primary contrasts; exploratory subgroup intervals labeled unadjusted
  seeds: paired seed mean with separate seed spread; never independent review replicates
sharing:
  new_empirical_artifacts: local only until applicable permission is established
  existing_remote_artifacts: audit exact paths and recommend remediation; no deletion/history rewrite
  publish: permitted code, protocol, tests and methodology-only faculty summary

```

```json
{
  "utc": "2026-12-04T00:02:33.710720+00:00",
  "protocol_sha256": "cbfb0801df53bad0ceab74c3ea1c8bcfd86cb73e597bec9e9b965e1097c4cca2",
  "parent_release": "0e2fe53a5ae63ca4cc6b658c00bb6227ebaaca88",
  "main_cohort_sha256": "f37a62112cd4e142478cc7334608b6a7d76b64277c5b5b435e4a294fa321df9f",
  "phase2_confirmation_sha256": "fb715216553a12a6fca0528a91a76a38529ecd8470ef41e8c4eb003194220a88",
  "phase3_evaluation_observed": false
}
```
