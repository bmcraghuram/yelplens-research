# Temporal Topic Discovery Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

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