"""Numerical handling of empty fixed-vocabulary columns in actual BERTopic."""
import numpy as np
from scipy import sparse
from bertopic.vectorizers import ClassTfidfTransformer


class FixedVocabularyClassTfidf(ClassTfidfTransformer):
    """Keep package weights for observed terms and zero absent terms.

    A fixed shared vocabulary can contain terms removed by BERTopic's text
    normalization or absent from a bootstrap sample. Their inverse term counts
    are undefined. Fit the package's unchanged formula on supported columns,
    then reinsert zero weights for unsupported terms. No outcome labels enter
    this deterministic numerical correction.
    """
    def fit(self, X, multiplier=None):
        X = sparse.csr_matrix(X)
        active = np.asarray(X.sum(axis=0)).ravel() > 0
        weights = np.zeros(X.shape[1], dtype=float)
        if active.any():
            selected = np.asarray(multiplier)[active] if multiplier is not None else None
            super().fit(X[:, active], selected)
            weights[active] = self._idf_diag.diagonal()
        self._idf_diag = sparse.diags(weights, format='csr')
        return self
