from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Document:
    id: int
    original_filename: str
    file_type: str
    file_path: str
    text_hash: str
    text_length: int
    created_at: str

    @classmethod
    def from_row(cls, row: Any) -> "Document":
        return cls(
            id=row["id"],
            original_filename=row["original_filename"],
            file_type=row["file_type"],
            file_path=row["file_path"],
            text_hash=row["text_hash"],
            text_length=row["text_length"],
            created_at=row["created_at"],
        )


@dataclass(frozen=True)
class StudyArtifact:
    id: int
    document_id: int
    artifact_type: str
    content_json: str
    created_at: str

    @classmethod
    def from_row(cls, row: Any) -> "StudyArtifact":
        return cls(
            id=row["id"],
            document_id=row["document_id"],
            artifact_type=row["artifact_type"],
            content_json=row["content_json"],
            created_at=row["created_at"],
        )


@dataclass(frozen=True)
class ChatMessage:
    id: int
    document_id: int
    question: str
    answer: str
    chunk_ids_json: str
    created_at: str

    @classmethod
    def from_row(cls, row: Any) -> "ChatMessage":
        return cls(
            id=row["id"],
            document_id=row["document_id"],
            question=row["question"],
            answer=row["answer"],
            chunk_ids_json=row["chunk_ids_json"],
            created_at=row["created_at"],
        )
