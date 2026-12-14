from pathlib import Path

import pytest

from src.core.docx_processor import DocxProcessor


TEST_DOCX = Path(__file__).parent / 'test_data' / 'test.docx'


class UploadResponse:
    status_code = 200
    is_redirect = False
    text = '{"success":true,"id":"image-id"}'
    headers = {}

    def json(self):
        return {'success': True, 'id': 'image-id'}


def test_image_upload_uses_configured_site_and_original_mime_type(monkeypatch):
    calls = []

    def upload(url, **kwargs):
        calls.append((url, kwargs))
        return UploadResponse()

    monkeypatch.setenv('SCILEDGER_URL', 'http://127.0.0.1:5173/')
    monkeypatch.setattr('src.core.docx_processor.requests.post', upload)

    html = DocxProcessor().convert(TEST_DOCX)

    assert calls
    assert '<img src="/api/images/image-id"' in html
    assert all(url == 'http://127.0.0.1:5173/api/images/uploadraw' for url, _ in calls)
    assert all(options['allow_redirects'] is False for _, options in calls)
    assert all(options['timeout'] == 15 for _, options in calls)
    assert any(options['headers']['X-Content-Type'] == 'image/png' for _, options in calls)
    assert all(options['headers']['X-Filename'].endswith('.png') for _, options in calls)


def test_image_upload_reports_redirect_instead_of_following_it_as_get(monkeypatch):
    class RedirectResponse(UploadResponse):
        status_code = 301
        is_redirect = True
        headers = {'location': 'https://sciledger.imd.ufrn.br/api/images/uploadraw'}

    monkeypatch.setenv('SCILEDGER_URL', 'https://scideep.imd.ufrn.br')
    monkeypatch.setattr('src.core.docx_processor.requests.post', lambda *args, **kwargs: RedirectResponse())

    with pytest.raises(Exception, match='check SCILEDGER_URL'):
        DocxProcessor().convert(TEST_DOCX)
