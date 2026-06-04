from __future__ import annotations

from dataclasses import dataclass

from studyforge.storage.repositories import ChunkRecord
from studyforge.storage.vector_store import SearchResult, VectorStore


@dataclass(frozen=True)
class RetrievedContext:
    context: str
    chunk_ids: list[str]
    results: list[SearchResult]


def build_context_from_chunks(chunks: list[ChunkRecord], max_chars: int = 7000) -> str:
    parts: list[str] = []
    used = 0
    for chunk in chunks:
        label = f"[Фрагмент {chunk.chunk_index + 1}]"
        text = f"{label}\n{chunk.text.strip()}"
        if used + len(text) > max_chars:
            break
        parts.append(text)
        used += len(text)
    return "\n\n".join(parts)


def retrieve_context(vector_store: VectorStore, document_id: int, question: str, n_results: int = 4) -> RetrievedContext:
    results = vector_store.search(document_id=document_id, query=question, n_results=n_results)
    context_parts: list[str] = []
    ids: list[str] = []
    for result in results:
        context_parts.append(f"[Фрагмент {result.chunk_index + 1}]\n{result.text}")
        ids.append(result.id)
    return RetrievedContext("\n\n".join(context_parts), ids, results)
