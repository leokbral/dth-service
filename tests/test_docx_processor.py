from docx import Document
import pytest

from src.core.docx_processor import DocxProcessor


def test_convert_docx_to_html(tmp_path):
    path = tmp_path / 'paper.docx'
    document = Document()
    document.add_paragraph('A test paragraph.')
    document.save(path)

    html = DocxProcessor().convert(path)

    assert '<p>A test paragraph.</p>' in html


def test_convert_rejects_invalid_docx(tmp_path):
    path = tmp_path / 'invalid.docx'
    path.write_bytes(b'not a DOCX')

    with pytest.raises(Exception):
        DocxProcessor().convert(path)
