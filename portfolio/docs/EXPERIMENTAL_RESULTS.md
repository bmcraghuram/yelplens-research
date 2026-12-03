# Executed experimental results

Complete source records: 6990280; eligible AZ restaurant reviews before quality: 267036; quality retained: 266383. Source dates: 2005-02-16 03:23:22 through 2022-01-19 19:48:45. Historical count agreement is not proof of original dataset byte identity.

Main retained 29992 reviews from 520 restaurants and 11 cities; requested30000. Date window2015-01-01 00:06:58 through2021-12-31 23:43:05. Selected-business eligible source pool44856; conditional review inclusion0.6688068485821295; business inclusion0.22463496817671283.

Main train2015–2018, development2019, calibration2020, final2021. Pilot train2015–2017, development2018, calibration2019, final2020. The reserved business hash group is excluded from fitting/tuning/calibration in every period. Temporal-protocol businesses are non-reserved; this does not imply every test restaurant was observed in training. Earlier reserved rows remain in the descriptive sample but are not predictive training data. Labels are noisy stars1–2/3/4–5 proxies; no star-derived predictor enters text-only sentiment models.

| Split | Reserved unseen group | n |
|---|---|---|
| calibration | False | 2727 |
| calibration | True | 617 |
| development | False | 3928 |
| development | True | 866 |
| test | False | 3003 |
| test | True | 814 |
| train | False | 14819 |
| train | True | 3218 |


| Model | Protocol | Test n | Macro-F1 | Restaurant95% CI | Accuracy | ECE |
|---|---|---|---|---|---|---|
| majority | temporal | 3003 | 0.2616 | [0.2515, 0.2704] | 0.6457 | 0.0097 |
| majority | unseen | 814 | 0.2656 | [0.2501, 0.2791] | 0.6622 | 0.0068 |
| vader | temporal | 3003 | 0.5262 | [0.5082, 0.544] | 0.7842 | not probabilistic |
| vader | unseen | 814 | 0.5360 | [0.5052, 0.5696] | 0.8034 | not probabilistic |
| word_logistic | temporal | 3003 | 0.7080 | [0.6854, 0.7301] | 0.8834 | 0.0120 |
| word_logistic | unseen | 814 | 0.7302 | [0.6822, 0.787] | 0.9005 | 0.0221 |
| word_svm | temporal | 3003 | 0.6773 | [0.6554, 0.702] | 0.8785 | 0.0078 |
| word_svm | unseen | 814 | 0.6900 | [0.6477, 0.737] | 0.8907 | 0.0184 |
| word_nb | temporal | 3003 | 0.6099 | [0.5955, 0.6242] | 0.8681 | 0.0117 |
| word_nb | unseen | 814 | 0.6033 | [0.5778, 0.6399] | 0.8747 | 0.0277 |
| char_logistic | temporal | 3003 | 0.6757 | [0.6525, 0.6979] | 0.8718 | 0.0162 |
| char_logistic | unseen | 814 | 0.7111 | [0.6647, 0.7613] | 0.8907 | 0.0205 |
| contextual_logistic | temporal | 3003 | 0.6704 | [0.6496, 0.692] | 0.8695 | 0.0087 |
| contextual_logistic | unseen | 814 | 0.6472 | [0.5982, 0.7139] | 0.8722 | 0.0148 |
| contextual_svm | temporal | 3003 | 0.6308 | [0.6103, 0.6521] | 0.8645 | 0.0173 |
| contextual_svm | unseen | 814 | 0.6337 | [0.5851, 0.6981] | 0.8649 | 0.0270 |
| contextual_mlp | temporal | 3003 | 0.6651 | [0.642, 0.6891] | 0.8595 | 0.0126 |
| contextual_mlp | unseen | 814 | 0.6609 | [0.6111, 0.7169] | 0.8661 | 0.0116 |
| fusion_logistic | temporal | 3003 | 0.7266 | [0.7032, 0.748] | 0.8934 | 0.0083 |
| fusion_logistic | unseen | 814 | 0.7349 | [0.6871, 0.7889] | 0.9005 | 0.0238 |


## Prespecified paired comparisons

| Protocol | Contrast | Absolute Δmacro-F1 | 95% CI | Holm p |
|---|---|---|---|---|
| temporal | word_logistic − majority | 0.4464 | [0.4234, 0.4687] | 0.005994 |
| temporal | contextual_logistic − word_logistic | -0.0376 | [-0.0612, -0.0114] | 0.02398 |
| temporal | fusion_logistic − word_logistic | 0.0186 | [0.003, 0.035] | 0.04396 |
| unseen | word_logistic − majority | 0.4647 | [0.4151, 0.521] | 0.005994 |
| unseen | contextual_logistic − word_logistic | -0.0831 | [-0.1229, -0.0415] | 0.005994 |
| unseen | fusion_logistic − word_logistic | 0.0047 | [-0.0335, 0.0378] | 0.7962 |


## Actual runtimes

| Stage | Status | Wall seconds | Sampled max RSS GB |
|---|---|---|---|
| full_source_stream | success | 107.625 | 0.069 |
| upstream_encoder_parity | success | 4.837 | 0.764 |
| pilot_embeddings | success | 237.695 | 0.723 |
| pilot_word_logistic_selection | success | 0.309 | 0.588 |
| pilot_word_svm_selection | success | 0.067 | 0.58 |
| pilot_word_nb_selection | success | 0.014 | 0.58 |
| pilot_char_logistic_selection | success | 0.745 | 0.597 |
| pilot_contextual_logistic_selection | success | 0.085 | 0.576 |
| pilot_contextual_svm_selection | success | 0.277 | 0.591 |
| pilot_contextual_mlp_selection | success | 0.666 | 0.58 |
| pilot_fusion_logistic_selection | success | 0.6 | 0.592 |
| pilot_lda_topics | success | 7.534 | 0.58 |
| pilot_nmf_topics | success | 0.573 | 0.579 |
| pilot_contextual_ctfidf_topics | success | 0.323 | 0.58 |
| pilot_drift | success | 2.581 | 0.58 |
| pilot_adaptation | success | 0.917 | 0.58 |
| pilot_business_backtest | success | 0.002 | 0.581 |
| pilot_complete | success | 279.738 | 0.727 |
| pilot_sensitivity | success | 3.328 | 0.241 |
| pilot_uncertainty | success | 0.11 | 0.222 |
| pilot_statistical_intervals | success | 0.63 | 0.265 |
| pilot_failure_audit | success | 0.004 | 0.268 |
| main_embeddings | success | 1051.838 | 1.007 |
| main_word_logistic_selection | success | 4.139 | 0.901 |
| main_word_svm_selection | success | 1.197 | 0.936 |
| main_word_nb_selection | success | 0.074 | 0.88 |
| main_char_logistic_selection | success | 12.518 | 0.985 |
| main_contextual_logistic_selection | success | 1.328 | 0.92 |
| main_contextual_svm_selection | success | 7.165 | 1.056 |
| main_contextual_mlp_selection | success | 52.917 | 0.919 |
| main_fusion_logistic_selection | success | 12.383 | 0.967 |
| main_lda_topics | success | 97.178 | 0.992 |
| main_nmf_topics | success | 5.286 | 0.966 |
| main_contextual_ctfidf_topics | success | 0.966 | 0.983 |
| main_drift | success | 16.944 | 0.937 |
| main_adaptation | success | 2.215 | 0.945 |
| main_business_backtest | success | 0.151 | 0.933 |
| main_sensitivity | success | 183.744 | 1.225 |
| main_uncertainty | success | 1.122 | 0.999 |
| main_complete | success | 1688.073 | 1.225 |
| main_uncertainty | success | 0.86 | 0.318 |
| main_business_backtest | success | 0.133 | 0.341 |
| main_statistical_intervals | success | 1.056 | 0.513 |
| main_failure_audit | success | 0.007 | 0.427 |
| main_drift_season_composition | success | 10.157 | 0.461 |
| main_topic_cluster_bootstrap | success | 19.976 | 0.47 |
| main_adaptation | success | 1.883 | 0.462 |


Pilot and main are separate artifacts; no pilot or fixture metric is substituted for a main result.
