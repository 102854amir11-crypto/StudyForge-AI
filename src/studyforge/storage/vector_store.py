from __future__ import annotations

from dataclasses import dataclass

from studyforge.ai.ollama_client import OllamaClient
from studyforge.config import settings
from studyforge.storage.repositories import ChunkRecord


@dataclass(frozen=True)
class SearchResult:
    id: str
    document_id: int
    chunk_index: int
    text: str
    distance: float | None


class VectorStore:
    def __init__(self, ollama_client: OllamaClient | None = None, path: str | None = None) -> None:
        self.ollama_client = ollama_client or OllamaClient()
        self.path = path or str(settings.chroma_dir)
        self._collection = None

    @property
    def collection(self):
        if self._collection is not None:
            return self._collection
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError("chromadb is required for vector search.") from exc

        client = chromadb.PersistentClient(path=self.path)
        self._collection = client.get_or_create_collection(name="studyforge_chunks", metadata={"hnsw:space": "cosine"})
        return self._collection

    def index_chunks(self, document_id: int, chunks: list[ChunkRecord]) -> None:
        if not chunks:
            return
        ids = [chunk.vector_id for chunk in chunks]
        documents = [chunk.text for chunk in chunks]
        embeddings = self.ollama_client.embed_many(documents)
        metadatas = [
            {"document_id": document_id, "chunk_index": chunk.chunk_index}
            for chunk in chunks
        ]
        self.collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

    def search(self, document_id: int, query: str, n_results: int = 4) -> list[SearchResult]:
        embedding = self.ollama_client.embed(query)
        raw = self.collection.query(
            query_embeddings=[embedding],
            n_results=n_results,
            where={"document_id": document_id},
            include=["documents", "metadatas", "distances"],
        )
        ids = raw.get("ids", [[]])[0]
        docs = raw.get("documents", [[]])[0]
        metadatas = raw.get("metadatas", [[]])[0]
        distances = raw.get("distances", [[]])[0]

        results: list[SearchResult] = []
        for index, result_id in enumerate(ids):
            metadata = metadatas[index] or {}
            results.append(
                SearchResult(
                    id=result_id,
                    document_id=int(metadata.get("document_id", document_id)),
                    chunk_index=int(metadata.get("chunk_index", 0)),
                    text=docs[index],
                    distance=float(distances[index]) if distances else None,
                )
            )
        return results
