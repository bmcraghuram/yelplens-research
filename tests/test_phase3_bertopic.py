"""Optional dependency tests; software fixtures are not research evidence."""
import numpy as np
import pytest
from scipy import sparse

pytest.importorskip('bertopic', reason='Full BERTopic tested in the separate Phase3 Python3.12 environment')
from bertopic.vectorizers import ClassTfidfTransformer
from yelplens.phase3.topic_weighting import FixedVocabularyClassTfidf


def test_absent_fixed_vocabulary_column_has_zero_finite_weight():
    counts = sparse.csr_matrix([[3., 0., 1.], [0., 0., 2.]])
    model = FixedVocabularyClassTfidf().fit(counts)
    assert model._idf_diag.diagonal()[1] == 0
    transformed = model.transform(counts.copy())
    assert np.isfinite(transformed.data).all()
    expected = ClassTfidfTransformer().fit_transform(counts[:, [0, 2]])
    assert np.allclose(transformed[:, [0, 2]].toarray(), expected.toarray())


def test_all_absent_vocabulary_produces_finite_zero_vectors():
    counts = sparse.csr_matrix((2, 3))
    result = FixedVocabularyClassTfidf().fit_transform(counts)
    assert np.isfinite(result.data).all() and result.nnz == 0


def test_multiplier_preserved_only_for_supported_columns():
    counts = sparse.csr_matrix([[1., 0., 3.], [2., 0., 2.]])
    weights = np.array([2., 100., 3.])
    model = FixedVocabularyClassTfidf().fit(counts, weights)
    expected = ClassTfidfTransformer().fit(counts[:, [0, 2]], weights[[0, 2]])
    assert np.allclose(model._idf_diag.diagonal()[[0, 2]], expected._idf_diag.diagonal())


def test_serialization_has_stable_import_path(tmp_path):
    import joblib
    path = tmp_path / 'ctfidf.joblib'
    model = FixedVocabularyClassTfidf().fit(sparse.csr_matrix([[1., 0., 3.]]))
    joblib.dump(model, path)
    assert type(joblib.load(path)).__module__ == 'yelplens.phase3.topic_weighting'


def test_topic_alignment_can_reject_and_keep_unmatched_topics():
    from yelplens.phase3.topics import alignment
    a = {'components': np.eye(2), 'centers': np.eye(2)}
    b = {'components': np.array([[1., 0.]]), 'centers': np.array([[1., 0.]])}
    result = alignment(a, b, .8)
    assert result['matches'][0]['accepted'] and result['unmatched_old'] == [1]
    rejected = alignment(a, b, 1.1)
    assert rejected['unmatched_old'] == [0, 1] and rejected['unmatched_new'] == [0]
