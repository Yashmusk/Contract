"""Reads a contract (PDF, DOCX, TXT) into text with [[PAGE n]] markers."""
from __future__ import annotations

from pathlib import Path

PSEUDO_PAGE_CHARS = 3000  # used when a format has no real pages


def _pseudo_pages(text: str) -> list[str]:
    return [text[i : i + PSEUDO_PAGE_CHARS] for i in range(0, len(text), PSEUDO_PAGE_CHARS)] or [""]


def read_pages(path: Path) -> list[str]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader

        pages = [(p.extract_text() or "") for p in PdfReader(str(path)).pages]
        if not any(p.strip() for p in pages):
            raise ValueError(f"{path.name} has no extractable text (scanned images need OCR, which is out of scope)")
        return pages
    if ext == ".docx":
        import docx

        doc = docx.Document(str(path))
        pages, cur = [], []
        for para in doc.paragraphs:
            cur.append(para.text)
            if 'w:br w:type="page"' in para._p.xml:
                pages.append("\n".join(cur))
                cur = []
        pages.append("\n".join(cur))
        if len(pages) == 1:  # no explicit page breaks: approximate
            pages = _pseudo_pages(pages[0])
        return pages
    if ext in (".txt", ".md"):
        return _pseudo_pages(path.read_text(encoding="utf-8", errors="ignore"))
    raise ValueError(f"Unsupported file type: {ext} (use PDF or Word)")


def read_contract(path: str | Path) -> str:
    path = Path(path)
    return "\n".join(f"[[PAGE {i}]]\n{t}" for i, t in enumerate(read_pages(path), 1))
