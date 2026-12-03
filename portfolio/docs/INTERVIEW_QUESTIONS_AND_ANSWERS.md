# Technical interview preparation

**Why TF-IDF before transformers?** It is a strong, inexpensive reference, preserves local phrases and exposes whether contextual compute adds useful information. Actual comparisons are in the local empirical report; independently verify them before use.

**How do Logistic Regression and SVM differ?** Logistic Regression optimizes probabilistic log loss with regularization; SVM optimizes margins. Raw SVM scores are not probabilities and require separate calibration.

**What does a frozen transformer contribute?** Context-dependent token processing and reusable sentence vectors. Freezing bounds CPU training costs and isolates representation versus head changes. Pretraining data may overlap evaluation domains/time; modern transfer is not a historically available deployment simulation.

**Why Sentence-BERT rather than raw CLS?** Sentence-level training and appropriate pooling produce comparable vectors. The exact checkpoint/pooling/truncation must be validated. Upstream tokenizer/vector parity was verified with documented offline compatibility shims.

**LDA versus NMF?** LDA is a generative discrete-word mixture; NMF is a nonnegative factorization typically applied to TF-IDF. Topic quality is empirical and coherence alone is insufficient.

**What is BERTopic?** An embedding/clustering/representation approach using c-TF-IDF; common pipelines use UMAP and HDBSCAN. This implementation uses a documented KMeans+c-TF-IDF alternative and must not be called full BERTopic.

**What does UMAP do?** Builds and optimizes a neighborhood-based low-dimensional representation. Distances and downstream clustering can change with its parameters/seed. It was historical code, not a newly executed method here.

**Why HDBSCAN?** Density-based clustering can identify clusters and noise without assigning every document to a cluster. Assignment coverage/outlier rates matter. The fixed-k alternative forces assignment and cannot represent the same noise behavior.

**Why align topics?** Topic numbers are arbitrary across fits. A common reference model supports longitudinal assignments; separate fits need shared-space matching, unmatched topics and uncertainty. Similar labels alone do not establish equivalence.

**JS divergence versus MMD?** JS compares discrete frequency distributions; MMD compares kernel mean embeddings and can detect broader representation differences. Neither alone proves a changed conditional sentiment function. The current MMD approximation is descriptive, not a calibrated formal test.

**What is concept drift?** A change in P(y|x), distinct from changes inP(x), P(y), restaurant composition or embedding means. Performance degradation plus careful controls may support further investigation; centroid changes alone do not establish it.

**Why calibration?** Confidence can be systematically misleading even when class predictions are accurate. Temperature is fitted on a dedicated calibration period; shifted future calibration must still be measured.

**What is selective prediction?** Abstain on uncertain cases, report accepted coverage and error. Use calibration-selected thresholds; selecting a threshold from final errors leaks labels. Overall risk may improve while minority-class coverage deteriorates.

**Where can temporal leakage arise?** Vocabulary fitting, topic discovery, threshold tuning, future business summaries, retrospective preprocessing choices, update labels or forecast horizon features. Same-review/near-duplicate contamination and previously unseen-business claims require separate audits.

**Why restaurant-cluster bootstrap?** Reviews from the same restaurant are dependent. The resampling unit preserves those observations and paired model comparisons. It does not automatically solve time shocks or reviewer cross-clustering.

**How is business value tested?** Next-quarter review outcomes against history-only baselines with information available at origin. A real retrospective backtest is saved locally; no deployed financial benefit is established.

**What is the main finding today?** Actual local results now distinguish supported, unsupported and exploratory findings. Read the local report, confidence intervals and verification evidence; do not assume every advanced model improved its baseline.

**What did you personally contribute?** Answer only from the dated contribution record. Historical group work, AI-generated implementation and your own review/reproduction must be distinguished. Do not claim independent human annotations, publication or novelty without evidence.
