# prompt-variation-cli

A small, local-first Python CLI that generates prompt variations through a
configurable OpenAI-compatible endpoint (default Ollama) and saves every
result to disk. No API keys, no cloud account, nothing leaves your machine.

Written for Dylan Asdale / Asdale Dynamics, LLC — beginner-friendly AI
education and practical local-LLM tools. Explained plain, step by step, like a
friend would.

## Why this exists

If you write AI guides, books, or tutorials, you often want to see how small
wording changes affect a model's output. For example, you might test the same
idea three ways:

- "Explain quantum computing like I'm 5"
- "Explain quantum computing like I'm a nurse"
- "Explain quantum computing like I'm a chess player"

Today, most people retype each version by hand in a chat window. It's slow,
easy to mistype, and there's no record linking each output back to the exact
prompt that produced it.

`prompt-variation-cli` does that repetition for you. You give it one prompt
and a number of variations, it asks your local model to rephrase it, runs each
variation (optional), and saves everything to a JSON file on your computer.
Nothing is uploaded, no account is needed, and no API key is required.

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

Generate variations **and** get the model's output for each one, all saved
locally:

```bash
prompt-variations run \
  --prompt "Write a two-sentence bedtime story" \
  --count 3 \
  --output ./prompt_variations
```

See every run you've saved, newest first:

```bash
prompt-variations list
```

Each run is saved as `prompt_variations/run_<timestamp>.json` with a
`latest.json` mirror, containing the endpoint, model, base prompt, and every
variation (plus its output when using `run`).

## Options

| Option | Meaning | Default |
|--------|---------|---------|
| `--prompt TEXT` | Prompt to vary (use with `--count`) | — |
| `--prompt-file PATH` | Read the prompt from a file instead of `--prompt` | — |
| `--count N` | Number of variations to generate (must be at least 1) | 5 |
| `--endpoint URL` | OpenAI-compatible base URL | http://localhost:11434/v1 |
| `--model NAME` | Model name sent to the endpoint | llama3 |
| `--temperature FLOAT` | Sampling temperature | 0.7 |
| `--timeout SECONDS` | Request timeout in seconds | 60 |
| `--output DIR` | Local folder for saved results | prompt_variations |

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
