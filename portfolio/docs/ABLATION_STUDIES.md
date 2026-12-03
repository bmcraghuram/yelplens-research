# Executed ablations and sensitivities

| Policy | Future quarter | n | Macro-F1 | NLL | Updates | New labels | Update seconds |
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

## Learning curves

| Model | Training n | Final n | Macro-F1 |
|---|---|---|---|
| word_logistic | 1000 | 3003 | 0.5079 |
| contextual_logistic | 1000 | 3003 | 0.5827 |
| word_logistic | 3000 | 3003 | 0.5757 |
| contextual_logistic | 3000 | 3003 | 0.6054 |
| word_logistic | 10000 | 3003 | 0.6677 |
| contextual_logistic | 10000 | 3003 | 0.6408 |
| word_logistic | 14819 | 3003 | 0.6939 |
| contextual_logistic | 14819 | 3003 | 0.6448 |


## Classifier seed variability

| Head | Seed | Final macro-F1 |
|---|---|---|
| contextual_svm | 21 | 0.6156 |
| contextual_mlp | 21 | 0.6686 |
| contextual_svm | 42 | 0.6156 |
| contextual_mlp | 42 | 0.6651 |
| contextual_svm | 123 | 0.6156 |
| contextual_mlp | 123 | 0.6855 |


Lexical/contextual/fusion, raw/calibrated probabilities and four uncertainty rankings are separately saved. Subgroup sensitivities include reviewer-disjoint, persistent restaurants, cities, review length, explicit-rating absence and a balanced final sensitivity. These conditional analyses are exploratory and never estimate population prevalence from balanced frequencies.
