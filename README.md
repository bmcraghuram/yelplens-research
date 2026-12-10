# YelpLens | Temporal semantic drift and sentiment reliability

**[Interactive research walkthrough](RESEARCH_WALKTHROUGH.ipynb)** — Start here for the scientific question, experimental design, step-by-step executable cells, result comparisons and interpretation. Open locally in JupyterLab to run the interactive controls. The notebook reanalyzes archived evidence; the original training and validation records remain authoritative.


**Research focus:** Natural language processing, contextual representations, temporal generalization and decision support.

## 1. Research question
How do sentiment-proxy classifiers, topic representations and model updates behave as review language and business populations change over time? Do text-derived features improve retrospective business prediction beyond conventional baselines?

## 2. Experimental design
The study extends an MSBA team project using authorized review data. It compares lexical and compact contextual models, LDA/NMF and contextual topic methods, temporal topic alignment, calibration and selective prediction, and bounded adaptation. Rating labels are noisy sentiment proxies rather than independent sentiment annotations.

## 3. Methodology
1. Stream authorized source reviews, validate source coverage and construct chronological cohorts.
2. Extract eligible observations and version text embeddings by checkpoint and preprocessing.
3. Fit lexical and contextual classifiers and topic representations on appropriate development periods.
4. Evaluate frozen models on later periods and disjoint-business confirmation cohorts.
5. Compare calibration, abstention, drift statistics and controlled update strategies.
6. Backtest future business outcomes using historical eligibility, compare text features with baseline predictors, and preserve negative and inconclusive findings.

## 4. Evidence and findings
- Frozen main cohort: 29,992 reviews; same-era disjoint-business confirmation: 3,999.
- Partial last-block adaptation improved matched frozen-head macro-F1 in the documented Phase 2 comparison; broader adaptation generalization remains inconclusive.
- The primary NLP business-value comparison remains negative. Genuine independent human annotations and larger confirmation remain outstanding.
- Research is retrospective and does not establish deployed financial benefits.

## 5. Reproduce and inspect
1. Clone with authorized access. Review [data rights](docs/DATA_LICENSE.md), [research protocol](docs/RESEARCH_PROTOCOL.md) and [reproduction guide](docs/REPRODUCIBILITY.md).
2. Inspect [Phase 3 portfolio](portfolio/phase3/README.md), aggregate results and the executed notebook before training. No raw review text, record-level predictions or checkpoints are distributed in that collection.
3. With authorized local source data and checkpoint, create the recorded Python environment on Windows:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.lock
   .\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
   ```
   The original environment used cached wheels offline; other platforms are not validated. See the pinned checkpoint and reconstruction instructions.
4. Set the documented thread limits and local model path. Run the documented [Phase 3 reconstruction workflow](docs/PHASE3_RECONSTRUCTION.md); earlier stages are described in the [protocol](docs/RESEARCH_PROTOCOL.md).
5. To browse local evidence, run:
   ```powershell
   .\.venv\Scripts\python.exe -m yelplens.phase3.dashboard --port 8502
   ```
   Missing local artifacts appear as unavailable; this is not a public deployment. See the portfolio validation records for executed checks.

## 6. Research documentation
[Consolidated report](portfolio/phase3/reports/FINAL_CONSOLIDATED_RESEARCH_REPORT.md) · [Manuscript](portfolio/phase3/reports/UNPUBLISHED_MANUSCRIPT.md) · [Executed notebook](portfolio/phase3/notebooks/PHASE3_EXECUTED_RESEARCH.ipynb) · [Methodology](docs/PHASE3_METHODS.md) · [Mathematical foundations](docs/PHASE3_MATHEMATICAL_FOUNDATIONS.md) · [Contribution record](portfolio/phase3/reports/CONTRIBUTION_AND_AI_ASSISTANCE.md).

Unpublished empirical research. Owner authorization covers the private academic collection but does not independently establish rights-holder permission; do not redistribute without review. Development assistance and contribution boundaries are documented in the contribution record. Prior phase documentation is preserved in Git history.

