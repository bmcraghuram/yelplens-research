# Phase 2 QA corrections

Owner-only local evidence.

Final review found that the first alert evaluation ranked the future-observed population. Corrected selection ranks all historically eligible restaurants before future availability is known, retaining unresolved alerts without topping up capacity. MAE and its paired contrasts are unchanged; alert metrics were recomputed. The prior summary is preserved as business_pre_alert_audit.json. A dedicated regression test now catches this error. Independent verification rebuilds issued and resolved alert counts from saved forecasts.

[
  {
    "model": "historical_average",
    "previous_resolved_population_precision": 0.725,
    "corrected_resolved_alert_precision": 0.7368421052631579,
    "issued": 40,
    "resolved": 38,
    "unresolved": 2
  },
  {
    "model": "rolling_average",
    "previous_resolved_population_precision": 0.7,
    "corrected_resolved_alert_precision": 0.7027027027027027,
    "issued": 40,
    "resolved": 37,
    "unresolved": 3
  },
  {
    "model": "seasonal_naive",
    "previous_resolved_population_precision": 0.625,
    "corrected_resolved_alert_precision": 0.6410256410256411,
    "issued": 40,
    "resolved": 39,
    "unresolved": 1
  },
  {
    "model": "history",
    "previous_resolved_population_precision": 0.7,
    "corrected_resolved_alert_precision": 0.7105263157894737,
    "issued": 40,
    "resolved": 38,
    "unresolved": 2
  },
  {
    "model": "topics",
    "previous_resolved_population_precision": 0.7,
    "corrected_resolved_alert_precision": 0.7297297297297297,
    "issued": 40,
    "resolved": 37,
    "unresolved": 3
  },
  {
    "model": "contextual_sentiment",
    "previous_resolved_population_precision": 0.725,
    "corrected_resolved_alert_precision": 0.7105263157894737,
    "issued": 40,
    "resolved": 38,
    "unresolved": 2
  },
  {
    "model": "nlp_uncertainty",
    "previous_resolved_population_precision": 0.725,
    "corrected_resolved_alert_precision": 0.7297297297297297,
    "issued": 40,
    "resolved": 37,
    "unresolved": 3
  },
  {
    "model": "nlp_drift",
    "previous_resolved_population_precision": 0.725,
    "corrected_resolved_alert_precision": 0.7297297297297297,
    "issued": 40,
    "resolved": 37,
    "unresolved": 3
  }
]

An initial annotation software assertion incorrectly rejected the instruction mentioning model predictions. The assertion was corrected to test actual field exposure; no human annotations were created. Original failing and final passing logs remain local.
