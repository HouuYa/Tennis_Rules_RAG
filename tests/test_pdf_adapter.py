import pytest
from tennis_rag.infra.pdf_adapter import PdfPlumberReader


class DummyPage:
    def __init__(self, text):
        self._text = text

    def extract_text(self, layout=True):
        return self._text


class DummyPDF:
    def __init__(self, pages):
        self.pages = pages

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_pdfplumber_reader_calls_pdfplumber_open(mocker):
    dummy = DummyPDF([DummyPage("Hello"), DummyPage("World")])
    mocker.patch("tennis_rag.infra.pdf_adapter.pdfplumber.open", return_value=dummy)

    reader = PdfPlumberReader()
    text = reader.extract_text("some.pdf")

    assert "Hello" in text
    assert "World" in text
