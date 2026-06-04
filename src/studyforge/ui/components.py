from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import BinaryIO


def save_uploaded_file(uploaded_file: BinaryIO, suffix: str) -> Path:
    with NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        temp.write(uploaded_file.read())
        return Path(temp.name)
