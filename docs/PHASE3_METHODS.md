# Phase3 methodology and access prerequisites

This final targeted extension preserves earlier evidence and distinguishes previously inspected evaluations from new restaurant membership. It uses local CPU execution, deterministic nested samples, frozen contextual encoders, inexpensive classifier heads, limited final-block adaptation and rank-controlled low-rank updates. No model novelty is assumed.

The prospective configuration is `configs/phase3.yaml`. A local hash record freezes it before new evaluation performance is inspected. Development data select methods; calibration data select temperatures and abstention thresholds. Test labels are stored separately and require a model-selection freeze before evaluation. Seed means and variability are reported without treating repeated predictions as independent observations.

The sentiment target is a noisy star-rating proxy. Three-star reviews can express ambiguity or mixed sentiment. Matched ordinary, weighted, focal, balanced-batch, ordinal and lexical-contextual heads investigate whether improving that class sacrifices other classes. Transformer and head changes are kept distinct; sequence lengths and training counts are recorded rather than silently mixed.

Cross-encoder comparisons require official model licenses, immutable revisions, correct task prefixes, tokenization, pooling and normalization. Inference cost is separated into encoder and classifier-head time. CPU pilots govern any expansion. Topic comparisons require the actual BERTopic package with UMAP, HDBSCAN and c-TF-IDF; a density-clustering fallback is never relabeled BERTopic. Topic alignment permits rejection and does not equate rejection with semantic emergence.

Business sensitivities reuse historical panels and strong rating baselines. Features must be available at the prediction origin, outcomes refer to explicit future calendar windows, and alert eligibility cannot use future review availability. Restaurant-cluster paired intervals and practical effect sizes accompany point estimates. Negative results remain valid research evidence.

## Separate owner-run environment setup

The existing environment is preserved. From a normal PowerShell window, after installing an appropriate Python3.11/3.12 interpreter:

```powershell
cd C:\Users\RR\Yelp-JSON
py -3.12 scripts\bootstrap_phase3.py
```

The script uses pinned direct dependencies from `requirements-phase3.in`, installs the official CPU-only PyTorch build, records the resolved environment, downloads/resumes public E5/BGE model snapshots at resolved immutable revisions and runs actual software smoke computations. It does not change security settings or read Yelp records. Installation success is not claimed until its checks complete. Read `runs/phase3/bootstrap_failure.json` after an error.

## Sharing and authorship

The prior private academic portfolio must be evaluated against the applicable dataset agreement, including its academic exception and presentation/publication clauses. Owner authorization is not independently verified rights-holder permission. New empirical Phase3 outputs stay local while scope remains uncertain. No existing remote evidence is deleted or history rewritten without explicit authorization.

This methodology is AI-assisted. The applicant must personally understand and verify the work before asserting authorship, findings or independent implementation. No expert annotation, peer review, publication, deployment benefit or causal pandemic effect is implied.
