# Contributing to PromptDuel

Thanks for being here. Small PRs are perfect. You do not need to be an expert in this codebase — most good contributions are one file.

## Set up

```bash
git clone https://github.com/Shekosheyar/promptduel
cd promptduel
pip install -e ".[dev]"
pytest
promptduel run "hi" --models mock:demo
```

Python 3.10 or newer. No API key needed to work on PromptDuel: tests use the mock provider.

## Good first contributions

These are the easiest ways to help, roughly in order:

1. **Add a provider** (about 15 minutes). Copy `src/promptduel/providers/_template.py` to `src/promptduel/providers/<yours>.py`, fill in the TODOs, register it in `src/promptduel/providers/__init__.py`, and add a test in `tests/`. Look at `mock.py` or `ollama.py` if you get stuck.
2. **Add an eval pack.** Create a TOML file like `examples/demo.toml` with real tasks people care about (coding questions, math, writing, summarising...). Eval packs are just data, no code needed.
3. **Update prices.** Check `src/promptduel/pricing.py` against your provider's pricing page and send a PR with the new numbers.
4. **Improve the HTML report.** It lives in `src/promptduel/report.py`. Dark mode, copy buttons, layout tweaks — all welcome.
5. **Docs and examples.** Fix a confusing sentence, add a usage example, translate the README.

Not sure where to start? Pick an issue labeled `good first issue`, or just open one saying what you want to do.

## Adding a provider checklist

- [ ] New file in `src/promptduel/providers/`, based on `_template.py`
- [ ] Registered in `PROVIDERS` in `src/promptduel/providers/__init__.py`
- [ ] API key read from the environment, with a clear error message when it is missing (so a run shows the error for that one model instead of crashing)
- [ ] Token counts taken from the API response when available, `estimate_tokens()` otherwise
- [ ] At least one test that needs no network and no real key (mock the HTTP layer or test error paths)
- [ ] README providers table updated

## Style

- Keep it simple and readable. Small functions, clear names.
- Standard library only at runtime (plus `tomli` on Python 3.10). Please do not add dependencies without asking first — lightweight is a feature here.
- Run `pytest` before sending. Tests must pass without any API keys.
- One topic per PR makes reviewing fast, and fast reviews mean fast merges.

## Reporting bugs

Open an issue with the exact command you ran, what you expected, and what happened instead. If a provider API returned an error message, paste it (remove your API key first!).
