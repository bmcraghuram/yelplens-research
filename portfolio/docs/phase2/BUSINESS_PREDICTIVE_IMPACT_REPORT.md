# Business Predictive Impact Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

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
