from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

from studyforge.ai.ollama_client import OllamaClient
from studyforge.ai.prompts import (
    CHAT_SYSTEM_PROMPT,
    CHAT_USER_TEMPLATE,
    FLASHCARDS_USER_TEMPLATE,
    NO_CONTEXT_ANSWER,
    QUESTIONS_USER_TEMPLATE,
    SUMMARY_SYSTEM_PROMPT,
    SUMMARY_USER_TEMPLATE,
    TERMS_USER_TEMPLATE,
)
from studyforge.ai.rag import build_context_from_chunks, retrieve_context
from studyforge.config import settings
from studyforge.db import init_db
from studyforge.documents.chunking import chunk_text
from studyforge.documents.extractors import extract_text
from studyforge.models import Document
from studyforge.storage.repositories import ArtifactRepository, ChatRepository, DocumentRepository
from studyforge.storage.vector_store import VectorStore


class StudyService:
    def __init__(
        self,
        document_repository: DocumentRepository | None = None,
        artifact_repository: ArtifactRepository | None = None,
        chat_repository: ChatRepository | None = None,
        ollama_client: OllamaClient | None = None,
        vector_store: VectorStore | None = None,
    ) -> None:
        settings.ensure_runtime_dirs()
        init_db()
        self.documents = document_repository or DocumentRepository()
        self.artifacts = artifact_repository or ArtifactRepository()
        self.chat_messages = chat_repository or ChatRepository()
        self.ollama = ollama_client or OllamaClient()
        self.vector_store = vector_store or VectorStore(self.ollama)

    def ingest_file(self, source_path: str | Path, original_filename: str | None = None) -> Document:
        source = Path(source_path)
        text = extract_text(source)
        if not text:
            raise ValueError("The uploaded document does not contain readable text.")
        self.ollama.assert_available()

        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        safe_name = _safe_filename(original_filename or source.name)
        target = settings.uploads_dir / f"{digest[:12]}_{safe_name}"
        if source.resolve() != target.resolve():
            shutil.copyfile(source, target)

        document = self.documents.create_document(
            original_filename=original_filename or source.name,
            file_type=source.suffix.lower().lstrip("."),
            file_path=str(target),
            text_hash=digest,
            text_length=len(text),
        )
        chunks = chunk_text(text, max_chars=settings.chunk_size, overlap=settings.chunk_overlap, source=document.original_filename)
        chunk_records = self.documents.save_chunks(document.id, chunks)
        self.vector_store.index_chunks(document.id, chunk_records)
        return document

    def list_documents(self) -> list[Document]:
        return self.documents.list_documents()

    def generate_summary(self, document_id: int) -> str:
        context = self._full_context(document_id)
        result = self.ollama.chat(SUMMARY_SYSTEM_PROMPT, SUMMARY_USER_TEMPLATE.format(context=context))
        self.artifacts.save_artifact(document_id, "summary", {"text": result})
        return result

    def generate_questions(self, document_id: int, count: int = 8) -> str:
        context = self._full_context(document_id)
        result = self.ollama.chat(SUMMARY_SYSTEM_PROMPT, QUESTIONS_USER_TEMPLATE.format(context=context, count=count))
        self.artifacts.save_artifact(document_id, "questions", {"text": result, "count": count})
        return result

    def generate_terms(self, document_id: int) -> str:
        context = self._full_context(document_id)
        result = self.ollama.chat(SUMMARY_SYSTEM_PROMPT, TERMS_USER_TEMPLATE.format(context=context))
        self.artifacts.save_artifact(document_id, "terms", {"text": result})
        return result

    def generate_flashcards(self, document_id: int) -> str:
        context = self._full_context(document_id)
        result = self.ollama.chat(SUMMARY_SYSTEM_PROMPT, FLASHCARDS_USER_TEMPLATE.format(context=context))
        self.artifacts.save_artifact(document_id, "flashcards", {"text": result})
        return result

    def answer_question(self, document_id: int, question: str) -> str:
        if not question.strip():
            raise ValueError("Question cannot be empty.")
        retrieved = retrieve_context(self.vector_store, document_id, question)
        if not retrieved.context.strip():
            answer = NO_CONTEXT_ANSWER
        else:
            answer = self.ollama.chat(
                CHAT_SYSTEM_PROMPT,
                CHAT_USER_TEMPLATE.format(context=retrieved.context, question=question.strip()),
            )
        self.chat_messages.save_message(document_id, question.strip(), answer, retrieved.chunk_ids)
        return answer

    def _full_context(self, document_id: int, max_chars: int = 9000) -> str:
        chunks = self.documents.get_chunks(document_id)
        if not chunks:
            raise ValueError("Document has no indexed text chunks.")
        return build_context_from_chunks(chunks, max_chars=max_chars)


def _safe_filename(filename: str) -> str:
    keep = []
    for char in filename:
        if char.isalnum() or char in {".", "-", "_"}:
            keep.append(char)
        else:
            keep.append("_")
    return "".join(keep).strip("._") or "document"
