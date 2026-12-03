# Windows reproduction and continuation

Run commands from C:\Users\RR\Yelp-JSON. The isolated .venv was installed offline from recovered local wheels; system Python and other projects were not modified. requirements.lock records the actual environment, excluding the editable project path. Standard online reconstruction is python -m venv .venv followed by .\.venv\Scripts\python.exe -m pip install -r requirements.lock and -m pip install --no-deps --no-build-isolation -e .; the current sandbox cannot reach PyPI. Offline use adds --no-index --find-links .wheelhouse. Recover wheels with python scripts/recover_wheels.py if authorized caches exist.

```powershell
$env:OMP_NUM_THREADS='2'
$env:MKL_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
$env:PYTHONIOENCODING='utf-8'
.\.venv\Scripts\python.exe -m yelplens.cli environment
.\.venv\Scripts\python.exe -m yelplens.cli permission-status
.\.venv\Scripts\python.exe -m yelplens.cli prepare
.\.venv\Scripts\python.exe -m yelplens.cli pilot
.\.venv\Scripts\python.exe -m yelplens.cli main
.\.venv\Scripts\python.exe -m yelplens.cli verify --stage main
.\.venv\Scripts\python.exe -m yelplens.cli report
.\.venv\Scripts\python.exe -m yelplens.cli dashboard
```

The permission record must reflect actual owner confirmation; do not manufacture one to bypass the gate. Review actual source coverage before freezing the protocol. Main requires a completed real pilot. If embeddings are unavailable, obtain the identified free checkpoint through its official source; do not call a paid API. Current custom encoder parity remains a scientific gate to interpretation. Dashboard URL:http://127.0.0.1:8501.

Use a new nonexistent workspace-local pytest temporary path on each run, e.g. --basetemp=runs/pytest_new_unique_name; pytest may remove a reused temporary directory. Run .\.venv\Scripts\python.exe -m pytest -q --basetemp=runs/pytest_new_unique_name --junitxml=runs/tests.xml. Tests use synthetic fixtures in isolated temporary roots only. scripts/browser_validation.py tests the running app; scripts/clean_install.py records independent installation evidence. Outputs under runs/, research/results/, models/ and data/ remain local.

Byte-offset source checkpoints verify source size/mtime/business hash. Embedding SQLite records key weights/revision/preprocessing/text hash; each missing batch commits immediately. Restarting later pipeline stages currently refits inexpensive models/topics. Independent verifier recomputes saved prediction metrics; full real interval/business/dashboard parity remains outstanding. No cross-platform or Docker result is implied.
