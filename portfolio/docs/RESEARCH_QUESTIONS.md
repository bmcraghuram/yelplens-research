# Falsifiable questions

RQ1: How does classifier macro-F1 change from development to later temporal cohorts? Composition-adjusted paired sensitivity is needed before interpreting decline.

RQ2: Do frozen contextual representations yield better temporal robustness than lexical representations? Primary comparison is MiniLM+Logistic versus word TF-IDF+Logistic on identical final reviews; stronger development accuracy alone is insufficient.

RQ3: Can common train-reference topics reveal changes in restaurant concerns? Test stable assignment, seed alignment and uncertainty before labeling change meaningful. Topic coherence alone cannot validate meaning.

RQ4: Does calibration-period-selected abstention reduce final errors at stated coverage? Evaluate risk, achieved coverage and class disparities; earlier calibration may fail under shift.

RQ5: Do drift-informed head updates or recalibration improve future accuracy/calibration over frozen and scheduled policies under comparable labeling/update costs? Report worst-quarter performance, updates and CPU time. No novel algorithm is asserted.

RQ6: Do NLP features improve next-quarter negative-review proportion forecasts over history-only models? Evaluate held-out restaurant-quarter losses and paired cluster intervals. This outcome measures future sampled platform feedback, not revenue or customer loyalty.

All six questions remain empirically unanswered in the extension. Historical word-cloud observations and synthetic QA do not answer them.
