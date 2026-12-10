# YelpLens research

## Faculty review — start here

**Question:** How do sentiment proxies, topic representations and inexpensive model updates behave under temporal and business-population shift?

The project compares lexical and compact contextual baselines, temporal topic alignment, calibration, selective prediction and bounded adaptation. It also evaluates whether text features add value to retrospective business-outcome models. Ratings are noisy sentiment proxies; genuine independent human annotations remain pending. The primary NLP business-value comparison is negative, and adaptation generalization is inconclusive.

- [Phase 3 academic portfolio](portfolio/phase3/README.md)
- [Consolidated research report](portfolio/phase3/reports/FINAL_CONSOLIDATED_RESEARCH_REPORT.md)
- [Unpublished manuscript](portfolio/phase3/reports/UNPUBLISHED_MANUSCRIPT.md)
- [Executed evidence notebook](portfolio/phase3/notebooks/PHASE3_EXECUTED_RESEARCH.ipynb)
- [Contribution disclosure](portfolio/phase3/reports/CONTRIBUTION_AND_AI_ASSISTANCE.md)

Unpublished AI-assisted research; repository remains private. Owner authorization for private upload is not independent rights-holder clearance. The historical implementation and phase records below remain unchanged.


**Temporal Semantic Drift, Sentiment Reliability and Business Intelligence under Distribution Shift**

This is a CPU-only, AI-assisted extension of an ASU MS Business Analytics team project. The original notebook was audited and preserved locally. The real-data pilot, frozen main experiment, statistical sensitivities and retrospective outcome backtest were executed; key prediction metrics, primary bootstrap intervals and outcome horizons were independently recomputed.

This private repository includes the implementation and an [owner-authorized academic portfolio](portfolio/README.md): reports, aggregate experimental results, manuscripts, figures, genuinely executed evidence notebooks and validation records. The owner explicitly confirmed permission for this private upload after the initial code-only release. Original source review text, identifiers, record-level datasets/predictions, serialized models and caches remain local. No public release, algorithmic novelty, deployed financial benefit or unaided owner implementation is claimed.

The study compares lexical and compact contextual sentiment models, common-reference LDA/NMF/contextual-clustering topics, bounded drift statistics, calibration, selective prediction, inexpensive updates and future review-outcome baselines. Rating-derived labels are noisy sentiment proxies. Natural-class descriptive sampling and predictive evaluation remain distinct.

The implementation targets two CPU threads and bounded memory. It streams JSONL, checkpoints eligible extraction in SQLite, writes local Parquet cohorts and caches each embedding by model revision/preprocessing/text hash. A small real pilot precedes main execution; the pilot final period ends before the main final year. No GPU, paid API or synthetic research substitute is required. Synthetic fixtures are used only for software tests.

```powershell
# Run from the repository root. Exact observed environment: Windows/Python3.14.
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
$env:OMP_NUM_THREADS='2'
$env:MKL_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -m yelplens.cli dashboard
# Open http://127.0.0.1:8501
```

The observed sandbox could not reach PyPI; its environment was reconstructed from existing cached wheels with `--no-index --find-links .wheelhouse`. The wheelhouse is local, not redistributed. Clean wheel installation outside the development checkout was actually tested. Other Python/platform combinations and Docker are not claimed tested.

After obtaining your own current authorized Yelp data, recording truthful local permission, inspecting actual source coverage and reviewing the prospective protocol:

```powershell
.\.venv\Scripts\python.exe -m yelplens.cli environment
.\.venv\Scripts\python.exe -m yelplens.cli prepare
.\.venv\Scripts\python.exe -m yelplens.cli pilot
.\.venv\Scripts\python.exe -m yelplens.cli main
.\.venv\Scripts\python.exe scripts/finalize_experiments.py main
.\.venv\Scripts\python.exe -m yelplens.cli verify --stage main
.\.venv\Scripts\python.exe -m yelplens.cli report
```

The encoder is the official free `sentence-transformers/all-MiniLM-L6-v2` checkpoint at the revision recorded in source. The existing local cache was reused. Set `YELPLENS_MODEL_PATH` to an authorized local snapshot directory if its path differs. No model download or review text is sent to an inference API. See its official model card and [model documentation](docs/MODEL_CARDS.md).

The local app uses Flask+Plotly because Streamlit was unavailable offline. Twelve research views load actual artifacts or truthful unavailable states, with relevant date/city/category/topic/model/confidence controls, sample warnings and privacy-preserving business displays. Browser validation covers populated desktop/mobile pages, invalid inputs, filters and displayed metric parity. Exact outcomes and remaining gaps are in the owner's generated local validation report.

Read the [protocol](docs/RESEARCH_PROTOCOL.md), [methodology](docs/RESEARCH_METHODOLOGY.md), [verified literature](docs/LITERATURE_REVIEW.md), [license boundaries](docs/DATA_LICENSE.md), [reproduction instructions](docs/REPRODUCIBILITY.md) and [contribution record](docs/CONTRIBUTION_RECORD.md). Empirical reports under `docs/` and local handoff receipts are intentionally ignored; the report command reconstructs them from authorized executed artifacts.

Tests: use a new workspace-local temporary directory, for example `python -m pytest -q --basetemp=runs/pytest_new_unique_name`. Pytest may delete a reused temporary directory. The research notebook source is provided without outputs; actual executed notebooks remain local. Source/embedding stages resume; inexpensive head/topic stages currently refit after a full command restart.

The GitHub connector provides the verified private code release. This sandbox denied local `.git` index writes, so a matching local checkout HEAD is not claimed. Owner study/reproduction, genuine human annotation and applicable findings review remain separate manual responsibilities.

## Phase 2 extension

The [Phase 2 protocol](docs/PHASE2_PROTOCOL.md) adds controlled last-layer and low-rank adaptation, period-specific topic alignment, detector diagnostics and budget-aware update policies, historical-eligibility business backtests, independent verification and blinded local annotation. It preserves the existing application and Phase 1 evidence. New application views load actual local evidence or show an unavailable state.

Run `python -m yelplens.phase2 all` to resume stages, `python -m yelplens.phase2 verify` to recompute critical checks, and `python -m yelplens.phase2 report` to rebuild owner-only reports. Original source/model prerequisites remain necessary. Model downloads and full BERTopic can be blocked in the offline environment; no substitute is presented as an executed additional encoder or full BERTopic. Human validation requires actual independent annotators.

Original empirical Phase 2 reports live under `docs/local/phase2`, with original evidence and figures under `research`. Those working paths remain excluded from Git. Reviewed publication copies are provided in `portfolio/`, together with provenance and sanitization records. This is a partial advanced extension when model-access or genuine human-validation requirements remain blocked, even if its executable code and tests pass.

## Phase 3 targeted extension

The [Phase 3 methods](docs/PHASE3_METHODS.md) and [reconstruction guide](docs/PHASE3_RECONSTRUCTION.md) describe the separate CPU workflow for additional pinned contextual encoders, matched classifier heads, bounded final-block/LoRA adaptation, minority rating-proxy analysis, actual BERTopic, temporal topic alignment, selective prediction and targeted business sensitivities. The original implementation and evidence remain preserved. Earlier model-access limitations above describe the historical Phase 2 environment; successful setup and actual execution must be established from the separate local Phase 3 records.

Launch the preserved app with its additional local evidence views using:

```powershell
.\.venv\Scripts\python.exe -m yelplens.phase3.dashboard --port 8502
```

The private Phase 3 release distributes permitted implementation, tests, prospective configuration and methodology/reconstruction instructions. New empirical evidence and executed outputs stay owner-local pending applicable sharing permission. Previously uploaded `portfolio/` entries are retained for a scope-specific rights review; their presence and earlier sanitization do not independently establish rights-holder permission. No evidence is deleted or history rewritten automatically. See the owner's local sharing audit for exact paths and proposed remediation.

The [faculty methodology summary](docs/FACULTY_METHODOLOGY_SUMMARY_PHASE3.md) and [mathematical foundations guide](docs/PHASE3_MATHEMATICAL_FOUNDATIONS.md) support personal study. This extension is AI-assisted. Genuine human annotations, applicant contribution verification and applicable sharing clearance remain distinct owner responsibilities. Previously inspected cohorts are never relabeled untouched holdouts, and negative or inconclusive findings remain valid research evidence.

## Owner-authorized Phase 3 research deliverables

The owner reaffirmed permission and directed upload of the completed academic deliverables to this private repository. The [Phase 3 portfolio](portfolio/phase3/README.md) contains the actual reports, aggregate results, figures, executed notebook, validation evidence and downloadable ZIP. Earlier local-only statements record the historical release decision; the owner's subsequent authorization applies to this private deliverable collection. See its permission record and publication provenance.

Publication copies preserve actual numerical findings and genuine execution outputs while removing source identifiers and machine-specific paths. Original local evidence and earlier portfolio files remain unchanged. Raw review text, user identifiers, source/processed datasets, record-level predictions, trained weights, embedding caches, credentials and virtual environments remain excluded under the standing project constraints. Repository visibility remains private. AI assistance, incomplete human validation, the small new cohort and negative/inconclusive findings remain disclosed in the reports.
