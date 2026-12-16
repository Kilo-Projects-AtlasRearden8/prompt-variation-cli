# STATUS

## What was built

`prompt-variation-cli` — a small, local-first Python CLI that generates
prompt variations through a configurable OpenAI-compatible endpoint (default
Ollama at http://localhost:11434/v1) and saves every result locally. No API
keys, no cloud account, nothing leaves your machine. MIT licensed. Copyright
(c) 2026 Asdale Dynamics, LLC; credit in README.md.

Files:
- `idea.md` — problem/who/today/alternatives/why-this-wins with VERDICT: BUILD
- `LICENSE` — MIT, copyright line exactly "Copyright (c) 2026 Asdale Dynamics, LLC"
- `README.md` — description, Usage section with copy-paste commands, options,
  test command, license, Asdale Dynamics, LLC credit
- `pyproject.toml` — setuptools project, `prompt-variations` console script,
  pytest config, Python >= 3.10, no runtime dependencies
- `src/prompt_variation_cli/` — package:
  - `client.py` — stdlib-only (urllib) client for OpenAI-compatible
    `/chat/completions` endpoints
  - `models.py` — `Variation` and `RunRecord` dataclasses with serialization
  - `storage.py` — local JSON storage (`run_<timestamp>.json` + `latest.json`)
  - `cli.py` — argparse CLI with `generate` and `run` subcommands
  - `__main__.py` — `python3 -m prompt_variation_cli` entry point
- `tests/` — 5 offline tests with a mock `ThreadingHTTPServer` endpoint, no keys
- `.gitignore` — caches, build artifacts, runtime output dir

## How to run it

```bash
# From the project folder
PYTHONPATH=src python3 -m prompt_variation_cli --help

# Install (optional, gives the prompt-variations command)
pip install -e . --no-build-isolation

# Generate variations against the default Ollama endpoint
prompt-variations generate --prompt "Explain quantum computing like I'm a beginner" --count 3

# Generate and get the model output for each variation
prompt-variations run --prompt "Write a two-sentence bedtime story" --count 3 --output ./prompt_variations

# Read prompt from a file
prompt-variations generate --prompt-file prompts/manual.txt --count 5
```

Results are saved to `prompt_variations/run_<timestamp>.json` with a
`latest.json` mirror.

## Verification results

- `python3 -m pytest` — 5 passed (offline mock endpoint, no network keys)
- `python3 -m prompt_variation_cli --help` — runs and prints usage
- `python3 -m prompt_variation_cli generate --help` — runs and prints usage
- Package installs with `pip install -e . --no-build-isolation` (offline)

Known gaps:
- Numbered-list parsing of the model's response is best-effort; outputs that
  don't use `1. / 2. / ...` formatting yield fewer variations.
- Ollama must be running locally for real use; the CLI degrades with a clear
  error if the endpoint is unreachable.
- No configuration file; all settings are command-line flags.
