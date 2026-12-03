"""Export bounded chunks of code-only files for the authorized GitHub connector.

No raw/restricted data or findings are included. Use only after the candidate
privacy scan succeeds. This does not work around local .git write restrictions;
publication uses the separate authenticated GitHub connector capability.
"""
import argparse
import json
import hashlib
import subprocess
from pathlib import Path
from yelplens.common import ROOT,read_json,write_json,filehash

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--chunk',type=int,default=-1);args=parser.parse_args()
    scan=read_json(ROOT/'runs/privacy_candidates.json')
    if scan['status']!='passed':raise RuntimeError('Candidate privacy scan must pass first')
    paths=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    # Conservative allowlist. Findings are local regardless of private visibility.
    accepted=[]
    for name in sorted(set(paths)):
        if name.startswith(('src/','scripts/','tests/','app/','configs/','docs/')) or name in ['.gitignore','README.md','pyproject.toml','requirements.lock','references.bib','reference/original/README.md','technical_handoff/CONTRIBUTION_RECORD.md','technical_handoff/RELEASE_CHECKLIST.md','notebooks/audit_evidence.ipynb','notebooks/research_evidence.ipynb','notebooks/phase2_evidence.ipynb']:
            accepted.append(name)
    chunks=[];current=[];size=0
    for name in accepted:
        text=(ROOT/name).read_bytes().decode('utf-8');entry={'path':name,'mode':'100644','type':'blob','content':text}
        if current and size+len(text.encode())>16000:chunks.append(current);current=[];size=0
        current.append(entry);size+=len(text.encode())
    if current:chunks.append(current)
    if args.chunk<0:
        manifest={'files':[{'path':name,'bytes':(ROOT/name).stat().st_size,'sha256':filehash(ROOT/name),'git_blob_sha1':hashlib.sha1(b'blob '+str((ROOT/name).stat().st_size).encode()+b'\0'+(ROOT/name).read_bytes()).hexdigest()} for name in accepted],'chunks':len(chunks),'purpose':'private code and prospective-method release; actual findings/text/artifacts remain local'}
        write_json(ROOT/'runs/release_candidates.json',manifest);print(json.dumps({'chunks':len(chunks),'file_count':len(accepted),'paths':accepted}))
    else:print(json.dumps(chunks[args.chunk],ensure_ascii=True))

if __name__=='__main__':main()
