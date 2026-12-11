# YelpLens
### What happens to sentiment models when review language changes?

YelpLens is a study of temporal NLP reliability built from an MS Business Analytics team project. It asks whether sentiment classifiers and topic representations remain reliable over time, whether inexpensive contextual-model adaptation helps, and whether textual information improves future business-outcome predictions beyond rating history.

The work treats star ratings as noisy sentiment proxies, not independently annotated sentiment. Review data and record-level predictions are not distributed in the academic portfolio.

[Research notebook](RESEARCH_WALKTHROUGH.ipynb) · [Executed notebook](RESEARCH_WALKTHROUGH_EXECUTED.ipynb) · [Execution receipt](RESEARCH_EXECUTION_RECEIPT.json) · [Executed Phase 3 notebook](portfolio/phase3/notebooks/PHASE3_EXECUTED_RESEARCH.ipynb) · [Manuscript](portfolio/phase3/reports/UNPUBLISHED_MANUSCRIPT.md) · [Repository map](REPOSITORY_MAP.md)

![Observed accuracy and estimated inference cost](portfolio/phase3/figures/accuracy_efficiency.png)

## What the experiments show

The frozen main study uses 29,992 reviews. Phase 3 adds a new restaurant cohort of 1,065 reviews across 343 restaurants, below its planned size; those results are exploratory.

| Question | Recorded result |
| --- | --- |
| Does adaptation generalize to the new cohort? | MiniLM, E5 and BGE adaptation contrasts have intervals spanning zero |
| Does focal loss improve macro-F1 over ordinary logistic regression? | Exploratory +4.58 pp on temporal seen restaurants and +6.62 pp on unseen restaurants |
| Does focal loss improve over ordinary MLP? | Both matched contrasts have intervals spanning zero |
| Can selective prediction reduce errors? | Exploratory error reduction 6.43 pp (95% interval 5.22–7.83 pp), at 83.00% coverage |
| Do stronger NLP features improve business prediction? | Incremental benefit over rating history was not established |

Selective prediction rejects more three-star proxy reviews, so coverage differences matter. Latency estimates in the figure combine separately measured encoder/head costs; they are not production request timings.

![Adaptation comparison](portfolio/phase3/figures/adaptation_cluster_intervals.png)

## From source data to research results

| Stage | Implementation | Evidence / configuration |
| --- | --- | --- |
| 1. Source extraction | Streaming JSONL, eligibility, deduplication, SQLite checkpoints and local Parquet cohorts | [Data](src/yelplens/data.py), [cohort](src/yelplens/phase3/cohort.py), [provenance](docs/DATA_PROVENANCE.md) |
| 2. Temporal protocol | 2015–2018 train, 2019 development, 2020 calibration, 2021 test; restaurant-disjoint comparisons | [Protocol](docs/RESEARCH_PROTOCOL.md), [Phase 3 settings](configs/phase3.yaml), [owner report](portfolio/phase3/handoff/FINAL_OWNER_HANDOFF.md) |
| 3. Sentiment baselines | Lexical and contextual heads; MiniLM, E5, BGE; class weighting, focal and ordinal models | [Sentiment](src/yelplens/sentiment.py), [encoders](src/yelplens/phase3/encoders.py), [benchmark](src/yelplens/phase3/benchmark.py), [minority heads](src/yelplens/phase3/neutral.py) |
| 4. Adaptation and reliability | Last-block/LoRA comparisons, calibration, abstention, frozen decisions | [Adaptation](src/yelplens/phase3/adaptation.py), [reliability](src/yelplens/phase3/reliability.py), [assessment](src/yelplens/phase3/assessment.py) |
| 5. Semantic drift | LDA/NMF/contextual topics, actual BERTopic, alignment and outlier/coverage analysis | [Topics](src/yelplens/phase3/topics.py), [temporal alignment](src/yelplens/phase3/temporal_topics.py), [Phase 3 topic evidence](portfolio/phase3/results/full_topic_benchmark.json) |
| 6. Business backtests | Historical eligibility, future outcome windows and rating-only baselines | [Business models](src/yelplens/phase3/business.py), [encoder sensitivity](src/yelplens/phase3/business_encoder.py) |
| 7. Statistical and software validation | Restaurant-cluster intervals, multiplicity, metric verification, clean installation and browser checks | [Statistics](src/yelplens/phase3/statistics.py), [final verification](src/yelplens/phase3/final_verify.py), [validation archive](portfolio/phase3/validation/) |

Phase 1 and Phase 2 are preserved in [the earlier academic portfolio](portfolio/README.md); [Phase 3](portfolio/phase3/README.md) is the targeted extension. Earlier blocked model-access statements describe historical conditions, not all of the later experiments.

## Explore and reproduce

1. Clone this private repository using authorized access. Read [data terms](docs/DATA_LICENSE.md), [mathematical methodology](docs/PHASE3_MATHEMATICAL_FOUNDATIONS.md) and [reconstruction](docs/PHASE3_RECONSTRUCTION.md).
2. Browse [committed results](portfolio/phase3/results/), [figures](portfolio/phase3/figures/) and the executed notebook. For interactive comparisons, open the research walkthrough with JupyterLab, pandas, NumPy, Matplotlib and ipywidgets.
3. Full training requires separately authorized source data, original classifier environment and a compatible Python 3.12 Phase 3 encoder/BERTopic environment. Use [setup and model pins](docs/PHASE3_METHODS.md) and [runtime lock](requirements-phase3-runtime.lock); do not unpickle across incompatible environments.
4. Check the local stage status before resuming, and use a separate output location for changed experiments. Original empirical outputs must not be silently overwritten.
5. Launch the local evidence dashboard once the required environment and artifacts exist:

```powershell
.\.venv\Scripts\python.exe scripts\phase3_status.py
.\.venv\Scripts\python.exe -m yelplens.phase3.dashboard --port 8502
```

Open http://127.0.0.1:8502. Missing artifacts are displayed as unavailable. The [validation records](portfolio/phase3/validation/) document prior browser and clean-install checks, not a public deployment.

## Research boundaries

[Consolidated research report](portfolio/phase3/reports/FINAL_CONSOLIDATED_RESEARCH_REPORT.md) · [Limitations](docs/RESEARCH_LIMITATIONS.md) · [Contribution record](portfolio/phase3/reports/CONTRIBUTION_AND_AI_ASSISTANCE.md)

Unpublished empirical work. Genuine independent human annotation is pending; the small new cohort and negative business-value result limit conclusions. Owner authorization for private academic upload does not independently establish rights-holder permission. Keep restricted artifacts local and do not publish the repository without rights review.

## Evidence verification

[Full-table numerical reanalysis](EVIDENCE_REANALYSIS.json) · [Source screening inventory](review/source_inventory/README.md) · [Run the source and notebook validation](RESEARCH_EXECUTION.md). The audit distinguishes recalculation from fresh training and records failure states explicitly.
