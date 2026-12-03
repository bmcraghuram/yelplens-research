# Failure Analysis Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

Phase1 global confidence abstention retained substantial three-star errors, so aggregate risk reduction cannot be interpreted as reliable classwise sentiment. Phase2 includes per-class F1 and confirmation risk curves. LoRA did not deliver the selected best adaptation; negative or epoch-zero results remain intact. Small/shifted detector batches yield false alerts. Inspect update-policy failures and matched-budget intervals; recent-only retraining may lose historical signal. Business feature value must be judged against the historical baseline.

{
  "selected_reviews": 180,
  "actual_human_annotations": 0,
  "agreement": null,
  "status": "awaiting two independent human annotators",
  "sampling": "deterministic hashed round-robin over year, star-proxy class, confidence band, prediction and NMF topic",
  "blinding": "model outputs, ratings, dates and source identifiers hidden; do not show sampling key to annotators",
  "not_expert_ground_truth": true
}

Use localhost /phase2/annotation?annotator=A or B. Work independently and blind to ratings/predictions. Sentiment disagreement with stars is calculated only after real annotations exist. Topic correctness requires mapping interpreted topic words to independently supplied concern labels; no agreement is reported without actual independent labels. The untouched raw sampling key remains local.
