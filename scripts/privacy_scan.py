"""Scan staged paths/content before commit/push without printing matched secrets."""
from pathlib import Path
import argparse
import json
import re
import subprocess
from yelplens.common import ROOT,write_json,read_json,filehash

def git(*args):
    return subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}',*args],cwd=ROOT)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--working-tree',action='store_true');args=parser.parse_args()
    paths=git('ls-files','--cached','--others','--exclude-standard').decode().splitlines() if args.working_tree else git('diff','--cached','--name-only','--diff-filter=ACM').decode().splitlines()
    if not paths:
        paths=git('ls-files').decode().splitlines()
    if not paths:
        report={'status':'blocked','files_scanned':0,'findings':[],'reason':'No staged/tracked files; Git index writes were denied. This is not a passing scan.'}
        write_json(ROOT/'runs/privacy_scan.json',report);print(json.dumps(report,indent=2));raise SystemExit(2)
    forbidden=['Yelp JSON/','data/','runs/','models/','.venv/','.wheelhouse/','research/results/','research/figures/','docs/local/','technical_handoff/local/']
    prohibited_suffix={'.parquet','.sqlite','.bin','.joblib','.npz','.npy','.tar','.pdf','.pem','.key'}
    patterns={
        'private_key':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
        'github_token':re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,})'),
        'aws_access_key':re.compile(r'(?:AKIA|ASIA)[A-Z0-9]{16}'),
        'real_looking_record_id':re.compile(r'''["'](?:review_id|user_id)["']\s*:\s*["'][A-Za-z0-9_-]{22}["']''')}
    findings=[]
    portfolio=ROOT/'runs/portfolio_upload_manifest.json'
    permitted={}
    if portfolio.exists():
        manifest=read_json(portfolio)
        if manifest.get('privacy_scan',{}).get('status')=='passed':permitted={r['path']:r['sha256'] for r in manifest['files']}
    for name in paths:
        if name.startswith('portfolio/'):
            if permitted.get(name)==filehash(ROOT/name):continue
            findings.append({'file':name,'reason':'unreviewed portfolio copy or changed content'});continue
        if any(name.startswith(p) for p in forbidden) or Path(name).suffix in prohibited_suffix:
            findings.append({'file':name,'reason':'restricted artifact path/type'});continue
        raw=(ROOT/name).read_bytes() if args.working_tree else git('show',':'+name)
        if len(raw)>2*1024**2:findings.append({'file':name,'reason':'unexpected large file'});continue
        text=raw.decode('utf-8')
        for rule,pattern in patterns.items():
            for match in pattern.finditer(text):findings.append({'file':name,'reason':rule,'line':text[:match.start()].count('\n')+1})
        if name.endswith('.ipynb'):
            nb=json.loads(text)
            if any(c.get('outputs') or c.get('attachments') for c in nb['cells']):findings.append({'file':name,'reason':'notebook outputs/attachments require separate privacy review'})
    report={'status':'passed' if not findings else 'failed','files_scanned':len(paths),'findings':findings,'scope':('working-tree candidate content; not a staged/final-push scan' if args.working_tree else 'staged/tracked content')+'; heuristic secrets and restricted-artifact scan, not proof of legal redistribution permission'}
    write_json(ROOT/('runs/privacy_candidates.json' if args.working_tree else 'runs/privacy_scan.json'),report);print(json.dumps(report,indent=2))
    if findings:raise SystemExit(1)

if __name__=='__main__':main()
