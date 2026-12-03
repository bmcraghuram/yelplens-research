# Observed environment

Inspected on2026-12-03T20:06:30.961285+00:00. OS:Windows-11-10.0.26300-SP0; architecture:AMD64. Physical cores:4; logical CPUs:8. RAM:16.99 GB; available at inspection:7.09 GB. Free disk:208.28 GB. Available memory changes with other applications.

Only Python3.14.8 was discoverable; the Python launcher reported no registered interpreters. No supported3.11/3.12 installation was found through available tools. The isolated .venv uses3.14.8. Network pip installation failed with Windows socket permission10013. An offline wheelhouse was recovered from the existing pip cache without modifying it; .venv was installed with --no-index. pip check passed. Exact observed versions are in requirements.lock. This lock is tested for the current Windows/Python combination; compatibility elsewhere is untested.

Use 2 threads for PyTorch, BLAS and OpenMP. The target process RSS budget is 3 GiB, leaving memory for the OS and existing applications. Actual pilot/main profiles are saved locally. Resource logs sample RSS every .25 seconds and report sampled maxima, not OS high-water marks. No GPU inference, paid API or cloud compute was used.

CIM CPU/OS queries and parent-directory listing were denied. psutil, platform and shutil supplied the usable resource readings. Model cache inspection found all-MiniLM-L6-v2 revision44eb4044493a3c34bc6d7faae1a71ec76665ebc6. Other model caches were not assumed. Git exists; gh is absent. GitHub connected authentication resolves to bmcraghuram; the connected repository list contained no dedicated Yelp research repository.

See runs/environment.json, runs/tests.xml, runs/clean_install.json and technical_handoff/FINAL_VALIDATION_REPORT.md for executed evidence. No Docker/cross-platform test is claimed.
