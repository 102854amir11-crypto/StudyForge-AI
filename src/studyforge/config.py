from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _env_path(name: str, default: Path) -> Path:
    value = os.getenv(name)
    if not value:
        return default
    path = Path(value)
    return path if path.is_absolute() else PROJECT_ROOT / path


@dataclass(frozen=True)
class Settings:
    project_root: Path = PROJECT_ROOT
    data_dir: Path = PROJECT_ROOT / "data"
    uploads_dir: Path = PROJECT_ROOT / "data" / "uploads"
    chroma_dir: Path = _env_path("STUDYFORGE_CHROMA_PATH", PROJECT_ROOT / "data" / "chroma")
    database_path: Path = _env_path("STUDYFORGE_DATABASE_PATH", PROJECT_ROOT / "data" / "studyforge.sqlite")
    ollama_base_url: str = os.getenv("STUDYFORGE_OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    chat_model: str = os.getenv("STUDYFORGE_CHAT_MODEL", "qwen2.5:7b")
    embed_model: str = os.getenv("STUDYFORGE_EMBED_MODEL", "bge-m3")
    chunk_size: int = int(os.getenv("STUDYFORGE_CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("STUDYFORGE_CHUNK_OVERLAP", "150"))

    def ensure_runtime_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)


settings = Settings()
