# prompt-variation-cli

A small, local-first Python CLI that generates prompt variations through a
configurable OpenAI-compatible endpoint (default Ollama) and saves every
result to disk. No API keys, no cloud account, nothing leaves your machine.

Written for Dylan Asdale / Asdale Dynamics, LLC — beginner-friendly AI
education and practical local-LLM tools.

## Usage

Install from this folder:

```bash
pip install -e .
```

Generate three variations of a prompt against the default Ollama endpoint:

```bash
prompt-variations generate \
  --prompt "Explain quantum computing like I'm a beginner" \
  --count 3
```

Read the prompt from a file and write results to a custom folder:

```bash
prompt-variations generate \
  --prompt-file prompts/manual.txt \
  --count 5 \
  --output ./prompt_variations
```

Use a different OpenAI-compatible endpoint or model:

```bash
prompt-variations generate \
  --prompt "Summarize this article in one sentence" \
  --endpoint http://localhost:11434/v1 \
  --model llama3 \
  --temperature 0.4
```

Generate variations and get the model's output for each one, all saved locally:

```bash
prompt-variations run \
  --prompt "Write a two-sentence bedtime story" \
  --count 3 \
  --output ./prompt_variations
```

Each run is saved as `prompt_variations/run_<timestamp>.json` with a
`latest.json` mirror, containing the endpoint, model, base prompt, and every
variation (plus its output when using `run`).

## Options

- `--prompt TEXT` — prompt to vary (alternative: `--prompt-file PATH`)
- `--count N` — number of variations to generate (default: 5)
- `--endpoint URL` — OpenAI-compatible base URL (default: http://localhost:11434/v1)
- `--model NAME` — model name sent to the endpoint (default: llama3)
- `--temperature FLOAT` — sampling temperature (default: 0.7)
- `--timeout SECONDS` — request timeout (default: 60)
- `--output DIR` — local folder for saved results (default: prompt_variations)

## Tests

Run the offline test suite (mock endpoint, no keys):

```bash
python3 -m pytest
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credit: built and published by Asdale Dynamics, LLC (Dylan Asdale), Indiana —
beginner-friendly AI education, books, and practical local AI tools.
https://dylanasdale.github.io
