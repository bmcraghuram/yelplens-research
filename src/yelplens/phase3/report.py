"""Generate owner-only reports and figures from executed, verified evidence."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from yelplens.common import ROOT, read_json, filehash, write_json
from .core import OUT


def markdown_table(rows, columns):
    def value(x):
        if x is None:
            return 'Unavailable'
        if isinstance(x, float):
            return f'{x:.6f}'
        return str(x).replace('|', '\\|').replace('\n', ' ')
    return '| ' + ' | '.join(columns) + ' |\n|' + '|'.join(['---'] * len(columns)) + '|\n' + '\n'.join('| ' + ' | '.join(value(row.get(c)) for c in columns) + ' |' for row in rows)


def write(name, text):
    directory = ROOT / 'docs/local/phase3'
    directory.mkdir(parents=True, exist_ok=True)
    (directory / (name + '.md')).write_text(text + '\n', encoding='utf-8')


def evidence_section(title, name):
    path = OUT / (name + '.json')
    return '# ' + title + '\n\nOwner-only local research evidence. Sharing requires applicable permission.\n\n```json\n' + (json.dumps(read_json(path), indent=2) if path.exists() else json.dumps({'status': 'unavailable', 'artifact': name})) + '\n```\n'


def run():
    if not (OUT / 'final_sensitivity.json').exists():
        from .final_sensitivity import run as sensitivity
        sensitivity()
    evidence = read_json(OUT / 'final_assessment.json')
    verified = read_json(OUT / 'final_independent_verification.json')
    if verified['status'] != 'passed':
        raise RuntimeError('Final reports require independent numerical verification')
    membership = read_json(OUT / 'confirmation_membership.json')
    topic = read_json(OUT / 'full_topic_benchmark.json')
    temporal = read_json(OUT / 'advanced_temporal_topics.json')
    business = read_json(OUT / 'business_encoder_sensitivity.json')
    raw = pd.DataFrame(evidence['results'])
    fresh = raw[raw.group == 'new_restaurants_exploratory'].copy()
    fresh['variant'] = fresh.model.str.replace(r'_(21|42|123)$', '', regex=True)
    grouped = fresh.groupby(['encoder', 'experiment', 'variant'], dropna=False).agg(n=('n', 'first'), restaurants=('restaurants', 'first'), seeds=('model', 'size'), mean_macro_f1=('macro_f1', 'mean'), seed_sd_macro_f1=('macro_f1', 'std'), balanced_accuracy=('balanced_accuracy', 'mean')).reset_index()
    fixed = grouped[(grouped.experiment == 'adapted') & grouped.variant.str.contains('_3000')]
    hypothesis_table = markdown_table(evidence['hypotheses'], ['question', 'encoder', 'status', 'practical_criteria_met', 'proxy_criteria_met'])
    contrasts = markdown_table(evidence['primary_contrasts'], ['question', 'encoder', 'mean_macro_f1_difference', 'macro_difference_ci95', 'mean_class_f1_difference', 'class_difference_ci95', 'mean_full_minus_selective_error', 'error_reduction_ci95', 'mean_coverage', 'holm_p'])
    model_table = markdown_table(grouped.to_dict('records'), grouped.columns.tolist())
    business_table = markdown_table([r for r in business['results'] if r['support'] == 5], ['horizon', 'model', 'eligible_rows', 'evaluated_rows', 'restaurants', 'mae', 'rmse', 'alert_precision'])
    text = f'''# YelpLens Phase 3: final local research report

Unpublished, AI-assisted research extension. This report contains data-derived evidence and stays local pending applicable sharing permission.

## Abstract

This extension tests whether bounded encoder adaptation generalizes across pretrained representations, whether difficult three-star rating proxies can be recognized more reliably, whether full BERTopic yields stable usable topics, and whether selective prediction reduces error under restaurant shift. Actual CPU experiments reuse the historical main cohort rather than rebuilding the research. The new restaurant-disjoint evaluation contains {membership['reviews']} reviews from {membership['restaurants']} restaurants, below the planned minimum of {membership['minimum_target']}; all new replication findings are exploratory. No pandemic causality, algorithm novelty or deployed commercial benefit is asserted.

## Motivation and related work

Restaurant review models face changes in vocabulary, restaurant composition, rating prevalence and customer concerns. Predictive performance, covariate shift, topic prevalence and semantic meaning are distinct quantities. Established lexical classifiers, sentence encoders, BERTopic, calibration and selective prediction provide the methodological context. Verified earlier references remain in `references.bib`; official model revisions and usage requirements are recorded in `configs/phase3_models.yaml`. Three-star ratings are noisy mixed/neutral proxies, not expert sentiment labels. No human validation is claimed.

## Data, protocol and chronology

The historical main cohort and Phase 2 confirmation remain preserved and previously inspected. Source eligibility and historical cohort totals are independently audited in `historical_audit.json`. Training uses 2015–2018, development uses 2019, calibration uses 2020, and inspected temporal and new restaurant evaluations use 2021. The new cohort dates are {membership['date_min']} through {membership['date_max']}. Prior restaurants, review IDs, exact text hashes and screened near-duplicate components were excluded. The cohort is a same-era restaurant replication, not evidence about a new future era.

The prospective protocol and operational adaptation addendum were frozen before first new-cohort scoring. Model parameters, prediction files and calibration rules were hashed in `selection_freeze.json` before labels were opened. The later historical evaluation was not used to select new encoders or thresholds. Development selection and calibration separation are documented in source and artifact timestamps; no timestamp log can prove the absence of every possible manual inspection.

## Methods

The newly evaluated class counts are `{evidence['new_cohort_class_counts']}`. The small three-star proxy count particularly limits minority-class inference.

MiniLM, E5-small and BGE-small use immutable official snapshots, model-specific input prefixes and pooling, normalized 384-dimensional embeddings and a 128-token cross-encoder limit. The separate minority-class experiment reuses 256-token MiniLM features. These experiments must not be treated as an identical representation comparison. Frozen heads include logistic regression, Linear SVM, a small MLP and lexical-contextual fusion. Controlled final-block adaptation compares frozen linear initialization, head-only optimization, partial adaptation and rank-four query/value LoRA, with nested 1,000/3,000 samples and seeds 21, 42 and 123. Original MiniLM trials are reused only after exact development metric parity checks. Bounded epochs and early stopping do not establish full convergence.

Calibration temperatures and abstention cutoffs use the dedicated 2020 calibration subset. The primary selective operating rule is selected before scoring. Per-class rejection is reported, because lower overall risk can conceal disproportionate rejection of the mixed/neutral proxy class. Prototype confidence uses a documented unadapted embedding space shared across adaptation methods.

Actual BERTopic uses UMAP, external HDBSCAN and class-based TF-IDF. LDA, NMF, contextual K-means/c-TF-IDF and PCA/sklearn-HDBSCAN remain explicit alternatives. Density methods choose their own topic count. Seed and restaurant-bootstrap sensitivity, coverage, outliers, diversity and coherence are proxy evaluations; none establishes human interpretability. PCA/sklearn-HDBSCAN has no supported out-of-sample assignment and is unavailable for that metric.

## Cross-encoder and adaptation results

The following rows are seed means on the same newly scored restaurant cohort. Individual predictions and seed results remain locally available. Seed standard deviations are not sampling confidence intervals.

{model_table}

## Primary statistical comparisons

Paired restaurant-cluster resampling shares each draw across both models and all fixed seeds. Approximately 1,000 draws produce conditional intervals. Repeated seed predictions are not independent reviews. Five primary comparisons use Holm multiplicity correction. Practical thresholds are prespecified, and absence of a positive result is retained.

{contrasts}

## Hypothesis status

{hypothesis_table}

## Minority-class investigation and error analysis

Ordinary/weighted objectives, focal loss, balanced batches, ordinal logistic regression and feature fusion were selected on development data with macro-F1 and other-class guardrails. Improvements against a linear baseline do not isolate focal loss from architecture. The same-architecture MLP contrast is reported separately in `final_assessment.json`. Three-star ambiguity, mixed sentiment and rating-text disagreement require real human annotations. The existing local blinded annotation framework is preserved for two independent annotators; agreement is unavailable until actual independent records exist.

## Topic and temporal findings

Full BERTopic used encoder `{topic['encoder']}` on {topic['training_reviews']} training and {topic['development_reviews']} development reviews. Selected parameters are `{topic['bertopic_selected_parameters']}`. Topic words and all quality measures are in `full_topic_benchmark.json`. The earlier high-outlier density finding used a different sample/sequence length and is not an identical-data comparison. Period discovery uses {temporal['matched_reviews_per_year']} matched reviews per year, {temporal['persistent_restaurants']} persistent restaurants for sensitivity analysis, a shared retrospective vocabulary and rejection threshold {temporal['rejection_threshold']:.6f}. Rejected matches and split/merge candidate edges are not proof of new real-world concerns. Composition- and season-adjusted fixed-reference prevalence accompanies natural prevalence.

## Reliability

Final risk-coverage curves and classwise accepted counts are in `final_reliability.json`. Cutoffs come from calibration data, not new test labels. Test-set coverage at a risk target is descriptive curve information, not an operational threshold selected on test data. Pre-shift calibration is not assumed to transfer under restaurant or temporal shift.

## Targeted business-impact sensitivity

Strongest-development encoder/head selection is `{business['selected']['encoder']}/{business['selected']['method']}`. The study reuses historical rating baselines and fixed ridge settings, adds pre-calibration sentiment, topic-negative interactions and sparse-observation shrinkage, and evaluates future calendar quarters. Only historically eligible restaurants receive an issued prediction. Missing future outcomes remain explicit and do not retroactively replace unresolved alerts.

{business_table}

Primary relative MAE reduction is {business['primary_relative_MAE_reduction']:.6f}; the prespecified business success criterion was {business['primary_success']}. Signed paired effects and restaurant-cluster intervals are in `business_encoder_sensitivity.json`. Other support/horizon settings are exploratory sensitivity analyses and must not replace the primary result after inspection. Sparse outcomes and redundancy with prior ratings are plausible limitations, not experimentally proven explanations. No revenue, loyalty or actual cost reduction is measured.

## Independent verification and software validation

Business outcomes are computed from the sampled main-cohort reviews, not all source reviews or all customer visits. Sampling noise and future-conditioned original cohort construction limit population-level generalization even when forecast eligibility itself uses only past information. Improved latent features do not remove missing outcomes or sparse restaurant-quarter labels.

The independent program recomputed {len(verified['metric_rows'])} model/cohort metric rows and {len(verified['primary_intervals'])} primary uncertainty intervals from saved predictions. It checked membership, chronology, model/prediction hashes and future outcome construction. {verified['prior_files_preserved']} earlier files remain byte-identical. Exact software, reconstruction and browser outcomes are recorded separately under `runs/phase3`; missing evidence is not counted as a pass.

## Limitations, ethics and sharing

The new cohort is below planned size and belongs to the previously studied 2021 era. Conditional intervals do not include model-selection uncertainty; only a few temporal periods and bootstrap topic refits are available. Reviewer overlap can remain despite restaurant isolation. Pretrained corpus overlap cannot be ruled out. Truncation and rating noise limit sentiment interpretation. Topic names are AI/researcher-assisted interpretations rather than expert annotations. Computational costs are shared-laptop observations, not isolated hardware benchmarks. Original negative business and inconclusive drift-triggered update findings remain preserved. Covariate drift is not proof of concept drift.

The applicable Yelp agreement and academic exception require scope-specific review. Owner authorization alone does not establish rights-holder permission. New empirical reports, figures, executed outputs, predictions, review text, identifiers, learned artifacts and model caches remain local. Previously uploaded portfolio paths are listed in the local sharing audit for remediation review; no history is rewritten or evidence deleted without authorization.

## Contributions and reproducibility

The owner supplied the original academic project, authorized local data and ran the separate environment/model setup. AI assistance implemented and ran this extension, analysis, tests and draft documentation. The applicant must personally inspect results, understand limitations and verify each contribution before claiming authorship. The manuscript is unpublished and has not been peer reviewed. Exact environments, revisions, seeds, checkpoints, predictions, hashes, source and Windows reconstruction commands support independent inspection.

## Conclusion

The hypothesis table records what the executed evidence supports and what remains unsupported or inconclusive. Positive results are not a requirement for a credible research portfolio. Further model searching is outside this final targeted iteration. Actual independent human validation and sharing-permission review remain owner tasks.
'''
    write('FINAL_CONSOLIDATED_RESEARCH_REPORT', text)
    write('UNPUBLISHED_MANUSCRIPT', text.replace('# YelpLens Phase 3: final local research report', '# Unpublished manuscript draft: temporal sentiment reliability across compact encoder families', 1))
    for name, title, artifact in [
        ('PHASE1_EMPIRICAL_AUDIT', 'Audit of previously inspected empirical evidence', 'historical_audit'),
        ('CONTEXTUAL_ENCODER_BENCHMARK', 'Contextual encoder benchmark', 'final_assessment'),
        ('TRANSFORMER_ADAPTATION_REPORT', 'Adaptation generalization and ablations', 'final_assessment'),
        ('TEMPORAL_TOPIC_DISCOVERY_REPORT', 'Retrospective temporal topic discovery', 'advanced_temporal_topics'),
        ('FULL_BERTOPIC_REPORT', 'Full BERTopic and simpler-method comparison', 'full_topic_benchmark'),
        ('UNCERTAINTY_REPORT', 'Calibration and selective prediction', 'final_reliability'),
        ('BUSINESS_PREDICTIVE_IMPACT_REPORT', 'Targeted predictive impact sensitivity', 'business_encoder_sensitivity'),
        ('INDEPENDENT_VERIFICATION_REPORT', 'Independent numerical verification', 'final_independent_verification'),
        ('STATISTICAL_ANALYSIS_REPORT', 'Primary endpoints and corrected comparisons', 'final_assessment'),
        ('ROBUSTNESS_SENSITIVITY_REPORT', 'Exploratory subgroup and time-block sensitivity', 'final_sensitivity'),
    ]:
        write(name, evidence_section(title, artifact))
    write('PHASE3_PROSPECTIVE_PROTOCOL', '# Frozen prospective protocol\n\n```yaml\n' + (ROOT / 'configs/phase3.yaml').read_text() + '\n```\n\n```json\n' + json.dumps(read_json(OUT / 'protocol_freeze.json'), indent=2) + '\n```')
    write('RESEARCH_LIMITATIONS', text.split('## Limitations, ethics and sharing')[1].split('## Contributions')[0])
    write('FAILURE_ANALYSIS_REPORT', '# Failure analysis\n\nThree-star rating proxies can be mixed, ambiguous or inconsistent with text. Class-specific F1 and rejection are reported; actual human annotation remains pending. See `final_assessment.json` and `final_reliability.json`. Computational failures and corrected attempts are preserved in `runs/phase3`; software fixtures are not research reviews.\n\n' + markdown_table([r for r in evidence['secondary_contrasts'] if 'architecture' in r.get('analysis', '')], ['analysis', 'mean_macro_f1_difference', 'macro_difference_ci95']))
    write('CONTRIBUTION_AND_AI_ASSISTANCE', '# Contribution record\n\nOwner: supplied historical academic work, authorized dataset/repository access and executed the separate dependency/model bootstrap. Historical team member contributions require owner verification.\n\nAI assistance: code, experimental execution, statistics, verification, application views and draft documentation in this extension. No unaided applicant authorship or human annotations are inferred.\n\nOwner checklist: reproduce metrics; inspect split hashes; explain every primary comparison; inspect class errors locally; complete genuine independent annotations if claimed; understand uncertainty and negative findings; confirm applicable sharing permission; verify exact personal/team contributions before using application wording.')
    write('PHD_APPLICATION_WORDING', '# Draft application wording requiring owner verification\n\nResume: “YelpLens — AI-assisted research extension examining temporal sentiment reliability, compact sentence encoders, bounded transformer adaptation and retrospective restaurant-outcome prediction; evaluated restaurant-disjoint generalization and cluster-aware uncertainty.”\n\nSOP: “My historical Yelp review project motivated a subsequent AI-assisted investigation into temporal generalization, rating-label noise and uncertainty-aware NLP. I am independently studying and verifying its experimental evidence, including negative findings about incremental business prediction.”\n\nDo not claim independent implementation, publication, real deployment, causal effects or verified personal authorship before completing the contribution checklist.')
    figures(grouped, evidence, topic)
    manifest = [{'path': str(p.relative_to(ROOT)), 'sha256': filehash(p), 'bytes': p.stat().st_size} for folder in [OUT, ROOT / 'models/phase3', ROOT / 'docs/local/phase3', ROOT / 'research/figures/phase3'] for p in folder.rglob('*') if p.is_file() and p.name != 'evidence_manifest.json']
    write_json(OUT / 'evidence_manifest.json', {'scope': 'Owner-local evidence; data, embeddings and large prefix caches have separate source/cache hashes, not duplicated here', 'files': manifest})
    print('Owner-only reports and actual evidence figures generated', flush=True)


def figures(grouped, evidence, topic):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    folder = ROOT / 'research/figures/phase3'
    folder.mkdir(parents=True, exist_ok=True)
    def export(fig, name):
        for extension in ['png', 'svg', 'pdf']:
            fig.savefig(folder / (name + '.' + extension), bbox_inches='tight', dpi=220)
        plt.close(fig)
    selected = grouped[(grouped.experiment == 'adapted') & grouped.variant.str.contains('_3000')].sort_values(['encoder', 'variant'])
    fig, axis = plt.subplots(figsize=(10, 5))
    axis.barh(selected.variant, selected.mean_macro_f1)
    axis.set(xlabel='Mean macro-F1 across fixed seeds', title='New-restaurant exploratory replication; rating-derived sentiment proxies', xlim=(0, 1))
    export(fig, 'adaptation_comparison')
    contrasts = [r for r in evidence['primary_contrasts'] if r['question'] == 'RQ1']
    fig, axis = plt.subplots(figsize=(7, 4))
    for i, row in enumerate(contrasts):
        point = row['mean_macro_f1_difference']
        lo, hi = row['macro_difference_ci95']
        axis.errorbar(point, i, xerr=[[point-lo], [hi-point]], fmt='o', capsize=4)
    axis.set(yticks=range(len(contrasts)), yticklabels=[r['encoder'] for r in contrasts], xlabel='Partial minus frozen macro-F1; paired restaurant-cluster 95% CI', title='Exploratory cross-family adaptation')
    axis.axvline(0, color='gray', linestyle='--')
    export(fig, 'adaptation_cluster_intervals')
    frame = pd.DataFrame(topic['results'])
    fig, axis = plt.subplots(figsize=(8, 4))
    frame.groupby('method').training_outlier_rate.mean().plot.barh(ax=axis)
    axis.set(xlabel='Training outlier fraction (seed/grid rows)', title='Actual topic methods; density coverage is not semantic validity', xlim=(0, 1))
    export(fig, 'topic_outliers')
    fresh = pd.DataFrame(evidence['results'])
    fresh = fresh[(fresh.group == 'new_restaurants_exploratory') & (fresh.experiment == 'frozen') & (fresh.training_n == 3000)]
    rows = []
    for alias in ['minilm', 'e5', 'bge']:
        encoding = read_json(OUT / (alias + '_study_encoding.json'))
        profile_rows = [json.loads(line) for line in (ROOT/'runs/resources.jsonl').read_text().splitlines()]
        resource = next((r for r in reversed(profile_rows) if r['name'] == 'phase3_encoder_' + alias + '_study'), None)
        times = read_json(OUT / (alias + '_frozen_operating_rules.json'))['timings']
        for method in ['linear', 'svm', 'mlp', 'fusion']:
            selected = fresh[(fresh.encoder == alias) & fresh.model.str.contains('_' + method + '_3000_')]
            matching = [r for r in times if r['model'] in set(selected.model)]
            head_ms = float(np.mean([1000*r['head_inference_including_loading_seconds']/r['evaluation_rows'] for r in matching]))
            encoder_ms = 1000*encoding['encoder_inference_seconds_this_run']/encoding['computed_rows']
            rows.append({'encoder': alias, 'head': method, 'encoding_seconds': encoding['encoder_inference_seconds_this_run'], 'encoder_ms_per_review': encoder_ms, 'head_ms_per_review_including_loading': head_ms, 'estimated_total_ms_per_review': encoder_ms+head_ms, 'macro_f1': float(selected.macro_f1.mean()), 'sampled_max_encoder_rss_mib': resource['sampled_max_rss_bytes']/1048576 if resource else None})
    for row in rows:
        row['pareto_frontier'] = not any(other['estimated_total_ms_per_review'] <= row['estimated_total_ms_per_review'] and other['macro_f1'] >= row['macro_f1'] and (other['estimated_total_ms_per_review'] < row['estimated_total_ms_per_review'] or other['macro_f1'] > row['macro_f1']) for other in rows)
    fig, axis = plt.subplots(figsize=(7, 4))
    for row in rows:
        axis.scatter(row['estimated_total_ms_per_review'], row['macro_f1'], marker='o' if row['pareto_frontier'] else 'x')
        axis.annotate(row['encoder']+'/'+row['head'], (row['estimated_total_ms_per_review'], row['macro_f1']), xytext=(5, 3), textcoords='offset points', fontsize=7)
    axis.set(xlabel='Estimated encoder plus head ms/review; shared laptop', ylabel='Mean macro-F1 across fixed seeds', title='Descriptive accuracy-efficiency profile; no test-based selection')
    export(fig, 'accuracy_efficiency')
    save = {'status': 'executed', 'rows': rows, 'scope': 'Frozen prespecified configurations, not selection on test outcomes; encoder and head profiles shown separately, combined per-review costs are estimates rather than directly timed end-to-end requests; shared-laptop costs, no dedicated microbenchmark; sampled maximum RSS is not guaranteed peak memory'}
    write_json(OUT / 'accuracy_efficiency.json', save)


if __name__ == '__main__':
    run()
