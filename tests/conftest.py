"""Shared pytest fixtures: an offline mock OpenAI-compatible endpoint."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

import pytest


class _MockHandler(BaseHTTPRequestHandler):
    """Handles POST /chat/completions with configurable canned content.

    The response body content is chosen by inspecting the request body:
    requests asking the model to rephrase into variations get
    ``variation_content``; everything else gets ``output_content``.
    """

    variation_content = "1. first rephrase\n2. second rephrase\n3. third rephrase\n"
    output_content = "This is the model output for the variation."
    status_code = 200

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        text = body.decode("utf-8", "replace")
        wants_variations = "variations" in text or "rephrased" in text
        content = self.variation_content if wants_variations else self.output_content
        payload = json.dumps({"choices": [{"message": {"content": content}}]}).encode("utf-8")
        self.send_response(self.status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args) -> None:  # noqa: ARG002 - silence server logs
        pass


@pytest.fixture
def mock_endpoint() -> str:
    """Start a ThreadingHTTPServer on a random localhost port and yield its base URL.

    The server is shut down when the fixture tears down. No network beyond
    localhost is used and no API keys are involved.
    """
    server = ThreadingHTTPServer(("127.0.0.1", 0), _MockHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        yield f"http://127.0.0.1:{port}/v1"
    finally:
        server.shutdown()
        server.server_close()
