from __future__ import annotations

from studyforge.ai.prompts import CHAT_SYSTEM_PROMPT, NO_CONTEXT_ANSWER


def test_chat_prompt_contains_strict_no_context_answer() -> None:
    assert NO_CONTEXT_ANSWER in CHAT_SYSTEM_PROMPT
    assert "Отвечай только на основе контекста" in CHAT_SYSTEM_PROMPT
