"""Anthropic (Claude) provider. Needs the ANTHROPIC_API_KEY environment variable."""

from __future__ import annotations

import os

from .base import BaseProvider, ProviderError, ProviderResult, estimate_tokens


class AnthropicProvider(BaseProvider):
    name = "anthropic"
    default_base_url = "https://api.anthropic.com"

    def __init__(self, api_key=None, base_url=None, timeout=120):
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout)
        if self.api_key is None:
            self.api_key = os.environ.get("ANTHROPIC_API_KEY")

    def complete(self, prompt: str, model: str) -> ProviderResult:
        if not self.api_key:
            raise ProviderError(
                "ANTHROPIC_API_KEY is not set. Put your key in the environment "
                "or use --models mock:demo to try without a key."
            )
        data = self._post_json(
            f"{self.base_url}/v1/messages",
            {
                "model": model,
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": prompt}],
            },
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
        )
        parts = [
            block.get("text", "")
            for block in (data.get("content") or [])
            if block.get("type") == "text"
        ]
        text = "".join(parts)
        usage = data.get("usage") or {}
        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=usage.get("input_tokens") or estimate_tokens(prompt),
            output_tokens=usage.get("output_tokens") or estimate_tokens(text),
        )
