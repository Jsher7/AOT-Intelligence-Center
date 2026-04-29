"""Word document extraction using python-docx."""
from docx import Document
from typing import Dict, List, Any, Optional
from pathlib import Path


class DocxExtractor:
    def extract_text(self, docx_path: str) -> Dict[str, Any]:
        if not Path(docx_path).exists():
            raise FileNotFoundError(f"DOCX not found: {docx_path}")
        doc = Document(docx_path)
        paragraphs = []
        full_text = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                paragraphs.append({"text": text, "style": para.style.name if para.style else "Normal"})
                full_text.append(text)
        tables_data = []
        for i, table in enumerate(doc.tables):
            table_content = [[cell.text.strip() for cell in row.cells] for row in table.rows]
            tables_data.append({"table_index": i + 1, "content": table_content})
        metadata = {
            "filename": Path(docx_path).name,
            "title": doc.core_properties.title or "",
            "author": doc.core_properties.author or "",
        }
        return {"text": "\n\n".join(full_text), "paragraphs": paragraphs,
                "tables": tables_data, "metadata": metadata}

    def extract_as_markdown(self, docx_path: str) -> str:
        doc = Document(docx_path)
        md_lines = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            style = para.style.name if para.style else "Normal"
            if "Title" in style:
                md_lines.append(f"# {text}\n")
            elif "Heading 1" in style:
                md_lines.append(f"## {text}\n")
            elif "Heading 2" in style:
                md_lines.append(f"### {text}\n")
            elif "List" in style:
                md_lines.append(f"- {text}")
            else:
                md_lines.append(text)
        return "\n".join(md_lines)


_docx_extractor: Optional[DocxExtractor] = None


def get_docx_extractor() -> DocxExtractor:
    global _docx_extractor
    if _docx_extractor is None:
        _docx_extractor = DocxExtractor()
    return _docx_extractor
