"""Command-line interface for generating and saving prompt variations."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from .client import CompletionClient, CompletionError
from .models import RunRecord
from .storage import DEFAULT_OUTPUT_DIR, save_run

VARIATION_SYSTEM = (
    "You are a helpful assistant that rewrites prompts. Return exactly the "
    "requested number of rephrased variations as a numbered list, one "
    "variation per line, starting each line with '1. ', '2. ', etc. Do not "
    "add any other text."
)

_NUMBERED_LINE = re.compile(r"^\s*\d+\.\s*(.+?)\s*$", re.MULTILINE)


def positive_int(value: str) -> int:
    """Argparse type validator: a positive integer (>= 1)."""
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid count: {value!r}") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError(f"count must be at least 1, got {parsed}")
    return parsed


def load_runs(output_dir: Path) -> List[RunRecord]:
    """Load every saved run record from the local output directory, newest first."""
    records: List[RunRecord] = []
    if not output_dir.exists():
        return records
    for path in sorted(output_dir.glob("run_*.json"), reverse=True):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            records.append(RunRecord.from_dict(data))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            continue
    return records


def build_variation_messages(base_prompt: str, count: int) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": VARIATION_SYSTEM},
        {
            "role": "user",
            "content": (
                f"Create {count} rephrased variations of this prompt, one per "
                "line as a numbered list:\n\n{base_prompt}"
            ),
        },
    ]


def parse_variations(text: str, count: int) -> List[str]:
    seen: set[str] = set()
    variations: List[str] = []
    for match in _NUMBERED_LINE.finditer(text):
        item = match.group(1).strip()
        if not item or item in seen:
            continue
        seen.add(item)
        variations.append(item)
        if len(variations) == count:
            return variations
    # Fallback: treat each non-empty line as a variation when the numbered
    # list wasn't used, so beginners still get usable results.
    if not variations:
        for line in text.splitlines():
            item = line.strip().lstrip("-•* ").strip()
            if not item or item in seen:
                continue
            seen.add(item)
            variations.append(item)
            if len(variations) == count:
                break
    return variations


def generate_variations(
    client: CompletionClient,
    base_prompt: str,
    count: int,
    temperature: float,
) -> List[str]:
    messages = build_variation_messages(base_prompt, count)
    result = client.chat_completion(messages, temperature=temperature)
    return parse_variations(result.text, count)


def run_generate(args: argparse.Namespace) -> int:
    base_prompt = _read_prompt(args)
    client = CompletionClient(endpoint=args.endpoint, model=args.model, timeout=args.timeout)
    variations = generate_variations(client, base_prompt, args.count, args.temperature)
    record = RunRecord.create(
        command="generate",
        endpoint=args.endpoint,
        model=args.model,
        temperature=args.temperature,
        base_prompt=base_prompt,
        count=args.count,
    )
    for index, text in enumerate(variations, start=1):
        record.add_variation(index=index, text=text)
    path = save_run(record, args.output)
    print(f"Generated {len(variations)} variation(s) -> {path}")
    for variation in record.variations:
        print(f"  {variation.index}. {variation.text}")
    return 0


def run_run(args: argparse.Namespace) -> int:
    base_prompt = _read_prompt(args)
    client = CompletionClient(endpoint=args.endpoint, model=args.model, timeout=args.timeout)
    variations = generate_variations(client, base_prompt, args.count, args.temperature)
    record = RunRecord.create(
        command="run",
        endpoint=args.endpoint,
        model=args.model,
        temperature=args.temperature,
        base_prompt=base_prompt,
        count=args.count,
    )
    for index, text in enumerate(variations, start=1):
        output: Optional[str] = None
        try:
            result = client.chat_completion(
                [{"role": "user", "content": text}], temperature=args.temperature
            )
            output = result.text
        except CompletionError as exc:
            output = f"<error: {exc}>"
        record.add_variation(index=index, text=text, output=output)
    path = save_run(record, args.output)
    print(f"Ran {len(record.variations)} variation(s) -> {path}")
    for variation in record.variations:
        print(f"  {variation.index}. {variation.text}")
        if variation.output:
            print(f"     => {variation.output}")
    return 0


def run_list(args: argparse.Namespace) -> int:
    output_dir = Path(args.output)
    records = load_runs(output_dir)
    if not records:
        print(f"No saved runs found in {output_dir}.")
        return 0
    print(f"Saved runs in {output_dir} (newest first):")
    for record in records:
        print(f"  {record.run_id}  {record.command}  model={record.model} "
              f"count={record.count}  variations={len(record.variations)}")
        print(f"      base: {record.base_prompt}")
    print()
    print("Open prompt_variations/latest.json for the most recent full record.")
    return 0


def _read_prompt(args: argparse.Namespace) -> str:
    if args.prompt_file:
        with open(args.prompt_file, "r", encoding="utf-8") as handle:
            return handle.read()
    return args.prompt


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prompt-variations",
        description=(
            "Generate and save prompt variations through a configurable "
            "OpenAI-compatible endpoint (default Ollama). Results are stored "
            "locally. No API keys required."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s 0.1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    shared = [
        (
            "--prompt",
            {"help": "Prompt to vary (use with --count)", "metavar": "TEXT"},
        ),
        (
            "--prompt-file",
            {"help": "Read the prompt from this file instead of --prompt", "metavar": "PATH"},
        ),
        (
            "--count",
            {"type": positive_int, "default": 5, "help": "Number of variations to generate (default: 5)"},
        ),
        (
            "--endpoint",
            {
                "default": "http://localhost:11434/v1",
                "help": "OpenAI-compatible endpoint base URL (default: http://localhost:11434/v1)",
                "metavar": "URL",
            },
        ),
        (
            "--model",
            {"default": "llama3", "help": "Model name passed to the endpoint (default: llama3)"},
        ),
        (
            "--temperature",
            {"type": float, "default": 0.7, "help": "Sampling temperature (default: 0.7)"},
        ),
        (
            "--timeout",
            {"type": float, "default": 60.0, "help": "Request timeout in seconds (default: 60)"},
        ),
        (
            "--output",
            {
                "default": str(DEFAULT_OUTPUT_DIR),
                "help": "Directory to store run results locally (default: prompt_variations)",
                "metavar": "DIR",
            },
        ),
    ]

    for name, sub_handler in (("generate", run_generate), ("run", run_run), ("list", run_list)):
        sub = subparsers.add_parser(name, help=f"{name} prompt variations and save them locally")
        sub.set_defaults(func=sub_handler)
        for argument, kwargs in shared:
            sub.add_argument(argument, **kwargs)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
