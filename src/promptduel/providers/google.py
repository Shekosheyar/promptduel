"""Google (Gemini) provider. Needs GOOGLE_API_KEY or GEMINI_API_KEY."""

from __future__ import annotations

import os

from .base import BaseProvider, ProviderError, ProviderResult, estimate_tokens


class GoogleProvider(BaseProvider):
    name = "google"
    default_base_url = "https://generativelanguage.googleapis.com"

    def __init__(self, api_key=None, base_url=None, timeout=120):
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout)
        if self.api_key is None:
            self.api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get(
                "GEMINI_API_KEY"
            )

    def complete(self, prompt: str, model: str) -> ProviderResult:
        if not self.api_key:
            raise ProviderError(
                "GOOGLE_API_KEY (or GEMINI_API_KEY) is not set. Put your key "
                "in the environment or use --models mock:demo to try "
                "without a key."
            )
        url = (
            f"{self.base_url}/v1beta/models/{model}:generateContent"
            f"?key={self.api_key}"
        )
        data = self._post_json(
            url,
            {"contents": [{"parts": [{"text": prompt}]}]},
        )
        parts = []
        candidates = data.get("candidates") or []
        if candidates:
            content = candidates[0].get("content") or {}
            for part in content.get("parts") or []:
                parts.append(part.get("text", ""))
        text = "".join(parts)
        usage = data.get("usageMetadata") or {}
        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=usage.get("promptTokenCount") or estimate_tokens(prompt),
            output_tokens=usage.get("candidatesTokenCount")
            or estimate_tokens(text),
        )
