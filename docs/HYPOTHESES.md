# Prespecified hypotheses and decision rules

Status: drafted before new real-data model results; not registered with an external registry. Source coverage and upstream parity were established before actual main evaluation. The criteria below preserve the prospective hypotheses; their original "Untested" column describes the pre-execution state, not current empirical status. Actual decisions and uncertainty are reported locally in STATISTICAL_ANALYSIS.md. Criteria were not rewritten after seeing results.

|Hypothesis|Endpoint and success rule|Current status|
|---|---|---|
|H1 temporal degradation|Fixed lexical model final macro-F1 lower than development; report absolute change and dependence-aware uncertainty with composition controls|Untested; cross-period matched comparison still needed|
|H2 contextual robustness (primary)|MiniLM-Logistic minus TF-IDF-Logistic final macro-F1 >=.02 and95% paired restaurant-cluster CI above0; report seen and unseen separately|Untested|
|H3 stable topic change|Aligned topic prevalence differences survive seed/bootstrap and season/composition sensitivity; Holm-adjust exploratory topic family|Untested; bootstrap/composition implementation incomplete|
|H4 selective reliability|At calibration-target80% coverage, final selective error is lower than full coverage; achieved coverage and class-specific risk reported with paired uncertainty|Untested; classwise uncertainty incomplete|
|H5 updating|Drift policy future macro-F1 higher than periodic under matched realized labels/updates, without material worst-quarter or calibration harm|Untested; realized-cost matching incomplete|
|H6 incremental business value|NLP+uncertainty MAE at least.01 below history-only and paired business-cluster CI favors it|Untested|

Report negative or inconclusive results without rewriting these thresholds. One1000-replicate paired restaurant bootstrap is the basic interval procedure; repeated model seeds describe model variability and are never independent test observations. Holm correction is used for reported secondary contrasts; future additional comparisons require an explicit family definition. Small cluster/time-block counts limit inference. Do not infer significance from non-overlap of separate intervals. Label post-freeze additions exploratory in an amendment log.
