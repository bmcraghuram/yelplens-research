"""Conservative path-level audit; never deletes previously released evidence."""
import re
from pathlib import Path
from pypdf import PdfReader
from yelplens.common import ROOT,filehash,write_json
from .core import OUT,save

def audit():
    agreements=[]
    for p in [ROOT/'Yelp JSON/yelp_dataset/Dataset_User_Agreement.pdf',ROOT/'Yelp JSON/Yelp Dataset Documentation & ToS copy.pdf']:
        text='\n'.join(page.extract_text() or '' for page in PdfReader(p).pages)
        agreements.append({'path':str(p.relative_to(ROOT)),'sha256':filehash(p),'contains_2021_terms':'February 16, 2021' in text,'contains_2023_terms':'July 7, 2023' in text,'academic_summary_exception':'excludes any disclosures necessary for academic purposes' in ' '.join(text.split()),'public_findings_review_clause':'Prior to any public presentation or publication' in text,'third_party_restriction':'share or make available the Data to any third party' in ' '.join(text.split())})
    rows=[]
    for p in sorted((ROOT/'portfolio').rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(ROOT).as_posix();scope='academic aggregate or derivative output; agreement scope/academic exception requires review'
        if p.suffix=='.zip':scope='archive containing the full prior deliverable set; evaluate all enclosed artifacts'
        elif '/notebooks/' in rel:scope='notebook may contain outputs or historical derived narrative; identifiers/quoted content and rights require review'
        elif '/figures/' in rel or '/reports/' in rel:scope='data-derived figure or manuscript; academic exception and any public-release review apply'
        elif '/validation/' in rel:scope='software/environment evidence; inspect embedded empirical metrics and machine-specific information'
        elif p.name=='PUBLICATION_PROVENANCE.json':scope='owner permission statement is not evidence of rights-holder authorization'
        rows.append({'remote_path':rel,'sha256':filehash(p),'classification':'review_required_not_independently_cleared','reason':scope,'action':'retain current evidence pending explicit owner remediation decision; do not expand distribution'})
    report={'status':'sharing permission unresolved; new empirical outputs local-only','agreements':agreements,'applicability':'Both2021 and2023 texts are present locally; exact download click-through/acquisition chain and rights-holder correspondence are not independently established. Do not assume the older public PDF supersedes the bundled2023 text.','interpretation':['Section4 restricts sharing source Data and includes an exception for disclosures necessary for academic purposes. The exception is not a blanket open-source dataset license.','Section3 requires review before public presentation/publication of findings. A private repository is not public presentation, but private hosting alone does not establish all derivative-sharing rights.','The owner statement i am permitted records owner authorization; it does not independently prove written rights-holder permission or establish the exact scope of an academic exception.','This is an implementation audit of observed terms, not a definitive legal determination that a violation occurred.'],'potentially_restricted_paths':rows,'remediation':['Freeze new empirical uploads. Preserve all local originals and existing Git history.','Obtain the applicable acceptance record and any rights-holder approval; document artifact scope and allowed audience.','If removal is required, ask the owner to authorize a regular deletion commit for exact paths; a regular deletion does not erase prior history.','Any history purge, remote artifact deletion, or repository access change requires separate explicit owner authorization. Do not force-push or rewrite history automatically.','Publish only source, tests, prospective protocol and methodology-only faculty summary while permission remains unresolved.'],'no_remote_deletions_or_history_rewrite':True,'official_reference':'https://s3-media0.fl.yelpcdn.com/assets/srv0/engineering_pages/dc1cabe7cb95/assets/vendor/Dataset_User_Agreement.pdf'}
    save('sharing_audit',report);folder=ROOT/'docs/local/phase3';folder.mkdir(parents=True,exist_ok=True)
    (folder/'DATA_SHARING_AUDIT.md').write_text('# Phase3 sharing audit\n\n'+report['applicability']+'\n\n'+'\n\n'.join(report['interpretation'])+'\n\n## Exact previously published paths requiring review\n\n'+'\n'.join('- '+r['remote_path']+' — '+r['reason'] for r in rows)+'\n\n## Proposed remediation; owner authorization required for any deletion\n\n'+'\n'.join(str(i+1)+'. '+s for i,s in enumerate(report['remediation'])),encoding='utf-8')
    print('Sharing audit saved; existing remote history preserved; new empirical publication paused',flush=True);return report

if __name__=='__main__':audit()
