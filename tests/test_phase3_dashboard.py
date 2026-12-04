"""Software fixtures only; no invented research evidence."""
import pytest
from yelplens.phase3 import dashboard


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(dashboard, 'OUT', tmp_path)
    return dashboard.create_app().test_client()


@pytest.mark.parametrize('key,title', dashboard.PAGES)
def test_phase3_unavailable_pages(client, key, title):
    response = client.get('/?page=' + key)
    assert response.status_code == 200
    assert title.encode() in response.data
    assert b'Owner-only local evidence' in response.data
    assert b'not complete' in response.data or b'Unavailable' in response.data or b'Human annotation' in response.data


@pytest.mark.parametrize('suffix', ['p3_unknown', 'p3_encoders&encoder=bad', 'p3_encoders&group=bad'])
def test_phase3_invalid_input(client, suffix):
    assert client.get('/?page=' + suffix).status_code == 400


def test_phase3_does_not_mutate_original_navigation(client):
    from yelplens.dashboard import PAGES
    before = list(PAGES)
    client.get('/?page=p3_evidence')
    assert PAGES == before


def test_phase3_table_escapes_markup():
    assert '<script>' not in dashboard.table([{'value': '<script>bad</script>'}])
