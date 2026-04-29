"""PDF extraction using PyMuPDF (fitz)."""
import fitz
from typing import Dict, List, Any, Optional
from pathlib import Path
import re


class PDFExtractor:
    def extract_text(self, pdf_path: str) -> Dict[str, Any]:
        if not Path(pdf_path).exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        doc = fitz.open(pdf_path)
        pages_text = []
        full_text = []
        for page_num, page in enumerate(doc):
            text = self._clean_text(page.get_text())
            pages_text.append({"page_number": page_num + 1, "text": text})
            full_text.append(text)
        metadata = {
            "filename": Path(pdf_path).name,
            "total_pages": len(doc),
            "title": doc.metadata.get("title", ""),
            "author": doc.metadata.get("author", ""),
        }
        doc.close()
        return {"text": "\n\n".join(full_text), "pages": pages_text, "metadata": metadata}

    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        return text.strip()

    def get_page_count(self, pdf_path: str) -> int:
        doc = fitz.open(pdf_path)
        count = len(doc)
        doc.close()
        return count


_pdf_extractor: Optional[PDFExtractor] = None


def get_pdf_extractor() -> PDFExtractor:
    global _pdf_extractor
    if _pdf_extractor is None:
        _pdf_extractor = PDFExtractor()
    return _pdf_extractor
