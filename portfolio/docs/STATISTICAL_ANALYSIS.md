# Statistical analysis: executed evidence

| Hypothesis | Evidence status |
|---|---|
| H2 | not supported under the prespecified .02/positive-interval rule |
| H1 | not established by the temporal interval; composition/time sensitivity still matters |
| H3 | exploratory topic evidence; semantic correctness and human validation unresolved |
| H4 | overall selective error reduction observed; strong class-conditional failure prevents a uniform reliability claim |
| H5 | not supported: fixed drift policy never triggered; at its realized zero-label budget it equals frozen prediction. Periodic updates consume additional labels and are not a matched-realized-cost superiority comparison. |
| H6 | not supported under the prespecified .01-MAE/negative-interval rule |


| Protocol | Contrast | Absolute Δmacro-F1 | 95% restaurant CI | Holm p |
|---|---|---|---|---|
| temporal | word_logistic − majority | 0.4464 | [0.4234, 0.4687] | 0.005994 |
| temporal | contextual_logistic − word_logistic | -0.0376 | [-0.0612, -0.0114] | 0.02398 |
| temporal | fusion_logistic − word_logistic | 0.0186 | [0.003, 0.035] | 0.04396 |
| unseen | word_logistic − majority | 0.4647 | [0.4151, 0.521] | 0.005994 |
| unseen | contextual_logistic − word_logistic | -0.0831 | [-0.1229, -0.0415] | 0.005994 |
| unseen | fusion_logistic − word_logistic | 0.0047 | [-0.0335, 0.0378] | 0.7962 |


## Temporal changes and time-block sensitivity

```json
{
  "temporal_changes": [
    {
      "model": "contextual_logistic",
      "test_minus_development_macro_f1": 0.020815467934620857,
      "cluster_ci95": [
        -0.007991314606480018,
        0.048767486038507085
      ],
      "restaurants_union": 346,
      "replicates": 1000,
      "interpretation": "Paired restaurant multiplicities across distinct time-window review sets; not identical-review pairing."
    },
    {
      "model": "word_logistic",
      "test_minus_development_macro_f1": -0.0071719622408114025,
      "cluster_ci95": [
        -0.03925184109804121,
        0.026259558838249725
      ],
      "restaurants_union": 346,
      "replicates": 1000,
      "interpretation": "Paired restaurant multiplicities across distinct time-window review sets; not identical-review pairing."
    }
  ],
  "time_block": {
    "circular_month_block_length": 3,
    "observed_months": 12,
    "replicates": 1000,
    "difference_ci95": [
      -0.06469553131123426,
      -0.011014575852117821
    ],
    "caveat": "Few temporal blocks; circular endpoint assumption and no simultaneous restaurant clustering. Sensitivity, not a definitive test."
  }
}
```

Observational Yelp platform data do not identify pandemic causality or all-customer behavior. Raw city labels include an apparent spelling variant, and the geography is concentrated in the Tucson region. Business/review two-stage sampling, sparse-business and future-support selection, reviewer overlap, shared regional shocks and imperfect language/near-duplicate screening limit inference. Restaurant bootstrap intervals are conditional on the cohort/model; temporal-block sensitivity has few blocks. Unvalidated topic words are not expert semantic labels. Some bounded MLP/NMF fits reached iteration caps; convergence is not assumed. Modern encoder pretraining prevents claiming strict historical deployment availability. Human annotations and inter-annotator agreement are absent. Fine-tuning/additional encoders and alternative-boundary refits were not executed. Public findings sharing still requires applicable Yelp review. Local Git metadata writes are denied; remote API publication and content verification are documented separately from a local HEAD match.
