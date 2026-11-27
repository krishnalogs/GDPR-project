import pytest

from src import parser


class FakePage:
    def __init__(self, text):
        self.text = text

    def extract_text(self):
        return self.text


class FakeReader:
    def __init__(self, path):
        self.pages = [FakePage("Page one"), FakePage(None), FakePage("Page two")]


def test_extract_pdf_text_joins_nonempty_pages(monkeypatch, tmp_path):
    pdf_path = tmp_path / "contract.pdf"
    pdf_path.write_bytes(b"test")
    monkeypatch.setattr(parser, "PdfReader", FakeReader)

    assert parser.extract_pdf_text(pdf_path) == "Page one\n\nPage two"


def test_extract_pdf_text_reports_missing_and_unreadable_files(monkeypatch, tmp_path):
    with pytest.raises(FileNotFoundError, match="Contract PDF not found"):
        parser.extract_pdf_text(tmp_path / "missing.pdf")

    pdf_path = tmp_path / "empty.pdf"
    pdf_path.write_bytes(b"test")

    class EmptyReader:
        pages = [FakePage(None)]

        def __init__(self, path):
            pass

    monkeypatch.setattr(parser, "PdfReader", EmptyReader)
    with pytest.raises(ValueError, match="No readable text"):
        parser.extract_pdf_text(pdf_path)
