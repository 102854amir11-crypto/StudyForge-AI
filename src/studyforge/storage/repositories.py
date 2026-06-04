from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from studyforge.db import get_connection
from studyforge.documents.chunking import TextChunk
from studyforge.models import ChatMessage, Document, StudyArtifact


@dataclass(frozen=True)
class ChunkRecord:
    document_id: int
    chunk_index: int
    text: str
    start_char: int
    end_char: int

    @property
    def vector_id(self) -> str:
        return f"{self.document_id}:{self.chunk_index}"


class DocumentRepository:
    def __init__(self, database_path: Path | None = None) -> None:
        self.database_path = database_path

    def create_document(
        self,
        original_filename: str,
        file_type: str,
        file_path: str,
        text_hash: str,
        text_length: int,
    ) -> Document:
        with get_connection(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO documents (original_filename, file_type, file_path, text_hash, text_length)
                VALUES (?, ?, ?, ?, ?)
                """,
                (original_filename, file_type, file_path, text_hash, text_length),
            )
            row = connection.execute("SELECT * FROM documents WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return Document.from_row(row)

    def get_document(self, document_id: int) -> Document | None:
        with get_connection(self.database_path) as connection:
            row = connection.execute("SELECT * FROM documents WHERE id = ?", (document_id,)).fetchone()
        return Document.from_row(row) if row else None

    def list_documents(self) -> list[Document]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute("SELECT * FROM documents ORDER BY created_at DESC, id DESC").fetchall()
        return [Document.from_row(row) for row in rows]

    def save_chunks(self, document_id: int, chunks: list[TextChunk]) -> list[ChunkRecord]:
        records = [
            ChunkRecord(
                document_id=document_id,
                chunk_index=chunk.index,
                text=chunk.text,
                start_char=chunk.start_char,
                end_char=chunk.end_char,
            )
            for chunk in chunks
        ]
        with get_connection(self.database_path) as connection:
            connection.executemany(
                """
                INSERT OR REPLACE INTO document_chunks
                (document_id, chunk_index, text, start_char, end_char)
                VALUES (?, ?, ?, ?, ?)
                """,
                [(record.document_id, record.chunk_index, record.text, record.start_char, record.end_char) for record in records],
            )
        return records

    def get_chunks(self, document_id: int) -> list[ChunkRecord]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                """
                SELECT document_id, chunk_index, text, start_char, end_char
                FROM document_chunks
                WHERE document_id = ?
                ORDER BY chunk_index ASC
                """,
                (document_id,),
            ).fetchall()
        return [
            ChunkRecord(
                document_id=row["document_id"],
                chunk_index=row["chunk_index"],
                text=row["text"],
                start_char=row["start_char"],
                end_char=row["end_char"],
            )
            for row in rows
        ]


class ArtifactRepository:
    def __init__(self, database_path: Path | None = None) -> None:
        self.database_path = database_path

    def save_artifact(self, document_id: int, artifact_type: str, content: Any) -> StudyArtifact:
        payload = json.dumps(content, ensure_ascii=False, indent=2)
        with get_connection(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO study_artifacts (document_id, artifact_type, content_json)
                VALUES (?, ?, ?)
                """,
                (document_id, artifact_type, payload),
            )
            row = connection.execute("SELECT * FROM study_artifacts WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return StudyArtifact.from_row(row)

    def get_latest_artifact(self, document_id: int, artifact_type: str) -> StudyArtifact | None:
        with get_connection(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT * FROM study_artifacts
                WHERE document_id = ? AND artifact_type = ?
                ORDER BY created_at DESC, id DESC
                LIMIT 1
                """,
                (document_id, artifact_type),
            ).fetchone()
        return StudyArtifact.from_row(row) if row else None


class ChatRepository:
    def __init__(self, database_path: Path | None = None) -> None:
        self.database_path = database_path

    def save_message(self, document_id: int, question: str, answer: str, chunk_ids: list[str]) -> ChatMessage:
        payload = json.dumps(chunk_ids, ensure_ascii=False)
        with get_connection(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO chat_messages (document_id, question, answer, chunk_ids_json)
                VALUES (?, ?, ?, ?)
                """,
                (document_id, question, answer, payload),
            )
            row = connection.execute("SELECT * FROM chat_messages WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return ChatMessage.from_row(row)

    def list_messages(self, document_id: int, limit: int = 20) -> list[ChatMessage]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                """
                SELECT * FROM chat_messages
                WHERE document_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT ?
                """,
                (document_id, limit),
            ).fetchall()
        return [ChatMessage.from_row(row) for row in reversed(rows)]
