from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import requests

from studyforge.config import settings


class OllamaError(RuntimeError):
    """Raised when the local Ollama service is unavailable or returns an error."""


@dataclass
class OllamaClient:
    base_url: str = settings.ollama_base_url
    chat_model: str = settings.chat_model
    embed_model: str = settings.embed_model
    timeout: int = 120

    def is_available(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.ok
        except requests.RequestException:
            return False

    def assert_available(self) -> None:
        if not self.is_available():
            raise OllamaError(
                "Ollama is not available. Start Ollama and pull the configured models: "
                f"{self.chat_model} and {self.embed_model}."
            )

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        payload = {
            "model": self.chat_model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        data = self._post_json("/api/chat", payload)
        message = data.get("message", {})
        content = message.get("content")
        if not content:
            raise OllamaError("Ollama returned an empty chat response.")
        return str(content).strip()

    def embed(self, text: str) -> list[float]:
        embeddings = self.embed_many([text])
        return embeddings[0] if embeddings else []

    def embed_many(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []

        embeddings: list[list[float]] = []
        for text in texts:
            payload = {"model": self.embed_model, "prompt": text}
            data = self._post_json("/api/embeddings", payload)
            embedding = data.get("embedding")
            if not isinstance(embedding, list):
                raise OllamaError("Ollama returned an invalid embedding response.")
            embeddings.append([float(value) for value in embedding])
        return embeddings

    def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = requests.post(f"{self.base_url}{path}", json=payload, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise OllamaError(f"Ollama request failed: {exc}") from exc
        return response.json()
