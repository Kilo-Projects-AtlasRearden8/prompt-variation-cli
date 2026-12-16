"""Tests for the CLI using a mock endpoint and local output directory."""

from __future__ import annotations

import json
from pathlib import Path

from prompt_variation_cli.cli import main


def _run(args: list[str]) -> int:
    return main(args)


def test_generate_writes_variations_locally(mock_endpoint: str, tmp_path) -> None:
    output_dir = tmp_path / "variations"
    code = _run(
        [
            "generate",
            "--prompt",
            "Explain quantum computing like I'm a beginner",
            "--count",
            "2",
            "--endpoint",
            mock_endpoint,
            "--model",
            "test-model",
            "--output",
            str(output_dir),
        ]
    )
    assert code == 0
    run_files = sorted(output_dir.glob("run_*.json"))
    assert len(run_files) == 1
    assert (output_dir / "latest.json").exists()
    record = json.loads(run_files[0].read_text(encoding="utf-8"))
    assert record["command"] == "generate"
    assert record["endpoint"] == mock_endpoint
    assert record["model"] == "test-model"
    assert record["count"] == 2
    assert record["base_prompt"] == "Explain quantum computing like I'm a beginner"
    assert [v["text"] for v in record["variations"]] == ["first rephrase", "second rephrase"]
    assert all(v["output"] is None for v in record["variations"])


def test_run_gets_output_for_each_variation(mock_endpoint: str, tmp_path) -> None:
    output_dir = tmp_path / "variations"
    code = _run(
        [
            "run",
            "--prompt",
            "Tell me a short story",
            "--count",
            "3",
            "--endpoint",
            mock_endpoint,
            "--output",
            str(output_dir),
        ]
    )
    assert code == 0
    record = json.loads((output_dir / "latest.json").read_text(encoding="utf-8"))
    assert record["command"] == "run"
    assert len(record["variations"]) == 3
    for variation in record["variations"]:
        assert variation["output"] == "This is the model output for the variation."


def test_prompt_file_is_read(mock_endpoint: str, tmp_path) -> None:
    prompt_file = tmp_path / "prompt.txt"
    prompt_file.write_text("Read me from a file", encoding="utf-8")
    output_dir = tmp_path / "variations"
    code = _run(
        [
            "generate",
            "--prompt-file",
            str(prompt_file),
            "--count",
            "1",
            "--endpoint",
            mock_endpoint,
            "--output",
            str(output_dir),
        ]
    )
    assert code == 0
    record = json.loads((output_dir / "latest.json").read_text(encoding="utf-8"))
    assert record["base_prompt"] == "Read me from a file"
    assert len(record["variations"]) == 1
