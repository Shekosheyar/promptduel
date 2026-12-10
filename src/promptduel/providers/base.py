"""Base classes for model providers.

A provider is one file in this package. To add a provider, copy
`_template.py`, fill in `complete()`, and register it in
`promptduel/providers/__init__.py`. See CONTRIBUTING.md.

Providers use only the Python standard library for HTTP, so PromptDuel
itself has no dependencies to install.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class ProviderResult:
    provider: str
    model: str
    text: str = ""
    input_tokens: int | None = None
    output_tokens: int | None = None
    error: str | None = None


class ProviderError(Exception):
    """Raised when a provider cannot answer (no key, network, API error)."""


def estimate_tokens(text: str) -> int:
    """Rough token estimate (~4 chars per token) when a provider hides usage."""
    if not text:
        return 0
    return max(1, len(text) // 4)


class BaseProvider:
    name = "base"
    default_base_url: str | None = None

    def __init__(self, api_key=None, base_url=None, timeout=120):
        self.api_key = api_key
        self.base_url = base_url or self.default_base_url
        self.timeout = timeout

    def complete(self, prompt: str, model: str) -> ProviderResult:
        raise NotImplementedError

    def _post_json(self, url: str, payload: dict, headers: dict | None = None) -> dict:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json", **(headers or {})},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:500]
            raise ProviderError(f"HTTP {e.code} from {url}: {body}") from e
        except urllib.error.URLError as e:
            raise ProviderError(f"Could not reach {url}: {e.reason}") from e
