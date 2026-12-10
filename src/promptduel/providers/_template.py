"""Template for adding a new provider. Copy this file, rename it, and fill in
the TODOs. Then register it in promptduel/providers/__init__.py.

Keep it simple: use `self._post_json(...)` from BaseProvider, read your API
key from the environment, and raise ProviderError with a helpful message
when the key is missing. See CONTRIBUTING.md for the full checklist.
"""

from __future__ import annotations

import os

from .base import BaseProvider, ProviderError, ProviderResult, estimate_tokens


class ExampleProvider(BaseProvider):
    name = "example"  # TODO: your provider name, used as `example:model`
    default_base_url = "https://api.example.com"  # TODO: real base URL

    def __init__(self, api_key=None, base_url=None, timeout=120):
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout)
        if self.api_key is None:
            self.api_key = os.environ.get("EXAMPLE_API_KEY")  # TODO

    def complete(self, prompt: str, model: str) -> ProviderResult:
        if not self.api_key:
            raise ProviderError(
                "EXAMPLE_API_KEY is not set. Put your key in the environment "
                "or use --models mock:demo to try without a key."
            )
        # TODO: send the request in your provider's format and parse the
        # answer text, token counts (when the API returns them), and model.
        data = self._post_json(
            f"{self.base_url}/v1/complete",  # TODO: real endpoint
            {"model": model, "prompt": prompt},
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
        text = data.get("text", "")  # TODO: where your API puts the answer
        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=estimate_tokens(prompt),
            output_tokens=estimate_tokens(text),
        )
