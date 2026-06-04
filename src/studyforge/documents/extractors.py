from __future__ import annotations

from pathlib import Path


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class UnsupportedDocumentError(ValueError):
    """Raised when a user uploads a file type StudyForge cannot read."""


def extract_text(path: str | Path, file_type: str | None = None) -> str:
    source = Path(path)
    extension = (file_type or source.suffix).lower()
    if not extension.startswith("."):
        extension = f".{extension}"

    if extension == ".pdf":
        return _extract_pdf(source)
    if extension == ".docx":
        return _extract_docx(source)
    if extension == ".txt":
        return _extract_txt(source)
    raise UnsupportedDocumentError(f"Unsupported file type: {extension}")


def _extract_pdf(path: Path) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PyMuPDF is required to read PDF files.") from exc

    parts: list[str] = []
    with fitz.open(path) as document:
        for page in document:
            text = page.get_text()
            if text:
                parts.append(text.strip())
    return _clean_text("\n\n".join(parts))


def _extract_docx(path: Path) -> str:
    try:
        from docx import Document as DocxDocument
    except ImportError as exc:
        raise RuntimeError("python-docx is required to read DOCX files.") from exc

    document = DocxDocument(path)
    paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
    table_cells: list[str] = []
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                value = cell.text.strip()
                if value:
                    table_cells.append(value)
    return _clean_text("\n\n".join(paragraphs + table_cells))


def _extract_txt(path: Path) -> str:
    encodings = ("utf-8", "utf-8-sig", "cp1251", "latin-1")
    last_error: UnicodeDecodeError | None = None
    for encoding in encodings:
        try:
            return _clean_text(path.read_text(encoding=encoding))
        except UnicodeDecodeError as exc:
            last_error = exc
    raise RuntimeError(f"Could not decode TXT file {path}") from last_error


def _clean_text(text: str) -> str:
    lines = [line.strip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    cleaned: list[str] = []
    blank = False
    for line in lines:
        if not line:
            if not blank:
                cleaned.append("")
            blank = True
            continue
        cleaned.append(" ".join(line.split()))
        blank = False
    return "\n".join(cleaned).strip()
