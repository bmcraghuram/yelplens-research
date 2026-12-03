# Actual retrospective business-outcome evaluation

| Model | Business-quarters | Restaurants | MAE | RMSE | Precision at10/quarter |
|---|---|---|---|---|---|
| historical_average | 166 | 66 | 0.11169 | 0.15364 | 0.55 |
| rolling_average | 166 | 66 | 0.12406 | 0.16758 | 0.55 |
| history | 166 | 66 | 0.11788 | 0.15155 | 0.55 |
| nlp | 166 | 66 | 0.11502 | 0.14762 | 0.55 |
| nlp_uncertainty | 166 | 66 | 0.11431 | 0.14552 | 0.575 |


```json
{
  "nlp_minus_history": {
    "mae_a_minus_b": -0.002852416170402486,
    "cluster_ci95": [
      -0.006470107128511133,
      0.0006248722425860916
    ],
    "restaurants": 66,
    "replicates": 1000
  },
  "nlp_uncertainty_minus_history": {
    "mae_a_minus_b": -0.003561998536569128,
    "cluster_ci95": [
      -0.008470959918950274,
      0.0014454146649446507
    ],
    "restaurants": 66,
    "replicates": 1000
  }
}
```

Outcome: next-calendar-quarter negative-rating proportion in the sampled reviews, with at least5 origin and5 future reviews. Training labels must have their whole horizon observed at the forecast origin. NLP features use fixed train-reference representations after the original training horizon. Sparse-business and future-support selection limit generalization; the future-support requirement is a retrospective evaluability condition, not information available when issuing a live signal. The simple historical-average baseline has the smallest observed MAE in this execution. NLP additions did not establish the prespecified incremental MAE benefit. Alert capacity10 and outcome threshold.4 were fixed design choices. No revenue, loyalty, causal operational benefit or live deployment was measured.
