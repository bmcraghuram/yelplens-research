"""Independently check final metrics, chronology and paired uncertainty from rows."""
from __future__ import annotations
import datetime as dt
import numpy as np
import pandas as pd
from yelplens.common import ROOT, read_json, filehash, digest
from yelplens.verification import independent_metrics
from .cohort import FEATURES, LABELS
from .core import OUT, save, preserve
from .verify import independent_seed_intervals, independent_mae


def adjusted_pvalues(values):
    """Independent monotone Holm calculation, in original hypothesis order."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.] * len(values)
    previous = 0.
    for rank, index in enumerate(order):
        previous = max(previous, min(1., (len(values) - rank) * values[index]))
        result[index] = previous
    return result


def risk_check(frame, names, method, rules):
    """Bootstrap row indices; do not call the experiment's risk implementation."""
    first = frame[frame.model == names[0]].reset_index(drop=True)
    labels = first.label.to_numpy()
    ids = first.review_id
    errors, keep = [], []
    for name in names:
        part = frame[frame.model == name].set_index('review_id').loc[ids]
        cutoff = next(r['cutoff'] for r in rules['rows'] if r['model'] == name and r['method'] == method)
        errors.append(part.prediction.to_numpy() != labels)
        keep.append(part['confidence_' + method].to_numpy() >= cutoff)
    def difference(indices):
        return np.mean([float(e[indices].mean()) - float(e[indices][k[indices]].mean()) if k[indices].any() else 0. for e, k in zip(errors, keep)])
    blocks = [g.index.to_numpy() for _, g in first.groupby('business_id', sort=True)]
    rng = np.random.default_rng(42)
    draws = []
    for _ in range(1000):
        indices = np.concatenate([blocks[i] for i in rng.integers(0, len(blocks), len(blocks))])
        draws.append(difference(indices))
    return difference(np.arange(len(first))), np.quantile(draws, [.025, .975]).tolist()


def verify_business():
    """Check actual future outcomes, prediction errors and paired intervals."""
    if not (OUT / 'business_encoder_sensitivity.json').exists():
        raise RuntimeError('Strongest-encoder business sensitivity has not completed; final verification unavailable')
    summary = read_json(OUT / 'business_encoder_sensitivity.json')
    predictions = pd.read_parquet(OUT / 'business_encoder_predictions.parquet')
    source = pd.read_parquet(ROOT / 'data/processed/main.parquet')
    source['quarter'] = pd.to_datetime(source.date).dt.to_period('Q').astype(str)
    counts = source.assign(negative=(source.stars <= 2).astype(int)).groupby(['business_id', 'quarter']).agg(n=('stars', 'size'), negative=('negative', 'sum'))
    for row in predictions.itertuples():
        origin = pd.Period(row.origin, freq='Q')
        assert str(origin + row.horizon) == row.outcome_quarter and row.n >= row.support
        n, negative = 0, 0
        for offset in range(1, row.horizon + 1):
            key = (row.business_id, str(origin + offset))
            if key in counts.index:
                n += int(counts.loc[key, 'n'])
                negative += int(counts.loc[key, 'negative'])
        assert row.future_n == n
        assert abs(row.outcome - negative / n) < 1e-12 if n else pd.isna(row.outcome)
    checks = []
    for row in summary['results']:
        part = predictions[(predictions.horizon == row['horizon']) & (predictions.support == row['support'])]
        observed = part[part.outcome.notna()]
        error = observed[row['model']] - observed.outcome
        assert abs(float(error.abs().mean()) - row['mae']) < 1e-12
        assert abs(float(np.sqrt((error ** 2).mean())) - row['rmse']) < 1e-12
        checks.append({'model': row['model'], 'horizon': row['horizon'], 'support': row['support'], 'observed': len(observed)})
    intervals = []
    for row in summary['comparisons']:
        part = predictions[(predictions.horizon == row['horizon']) & (predictions.support == row['support'])]
        effect, interval = independent_mae(part, row['model'], 'strong_history')
        assert abs(effect - row['mae_a_minus_b']) < 1e-12
        assert np.allclose(interval, row['cluster_ci95'], atol=1e-12)
        intervals.append({'horizon': row['horizon'], 'support': row['support'], 'model': row['model'], 'ci95': interval})
    return {'status': 'passed', 'metric_rows': checks, 'cluster_intervals': intervals, 'outcome_rows': len(predictions), 'scope': 'Rows include issued historically eligible observations with missing future outcomes; only observed outcomes enter error calculations.'}


def run():
    prior = preserve()
    summary = read_json(OUT / 'final_assessment.json')
    freeze = read_json(OUT / 'selection_freeze.json')
    unsealed = read_json(OUT / 'confirmation_unsealed.json')
    assert dt.datetime.fromisoformat(freeze['utc']) <= dt.datetime.fromisoformat(unsealed['utc'])
    assert filehash(OUT / 'selection_freeze.json') == summary['selection_freeze_sha256']
    for row in freeze['artifacts']:
        assert filehash(ROOT / row['path']) == row['sha256'], row['path']
    features = pd.read_parquet(FEATURES)
    labels = pd.read_parquet(LABELS)
    membership = read_json(OUT / 'confirmation_membership.json')
    assert filehash(FEATURES) == membership['features_sha256'] and filehash(LABELS) == membership['sealed_labels_sha256']
    assert digest('|'.join(features.review_id)) == membership['membership_sha256']
    assert features.review_id.is_unique and features.text_hash.is_unique and features.component.is_unique
    main = pd.read_parquet(ROOT / 'data/processed/main.parquet')
    old_confirmation = pd.read_parquet(ROOT / 'data/processed/phase2_confirmation.parquet')
    protocol = read_json(OUT / 'protocol_freeze.json')
    assert filehash(ROOT / 'data/processed/main.parquet') == protocol['main_cohort_sha256']
    assert filehash(ROOT / 'data/processed/phase2_confirmation.parquet') == protocol['phase2_confirmation_sha256']
    selected = pd.read_parquet(ROOT / 'data/processed/phase2_adaptation.parquet')
    assert len(selected) == 4050
    assert selected.iloc[:3000].date.str[:4].between('2015', '2018').all()
    assert selected.iloc[3000:3450].date.str[:4].eq('2019').all()
    assert selected.iloc[3450:].date.str[:4].eq('2020').all()
    assert not set(selected.business_id) & set(main.loc[main.unseen, 'business_id'])
    encoding_checks = []
    for alias in ['minilm', 'e5', 'bge']:
        meta = read_json(OUT / (alias + '_study_encoding.json'))
        path = ROOT / 'data/phase3_encoders' / (alias + '_study.npy')
        assert filehash(path) == meta['artifact_sha256']
        vectors = np.load(path, mmap_mode='r')
        assert vectors.shape == (meta['rows'], 384) and np.isfinite(vectors).all()
        assert np.max(abs(np.linalg.norm(vectors, axis=1)-1)) < .0001
        encoding_checks.append({'encoder': alias, 'rows': len(vectors), 'sha256': meta['artifact_sha256']})
    old = pd.concat([main, old_confirmation], ignore_index=True)
    for column in ['review_id', 'business_id', 'text_hash']:
        assert not set(features[column]) & set(old[column]), column
    assert features.date.str[:4].eq('2021').all()
    source = pd.concat([main.loc[main.split == 'test', ['review_id', 'business_id', 'date', 'label', 'unseen']], features.merge(labels, on='review_id', validate='one_to_one')[['review_id', 'business_id', 'date', 'label']].assign(unseen=True)], ignore_index=True).set_index('review_id')
    saved = pd.read_parquet(OUT / 'final_scored_predictions.parquet')
    assert filehash(OUT / 'final_scored_predictions.parquet') == summary['prediction_sha256']
    checks = []
    for row in summary['results']:
        part = saved[saved.model == row['model']]
        if row['group'] == 'new_restaurants_exploratory':
            part = part[part.segment == 'sealed_new_restaurants']
        else:
            part = part[(part.segment != 'sealed_new_restaurants') & (part.unseen == (row['group'] == 'inspected_unseen_restaurants'))]
        assert len(part) == row['n'] and part.review_id.is_unique
        truth = source.loc[part.review_id]
        for column in ['business_id', 'date', 'label']:
            assert np.array_equal(truth[column].to_numpy(), part[column].to_numpy())
        if row['group'] == 'new_restaurants_exploratory':
            assert set(part.review_id) == set(features.review_id)
        prob = part[['p0', 'p1', 'p2']].to_numpy()
        prob = prob if np.isfinite(prob).all() else None
        observed = independent_metrics(part.label, part.prediction, prob)
        for key in ['macro_f1', 'accuracy', 'nll', 'brier']:
            if key in observed:
                assert abs(observed[key] - row[key]) < 1e-8, (row['model'], key)
        assert observed['confusion_matrix'] == row['confusion_matrix']
        cm = np.asarray(observed['confusion_matrix'])
        f1 = [2*cm[k,k]/(cm[k].sum()+cm[:,k].sum()) if cm[k].sum()+cm[:,k].sum() else 0. for k in range(3)]
        assert np.allclose(f1, row['per_class_f1'], atol=1e-12)
        recall = np.divide(cm.diagonal(), cm.sum(1), out=np.zeros(3), where=cm.sum(1) > 0)
        assert abs(float(recall.mean()) - row['balanced_accuracy']) < 1e-12
        if prob is not None:
            from scipy.stats import rankdata
            probabilities = np.clip(prob.astype(float), 1e-12, 1)
            probabilities /= probabilities.sum(1, keepdims=True)
            y = part.label.to_numpy()
            error = probabilities.argmax(1) == y
            confidence = probabilities.max(1)
            ece = 0.
            for bin_index in range(10):
                lo, hi = bin_index/10, (bin_index+1)/10
                keep = (confidence >= lo) & ((confidence < hi) if bin_index < 9 else (confidence <= 1))
                if keep.any():
                    ece += abs(float(error[keep].sum()) - float(confidence[keep].sum()))/len(y)
            assert abs(ece - row['ece']) < 1e-8
            if len(set(y)) == 3:
                auc = []
                for k in range(3):
                    positive = y == k
                    n_pos = int(positive.sum())
                    n_neg = len(y) - n_pos
                    ranks = rankdata(probabilities[:,k], method='average')
                    auc.append((ranks[positive].sum() - n_pos*(n_pos+1)/2)/(n_pos*n_neg))
                assert abs(float(np.mean(auc)) - row['auroc_ovr_macro']) < 1e-10
        checks.append({'model': row['model'], 'group': row['group'], 'n': len(part), 'status': 'passed'})
    fresh = saved[saved.segment == 'sealed_new_restaurants']
    neutral = read_json(OUT / 'neutral_selection.json')['selected_models']
    intervals = []
    for row in summary['primary_contrasts']:
        if row['question'] == 'RQ1':
            alias = row['encoder']
            a = [f'{alias}_partial_3000_{s}' for s in [21, 42, 123]]
            b = [f'{alias}_frozen_3000_{s}' for s in [21, 42, 123]]
        elif row['question'] == 'RQ2':
            a = neutral
            b = [f'ordinary_logistic_3000_{s}' for s in [21, 42, 123]]
        else:
            point, interval = risk_check(fresh, neutral, row['confidence_method'], read_json(OUT / 'reliability_rules.json'))
            assert abs(point - row['mean_full_minus_selective_error']) < 1e-12
            assert np.allclose(interval, row['error_reduction_ci95'], atol=1e-12)
            intervals.append({'question': 'RQ4', 'ci95': interval})
            continue
        macro, classes = independent_seed_intervals(fresh, a, b)
        assert np.allclose(macro, row['macro_difference_ci95'], atol=1e-12)
        assert np.allclose(classes, row['class_difference_ci95'], atol=1e-12)
        intervals.append({'question': row['question'], 'encoder': row.get('encoder'), 'macro_ci95': macro, 'class_ci95': classes})
    adjusted = adjusted_pvalues([r['p_for_adjustment'] for r in summary['primary_contrasts']])
    assert np.allclose(adjusted, [r['holm_p'] for r in summary['primary_contrasts']], atol=1e-15)
    reviewer_overlap = len(set(features.user_hash) & set(old.user_hash)) if 'user_hash' in features and 'user_hash' in old else None
    assignments = np.load(ROOT/'models/phase3/topics/reference_assignments.npz')
    topics = read_json(OUT/'full_topic_benchmark.json')
    topic_checks = []
    for method in assignments.files:
        predicted = assignments[method]
        assert len(predicted) == 3000
        candidates = [r for r in topics['results'] if r['method'] == method and r['seed'] == 21]
        if method == 'bertopic':candidates = [r for r in candidates if r['parameters'] == topics['bertopic_selected_parameters']]
        assert len(candidates) == 1
        assert abs(float((predicted < 0).mean())-candidates[0]['training_outlier_rate']) < 1e-12
        topic_checks.append({'method': method, 'training_assignment_rows': len(predicted), 'status': 'passed'})
    result = {'status': 'passed', 'metric_rows': checks, 'primary_intervals': intervals, 'embedding_hash_and_normalization_checks': encoding_checks, 'topic_assignment_checks': topic_checks, 'holm_recalculation': 'passed', 'selection_and_calibration_freeze_hashes': 'passed', 'prior_files_preserved': len(prior), 'new_reviews': len(features), 'new_businesses': int(features.business_id.nunique()), 'reviewer_hash_overlap_with_prior': reviewer_overlap, 'reviewer_interpretation': 'Restaurant disjointness does not guarantee reviewer disjointness.', 'business': verify_business(), 'limitations': 'Conditional bootstrap intervals omit model-selection uncertainty; data-access timestamp logs and source structure support chronology but cannot prove absence of every manual inspection. Numerical verification does not validate sentiment proxy truth or topic meaning.'}
    save('final_independent_verification', result)
    print('Final independent verification passed:', len(checks), 'metric rows;', len(intervals), 'primary intervals', flush=True)
    return result


if __name__ == '__main__':
    run()
