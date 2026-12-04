"""Reconstruct actual saved predictions using the clean noneditable package."""
from __future__ import annotations
import os
from pathlib import Path
import sys

# Locate evidence without adding development src to the module import path.
os.environ['YELPLENS_ROOT'] = str(Path(__file__).resolve().parents[1])
import numpy as np
import pandas as pd
import torch
import yelplens
from scipy.special import softmax
from yelplens.common import ROOT, read_json, write_json
from yelplens.phase3.adaptation import Block, Prefix, weights_for, infer, DEST


def main():
    if 'site-packages' not in str(yelplens.__file__) or '.cleanenv-phase3' not in sys.prefix:
        raise RuntimeError('Use the isolated clean installation, not an editable source import')
    torch.set_num_threads(2)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    name = 'e5_partial_3000_21'
    weights, pooling = weights_for('e5')
    model = Block(weights, 'partial', pooling)
    model.load_state_dict(torch.load(DEST / (name + '.pt'), weights_only=True))
    rows = np.array([4050, 5000, 8000])
    features = pd.read_parquet(ROOT / 'data/phase3_encoders/study_features.parquet')
    prefix = Prefix('e5')
    logits = infer(model, prefix, rows)
    record = read_json(ROOT / 'research/results/phase3/e5_adapted_operating_rules.json')
    temperature = next(r['temperature'] for r in record['timings'] if r['model'] == name)
    probabilities = softmax(logits / temperature, axis=1)
    saved = pd.read_parquet(ROOT / 'research/results/phase3/e5_adapted_predictions.parquet')
    saved = saved[saved.model == name].set_index('review_id').loc[features.iloc[rows].review_id]
    error = float(abs(probabilities - saved[['p0', 'p1', 'p2']].to_numpy()).max())
    assert error < 1e-6
    assert np.array_equal(probabilities.argmax(1), saved.prediction.to_numpy())
    write_json(ROOT / 'runs/phase3/clean_real_prediction_reconstruction.json', {'status': 'passed', 'actual_predictions_checked': len(rows), 'maximum_probability_difference': error, 'model': name, 'installation': str(yelplens.__file__), 'scope': 'Actual saved checkpoint and probabilities, no labels used for reconstruction or fitting; cached prefix/model snapshots shared locally'})
    print('Clean reconstruction reproduced', len(rows), 'actual real-review predictions', flush=True)


if __name__ == '__main__':
    main()
