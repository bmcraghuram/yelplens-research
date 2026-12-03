# Phase2 Prospective Protocol

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

# Phase 2 prospective protocol and reconstruction

This extension preserves Phase 1. Its previously inspected test era remains exploratory. A separate hash-selected cohort of different restaurants in the same era provides limited independent confirmation; it does not provide an unseen future period.

The machine-readable protocol is `configs/phase2.yaml`. Before confirmation inference, record the hashes of the protocol, selected model and development-only amendment. Select adaptation using chronological development performance only. Fit calibration with its dedicated split. Never replace a selected model using confirmation performance. Report seed selection and finite development-set uncertainty.

Investigation A tests whether limited last-block adaptation improves macro-F1 over the matched frozen linear head by at least 0.02, with a positive restaurant-cluster interval. Investigation B evaluates drift adaptation under label and update budgets; unequal realized budgets cannot establish superiority under a matched-cost claim. Investigation C tests whether NLP features reduce next-quarter negative-rating-proportion MAE by at least 5% versus the historical average, with a negative paired interval. B and C are exploratory extensions of the inspected historical era.

Use restaurant-cluster bootstrap intervals with 1,000 replicates; report time-block and seed sensitivity separately. Avoid claiming concept drift from representation changes. Controlled diagnostic shifts resample actual reviews and are labeled separately from natural historical monitoring.

Current-quarter support determines business forecast eligibility. Missing future outcomes are recorded rather than replaced with zero. Outcomes refer to the next calendar quarter. Fit and tune only on outcomes available at the historical decision date. Compare NLP features with ratings, volume, rolling and seasonal baselines. Account for sparse future outcomes and conditional evaluation coverage.

Use only authorized local data and cached models. Additional encoders require verified model cards, licenses and pinned revisions before execution. Missing network access or binary dependencies are explicit blockers, not substitutes for executed comparisons. PCA with sklearn HDBSCAN is a separate density baseline and must never be called full BERTopic.

## Windows PowerShell commands

Run from the project root after activating its isolated environment:

```powershell
$env:OMP_NUM_THREADS='2'
$env:MKL_NUM_THREADS='2'
.\.venv\Scripts\python.exe -m yelplens.phase2 all
.\.venv\Scripts\python.exe -m yelplens.phase2 verify
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m yelplens.cli dashboard
```

The Phase2 driver resumes completed stages. Review `research/results/phase2`, `docs/local/phase2`, and logs under `runs` locally. Open `http://127.0.0.1:8501`. Blinded annotation routes accept independent annotators A and B. Never publish annotation packets, model artifacts, embeddings, predictions or local empirical reports without applicable permission.

AI assistance: implementation, experimental execution, statistical checks and drafting are AI-assisted. The owner must independently review the methods and evidence before claiming personal research understanding or authorship. Human annotations are absent until actual independent participants submit them.


Protocol and pre-confirmation freeze:
```json
{
  "protocol_sha256": "df740d5fe98645384287708e174f6d34f7ed34e73f02a67c528f192a5dd8270e",
  "phase1_fingerprint": "dc580c16490848aaabfb8d02fc4354700666a05e60eedf39b22d34fd80fde383",
  "cached_embeddings_sha256": "eab69302bb607175bc61a1c830200b0fa58a643e7b8c4b6468bf53847c7f0e57",
  "parent_release": "450c7a93c5f50651201f572dddc814d418bdb12e",
  "frozen_utc": "2026-12-03T21:58:00.660463+00:00",
  "confirmation_outcomes_inspected": false
}
{
  "utc": "2026-12-03T22:41:41.980920+00:00",
  "amendment_sha256": "f4d8925beffcf51d08b333eda7019e76ec48b810f91406aa558fc530276e688f",
  "selection_sha256": "ca2c940dd1e58b209e1029db6da3bd30ef742d904f61bb5337f75dd06cbc1c90",
  "confirmation_previously_evaluated": false
}
```
