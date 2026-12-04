# Unpublished manuscript draft: temporal sentiment reliability across compact encoder families

Unpublished, AI-assisted research extension. This report contains data-derived evidence and stays local pending applicable sharing permission.

## Abstract

This extension tests whether bounded encoder adaptation generalizes across pretrained representations, whether difficult three-star rating proxies can be recognized more reliably, whether full BERTopic yields stable usable topics, and whether selective prediction reduces error under restaurant shift. Actual CPU experiments reuse the historical main cohort rather than rebuilding the research. The new restaurant-disjoint evaluation contains 1065 reviews from 343 restaurants, below the planned minimum of 3000; all new replication findings are exploratory. No pandemic causality, algorithm novelty or deployed commercial benefit is asserted.

## Motivation and related work

Restaurant review models face changes in vocabulary, restaurant composition, rating prevalence and customer concerns. Predictive performance, covariate shift, topic prevalence and semantic meaning are distinct quantities. Established lexical classifiers, sentence encoders, BERTopic, calibration and selective prediction provide the methodological context. Verified earlier references remain in `references.bib`; official model revisions and usage requirements are recorded in `configs/phase3_models.yaml`. Three-star ratings are noisy mixed/neutral proxies, not expert sentiment labels. No human validation is claimed.

## Data, protocol and chronology

The historical main cohort and Phase 2 confirmation remain preserved and previously inspected. Source eligibility and historical cohort totals are independently audited in `historical_audit.json`. Training uses 2015–2018, development uses 2019, calibration uses 2020, and inspected temporal and new restaurant evaluations use 2021. The new cohort dates are 2021-01-01 00:57:18 through 2021-12-31 19:28:16. Prior restaurants, review IDs, exact text hashes and screened near-duplicate components were excluded. The cohort is a same-era restaurant replication, not evidence about a new future era.

The prospective protocol and operational adaptation addendum were frozen before first new-cohort scoring. Model parameters, prediction files and calibration rules were hashed in `selection_freeze.json` before labels were opened. The later historical evaluation was not used to select new encoders or thresholds. Development selection and calibration separation are documented in source and artifact timestamps; no timestamp log can prove the absence of every possible manual inspection.

## Methods

The newly evaluated class counts are `{'0': 437, '1': 86, '2': 542}`. The small three-star proxy count particularly limits minority-class inference.

MiniLM, E5-small and BGE-small use immutable official snapshots, model-specific input prefixes and pooling, normalized 384-dimensional embeddings and a 128-token cross-encoder limit. The separate minority-class experiment reuses 256-token MiniLM features. These experiments must not be treated as an identical representation comparison. Frozen heads include logistic regression, Linear SVM, a small MLP and lexical-contextual fusion. Controlled final-block adaptation compares frozen linear initialization, head-only optimization, partial adaptation and rank-four query/value LoRA, with nested 1,000/3,000 samples and seeds 21, 42 and 123. Original MiniLM trials are reused only after exact development metric parity checks. Bounded epochs and early stopping do not establish full convergence.

Calibration temperatures and abstention cutoffs use the dedicated 2020 calibration subset. The primary selective operating rule is selected before scoring. Per-class rejection is reported, because lower overall risk can conceal disproportionate rejection of the mixed/neutral proxy class. Prototype confidence uses a documented unadapted embedding space shared across adaptation methods.

Actual BERTopic uses UMAP, external HDBSCAN and class-based TF-IDF. LDA, NMF, contextual K-means/c-TF-IDF and PCA/sklearn-HDBSCAN remain explicit alternatives. Density methods choose their own topic count. Seed and restaurant-bootstrap sensitivity, coverage, outliers, diversity and coherence are proxy evaluations; none establishes human interpretability. PCA/sklearn-HDBSCAN has no supported out-of-sample assignment and is unavailable for that metric.

## Cross-encoder and adaptation results

The following rows are seed means on the same newly scored restaurant cohort. Individual predictions and seed results remain locally available. Seed standard deviations are not sampling confidence intervals.

| encoder | experiment | variant | n | restaurants | seeds | mean_macro_f1 | seed_sd_macro_f1 | balanced_accuracy |
|---|---|---|---|---|---|---|---|---|
| bge | adapted | bge_frozen_1000 | 1065 | 343 | 3 | 0.690276 | 0.000000 | 0.681957 |
| bge | adapted | bge_frozen_3000 | 1065 | 343 | 3 | 0.712894 | 0.000000 | 0.701913 |
| bge | adapted | bge_head_only_1000 | 1065 | 343 | 3 | 0.690276 | 0.000000 | 0.681957 |
| bge | adapted | bge_head_only_3000 | 1065 | 343 | 3 | 0.712894 | 0.000000 | 0.701913 |
| bge | adapted | bge_lora_1000 | 1065 | 343 | 3 | 0.690276 | 0.000000 | 0.681957 |
| bge | adapted | bge_lora_3000 | 1065 | 343 | 3 | 0.712894 | 0.000000 | 0.701913 |
| bge | adapted | bge_partial_1000 | 1065 | 343 | 3 | 0.706634 | 0.014691 | 0.699230 |
| bge | adapted | bge_partial_3000 | 1065 | 343 | 3 | 0.719754 | 0.006428 | 0.708009 |
| bge | frozen | bge_fusion_1000 | 1065 | 343 | 3 | 0.667524 | 0.000000 | 0.666710 |
| bge | frozen | bge_fusion_3000 | 1065 | 343 | 3 | 0.709271 | 0.000000 | 0.699773 |
| bge | frozen | bge_linear_1000 | 1065 | 343 | 3 | 0.690934 | 0.000000 | 0.682572 |
| bge | frozen | bge_linear_3000 | 1065 | 343 | 3 | 0.712894 | 0.000000 | 0.701913 |
| bge | frozen | bge_mlp_1000 | 1065 | 343 | 3 | 0.714064 | 0.014348 | 0.706231 |
| bge | frozen | bge_mlp_3000 | 1065 | 343 | 3 | 0.730488 | 0.014506 | 0.721800 |
| bge | frozen | bge_svm_1000 | 1065 | 343 | 3 | 0.663571 | 0.000000 | 0.663931 |
| bge | frozen | bge_svm_3000 | 1065 | 343 | 3 | 0.707755 | 0.000000 | 0.697670 |
| e5 | adapted | e5_frozen_1000 | 1065 | 343 | 3 | 0.696558 | 0.000000 | 0.687344 |
| e5 | adapted | e5_frozen_3000 | 1065 | 343 | 3 | 0.727247 | 0.000000 | 0.710576 |
| e5 | adapted | e5_head_only_1000 | 1065 | 343 | 3 | 0.696558 | 0.000000 | 0.687344 |
| e5 | adapted | e5_head_only_3000 | 1065 | 343 | 3 | 0.724880 | 0.003027 | 0.709284 |
| e5 | adapted | e5_lora_1000 | 1065 | 343 | 3 | 0.729780 | 0.001561 | 0.716926 |
| e5 | adapted | e5_lora_3000 | 1065 | 343 | 3 | 0.729239 | 0.002132 | 0.717411 |
| e5 | adapted | e5_partial_1000 | 1065 | 343 | 3 | 0.732847 | 0.005251 | 0.720929 |
| e5 | adapted | e5_partial_3000 | 1065 | 343 | 3 | 0.743670 | 0.010422 | 0.734134 |
| e5 | frozen | e5_fusion_1000 | 1065 | 343 | 3 | 0.667223 | 0.000000 | 0.670252 |
| e5 | frozen | e5_fusion_3000 | 1065 | 343 | 3 | 0.684050 | 0.000000 | 0.682176 |
| e5 | frozen | e5_linear_1000 | 1065 | 343 | 3 | 0.696558 | 0.000000 | 0.687344 |
| e5 | frozen | e5_linear_3000 | 1065 | 343 | 3 | 0.726627 | 0.000000 | 0.710576 |
| e5 | frozen | e5_mlp_1000 | 1065 | 343 | 3 | 0.689761 | 0.065687 | 0.690373 |
| e5 | frozen | e5_mlp_3000 | 1065 | 343 | 3 | 0.730178 | 0.005819 | 0.719126 |
| e5 | frozen | e5_svm_1000 | 1065 | 343 | 3 | 0.674095 | 0.000000 | 0.672493 |
| e5 | frozen | e5_svm_3000 | 1065 | 343 | 3 | 0.710509 | 0.000000 | 0.696807 |
| lexical | legacy_reference | legacy_char_logistic | 1065 | 343 | 1 | 0.679516 | nan | 0.670982 |
| lexical | legacy_reference | legacy_vader | 1065 | 343 | 1 | 0.540971 | nan | 0.544847 |
| lexical | legacy_reference | legacy_word_logistic | 1065 | 343 | 1 | 0.671839 | nan | 0.666958 |
| lexical | legacy_reference | legacy_word_svm | 1065 | 343 | 1 | 0.654857 | nan | 0.655307 |
| minilm | adapted | minilm_frozen_1000 | 1065 | 343 | 3 | 0.609713 | 0.000000 | 0.613430 |
| minilm | adapted | minilm_frozen_3000 | 1065 | 343 | 3 | 0.612101 | 0.000000 | 0.619322 |
| minilm | adapted | minilm_head_only_1000 | 1065 | 343 | 3 | 0.609441 | 0.000471 | 0.613175 |
| minilm | adapted | minilm_head_only_3000 | 1065 | 343 | 3 | 0.612101 | 0.000000 | 0.619322 |
| minilm | adapted | minilm_lora_1000 | 1065 | 343 | 3 | 0.609285 | 0.000755 | 0.613668 |
| minilm | adapted | minilm_lora_3000 | 1065 | 343 | 3 | 0.612101 | 0.000000 | 0.619322 |
| minilm | adapted | minilm_partial_1000 | 1065 | 343 | 3 | 0.625251 | 0.013701 | 0.625379 |
| minilm | adapted | minilm_partial_3000 | 1065 | 343 | 3 | 0.628266 | 0.001368 | 0.630589 |
| minilm | frozen | minilm_fusion_1000 | 1065 | 343 | 3 | 0.621583 | 0.000000 | 0.622988 |
| minilm | frozen | minilm_fusion_3000 | 1065 | 343 | 3 | 0.635373 | 0.000000 | 0.638392 |
| minilm | frozen | minilm_linear_1000 | 1065 | 343 | 3 | 0.609713 | 0.000000 | 0.613430 |
| minilm | frozen | minilm_linear_3000 | 1065 | 343 | 3 | 0.612101 | 0.000000 | 0.619322 |
| minilm | frozen | minilm_mlp_1000 | 1065 | 343 | 3 | 0.624676 | 0.007562 | 0.622788 |
| minilm | frozen | minilm_mlp_3000 | 1065 | 343 | 3 | 0.619963 | 0.007461 | 0.622799 |
| minilm | frozen | minilm_svm_1000 | 1065 | 343 | 3 | 0.573633 | 0.000000 | 0.592424 |
| minilm | frozen | minilm_svm_3000 | 1065 | 343 | 3 | 0.600991 | 0.000000 | 0.613734 |
| minilm | neutral256 | balanced_batches_1000 | 1065 | 343 | 3 | 0.633753 | 0.003480 | 0.637127 |
| minilm | neutral256 | balanced_batches_3000 | 1065 | 343 | 3 | 0.638842 | 0.003893 | 0.640925 |
| minilm | neutral256 | focal_loss_1000 | 1065 | 343 | 3 | 0.640123 | 0.004380 | 0.637418 |
| minilm | neutral256 | focal_loss_3000 | 1065 | 343 | 3 | 0.648581 | 0.006047 | 0.645286 |
| minilm | neutral256 | lexical_contextual_fusion_1000 | 1065 | 343 | 3 | 0.622674 | 0.000000 | 0.626297 |
| minilm | neutral256 | lexical_contextual_fusion_3000 | 1065 | 343 | 3 | 0.646906 | 0.000000 | 0.647311 |
| minilm | neutral256 | ordinal_logistic_1000 | 1065 | 343 | 3 | 0.619482 | 0.000000 | 0.620233 |
| minilm | neutral256 | ordinal_logistic_3000 | 1065 | 343 | 3 | 0.630112 | 0.000000 | 0.631970 |
| minilm | neutral256 | ordinary_logistic_1000 | 1065 | 343 | 3 | 0.613062 | 0.000000 | 0.617096 |
| minilm | neutral256 | ordinary_logistic_3000 | 1065 | 343 | 3 | 0.634665 | 0.000000 | 0.636399 |
| minilm | neutral256 | ordinary_mlp_1000 | 1065 | 343 | 3 | 0.639664 | 0.003701 | 0.635784 |
| minilm | neutral256 | ordinary_mlp_3000 | 1065 | 343 | 3 | 0.642699 | 0.004952 | 0.640756 |
| minilm | neutral256 | weighted_cross_entropy_1000 | 1065 | 343 | 3 | 0.635884 | 0.004427 | 0.639045 |
| minilm | neutral256 | weighted_cross_entropy_3000 | 1065 | 343 | 3 | 0.655930 | 0.005274 | 0.664975 |
| minilm | neutral256 | weighted_logistic_1000 | 1065 | 343 | 3 | 0.628119 | 0.000000 | 0.633167 |
| minilm | neutral256 | weighted_logistic_3000 | 1065 | 343 | 3 | 0.639345 | 0.000000 | 0.648561 |

## Primary statistical comparisons

Paired restaurant-cluster resampling shares each draw across both models and all fixed seeds. Approximately 1,000 draws produce conditional intervals. Repeated seed predictions are not independent reviews. Five primary comparisons use Holm multiplicity correction. Practical thresholds are prespecified, and absence of a positive result is retained.

| question | encoder | mean_macro_f1_difference | macro_difference_ci95 | mean_class_f1_difference | class_difference_ci95 | mean_full_minus_selective_error | error_reduction_ci95 | mean_coverage | holm_p |
|---|---|---|---|---|---|---|---|---|---|
| RQ1 | minilm | 0.016165 | [-0.0009225405980677751, 0.037422647609733885] | [0.0071478342650177495, 0.030467922421177074, 0.010880182460655474] | [[-0.0026576667936711483, 0.017577815868165828], [-0.01688525109455156, 0.08769585925721121], [0.002185558933643095, 0.020865142651255688]] | Unavailable | Unavailable | Unavailable | 0.303696 |
| RQ1 | e5 | 0.016423 | [-0.005536657280388245, 0.03976427644756182] | [-0.006126952952023257, 0.049276673520781966, 0.0061201431510664595] | [[-0.013191222693547488, 0.0007626027000534271], [-0.009949333281136317, 0.11388733277685321], [-0.0025947525935202235, 0.01503482467849634]] | Unavailable | Unavailable | Unavailable | 0.317682 |
| RQ1 | bge | 0.006860 | [-0.007153877623331787, 0.02280521419477814] | [-0.006248999010524152, 0.027784252387086223, -0.0009551187889431286] | [[-0.010977041846787024, -0.0018053007994388484], [-0.011164795488087709, 0.07372426444456949], [-0.004568039667072656, 0.0028849803301415197]] | Unavailable | Unavailable | Unavailable | 0.368631 |
| RQ2 | Unavailable | 0.013917 | [-0.004786373505214416, 0.03427517440663508] | [-0.005337339518164026, 0.050184166027899074, -0.0030967601073441284] | [[-0.01551354092650631, 0.0043395161146122605], [-0.0028556603854971233, 0.10689312117409619], [-0.010831775529219857, 0.005572515674315154]] | Unavailable | Unavailable | Unavailable | 0.303696 |
| RQ4 | Unavailable | Unavailable | Unavailable | Unavailable | Unavailable | 0.064291 | [0.05219984432221731, 0.07829182320426616] | 0.830047 | 0.004995 |

## Hypothesis status

| question | encoder | status | practical_criteria_met | proxy_criteria_met |
|---|---|---|---|---|
| RQ1 | minilm | unsupported_or_inconclusive | False | Unavailable |
| RQ1 | e5 | unsupported_or_inconclusive | False | Unavailable |
| RQ1 | bge | unsupported_or_inconclusive | False | Unavailable |
| RQ2 | Unavailable | unsupported_or_inconclusive | False | Unavailable |
| RQ4 | Unavailable | exploratory support | True | Unavailable |
| RQ1_cross_family_generalization | Unavailable | not established across two families | Unavailable | Unavailable |
| RQ3 | Unavailable | proxy criteria met; human interpretability unvalidated | Unavailable | True |

## Minority-class investigation and error analysis

Ordinary/weighted objectives, focal loss, balanced batches, ordinal logistic regression and feature fusion were selected on development data with macro-F1 and other-class guardrails. Improvements against a linear baseline do not isolate focal loss from architecture. The same-architecture MLP contrast is reported separately in `final_assessment.json`. Three-star ambiguity, mixed sentiment and rating-text disagreement require real human annotations. The existing local blinded annotation framework is preserved for two independent annotators; agreement is unavailable until actual independent records exist.

## Topic and temporal findings

Full BERTopic used encoder `e5` on 3000 training and 450 development reviews. Selected parameters are `{'neighbors': 10, 'min_cluster': 50}`. Topic words and all quality measures are in `full_topic_benchmark.json`. The earlier high-outlier density finding used a different sample/sequence length and is not an identical-data comparison. Period discovery uses 445 matched reviews per year, 96 persistent restaurants for sensitivity analysis, a shared retrospective vocabulary and rejection threshold 0.900000. Rejected matches and split/merge candidate edges are not proof of new real-world concerns. Composition- and season-adjusted fixed-reference prevalence accompanies natural prevalence.

## Reliability

Final risk-coverage curves and classwise accepted counts are in `final_reliability.json`. Cutoffs come from calibration data, not new test labels. Test-set coverage at a risk target is descriptive curve information, not an operational threshold selected on test data. Pre-shift calibration is not assumed to transfer under restaurant or temporal shift.

## Targeted business-impact sensitivity

Strongest-development encoder/head selection is `e5/mlp`. The study reuses historical rating baselines and fixed ridge settings, adds pre-calibration sentiment, topic-negative interactions and sparse-observation shrinkage, and evaluates future calendar quarters. Only historically eligible restaurants receive an issued prediction. Missing future outcomes remain explicit and do not retroactively replace unresolved alerts.

| horizon | model | eligible_rows | evaluated_rows | restaurants | mae | rmse | alert_precision |
|---|---|---|---|---|---|---|---|
| 1 | strong_history | 254 | 248 | 110 | 0.150277 | 0.209047 | 0.710526 |
| 1 | encoder_sentiment | 254 | 248 | 110 | 0.151030 | 0.209479 | 0.789474 |
| 1 | encoder_topic_negative | 254 | 248 | 110 | 0.151077 | 0.210082 | 0.736842 |
| 1 | encoder_compact_nlp | 254 | 248 | 110 | 0.151072 | 0.210172 | 0.763158 |
| 2 | strong_history | 197 | 195 | 102 | 0.107872 | 0.148722 | 0.758621 |
| 2 | encoder_sentiment | 197 | 195 | 102 | 0.107619 | 0.148684 | 0.793103 |
| 2 | encoder_topic_negative | 197 | 195 | 102 | 0.108910 | 0.150320 | 0.758621 |
| 2 | encoder_compact_nlp | 197 | 195 | 102 | 0.108557 | 0.149931 | 0.758621 |

Primary relative MAE reduction is -0.005294; the prespecified business success criterion was False. Signed paired effects and restaurant-cluster intervals are in `business_encoder_sensitivity.json`. Other support/horizon settings are exploratory sensitivity analyses and must not replace the primary result after inspection. Sparse outcomes and redundancy with prior ratings are plausible limitations, not experimentally proven explanations. No revenue, loyalty or actual cost reduction is measured.

## Independent verification and software validation

Business outcomes are computed from the sampled main-cohort reviews, not all source reviews or all customer visits. Sampling noise and future-conditioned original cohort construction limit population-level generalization even when forecast eligibility itself uses only past information. Improved latent features do not remove missing outcomes or sparse restaurant-quarter labels.

The independent program recomputed 484 model/cohort metric rows and 5 primary uncertainty intervals from saved predictions. It checked membership, chronology, model/prediction hashes and future outcome construction. 287 earlier files remain byte-identical. Exact software, reconstruction and browser outcomes are recorded separately under `runs/phase3`; missing evidence is not counted as a pass.

## Limitations, ethics and sharing

The new cohort is below planned size and belongs to the previously studied 2021 era. Conditional intervals do not include model-selection uncertainty; only a few temporal periods and bootstrap topic refits are available. Reviewer overlap can remain despite restaurant isolation. Pretrained corpus overlap cannot be ruled out. Truncation and rating noise limit sentiment interpretation. Topic names are AI/researcher-assisted interpretations rather than expert annotations. Computational costs are shared-laptop observations, not isolated hardware benchmarks. Original negative business and inconclusive drift-triggered update findings remain preserved. Covariate drift is not proof of concept drift.

The applicable Yelp agreement and academic exception require scope-specific review. Owner authorization alone does not establish rights-holder permission. New empirical reports, figures, executed outputs, predictions, review text, identifiers, learned artifacts and model caches remain local. Previously uploaded portfolio paths are listed in the local sharing audit for remediation review; no history is rewritten or evidence deleted without authorization.

## Contributions and reproducibility

The owner supplied the original academic project, authorized local data and ran the separate environment/model setup. AI assistance implemented and ran this extension, analysis, tests and draft documentation. The applicant must personally inspect results, understand limitations and verify each contribution before claiming authorship. The manuscript is unpublished and has not been peer reviewed. Exact environments, revisions, seeds, checkpoints, predictions, hashes, source and Windows reconstruction commands support independent inspection.

## Conclusion

The hypothesis table records what the executed evidence supports and what remains unsupported or inconclusive. Positive results are not a requirement for a credible research portfolio. Further model searching is outside this final targeted iteration. Actual independent human validation and sharing-permission review remain owner tasks.

