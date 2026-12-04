# Phase 3 CPU reconstruction and evidence boundaries

The extension uses separate environments to preserve earlier execution. Use the original environment for saved scikit-learn classifier heads and the isolated Python 3.12 environment for Hugging Face encoders, controlled transformer adaptation and actual BERTopic. Do not unpickle classifier or topic objects across incompatible scikit-learn versions.

From the project directory in PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\phase3_status.py
.\.venv\Scripts\python.exe -m yelplens.phase3.dashboard --port 8502
```

The dashboard binds only to `127.0.0.1`; open `http://127.0.0.1:8502`. Actual empirical evidence must already exist locally. Missing stages display an unavailable state. The original application and its annotation forms remain available through this wrapper.

Run software validation without treating fixtures as research evidence:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv-phase3\Scripts\python.exe -m pytest tests\test_phase3_bertopic.py -q
.\.venv-phase3\Scripts\python.exe scripts\phase3_clean_validation.py
```

The clean-install script reconstructs an isolated environment using existing wheel caches and a portable resolved runtime lock. A missing wheel, installation failure or timeout must be reported rather than bypassed. It installs a noneditable project wheel outside the development checkout and executes software tests there. This is a Windows reconstruction check, not cross-platform validation.

Only after the actual experiments have finished:

```powershell
.\.venv\Scripts\python.exe -m yelplens.phase3.final_verify
.\.venv\Scripts\python.exe -m yelplens.phase3.report
.\.venv\Scripts\python.exe scripts\phase3_browser_validation.py
.\.venv-phase3\Scripts\python.exe scripts\phase3_notebook.py
```

Do not rerun expensive stages blindly. Existing completion records, model snapshots, embedding caches and per-fit topic checkpoints support resumption. Check `runs\phase3\live_status.json` and the stage log before starting another worker. Avoid multiple writers to the same cache or experiment.

The prospective settings are in `configs/phase3.yaml` and `configs/phase3_adaptation_details.yaml`. Official model pins and usage instructions are in `configs/phase3_models.yaml`. Setup uses `requirements-phase3.in`; `requirements-phase3-runtime.lock` records the resolved portable environment. CPU-only PyTorch wheels come from the official PyTorch CPU index when a legitimate online installation is needed. The setup script avoids Windows symlink requirements by using ordinary local model files.

Actual review text, identifiers, processed data, model checkpoints, embeddings, predictions, empirical reports, figures and executed outputs stay local pending applicable sharing permission. Source availability does not grant dataset rights. The owner must acquire the dataset through its authorized route and record applicable permission separately. Prior empirical uploads are preserved pending an explicit remediation decision; this document does not clear them for redistribution.

AI assistance contributed implementation, execution and draft analysis. The applicant must verify personal contributions, rerun important checks and understand negative findings before claiming authorship or using application wording.
