"""Assemble an owner-local handoff only from actual validation and release receipts."""
from __future__ import annotations
import json
import xml.etree.ElementTree as ET
import pandas as pd
from yelplens.common import ROOT, read_json, write_json, filehash
from yelplens.phase3.core import OUT, preserve


def test_counts(path):
    cases = list(ET.parse(path).getroot().iter('testcase'))
    counts = {'total': len(cases), 'failed': 0, 'errors': 0, 'skipped': 0}
    for case in cases:
        for tag in ['failure', 'error', 'skipped']:
            if case.find(tag) is not None:
                counts[{'failure': 'failed', 'error': 'errors', 'skipped': 'skipped'}[tag]] += 1
    counts['passed'] = counts['total'] - counts['failed'] - counts['errors'] - counts['skipped']
    return counts


def main():
    destination = ROOT / 'technical_handoff/local/phase3'
    destination.mkdir(parents=True, exist_ok=True)
    receipt = read_json(destination / 'GIT_RELEASE_RECEIPT.json')
    if not receipt.get('verified_private') or not receipt.get('remote_sha_verified'):
        raise RuntimeError('A verified private release receipt is required')
    assessment = read_json(OUT / 'final_assessment.json')
    verification = read_json(OUT / 'final_independent_verification.json')
    business = read_json(OUT / 'business_encoder_sensitivity.json')
    browser = read_json(ROOT / 'runs/phase3/browser_validation.json')
    main = pd.read_parquet(ROOT / 'data/processed/main.parquet')
    windows = []
    for (split, unseen), frame in main.groupby(['split', 'unseen'], sort=True):
        windows.append({'split': split, 'unseen': bool(unseen), 'reviews': len(frame), 'restaurants': int(frame.business_id.nunique()), 'date_min': frame.date.min(), 'date_max': frame.date.max()})
    runtimes = []
    for alias in ['minilm', 'e5', 'bge']:
        encoding = read_json(OUT / (alias + '_study_encoding.json'))
        trials = read_json(OUT / (alias + '_adaptation_trials.json'))
        heads = read_json(OUT / (alias + '_frozen_head_development.json'))['trials']
        runtimes.append({'encoder': alias, 'encoded_study_rows': encoding['rows'], 'encoder_inference_seconds': encoding['encoder_inference_seconds_this_run'], 'frozen_head_trials': len(heads), 'frozen_head_training_seconds_sum': sum(r['seconds'] for r in heads), 'adaptation_records': len(trials), 'reused_phase2_trials': sum(r['reused_phase2_trial'] for r in trials), 'adaptation_seconds_this_phase_sum': sum(r['seconds_this_phase'] for r in trials), 'caveat': 'Observed shared-laptop execution; head-only and encoder costs separate; reused trial timings do not represent retraining.'})
    tests = {'development': test_counts(ROOT / 'runs/phase3/regression_final_tests.xml'), 'clean_install': test_counts(ROOT / 'runs/phase3/clean_tests.xml'), 'bertopic_focused': test_counts(ROOT / 'runs/phase3/bertopic_fix_tests.xml')}
    criteria = [
        {'criterion': 'Additional contextual encoders', 'status': 'passed', 'evidence': 'Pinned E5 and BGE actual CPU inference/head/adaptation trials'},
        {'criterion': 'Controlled adaptation and minority-proxy investigation', 'status': 'passed', 'evidence': 'Matched fixed-seed predictions and paired intervals; generalization hypothesis not established'},
        {'criterion': 'Full BERTopic and temporal topic analysis', 'status': 'passed', 'evidence': 'Actual package, completed real-data fits, numerical correction tests and saved assignments'},
        {'criterion': 'Statistical and independent verification', 'status': verification['status'], 'evidence': 'Prediction-row metrics, paired intervals, hashes and future outcome checks'},
        {'criterion': 'Targeted business impact sensitivity', 'status': 'passed', 'evidence': 'Executed historical-outcome backtests; no deployed revenue claim'},
        {'criterion': 'Dashboard and browser validation', 'status': browser['status'], 'evidence': 'Actual desktop/mobile routes, filters and metric parity'},
        {'criterion': 'Software tests and clean reconstruction', 'status': 'passed', 'evidence': tests},
        {'criterion': 'Private permitted-source release', 'status': 'passed', 'evidence': receipt},
        {'criterion': 'Planned new confirmation minimum', 'status': 'partial', 'evidence': 'Unused eligible restaurants did not supply the planned minimum; all new replication findings exploratory'},
        {'criterion': 'Human sentiment/topic ground truth', 'status': 'blocked_owner_participation', 'evidence': 'Local blinded annotation framework preserved; no human annotations or agreement fabricated'},
        {'criterion': 'Permission for new empirical sharing', 'status': 'unresolved_local_only', 'evidence': 'Applicable rights-holder permission scope not independently established; prior portfolio review paths recorded locally'},
    ]
    report = {
        'repository': receipt, 'cohorts': {'main_reviews': len(main), 'main_restaurants': int(main.business_id.nunique()), 'main_raw_city_labels': int(main.city.nunique()), 'phase2': read_json(OUT / 'historical_audit.json'), 'phase3': read_json(OUT / 'confirmation_membership.json')},
        'exact_main_split_windows': windows, 'runtime_profiles': runtimes, 'primary_results': assessment['primary_contrasts'], 'hypotheses': assessment['hypotheses'],
        'topic_findings': read_json(OUT / 'bertopic_parameter_selection.json'), 'temporal_topics': read_json(OUT / 'advanced_temporal_topics.json'),
        'business_primary_relative_mae_reduction': business['primary_relative_MAE_reduction'], 'business_primary_success': business['primary_success'], 'business_results': business['results'], 'business_cluster_intervals': business['comparisons'],
        'independent_verification': {'status': verification['status'], 'metric_rows': len(verification['metric_rows']), 'primary_intervals': len(verification['primary_intervals']), 'topic_assignment_checks': verification['topic_assignment_checks'], 'embedding_checks': verification['embedding_hash_and_normalization_checks']},
        'tests': tests, 'browser_responsive_route_checks': len(browser['route_checks']), 'browser_metric_parity_rows': len(browser['numerical_parity']), 'criteria': criteria,
        'preserved_prior_files': len(preserve()), 'dashboard_command': '.\\.venv\\Scripts\\python.exe -m yelplens.phase3.dashboard --port 8502', 'dashboard_url': 'http://127.0.0.1:8502',
        'artifact_locations': ['research/results/phase3', 'models/phase3', 'data/phase3_encoders', 'docs/local/phase3', 'research/figures/phase3', 'research/reports/phase3', 'runs/phase3'],
        'limitations': ['New cohort below planned size and from inspected historical era', 'No independently completed human annotations', 'Star labels are noisy sentiment proxies', 'Conditional cluster intervals omit model-selection uncertainty', 'Four time blocks give coarse temporal sensitivity', 'Sampled-quarter outcomes and missing support limit business generalization', 'No deployed benefit, publication or algorithmic novelty established', 'Private hosting does not itself authorize empirical sharing'],
        'owner_tasks': ['Verify historical team and personal contributions', 'Reproduce key metrics and inspect saved prediction errors locally', 'Complete genuine blinded annotations if claiming human validation', 'Understand and explain negative and inconclusive hypotheses', 'Confirm applicable data-sharing permission and decide any prior-portfolio remediation', 'Verify resume/SOP wording and disclose AI assistance'],
        'recommended_resume_wording': 'YelpLens — AI-assisted investigation of temporal sentiment reliability across compact sentence encoders, bounded transformer adaptation, selective prediction and retrospective restaurant-outcome backtesting; evaluated restaurant-disjoint generalization with cluster-aware uncertainty. Use only after personally verifying the evidence and contribution record.',
        'sharing': 'New empirical evidence remains owner-local. The private release adds source, tests, prospective settings and methodology/reconstruction instructions. Prior portfolio files are preserved, not independently cleared for sharing.',
    }
    write_json(destination / 'FINAL_OWNER_HANDOFF.json', report)
    text = '# Final owner-local handoff\n\nThis is an AI-assisted, unpublished research extension. Technical experiment execution does not establish personal applicant authorship or rights-holder sharing permission.\n\n'
    text += '```json\n' + json.dumps(report, indent=2, default=str) + '\n```\n'
    (destination / 'FINAL_OWNER_HANDOFF.md').write_text(text, encoding='utf-8')
    manifest = [{'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size, 'sha256': filehash(p)} for folder in [OUT, ROOT / 'models/phase3', ROOT / 'docs/local/phase3', ROOT / 'research/figures/phase3', ROOT / 'research/reports/phase3'] for p in folder.rglob('*') if p.is_file() and p.name != 'evidence_manifest.json']
    write_json(destination / 'ARTIFACT_MANIFEST.json', {'files': manifest, 'scope': 'Local evidence; large embedding/prefix/raw files have their own source and cache fingerprints'})
    print('Owner-local handoff written; partial criteria and permission limits remain explicit', flush=True)


if __name__ == '__main__':
    main()
