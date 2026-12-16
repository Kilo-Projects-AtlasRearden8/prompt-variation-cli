# STATUS

## What was built

`prompt-variation-cli` — a small, local-first Python CLI that generates prompt
variations through a configurable OpenAI-compatible endpoint (default Ollama at
http://localhost:11434/v1) and saves every result locally. No API keys, no
cloud account, nothing leaves your machine. MIT licensed. Copyright
(c) 2026 Asdale Dynamics, LLC; credit in README.md.

Built for Dylan Asdale / Asdale Dynamics, LLC (Indiana, formed Oct 2026) —
beginner-friendly AI education and practical local-LLM tools. Written plain,
step by step, like a friend would.

Files:
- `idea.md` — problem/who/today/alternatives/why-this-wins with VERDICT: BUILD
- `LICENSE` — MIT, copyright line exactly "Copyright (c) 2026 Asdale Dynamics, LLC"
- `README.md` — description, why-this-exists, Usage section with copy-paste
  commands, options table, test command, license, Asdale Dynamics, LLC credit
- `pyproject.toml` — setuptools project, `prompt-variations` console script,
  pytest config, Python >= 3.10, no runtime dependencies
- `src/prompt_variation_cli/` — package:
  - `client.py` — stdlib-only (urllib) client for OpenAI-compatible
    `/chat/completions` endpoints
  - `models.py` — `Variation` and `RunRecord` dataclasses with serialization
  - `storage.py` — local JSON storage (`run_<timestamp>.json` + `latest.json`)
  - `cli.py` — argparse CLI with `generate`, `run`, and `list` subcommands;
    robust variation parsing with bullet-list fallback; positive count
    validation
  - `__main__.py` — `python3 -m prompt_variation_cli` entry point
- `tests/` — 12 offline tests with a mock `ThreadingHTTPServer` endpoint, no keys
- `.gitignore` — caches, build artifacts, runtime output dir

## How to run it

```bash
# From the project folder (no install needed)
PYTHONPATH=src python3 -m prompt_variation_cli --help

# Install (optional, gives the prompt-variations command)
pip install -e . --no-build-isolation [--break-system-packages]

# Generate variations against the default Ollama endpoint
prompt-variations generate \
  --prompt "Explain quantum computing like I'm a beginner" \
  --count 3

# Read the prompt from a file
prompt-variations generate \
  --prompt-file prompts/manual.txt \
  --count 5 \
  --output ./prompt_variations

# Generate variations and get the model's output for each one
prompt-variations run \
  --prompt "Write a two-sentence bedtime story" \
  --count 3 \
  --output ./prompt_variations

# See every saved run, newest first
prompt-variations list
```

Results are saved to `prompt_variations/run_<timestamp>.json` with a
`latest.json` mirror. Open `latest.json` for the most recent full record.

## Verification results

- `python3 -m pytest` — 12 passed (offline mock endpoint, no network keys)
- `python3 -m prompt_variation_cli --help` — runs and prints usage
- `python3 -m prompt_variation_cli generate --help` — runs and prints usage
- `python3 -m prompt_variation_cli list` — runs on empty dir with friendly message
- `pip install -e . --no-build-isolation --break-system-packages` — installs cleanly
- `prompt-variations --version` — prints `0.1.0`
- Count validation rejects `--count 0` and negative values with a clear error

Known gaps:
- Numbered-list parsing of the model's response is best-effort; a bullet-list
  fallback is included, but outputs using neither format yield fewer variations.
- Ollama (or another OpenAI-compatible endpoint) must be running locally for
  real use; the CLI reports a clear error if the endpoint is unreachable.
- No configuration file; all settings are command-line flags.
