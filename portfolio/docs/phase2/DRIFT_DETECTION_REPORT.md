# Drift Detection Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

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
