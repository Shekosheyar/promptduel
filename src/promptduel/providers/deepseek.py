"""DeepSeek provider. Needs the DEEPSEEK_API_KEY environment variable."""

from __future__ import annotations

import os

from .base import BaseProvider, ProviderError, ProviderResult, estimate_tokens


class DeepSeekProvider(BaseProvider):
    name = "deepseek"
    default_base_url = "https://api.deepseek.com"

    def __init__(self, api_key=None, base_url=None, timeout=120):
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout)
        if self.api_key is None:
            self.api_key = os.environ.get("DEEPSEEK_API_KEY")

    def complete(self, prompt: str, model: str) -> ProviderResult:
        if not self.api_key:
            raise ProviderError(
                "DEEPSEEK_API_KEY is not set. Put your key in the environment "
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
        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=usage.get("prompt_tokens") or estimate_tokens(prompt),
            output_tokens=usage.get("completion_tokens") or estimate_tokens(text),
        )