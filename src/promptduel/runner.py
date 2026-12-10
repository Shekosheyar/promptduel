"""Run one prompt (or an eval file) across many models."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

from .pricing import estimate_cost
from .providers import ProviderError, ProviderResult, resolve_model

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib


@dataclass
class ModelRun:
    spec: str
    provider: str
    model: str
    text: str = ""
    error: str | None = None
    latency_s: float = 0.0
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None


@dataclass
class TaskOutcome:
    name: str
    prompt: str
    runs: list[ModelRun] = field(default_factory=list)


def run_model(spec: str, prompt: str, timeout: int = 120) -> ModelRun:
    start = time.perf_counter()
    provider_name = "?"
    model = spec
    result: ProviderResult | None = None
    error: str | None = None
    try:
        provider, model = resolve_model(spec)
        provider.timeout = timeout
        provider_name = provider.name
        result = provider.complete(prompt, model)
    except Exception as e:  # one bad model should not kill the whole run
        error = str(e) or e.__class__.__name__
    latency = time.perf_counter() - start
    if result is None:
        return ModelRun(
            spec=spec,
            provider=provider_name,
            model=model,
            error=error or "unknown error",
            latency_s=latency,
        )
    return ModelRun(
        spec=spec,
        provider=result.provider or provider_name,
        model=result.model or model,
        text=result.text,
        error=result.error,
        latency_s=latency,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        cost_usd=estimate_cost(
            result.provider or provider_name,
            result.model or model,
            result.input_tokens,
            result.output_tokens,
        ),
    )


def run_task(name: str, prompt: str, specs: list[str], timeout: int = 120) -> TaskOutcome:
    return TaskOutcome(
        name=name,
        prompt=prompt,
        runs=[run_model(spec, prompt, timeout=timeout) for spec in specs],
    )


def load_eval_file(path: str | Path) -> tuple[str, list[tuple[str, str, list[str]]]]:
    """Load an eval TOML file. Returns (title, [(name, prompt, models), ...])."""
    with open(path, "rb") as f:
        data = tomllib.load(f)
    title = data.get("title", Path(path).stem)
    tasks: list[tuple[str, str, list[str]]] = []
    for i, task in enumerate(data.get("tasks", [])):
        name = task.get("name") or f"task-{i + 1}"
        prompt = task.get("prompt", "")
        models = task.get("models") or []
        if not prompt:
            raise ProviderError(f"task {name!r} in {path} has no prompt")
        if not models:
            raise ProviderError(f"task {name!r} in {path} has no models")
        tasks.append((name, prompt, list(models)))
    if not tasks:
        raise ProviderError(f"no [[tasks]] found in {path}")
    return title, tasks


def run_eval_file(path: str | Path, timeout: int = 120) -> tuple[str, list[TaskOutcome]]:
    title, tasks = load_eval_file(path)
    outcomes = [
        run_task(name, prompt, specs, timeout=timeout) for name, prompt, specs in tasks
    ]
    return title, outcomes
