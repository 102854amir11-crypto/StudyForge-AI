from __future__ import annotations

import pytest

from studyforge.documents.chunking import chunk_text


def test_chunk_text_returns_empty_for_blank_text() -> None:
    assert chunk_text("   \n\n") == []


def test_chunk_text_keeps_short_text_in_one_chunk() -> None:
    chunks = chunk_text("Short lecture note.", max_chars=500, overlap=50)
    assert len(chunks) == 1
    assert chunks[0].index == 0
    assert chunks[0].text == "Short lecture note."


def test_chunk_text_splits_long_text_with_overlap() -> None:
    text = ("Sentence about learning. " * 120).strip()
    chunks = chunk_text(text, max_chars=500, overlap=80)
    assert len(chunks) > 1
    assert chunks[1].start_char < chunks[0].end_char
    assert chunks[-1].end_char == len(text)


def test_chunk_text_rejects_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        chunk_text("hello", max_chars=300, overlap=300)
