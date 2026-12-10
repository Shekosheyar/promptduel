"""Approximate token prices, for cost estimates in reports.

Values are USD per 1M tokens (input, output), matched by longest model
name prefix. These are rounded public list prices at the time of writing.
Providers change prices often, so always treat them as estimates and
check for the real number. Local models (Ollama, mock) are free and
stay at None/0 here on purpose: unknown model -> cost is None (shown
as a dash in reports) rather than a made-up number.

Help wanted: keep this table current. See CONTRIBUTING.md.
"""

from __future__ import annotations

PRICES: dict[str, tuple[float, float]] = {
    # OpenAI
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1": (2.00, 8.00),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    # Anthropic
    "claude-haiku-4-5": (1.00, 5.00),
    "claude-3-5-haiku": (0.80, 4.00),
    "claude-sonnet-4": (3.00, 15.00),
    "claude-3-5-sonnet": (3.00, 15.00),
    # Google
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-2.5-pro": (1.25, 10.00),
    "gemini-2.0-flash": (0.10, 0.40),
    "gemini-1.5-flash": (0.075, 0.30),
    "gemini-1.5-pro": (1.25, 5.00),
}

FREE_PROVIDERS = {"mock", "ollama"}


def estimate_cost(
    provider: str,
    model: str,
    input_tokens: int | None,
    output_tokens: int | None,
) -> float | None:
    if provider in FREE_PROVIDERS:
        return 0.0
    if input_tokens is None or output_tokens is None:
        return None
    best: tuple[str, tuple[float, float]] | None = None
    for prefix, prices in PRICES.items():
        if model.startswith(prefix) and (best is None or len(prefix) > len(best[0])):
            best = (prefix, prices)
    if best is None:
        return None
    price_in, price_out = best[1]
    return round(input_tokens / 1_000_000 * price_in + output_tokens / 1_000_000 * price_out, 6)
