from __future__ import annotations

from pathlib import Path

from studyforge.db import init_db
from studyforge.documents.chunking import TextChunk
from studyforge.storage.repositories import ArtifactRepository, DocumentRepository


def test_document_and_artifact_storage(tmp_path: Path) -> None:
    database_path = tmp_path / "studyforge.sqlite"
    init_db(database_path)
    documents = DocumentRepository(database_path)
    artifacts = ArtifactRepository(database_path)

    document = documents.create_document(
        original_filename="lecture.txt",
        file_type="txt",
        file_path=str(tmp_path / "lecture.txt"),
        text_hash="abc123",
        text_length=42,
    )
    documents.save_chunks(
        document.id,
        [TextChunk(index=0, text="Chunk text", start_char=0, end_char=10)],
    )
    artifact = artifacts.save_artifact(document.id, "summary", {"text": "Short summary"})

    assert documents.get_document(document.id).original_filename == "lecture.txt"
    assert documents.get_chunks(document.id)[0].text == "Chunk text"
    assert artifacts.get_latest_artifact(document.id, "summary").id == artifact.id
