"""Software fixtures for owner-authorized publication boundaries."""
import importlib.util
from pathlib import Path
import sys
import pytest
import json


def publisher():
    scripts = Path(__file__).parents[1]/'scripts'
    sys.path.insert(0, str(scripts))
    try:
        spec = importlib.util.spec_from_file_location('phase3_publication', scripts/'prepare_phase3_portfolio.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(str(scripts))


def test_sanitization_keeps_metrics_and_removes_source_identities():
    module = publisher()
    identifier = 'A' * 22
    user_hash = 'b' * 64
    module.SOURCE_IDS.add(identifier)
    module.SENSITIVE_HASHES.add(user_hash)
    original = {'macro_f1': .123456789, 'n': 17, 'user_hash': user_hash, 'path': json.dumps(str(module.ROOT/'data')), 'nested': [{'business_id': identifier, 'note': identifier+' '+user_hash}]}
    result = module.sanitize(original)
    assert result['macro_f1'] == original['macro_f1'] and result['n'] == 17
    assert identifier not in str(result) and user_hash not in str(result)
    assert 'user_hash' in original
    assert '<PROJECT_ROOT>' in result['path']


def test_textual_notebook_scan_does_not_scan_binary_image_encoding():
    module = publisher()
    notebook = {'cells': [{'source': 'print(17)', 'execution_count': 2, 'outputs': [{'data': {'text/plain': 'actual table', 'image/png': 'BINARY_FIXTURE'}}]}]}
    text = module.textual_notebook(notebook)
    assert 'actual table' in text and 'BINARY_FIXTURE' not in text


def test_privacy_scan_rejects_a_known_source_identifier(monkeypatch, tmp_path):
    module = publisher()
    monkeypatch.setattr(module, 'ROOT', tmp_path)
    identifier = 'Q' * 22
    module.SOURCE_IDS.add(identifier)
    path = tmp_path/'unsafe.md'
    path.write_text('A fixture containing '+identifier, encoding='utf-8')
    with pytest.raises(RuntimeError, match='privacy scan failed'):
        module.scan([path])


def test_notebook_stream_redaction_preserves_schema():
    module = publisher()
    original = {'cells': [{'cell_type': 'code', 'source': 'print(17)',
                           'execution_count': 1, 'metadata': {},
                           'outputs': [{'output_type': 'stream', 'name': 'stdout',
                                        'text': 'private stream content'},
                                       {'output_type': 'display_data', 'metadata': {},
                                        'data': {'text/plain': '17'}}]}]}
    fixed = module.sanitize_notebook(original)
    assert fixed['cells'][0]['outputs'][0] == {
        'output_type': 'stream', 'name': 'stdout', 'text': ''}
    assert fixed['cells'][0]['outputs'][1] == original['cells'][0]['outputs'][1]
    assert fixed['cells'][0]['execution_count'] == 1
    assert original['cells'][0]['outputs'][0]['text'] == 'private stream content'
