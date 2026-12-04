"""Prespecified diagnostic subgroups without model or threshold reselection."""
from __future__ import annotations
import numpy as np
import pandas as pd
from yelplens.common import ROOT, read_json
from .core import OUT, save
from .cohort import FEATURES
from .statistics import seed_paired_interval


def run():
    read_json(OUT / 'final_assessment.json')
    features = pd.read_parquet(FEATURES)
    main = pd.read_parquet(ROOT / 'data/processed/main.parquet')
    previous = pd.read_parquet(ROOT / 'data/processed/phase2_confirmation.parquet')
    old_reviewers = set(main.user_hash) | set(previous.user_hash)
    same_reviewer = features.user_hash.isin(old_reviewers)
    cases = {
        'no_explicit_rating_expression': ~features.explicit_rating,
        'explicit_rating_expression': features.explicit_rating,
        'short_reviews_up_to50_words': features.words <= 50,
        'long_reviews_over200_words': features.words > 200,
        'no_reviewer_hash_overlap_with_previous_cohorts': ~same_reviewer,
        'reviewer_hash_overlap_with_previous_cohorts': same_reviewer,
    }
    predictions = pd.read_parquet(OUT / 'final_scored_predictions.parquet')
    predictions = predictions[predictions.segment == 'sealed_new_restaurants']
    rows = []
    for subgroup, mask in cases.items():
        chosen = features[mask]
        size = {'reviews': len(chosen), 'restaurants': int(chosen.business_id.nunique())}
        if len(chosen) < 30 or chosen.business_id.nunique() < 30:
            rows.append({'subgroup': subgroup, 'status': 'insufficient support for interval', **size})
            continue
        ids = chosen.review_id
        for alias in ['minilm', 'e5', 'bge']:
            a, b = [], []
            labels = None
            for seed in [21, 42, 123]:
                for method, destination in [('partial', a), ('frozen', b)]:
                    part = predictions[predictions.model == f'{alias}_{method}_3000_{seed}'].set_index('review_id').loc[ids]
                    destination.append(part.prediction.to_numpy())
                    labels = part.label.to_numpy()
            rows.append({'subgroup': subgroup, 'encoder': alias, 'status': 'exploratory sensitivity', **size, **seed_paired_interval(labels, np.stack(a), np.stack(b), chosen.business_id.to_numpy())})
    # A four-quarter block sensitivity has very limited temporal resolution.
    blocks = []
    for alias in ['minilm', 'e5', 'bge']:
        part = predictions[predictions.model == f'{alias}_frozen_3000_21'].set_index('review_id').loc[features.review_id]
        a = np.stack([predictions[predictions.model == f'{alias}_partial_3000_{seed}'].set_index('review_id').loc[features.review_id].prediction for seed in [21, 42, 123]])
        b = np.stack([predictions[predictions.model == f'{alias}_frozen_3000_{seed}'].set_index('review_id').loc[features.review_id].prediction for seed in [21, 42, 123]])
        quarters = pd.to_datetime(features.date).dt.to_period('Q').astype(str).to_numpy()
        statistics = seed_paired_interval(part.label.to_numpy(), a, b, quarters)
        statistics['resampling_blocks'] = statistics.pop('restaurants')
        blocks.append({'encoder': alias, 'time_blocks': len(set(quarters)), **statistics, 'limitation': 'Only four calendar-quarter blocks; this is a coarse sensitivity, not a reliable long-series interval or two-way cluster estimator.'})
    result = {'status': 'executed exploratory robustness diagnostics', 'subgroups': rows, 'time_block_sensitivity': blocks, 'selection': 'No tuning, model replacement or threshold adjustment; descriptive subgroup comparisons not included in the primary hypothesis family', 'reviewer_note': 'Hash overlap can indicate repeat reviewers across restaurant-disjoint cohorts. No identifiers are exported.'}
    save('final_sensitivity', result)
    print('Subgroup and four-quarter time-block sensitivities completed', flush=True)
    return result


if __name__ == '__main__':
    run()
