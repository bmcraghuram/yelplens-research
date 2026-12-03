# Adaptive Learning Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

| policy | n | macro_f1 | worst_quarter_f1 | ece | labels | updates | triggers | recalibrations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| composite_budget1 | 3003 | 0.643878 | 0.632146 | 0.010200 | 471 | 1 | 1 | 1 |
| composite_budget2 | 3003 | 0.643878 | 0.632146 | 0.010200 | 471 | 1 | 1 | 1 |
| frozen_budget0 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| periodic_budget1 | 3003 | 0.646909 | 0.631369 | 0.017486 | 482 | 1 | 2 | 1 |
| periodic_budget2 | 3003 | 0.649191 | 0.639875 | 0.010950 | 953 | 2 | 2 | 2 |
| rolling_budget1 | 3003 | 0.597611 | 0.565929 | 0.023919 | 482 | 1 | 2 | 1 |
| rolling_budget2 | 3003 | 0.598744 | 0.565929 | 0.011686 | 953 | 2 | 2 | 2 |
| semantic_budget1 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| semantic_budget2 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| uncertainty_recalibrate_budget1 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |
| uncertainty_recalibrate_budget2 | 3003 | 0.644447 | 0.632146 | 0.013110 | 0 | 0 | 0 | 0 |

| a | b | realized_labels | realized_updates | paired_difference | difference_ci95 | holm_p |
| --- | --- | --- | --- | --- | --- | --- |
| semantic_budget1 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |
| semantic_budget2 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |
| uncertainty_recalibrate_budget1 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |
| uncertainty_recalibrate_budget2 | frozen_budget0 | 0 | 0 | 0.000000 | [0.0, 0.0] | 1.000000 |

The table records actual trigger counts and update/label costs. Unequal realized budgets cannot establish equal-cost superiority. Zero-update contrasts provide no evidence of effective adaptation. Recent-only retraining can lose historical signal. Inspect paired contrasts and practical effect thresholds rather than ranking point estimates alone. A one-completed-month processing delay applies to observed star proxies; these are not human-acquired sentiment labels. Four evaluation quarters severely limit time-block inference.


Realized-cost matched control:
| labels_each | updates_each | paired_difference | difference_ci95 | centered_bootstrap_p |
| --- | --- | --- | --- | --- |
| 471 | 1 | -0.002802 | [-0.007686005184168751, 0.0001939104426833231] | 0.130869 |

Retrospectively matches realized composite label/update costs; schedule remains fixed Q2/Q4 and earliest allowed update is used. Equal costs do not imply identical label dates or label composition. Thresholds are unchanged; no policy is selected on these outcomes. CI is exploratory and unadjusted.
