"""Command line interface.

Examples:
  promptduel run "Write a haiku about rain" --models mock:demo-a mock:demo-b
  promptduel run "Explain recursion simply" --models openai:gpt-4o-mini ollama:llama3.2
  promptduel run --file examples/demo.toml --format html --output report.html
  promptduel models
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .pricing import PRICES
from .providers import PROVIDERS
from .report import render_html, render_json, render_text
from .runner import TaskOutcome, load_eval_file, run_task


def _add_run_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "prompt",
        nargs="?",
        help="The prompt to send to every model (not needed with --file).",
    )
    parser.add_argument(
        "--file",
        metavar="PATH",
        help="Eval TOML file with [[tasks]] (see examples/demo.toml).",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        metavar="SPEC",
        help="Models as provider:model, e.g. openai:gpt-4o-mini ollama:llama3.2. "
        "With --file this overrides the models in the file for every task.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "html"),
        default="text",
        help="Report format (default: text).",
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Write the report here. For html the default file is "
        "promptduel-report.html in the current directory.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Per-model timeout in seconds (default: 120).",
    )


def _cmd_run(args: argparse.Namespace) -> int:
    title = "PromptDuel report"
    if args.file:
        title, loaded = load_eval_file(args.file)
        outcomes: list[TaskOutcome] = []
        for name, prompt, specs in loaded:
            use_specs = args.models or specs
            outcomes.append(run_task(name, prompt, use_specs, timeout=args.timeout))
    elif args.prompt:
        if not args.models:
            print(
                "error: give at least one model with --models, "
                "for example: --models mock:demo",
                file=sys.stderr,
            )
            return 2
        outcomes = [
            run_task("prompt", args.prompt, args.models, timeout=args.timeout)
        ]
    else:
        print(
            "error: give a prompt or use --file with an eval file",
            file=sys.stderr,
        )
        return 2

    if args.format == "json":
        output = render_json(outcomes)
    elif args.format == "html":
        output = render_html(outcomes, title=title)
    else:
        output = render_text(outcomes)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"report written to {args.output}", file=sys.stderr)
    elif args.format == "html":
        default_path = Path("promptduel-report.html")
        default_path.write_text(output, encoding="utf-8")
        print(f"report written to {default_path}", file=sys.stderr)
    else:
        sys.stdout.write(output)

    failed = any(run.error for outcome in outcomes for run in outcome.runs)
    return 1 if failed else 0


def _cmd_models(_args: argparse.Namespace) -> int:
    print("Providers (use provider:model):")
    for name in sorted(PROVIDERS):
        print(f"  {name}")
    print()
    print("Models with built-in cost estimates (bare names also work):")
    for model in sorted(PRICES):
        price_in, price_out = PRICES[model]
        print(f"  {model}  (${price_in:.2f} in / ${price_out:.2f} out per 1M tokens)")
    print()
    print("Try it without any API key:")
    print("  promptduel run \"Write a haiku about rain\" --models mock:demo-a mock:demo-b")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="promptduel",
        description=(
            "Run the same prompt on every AI model and compare answers, "
            "cost, and speed in one report."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser(
        "run", help="Run a prompt on one or more models."
    )
    _add_run_arguments(run_parser)
    run_parser.set_defaults(func=_cmd_run)

    models_parser = subparsers.add_parser(
        "models", help="List supported providers and models."
    )
    models_parser.set_defaults(func=_cmd_models)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
