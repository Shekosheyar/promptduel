"""Provider response-parsing tests with fake HTTP responses.

No network and no API keys: each provider's `_post_json` is replaced
with a canned API response. If you add a provider, copy this pattern —
it is the fastest way to prove your parsing works.
"""

from __future__ import annotations

import pytest

from promptduel.providers.anthropic import AnthropicProvider
from promptduel.providers.base import ProviderError
from promptduel.providers.google import GoogleProvider
from promptduel.providers.ollama import OllamaProvider
from promptduel.providers.openai import OpenAIProvider
from promptduel.providers.mistral import MistralProvider

def test_openai_parses_choices_and_usage():
    provider = OpenAIProvider(api_key="test-key")
    provider._post_json = lambda url, payload, headers=None: {  # noqa: SLF001
        "choices": [{"message": {"content": "hello from gpt"}}],
        "usage": {"prompt_tokens": 11, "completion_tokens": 7},
    }
    result = provider.complete("hi", "gpt-4o-mini")
    assert result.text == "hello from gpt"
    assert result.input_tokens == 11
    assert result.output_tokens == 7


def test_openai_sends_bearer_key_and_model():
    seen = {}

    def fake_post(url, payload, headers=None):
        seen["url"] = url
        seen["payload"] = payload
        seen["headers"] = headers or {}
        return {"choices": [{"message": {"content": "ok"}}], "usage": {}}

    provider = OpenAIProvider(api_key="secret123")
    provider._post_json = fake_post  # noqa: SLF001
    provider.complete("hi", "gpt-4o-mini")
    assert "api.openai.com" in seen["url"]
    assert seen["payload"]["model"] == "gpt-4o-mini"
    assert seen["headers"]["Authorization"] == "Bearer secret123"


def test_anthropic_parses_text_blocks_and_usage():
    provider = AnthropicProvider(api_key="test-key")
    provider._post_json = lambda url, payload, headers=None: {  # noqa: SLF001
        "content": [
            {"type": "text", "text": "hello "},
            {"type": "thinking", "thinking": "ignore me"},
            {"type": "text", "text": "world"},
        ],
        "usage": {"input_tokens": 5, "output_tokens": 3},
    }
    result = provider.complete("hi", "claude-sonnet-4-5")
    assert result.text == "hello world"
    assert result.input_tokens == 5
    assert result.output_tokens == 3


def test_google_parses_parts_and_usage():
    provider = GoogleProvider(api_key="test-key")
    provider._post_json = lambda url, payload, headers=None: {  # noqa: SLF001
        "candidates": [
            {"content": {"parts": [{"text": "hello "}, {"text": "gemini"}]}}
        ],
        "usageMetadata": {"promptTokenCount": 4, "candidatesTokenCount": 2},
    }
    result = provider.complete("hi", "gemini-2.5-flash")
    assert result.text == "hello gemini"
    assert result.input_tokens == 4
    assert result.output_tokens == 2


def test_ollama_parses_response_and_counts():
    provider = OllamaProvider()
    provider._post_json = lambda url, payload, headers=None: {  # noqa: SLF001
        "response": "local answer",
        "prompt_eval_count": 9,
        "eval_count": 4,
    }
    result = provider.complete("hi", "llama3.2")
    assert result.text == "local answer"
    assert result.input_tokens == 9
    assert result.output_tokens == 4
    assert result.provider == "ollama"
def test_mistral_parses_choices_and_usage():
    provider = MistralProvider(api_key="test-key")

    provider._post_json = lambda url, payload, headers=None: {  # noqa: SLF001
        "choices": [{"message": {"content": "hello from mistral"}}],
        "usage": {"prompt_tokens": 11, "completion_tokens": 7},
    }

    result = provider.complete("hi", "mistral-small-latest")

    assert result.text == "hello from mistral"
    assert result.input_tokens == 11
    assert result.output_tokens == 7
    assert result.provider == "mistral"
    assert result.model == "mistral-small-latest"
def test_mistral_sends_bearer_key_and_model():
    seen = {}

    def fake_post(url, payload, headers=None):
        seen["url"] = url
        seen["payload"] = payload
        seen["headers"] = headers or {}

        return {
            "choices": [{"message": {"content": "ok"}}],
            "usage": {},
        }

    provider = MistralProvider(api_key="test-key")
    provider._post_json = fake_post  # noqa: SLF001

    provider.complete("hi", "mistral-small-latest")

    assert seen["url"] == "https://api.mistral.ai/v1/chat/completions"
    assert seen["payload"]["model"] == "mistral-small-latest"
    assert seen["payload"]["messages"] == [
        {"role": "user", "content": "hi"}
    ]
    assert seen["headers"]["Authorization"] == "Bearer test-key"
def test_mistral_estimates_tokens_when_usage_missing():
    provider = MistralProvider(api_key="test-key")

    provider._post_json = lambda url, payload, headers=None: {
        "choices": [{"message": {"content": "hello world"}}]
    }

    result = provider.complete("hi", "mistral-small-latest")

    assert result.text == "hello world"
    assert result.input_tokens == 1
    assert result.output_tokens == 2
def test_missing_keys_raise_clear_errors(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    with pytest.raises(ProviderError, match="OPENAI_API_KEY is not set"):
        OpenAIProvider().complete("hi", "gpt-4o-mini")
    with pytest.raises(ProviderError, match="ANTHROPIC_API_KEY is not set"):
        AnthropicProvider().complete("hi", "claude-sonnet-4-5")
    with pytest.raises(ProviderError, match="GOOGLE_API_KEY"):
        GoogleProvider().complete("hi", "gemini-2.5-flash")
    with pytest.raises(ProviderError, match="MISTRAL_API_KEY is not set"):
        MistralProvider().complete("hi", "mistral-small-latest")
