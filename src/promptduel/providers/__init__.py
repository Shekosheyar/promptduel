"""Provider registry.

A model spec looks like `provider:model`, for example
`openai:gpt-4o-mini`, `anthropic:claude-sonnet-4-5`, `ollama:llama3.2`,
or `mock:demo` (no key needed). You can also give a bare model name and
PromptDuel will guess the provider from the name.
"""

from __future__ import annotations

from .anthropic import AnthropicProvider
from .base import BaseProvider, ProviderError, ProviderResult
from .google import GoogleProvider
from .mock import MockProvider
from .ollama import OllamaProvider
from .openai import OpenAIProvider
from .deepseek import DeepSeekProvider

PROVIDERS: dict[str, type[BaseProvider]] = {
    "mock": MockProvider,
    "ollama": OllamaProvider,
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "google": GoogleProvider,
    "deepseek": DeepSeekProvider,
}

ALIASES: dict[str, str] = {
    "gemini": "google",
    "claude": "anthropic",
}

_MODEL_PREFIXES: list[tuple[tuple[str, ...], str]] = [
    (("gpt-", "o1-", "o3-", "o4-"), "openai"),
    (("claude",), "anthropic"),
    (("gemini",), "google"),
    (("deepseek-",), "deepseek"),
]


def get_provider(name: str) -> BaseProvider:
    canonical = ALIASES.get(name, name)
    cls = PROVIDERS.get(canonical)
    if cls is None:
        known = ", ".join(sorted([*PROVIDERS, *ALIASES]))
        raise ProviderError(
            f"unknown provider {name!r}. Known providers: {known}"
        )
    return cls()


def guess_provider(model: str) -> str:
    for prefixes, provider in _MODEL_PREFIXES:
        if model.startswith(prefixes):
            return provider
    return "ollama"


def resolve_model(spec: str) -> tuple[BaseProvider, str]:
    """Turn `provider:model` or a bare model name into (provider, model)."""
    if ":" in spec:
        prefix, rest = spec.split(":", 1)
        canonical = ALIASES.get(prefix, prefix)
        if canonical in PROVIDERS:
            return get_provider(prefix), rest
    return get_provider(guess_provider(spec)), spec


__all__ = [
    "PROVIDERS",
    "ALIASES",
    "BaseProvider",
    "ProviderError",
    "ProviderResult",
    "get_provider",
    "guess_provider",
    "resolve_model",
    "DeepSeekProvider",
]
