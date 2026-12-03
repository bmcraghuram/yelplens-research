# Contextual model access and intended usage

Candidate comparisons require official metadata, a license check, a pinned revision and correct model-specific inputs before execution. Availability of a model card is not evidence that weights were downloaded or evaluated.

| Candidate | Official source | License in model card | Intended encoding |
| --- | --- | --- | --- |
| MiniLM-L6 | [Sentence Transformers](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | Apache-2.0 | Mean pooling with attention mask, normalized sentence embedding |
| E5-small-v2 | [Microsoft E5](https://huggingface.co/intfloat/e5-small-v2) | MIT | Masked mean pooling and normalization; query prefix for classification features |
| BGE-small-en-v1.5 | [BAAI](https://huggingface.co/BAAI/bge-small-en-v1.5) | MIT | CLS representation and normalization; distinguish retrieval query instructions from nonretrieval classification |
| Nomic Embed v1.5 | [Nomic](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5) | Apache-2.0 | Task prefix, including classification; model-card pooling and normalization; custom architecture compatibility required |
| ModernBERT Embed Base | [Nomic ModernBERT](https://huggingface.co/nomic-ai/modernbert-embed-base) | Apache-2.0 | Follow task-prefix and pooling requirements; newer Transformers compatibility required |

Only an authorized locally cached checkpoint can execute without network access. The observed Phase2 environment denied direct Hugging Face requests with WinError10013, and extra candidate weights were not cached. Their immutable revisions remain unresolved. Do not invent pinned revisions or substitute a model-card description for an experiment.

The existing cached MiniLM revision is recorded by the encoder module and local model provenance. Controlled adaptation retains its first five layers and compares last-layer changes against matched frozen heads at the same maximum sequence length. It is not an experiment with additional encoder families.

An offline BERTopic installation attempt found no compatible cached external `hdbscan` distribution. The local attempt log captures the exact resolver error. The standard library supplied by scikit-learn offers a distinct HDBSCAN estimator that supports a separately named PCA/density baseline; it does not satisfy the full UMAP + external HDBSCAN + BERTopic pipeline. No dependency blocker is treated as a successful installation.
