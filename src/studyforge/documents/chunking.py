from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    index: int
    text: str
    start_char: int
    end_char: int
    source: str = "document"


def chunk_text(text: str, max_chars: int = 1000, overlap: int = 150, source: str = "document") -> list[TextChunk]:
    normalized = text.strip()
    if not normalized:
        return []
    if max_chars < 200:
        raise ValueError("max_chars must be at least 200")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must be non-negative and smaller than max_chars")

    chunks: list[TextChunk] = []
    start = 0
    length = len(normalized)

    while start < length:
        target_end = min(start + max_chars, length)
        end = _best_breakpoint(normalized, start, target_end) if target_end < length else target_end
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(TextChunk(len(chunks), chunk, start, end, source))
        if end >= length:
            break
        start = max(0, end - overlap)
        while start < length and normalized[start].isspace():
            start += 1

    return chunks


def _best_breakpoint(text: str, start: int, target_end: int) -> int:
    min_end = min(start + 400, target_end)
    candidates = []
    for marker in ("\n\n", ". ", "? ", "! ", "\n", "; "):
        index = text.rfind(marker, min_end, target_end)
        if index != -1:
            candidates.append(index + len(marker))
    return max(candidates) if candidates else target_end
