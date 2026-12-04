# Faculty-facing methodology summary

YelpLens investigates reliability of restaurant-review sentiment and customer-concern representations under temporal and restaurant-composition changes. The methodology separates rating-derived sentiment proxies, contextual representation shift, topic prevalence change, predictive error and calibration. These distinctions prevent distributional changes from being interpreted automatically as concept drift or pandemic causality.

The proposed comparisons use local CPU inference with compact pretrained encoders, matched lexical baselines, frozen classifier heads and controlled limited adaptation. Chronological development and calibration sets support model selection and uncertainty thresholds. Separate restaurant membership and duplicate diagnostics evaluate contamination risks. Seed variability is distinguished from restaurant-cluster sampling uncertainty.

Topic analysis compares fixed reference assignments and retrospective period-specific models with explicit alignment rejection. Business-outcome backtests compare NLP signals with historical ratings using information available at each forecast origin. The design retains negative and inconclusive findings and requires evidence before asserting practical benefit.

This summary presents research methods rather than empirical results. Dataset-dependent materials and findings require applicable sharing permissions. Development and drafting are AI-assisted; personal applicant contribution and understanding require independent verification. The work is an unpublished portfolio project and makes no claim of algorithmic novelty, peer review or deployed impact.
