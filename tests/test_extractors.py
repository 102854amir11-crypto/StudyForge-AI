from __future__ import annotations

from pathlib import Path

import pytest

from studyforge.documents.extractors import extract_text


def test_extract_txt_utf8(tmp_path: Path) -> None:
    path = tmp_path / "note.txt"
    path.write_text("  Машинное обучение  \n\n  Данные и модель  ", encoding="utf-8")
    assert extract_text(path) == "Машинное обучение\n\nДанные и модель"


def test_extract_docx(tmp_path: Path) -> None:
    docx = pytest.importorskip("docx")
    path = tmp_path / "note.docx"
    document = docx.Document()
    document.add_paragraph("Ключевой термин")
    document.add_paragraph("Определение термина")
    document.save(path)

    text = extract_text(path)

    assert "Ключевой термин" in text
    assert "Определение термина" in text


def test_extract_pdf(tmp_path: Path) -> None:
    fitz = pytest.importorskip("fitz")
    path = tmp_path / "note.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Machine learning basics")
    document.save(path)
    document.close()

    assert "Machine learning basics" in extract_text(path)
