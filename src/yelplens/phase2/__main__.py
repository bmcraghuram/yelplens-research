"""Resumable Phase2 stages; no repeated confirmation-driven model selection."""
import argparse
from .core import OUT,frozen,confirmation,dependencies

def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['all','audit','development','confirmation','business','monitoring','matched','topics','annotation','sensitivity','verify','report']);args=parser.parse_args();frozen()
    stages=['audit','development','confirmation','business','monitoring','matched','topics','annotation','sensitivity','verify','report'] if args.stage=='all' else [args.stage]
    from . import audit,encoder_adaptation,business,monitoring,matched_budget,topics,annotation,sensitivity,verify,reporting
    def evaluate_confirmation():
        import datetime as dt
        from yelplens.common import ROOT,filehash
        from .core import save
        frame=confirmation()
        save('pre_confirmation_freeze',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'amendment_sha256':filehash(ROOT/'configs/phase2_development_amendment.yaml'),'selection_sha256':filehash(OUT/'adaptation_selection.json'),'confirmation_previously_evaluated':False})
        return encoder_adaptation.confirmation(frame)
    operations={'audit':('phase1_audit',audit.run),'development':('adaptation_selection',encoder_adaptation.development),'confirmation':('adaptation_confirmation',evaluate_confirmation),'business':('business',business.run),'monitoring':('monitoring',monitoring.run),'matched':('matched_budget',matched_budget.run),'topics':('temporal_topics',topics.run),'annotation':('annotation_status',annotation.prepare),'sensitivity':('confirmation_sensitivity',sensitivity.run),'verify':('independent_verification',verify.run),'report':('report_generation',reporting.generate)}
    for stage in stages:
        artifact,operation=operations[stage]
        if args.stage=='all' and (OUT/(artifact+'.json')).exists():print('Resume: retained completed',stage);continue
        if stage=='confirmation' and (OUT/(artifact+'.json')).exists():print('Confirmation already evaluated; retained frozen results');continue
        operation()

if __name__=='__main__':main()
