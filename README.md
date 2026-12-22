# PromptDuel

[![Tests](https://github.com/Shekosheyar/promptduel/actions/workflows/tests.yml/badge.svg)](https://github.com/Shekosheyar/promptduel/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)

Run the same prompt on every AI model. Compare the answers, cost, and speed in one report.

You know the moment: three chat tabs open, same prompt pasted into each one, scrolling back and forth trying to remember which answer came from which model and what it cost. PromptDuel does that run for you in one command.

```
promptduel run "Write a haiku about rain" --models openai:gpt-4o-mini anthropic:claude-sonnet-4-5 ollama:llama3.2
```

You get the answers side by side, how long each model took, how many tokens were used, and an estimated cost for every run.

## Try it with no API key

The `mock` provider gives fake answers, and `ollama` runs models locally on your machine. Both need no key and cost nothing:

```bash
promptduel run "Write a haiku about rain" --models mock:demo-a mock:demo-b
```

## Quick start

```bash
git clone https://github.com/Shekosheyar/promptduel
cd promptduel
pip install -e .
```

Set the keys for the providers you want to use:

```bash
# OpenAI
export OPENAI_API_KEY=sk-...

# Anthropic (Claude)
export ANTHROPIC_API_KEY=sk-ant-...

# Google (Gemini)
export GOOGLE_API_KEY=...
```

**Windows** — set the key for your provider in the same terminal where you run PromptDuel. Replace `your-key` with your own value.

PowerShell

```powershell
$env:OPENAI_API_KEY = "your-key"
```

Command Prompt (cmd.exe)

```bat
set "OPENAI_API_KEY=your-key"
```

Use `ANTHROPIC_API_KEY` or `GOOGLE_API_KEY` for the other providers. These settings last only for the current session. In either Windows shell, enter the command below on one line without the trailing backslash.

Then run your first duel:

```bash
promptduel run "Explain recursion to a 10 year old in two sentences" \
  --models openai:gpt-4o-mini anthropic:claude-sonnet-4-5 google:gemini-2.5-flash ollama:llama3.2
```

Bare model names also work — PromptDuel guesses the provider: `gpt-4o-mini`, `claude-sonnet-4-5`, `gemini-2.5-flash`, or anything else goes to Ollama.

## Reports

- `--format text` (default) prints a readable comparison in the terminal.
- `--format json` prints machine-readable results, handy for scripts.
- `--format html` writes one self-contained `promptduel-report.html` file with all answers side by side. Nothing is loaded from the network.

```bash
promptduel run "Write a haiku about rain" --models mock:a mock:b --format html
```

## Eval files

For bigger comparisons, put several tasks in a TOML file:

```toml
title = "My weekly check"

[[tasks]]
name = "haiku"
prompt = "Write a haiku about rain in the city."
models = ["openai:gpt-4o-mini", "anthropic:claude-sonnet-4-5"]

[[tasks]]
name = "code"
prompt = "Write a Python function that returns the nth Fibonacci number."
models = ["openai:gpt-4o-mini", "ollama:llama3.2"]
```

```bash
promptduel run --file my-eval.toml --format html --output report.html
```

See `examples/demo.toml` for a runnable example. `--models` on the command line overrides the models in the file for every task.

## Providers

| Provider | Spec | Key needed | Notes |
|---|---|---|---|
| Mock | `mock:anything` | No | Fake answers, for trying things and tests |
| Ollama | `ollama:llama3.2` | No | Local models via [Ollama](https://ollama.com) |
| OpenAI | `openai:gpt-4o-mini` | `OPENAI_API_KEY` | |
| Anthropic | `anthropic:claude-sonnet-4-5` | `ANTHROPIC_API_KEY` | |
| Google | `google:gemini-2.5-flash` | `GOOGLE_API_KEY` | `gemini:` also works |

Run `promptduel models` to list providers and the models with built-in cost estimates.

Costs are estimates from a built-in price table (`src/promptduel/pricing.py`). Prices change often, so treat them as a guide and check your provider bill for the real numbers. Local models (Ollama, mock) cost $0 by definition here.

## Why no dependencies?

PromptDuel uses only the Python standard library for HTTP calls. `pip install -e .` and you are running. That also makes it easy to read and hack on.

## Contributing

Yes please — providers, eval packs, report improvements, docs, all welcome. New here? Start with an issue labeled `good first issue`. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a provider in about 15 minutes.

## License

MIT. See [LICENSE](LICENSE).
