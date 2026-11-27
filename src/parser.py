from pathlib import Path

from pypdf import PdfReader


def extract_pdf_text(pdf_path: Path) -> str:
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"Contract PDF not found: {path}")
    pages = []
    for page in PdfReader(str(path)).pages:
        page_text = page.extract_text()
        if page_text:
            pages.append(page_text)
    text = "\n\n".join(pages).strip()
    if not text:
        raise ValueError(f"No readable text found in {path}.")
    return text
