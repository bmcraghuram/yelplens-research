"""Hash actual authored/evidence artifacts without including restricted payloads."""
from pathlib import Path
import subprocess
from yelplens.common import ROOT,filehash,write_json

paths=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
artifacts=[]
for name in sorted(set(paths)):
    f=ROOT/name
    if f.is_file():artifacts.append({'path':name,'bytes':f.stat().st_size,'sha256':filehash(f),'class':'authored_candidate; staged scan and license review still required'})
for name in ['runs/tests.xml','runs/browser_validation.json','runs/environment.json','runs/notebook_execution.json','runs/encoder_smoke.json','runs/clean_install.json','runs/privacy_scan.json','runs/privacy_candidates.json','docs/ORIGINAL_PROJECT_AUDIT.md','docs/CONSOLIDATED_RESEARCH_REPORT.md','notebooks/audit_evidence_executed_LOCAL.ipynb']:
    f=ROOT/name
    if f.exists():artifacts.append({'path':name,'bytes':f.stat().st_size,'sha256':filehash(f),'class':'local audit/QA evidence; not approved for upload'})
write_json(ROOT/'technical_handoff/ARTIFACT_MANIFEST.json',{'status':'local partial inventory; not a release attestation','artifacts':artifacts,'restricted_data':'payloads excluded; input hashes recorded separately','release_commit':None})
print('Hashed',len(artifacts),'authored and evidence files')
