"""Tests for PromptDuel core behavior. No network and no API keys needed."""

from __future__ import annotations

import json

import pytest

from promptduel.cli import main
from promptduel.pricing import estimate_cost
from promptduel.providers import resolve_model
from promptduel.report import render_html, render_text
from promptduel.runner import load_eval_file, run_task


def test_mock_provider_answers():
    provider, model = resolve_model("mock:demo-a")
    result = provider.complete("Write a haiku about rain.", model)
    assert result.error is None
    assert "demo-a" in result.text
    assert result.input_tokens and result.input_tokens > 0
    assert result.output_tokens and result.output_tokens > 0


def test_bare_model_names_guess_provider():
    provider, model = resolve_model("gpt-4o-mini")
    assert provider.name == "openai"
    assert model == "gpt-4o-mini"

    provider, model = resolve_model("claude-sonnet-4-5")
    assert provider.name == "anthropic"

    provider, model = resolve_model("gemini-2.5-flash")
    assert provider.name == "google"

    provider, model = resolve_model("llama3.2")
    assert provider.name == "ollama"
    assert model == "llama3.2"


def test_spec_with_colon_in_model_name():
    # Ollama tags contain a colon, e.g. llama3:latest. The prefix before the
    # first colon is not a provider, so the whole string is the model name.
    provider, model = resolve_model("llama3:latest")
    assert provider.name == "ollama"
    assert model == "llama3:latest"


def test_unknown_prefix_falls_back_to_model_guess():
    # "nonsense:x" is not a known provider prefix, so the whole string is
    # treated as a bare model name and guessed (ollama in this case).
    provider, model = resolve_model("nonsense:x")
    assert provider.name == "ollama"
    assert model == "nonsense:x"


def test_pricing_longest_prefix_wins():
    # gpt-4o-mini must use its own cheaper price, not gpt-4o's.
    mini = estimate_cost("openai", "gpt-4o-mini", 1_000_000, 1_000_000)
    full = estimate_cost("openai", "gpt-4o", 1_000_000, 1_000_000)
    assert mini == pytest.approx(0.15 + 0.60)
    assert full == pytest.approx(2.50 + 10.00)


def test_pricing_unknown_model_and_free_providers():
    assert estimate_cost("openai", "some-custom-model", 100, 100) is None
    assert estimate_cost("ollama", "llama3.2", 100, 100) == 0.0
    assert estimate_cost("mock", "demo", 100, 100) == 0.0


def test_run_task_with_mock_models():
    outcome = run_task("greet", "Say hi.", ["mock:a", "mock:b"])
    assert [run.model for run in outcome.runs] == ["a", "b"]
    assert all(run.error is None for run in outcome.runs)
    assert all(run.cost_usd == 0.0 for run in outcome.runs)


def test_missing_api_key_becomes_run_error_not_crash(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    outcome = run_task("t", "hi", ["openai:gpt-4o-mini", "mock:demo"])
    by_model = {run.model: run for run in outcome.runs}
    assert "OPENAI_API_KEY" in by_model["gpt-4o-mini"].error
    assert by_model["demo"].error is None


def test_html_report_escapes_prompt_and_answers():
    outcome = run_task("t", "<script>alert(1)</script>", ["mock:demo"])
    page = render_html([outcome], title="t<bad>")
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_text_report_contains_cost_and_latency():
    outcome = run_task("t", "hi", ["mock:demo"])
    text = render_text([outcome])
    assert "latency:" in text
    assert "cost: $0.000000" in text


def test_load_eval_file(tmp_path):
    path = tmp_path / "eval.toml"
    path.write_text(
        'title = "My eval"\n'
        "[[tasks]]\n"
        'name = "one"\n'
        'prompt = "Say hi"\n'
        'models = ["mock:a"]\n',
        encoding="utf-8",
    )
    title, tasks = load_eval_file(path)
    assert title == "My eval"
    assert tasks == [("one", "Say hi", ["mock:a"])]


def test_cli_run_mock_json(tmp_path, capsys):
    out_file = tmp_path / "out.json"
    code = main(
        [
            "run",
            "Write a haiku about rain",
            "--models",
            "mock:demo-a",
            "mock:demo-b",
            "--format",
            "json",
            "--output",
            str(out_file),
        ]
    )
    assert code == 0
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data[0]["runs"][0]["model"] == "demo-a"
    assert data[0]["runs"][1]["model"] == "demo-b"


def test_cli_models_command(capsys):
    assert main(["models"]) == 0
    out = capsys.readouterr().out
    assert "mock" in out
    assert "gpt-4o-mini" in out
