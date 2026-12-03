"""Preserve actual child exit code and merge logs without PowerShell warning errors."""
import subprocess
import sys
from pathlib import Path

log=Path(sys.argv[1]);log.parent.mkdir(parents=True,exist_ok=True)
with log.open('w',encoding='utf-8') as stream:
    result=subprocess.run([sys.executable,'-m',*sys.argv[2:]],stdout=stream,stderr=subprocess.STDOUT)
raise SystemExit(result.returncode)
