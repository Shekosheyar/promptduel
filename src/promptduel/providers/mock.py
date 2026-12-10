"""A fake provider that needs no API key and no network.

Useful for trying PromptDuel, for tests, and for contributors who
cannot run real models yet. `mock:any-name` always works.
"""

from __future__ import annotations

from .base import BaseProvider, ProviderResult, estimate_tokens


class MockProvider(BaseProvider):
    name = "mock"

    def complete(self, prompt: str, model: str) -> ProviderResult:
        text = (
            f"[mock answer from {model}]\n"
            f"You asked: {prompt}\n"
            "This is a fake answer so you can try PromptDuel "
            "without any API keys or cost."
        )
        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=estimate_tokens(prompt),
            output_tokens=estimate_tokens(text),
        )
