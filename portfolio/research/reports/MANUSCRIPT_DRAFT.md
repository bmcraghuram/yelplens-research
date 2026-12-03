# YelpLens: executed research report — unpublished

## 1. Abstract

This unpublished, AI-assisted extension evaluates CPU-bounded temporal sentiment reliability, common-reference topics, uncertainty and future review outcomes. Main retained 29992 reviews from 520 restaurants and 11 cities; requested30000. Date window2015-01-01 00:06:58 through2021-12-31 23:43:05. Selected-business eligible source pool44856; conditional review inclusion0.6688068485821295; business inclusion0.22463496817671283. {'H2': 'not supported under the prespecified .02/positive-interval rule', 'H1': 'not established by the temporal interval; composition/time sensitivity still matters', 'H3': 'exploratory topic evidence; semantic correctness and human validation unresolved', 'H4': 'overall selective error reduction observed; strong class-conditional failure prevents a uniform reliability claim', 'H5': 'not supported: fixed drift policy never triggered; at its realized zero-label budget it equals frozen prediction. Periodic updates consume additional labels and are not a matched-realized-cost superiority comparison.', 'H6': 'not supported under the prespecified .01-MAE/negative-interval rule'}

## 2. Introduction

An ASU MS team project examined restaurant sentiment/topics and platform engagement around COVID-related periods. Its exact original is preserved locally; this extension is subsequent work. No algorithmic novelty is asserted.

## 3. Research motivation

Random review splits can obscure temporal and restaurant-distribution changes. Reliable probabilities and ordinary rating-history controls matter alongside classification accuracy.

## 4. Related work

Verified primary citations are in LITERATURE_REVIEW.md and references.bib, including VADER, LDA, NMF, BERT, Sentence-BERT, calibration, selective prediction, kernel drift and cluster dependence. The review is focused rather than exhaustive.

## 5. Research questions

| Prespecified question/hypothesis | Observed status |
|---|---|
| H2 | not supported under the prespecified .02/positive-interval rule |
| H1 | not established by the temporal interval; composition/time sensitivity still matters |
| H3 | exploratory topic evidence; semantic correctness and human validation unresolved |
| H4 | overall selective error reduction observed; strong class-conditional failure prevents a uniform reliability claim |
| H5 | not supported: fixed drift policy never triggered; at its realized zero-label budget it equals frozen prediction. Periodic updates consume additional labels and are not a matched-realized-cost superiority comparison. |
| H6 | not supported under the prespecified .01-MAE/negative-interval rule |


## 6. Hypotheses

H1 degradation; H2 contextual primary improvement>=.02 with positive cluster interval; H3 stable topic changes; H4 lower error under calibration-selected abstention; H5 drift updating under cost controls; H6 NLP MAE improvement>=.01 with negative cluster interval. Protocol/source hashes were frozen before real main performance.

## 7. Dataset

Complete source records: 6990280; eligible AZ restaurant reviews before quality: 267036; quality retained: 266383. Source dates: 2005-02-16 03:23:22 through 2022-01-19 19:48:45. Historical count agreement is not proof of original dataset byte identity.

Main retained 29992 reviews from 520 restaurants and 11 cities; requested30000. Date window2015-01-01 00:06:58 through2021-12-31 23:43:05. Selected-business eligible source pool44856; conditional review inclusion0.6688068485821295; business inclusion0.22463496817671283.

## 8. Sampling strategy

Exact AZ restaurant category-token filter, full-stream eligible quality extraction, hash-selected600 businesses and review selection across the entire window. All exclusions and conditional inclusion rates are saved. The resulting sample is natural-class, not balanced for prevalence.

## 9. Experimental design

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


## 10. Methodology

Train-only word/character TF-IDF; small development grids; dedicated-period calibration; frozen compact contextual embeddings with cached text/model hashes. Minimal CPU inference passed14-fixture upstream tokenizer/vector parity with maximum difference 1.4621764421463013e-07. Independent PyTorch layer-equation QA also passed.

## 11. Baseline comparisons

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


## 12. Advanced model comparisons

Frozen MiniLM+Logistic/SVM/64-unit MLP and lexical-contextual fusion use the same frozen cohorts. Per-model selection/inference times are in EXPERIMENTAL_RESULTS.md and saved timings. No transformer fine-tuning or compact sentiment-transfer baseline was executed.

## 13. Topic evolution

| Method | Development UMass | Top10 diversity | Assignment coverage | Outlier rate |
|---|---|---|---|---|
| lda | -1.826 | 0.7 | 1.0 | 0.0 |
| nmf | -1.9374 | 0.8375 | 0.9999666577754067 | 0.0 |
| contextual_ctfidf | -1.688 | 0.5875 | 1.0 | 0.0 |


Common training-reference topics are assigned forward; three seeds are aligned by Hungarian cosine matching. Bounded10-replicate restaurant-bootstrap NMF refits use up to3000 training reviews/replicate and are exploratory stability checks, not1000-replicate inferential intervals. KMeans+c-TF-IDF is a documented CPU alternative, not full BERTopic. Top words require human semantic review.

## 14. Semantic drift

Rating/topic JS divergence, centroid cosine distance and64-feature approximate RBF MMD use deterministic bounded comparison samples. Matched-season/size/ratings/persistent-business controls and paired restaurant sign-flip sensitivities are separately saved. Sign exchangeability and restaurant independence are assumptions; representation changes do not establish concept drift or pandemic causality.

## 15. Uncertainty estimation

| Model | Ranking | Protocol | n | Coverage | Selective error | Full error | AURC |
|---|---|---|---|---|---|---|---|
| word_logistic | maximum_probability | temporal | 3003 | 0.8105 | 0.0485 | 0.1166 | 0.0233 |
| word_logistic | maximum_probability | unseen | 814 | 0.812 | 0.0333 | 0.0995 | 0.0204 |
| word_logistic | negative_entropy | temporal | 3003 | 0.8082 | 0.0478 | 0.1166 | 0.0233 |
| word_logistic | negative_entropy | unseen | 814 | 0.8096 | 0.0349 | 0.0995 | 0.0203 |
| word_logistic | top_two_margin | temporal | 3003 | 0.8079 | 0.0466 | 0.1166 | 0.0234 |
| word_logistic | top_two_margin | unseen | 814 | 0.817 | 0.0346 | 0.0995 | 0.0205 |
| word_logistic | prototype_proximity | temporal | 3003 | 0.8159 | 0.0992 | 0.1166 | 0.083 |
| word_logistic | prototype_proximity | unseen | 814 | 0.8489 | 0.0883 | 0.0995 | 0.0654 |
| contextual_logistic | maximum_probability | temporal | 3003 | 0.8112 | 0.0599 | 0.1305 | 0.0306 |
| contextual_logistic | maximum_probability | unseen | 814 | 0.8256 | 0.0625 | 0.1278 | 0.0308 |
| contextual_logistic | negative_entropy | temporal | 3003 | 0.8112 | 0.0587 | 0.1305 | 0.0306 |
| contextual_logistic | negative_entropy | unseen | 814 | 0.8219 | 0.0598 | 0.1278 | 0.0304 |
| contextual_logistic | top_two_margin | temporal | 3003 | 0.8125 | 0.0598 | 0.1305 | 0.0308 |
| contextual_logistic | top_two_margin | unseen | 814 | 0.8243 | 0.0581 | 0.1278 | 0.0315 |
| contextual_logistic | prototype_proximity | temporal | 3003 | 0.8175 | 0.1214 | 0.1305 | 0.1065 |
| contextual_logistic | prototype_proximity | unseen | 814 | 0.8477 | 0.1174 | 0.1278 | 0.0908 |
| fusion_logistic | maximum_probability | temporal | 3003 | 0.8129 | 0.0455 | 0.1066 | 0.0206 |
| fusion_logistic | maximum_probability | unseen | 814 | 0.8354 | 0.0368 | 0.0995 | 0.0206 |
| fusion_logistic | negative_entropy | temporal | 3003 | 0.8035 | 0.041 | 0.1066 | 0.0207 |
| fusion_logistic | negative_entropy | unseen | 814 | 0.8268 | 0.0342 | 0.0995 | 0.0203 |
| fusion_logistic | top_two_margin | temporal | 3003 | 0.8125 | 0.0455 | 0.1066 | 0.0208 |
| fusion_logistic | top_two_margin | unseen | 814 | 0.8366 | 0.0382 | 0.0995 | 0.0208 |
| fusion_logistic | prototype_proximity | temporal | 3003 | 0.8159 | 0.0959 | 0.1066 | 0.0876 |
| fusion_logistic | prototype_proximity | unseen | 814 | 0.8501 | 0.0925 | 0.0995 | 0.0628 |


### Critical class-conditional failure

| True rating-proxy class | n | Accepted | Coverage | Accepted error | Error95% restaurant CI |
|---|---|---|---|---|---|
| 0 | 804 | 569 | 0.7077 | 0.0299 | [0.01697641280620907, 0.04423611111111111] |
| 1 | 260 | 99 | 0.3808 | 0.9293 | [0.875, 0.9775343320848938] |
| 2 | 1939 | 1766 | 0.9108 | 0.0051 | [0.002104823645753214, 0.008790261928084258] |


Class1 is the three-star mixed/neutral proxy. Global error reduction and low ECE must not be interpreted as reliable handling of this class.


Maximum probability, negative entropy, top-two margin and prototype proximity set80% target-coverage thresholds using calibration only. Actual final coverage/error and restaurant intervals are reported. Earlier calibration need not remain valid after shift.

## 16. Model-update results

| Policy | Quarter | n | Macro-F1 | NLL | Updates | New labels | Seconds |
|---|---|---|---|---|---|---|---|
| frozen | 2021Q1 | 767 | 0.6671 | 0.3624 | 0 | 0 | 0.0 |
| frozen | 2021Q2 | 839 | 0.6365 | 0.3568 | 0 | 0 | 0.0 |
| frozen | 2021Q3 | 669 | 0.6321 | 0.3484 | 0 | 0 | 0.0 |
| frozen | 2021Q4 | 728 | 0.6357 | 0.3702 | 0 | 0 | 0.0 |
| periodic | 2021Q1 | 767 | 0.6671 | 0.3624 | 0 | 0 | 0.0 |
| periodic | 2021Q2 | 839 | 0.6384 | 0.3613 | 1 | 500 | 0.45 |
| periodic | 2021Q3 | 669 | 0.6425 | 0.3506 | 1 | 500 | 0.0 |
| periodic | 2021Q4 | 728 | 0.6468 | 0.3752 | 2 | 1000 | 0.5387 |
| drift_update | 2021Q1 | 767 | 0.6671 | 0.3624 | 0 | 0 | 0.0 |
| drift_update | 2021Q2 | 839 | 0.6365 | 0.3568 | 0 | 0 | 0.0 |
| drift_update | 2021Q3 | 669 | 0.6321 | 0.3484 | 0 | 0 | 0.0 |
| drift_update | 2021Q4 | 728 | 0.6357 | 0.3702 | 0 | 0 | 0.0 |
| drift_recalibrate | 2021Q1 | 767 | 0.6671 | 0.3624 | 0 | 0 | 0.0 |
| drift_recalibrate | 2021Q2 | 839 | 0.6365 | 0.3568 | 0 | 0 | 0.0 |
| drift_recalibrate | 2021Q3 | 669 | 0.6321 | 0.3484 | 0 | 0 | 0.0 |
| drift_recalibrate | 2021Q4 | 728 | 0.6357 | 0.3702 | 0 | 0 | 0.0 |
| drift_recent_only | 2021Q1 | 767 | 0.6671 | 0.3624 | 0 | 0 | 0.0 |
| drift_recent_only | 2021Q2 | 839 | 0.6365 | 0.3568 | 0 | 0 | 0.0 |
| drift_recent_only | 2021Q3 | 669 | 0.6321 | 0.3484 | 0 | 0 | 0.0 |
| drift_recent_only | 2021Q4 | 728 | 0.6357 | 0.3702 | 0 | 0 | 0.0 |


Policies share the same maximum label/update budget; use reported realized labels/updates to determine which comparisons are actually cost matched. Unequal-cost superiority is not established. Fixed initial/calibration labels are common to all policies.

## 17. Business impact evaluation

| Model | Business-quarters | Restaurants | MAE | RMSE | Precision at10/quarter |
|---|---|---|---|---|---|
| historical_average | 166 | 66 | 0.11169 | 0.15364 | 0.55 |
| rolling_average | 166 | 66 | 0.12406 | 0.16758 | 0.55 |
| history | 166 | 66 | 0.11788 | 0.15155 | 0.55 |
| nlp | 166 | 66 | 0.11502 | 0.14762 | 0.55 |
| nlp_uncertainty | 166 | 66 | 0.11431 | 0.14552 | 0.575 |


The outcome is sampled future negative-review proportion, not revenue. Rolling-origin feature/label horizons are independently checked.

## 18. Statistical analysis

| Prespecified question/hypothesis | Observed status |
|---|---|
| H2 | not supported under the prespecified .02/positive-interval rule |
| H1 | not established by the temporal interval; composition/time sensitivity still matters |
| H3 | exploratory topic evidence; semantic correctness and human validation unresolved |
| H4 | overall selective error reduction observed; strong class-conditional failure prevents a uniform reliability claim |
| H5 | not supported: fixed drift policy never triggered; at its realized zero-label budget it equals frozen prediction. Periodic updates consume additional labels and are not a matched-realized-cost superiority comparison. |
| H6 | not supported under the prespecified .01-MAE/negative-interval rule |


| Protocol | Paired contrast | ΔF1 | 95% CI | Holm p |
|---|---|---|---|---|
| temporal | word_logistic − majority | 0.4464 | [0.4234, 0.4687] | 0.005994 |
| temporal | contextual_logistic − word_logistic | -0.0376 | [-0.0612, -0.0114] | 0.02398 |
| temporal | fusion_logistic − word_logistic | 0.0186 | [0.003, 0.035] | 0.04396 |
| unseen | word_logistic − majority | 0.4647 | [0.4151, 0.521] | 0.005994 |
| unseen | contextual_logistic − word_logistic | -0.0831 | [-0.1229, -0.0415] | 0.005994 |
| unseen | fusion_logistic − word_logistic | 0.0047 | [-0.0335, 0.0378] | 0.7962 |


## 19. Ablation studies

See ABLATION_STUDIES.md for actual nested learning curves,21/42/123 seed variability, natural/balanced controlled evaluation, review length, geography, reviewer and persistent-restaurant sensitivities. Multiple model seeds are not independent test observations.

## 20. Failure analysis

Actual error associations are saved by prespecified heuristic pattern; they do not diagnose sarcasm or causality. A local150-case maximum stratified annotation template contains actual reviews. No independent human labels or agreement are fabricated. The original audit found inconsistent saved counts/date windows and unsupported precision.

## 21. Limitations

Observational Yelp platform data do not identify pandemic causality or all-customer behavior. Raw city labels include an apparent spelling variant, and the geography is concentrated in the Tucson region. Business/review two-stage sampling, sparse-business and future-support selection, reviewer overlap, shared regional shocks and imperfect language/near-duplicate screening limit inference. Restaurant bootstrap intervals are conditional on the cohort/model; temporal-block sensitivity has few blocks. Unvalidated topic words are not expert semantic labels. Some bounded MLP/NMF fits reached iteration caps; convergence is not assumed. Modern encoder pretraining prevents claiming strict historical deployment availability. Human annotations and inter-annotator agreement are absent. Fine-tuning/additional encoders and alternative-boundary refits were not executed. Public findings sharing still requires applicable Yelp review. Local Git metadata writes are denied; remote API publication and content verification are documented separately from a local HEAD match.

## 22. Ethics and privacy

Owner-confirmed recent download is recorded locally. Text, reviewer pseudonyms, source/processed data, embeddings, predictions and learned Yelp artifacts stay local. No paid compute/API or GPU was used. Public sharing requires applicable terms review; private visibility alone does not permit redistribution.

## 23. Reproducibility

Actual Windows CPU environment, exact lock, source hashes, protocol freeze, per-text embedding checkpoints, saved predictions, independent metric/interval checks, browser/fixture QA and clean installation evidence are recorded. Source and embedding stages resume; inexpensive model/topic stages currently rerun after a full command restart.

## 24. Conclusion

| Prespecified question/hypothesis | Observed status |
|---|---|
| H2 | not supported under the prespecified .02/positive-interval rule |
| H1 | not established by the temporal interval; composition/time sensitivity still matters |
| H3 | exploratory topic evidence; semantic correctness and human validation unresolved |
| H4 | overall selective error reduction observed; strong class-conditional failure prevents a uniform reliability claim |
| H5 | not supported: fixed drift policy never triggered; at its realized zero-label budget it equals frozen prediction. Periodic updates consume additional labels and are not a matched-realized-cost superiority comparison. |
| H6 | not supported under the prespecified .01-MAE/negative-interval rule |


Scientific success is not assumed to require beating every baseline. Interpret effects with their uncertainty and cost/selection limitations. Publication, acceptance, deployed impact and unaided owner implementation are not claimed.

## 25. Future research

Obtain genuine human annotation, complete additional boundary/category sensitivities as needed, test external datasets and future periods, investigate a fuller prospective deployment under valid permissions, and resolve local Git checkout metadata access.

## 26. References

See references.bib and LITERATURE_REVIEW.md. Citation links were verified from primary paper/model/author institutional sources; BERTopic is labeled a preprint.

Manuscript status: unpublished draft, no peer review/acceptance. Pagination has not been asserted. Local only pending applicable Yelp review.
