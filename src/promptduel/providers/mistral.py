"""Mistral provider. Needs the MISTRAL_API_KEY environment variable."""

from __future__ import annotations

import os

from .base import BaseProvider, ProviderError, ProviderResult, estimate_tokens


class MistralProvider(BaseProvider):
    name = "mistral"
    default_base_url = "https://api.mistral.ai"

    def __init__(self, api_key=None, base_url=None, timeout=120):
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )

        if self.api_key is None:
            self.api_key = os.environ.get("MISTRAL_API_KEY")

    def complete(self, prompt: str, model: str) -> ProviderResult:
        if not self.api_key:
            raise ProviderError(
                "MISTRAL_API_KEY is not set. Put your key in the environment "
                "or use --models mock:demo to try without a key."
            )

        data = self._post_json(
            f"{self.base_url}/v1/chat/completions",
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
            },
            headers={"Authorization": f"Bearer {self.api_key}"},
        )

        text = ""
        choices = data.get("choices") or []

        if choices:
            text = (choices[0].get("message") or {}).get("content") or ""

        usage = data.get("usage") or {}

        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")

        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=(
                input_tokens
                if input_tokens is not None
                else estimate_tokens(prompt)
            ),
            output_tokens=(
                output_tokens
                if output_tokens is not None
                else estimate_tokens(text)
            ),
        )