"""Tests for the OpenAI-compatible completion client using a mock endpoint."""

from prompt_variation_cli.client import CompletionClient, CompletionError


def test_chat_completion_returns_assistant_text(mock_endpoint: str) -> None:
    client = CompletionClient(endpoint=mock_endpoint, model="test-model")
    result = client.chat_completion(
        [{"role": "user", "content": "create variations of hello"}],
        temperature=0.5,
    )
    assert "first rephrase" in result.text
    assert "second rephrase" in result.text
    assert "third rephrase" in result.text
    assert result.raw["choices"][0]["message"]["content"] == result.text


def test_unreachable_endpoint_raises_completion_error() -> None:
    client = CompletionClient(endpoint="http://127.0.0.1:1/v1", model="test-model", timeout=2.0)
    try:
        client.chat_completion([{"role": "user", "content": "hello"}])
    except CompletionError:
        return
    raise AssertionError("expected CompletionError for unreachable endpoint")
