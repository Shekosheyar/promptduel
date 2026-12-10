"""Ollama provider: local models, no API key needed.

Runs against a local Ollama server (default http://localhost:11434).
Install Ollama from https://ollama.com and pull a model first, for
example:  ollama pull llama3.2
"""

from __future__ import annotations

from .base import BaseProvider, ProviderResult, estimate_tokens


class OllamaProvider(BaseProvider):
    name = "ollama"
    default_base_url = "http://localhost:11434"

    def complete(self, prompt: str, model: str) -> ProviderResult:
        data = self._post_json(
            f"{self.base_url}/api/generate",
            {"model": model, "prompt": prompt, "stream": False},
        )
        text = data.get("response", "")
        return ProviderResult(
            provider=self.name,
            model=model,
            text=text,
            input_tokens=data.get("prompt_eval_count") or estimate_tokens(prompt),
            output_tokens=data.get("eval_count") or estimate_tokens(text),
        )
