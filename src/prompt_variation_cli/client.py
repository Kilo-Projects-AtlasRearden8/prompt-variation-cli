"""HTTP client for OpenAI-compatible chat completion endpoints (default Ollama)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass
class CompletionResult:
    text: str
    raw: dict


class CompletionError(Exception):
    """Raised when the completion endpoint cannot be reached or returns bad data."""


class CompletionClient:
    """Small stdlib-only client for OpenAI-compatible /chat/completions endpoints."""

    def __init__(
        self,
        endpoint: str = "http://localhost:11434/v1",
        model: str = "llama3",
        timeout: float = 60.0,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat_completion(
        self,
        messages: Iterable[Mapping[str, str]],
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> CompletionResult:
        url = f"{self.endpoint}/chat/completions"
        payload: dict = {
            "model": self.model,
            "messages": [dict(message) for message in messages],
            "temperature": temperature,
            "stream": False,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise CompletionError(
                f"endpoint returned HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise CompletionError(f"endpoint request failed: {exc}") from exc
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            raise CompletionError(f"endpoint returned invalid JSON: {exc}") from exc
        text = ""
        try:
            text = parsed["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            text = ""
        if not isinstance(text, str):
            text = str(text)
        return CompletionResult(text=text, raw=parsed)
