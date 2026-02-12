#!/usr/bin/env python3
"""Investment Guru Research Team – CLI entry point.

Usage:
    python main.py TICKER [--context "additional context"] [--model MODEL]
    python main.py AAPL
    python main.py TSLA --context "Recent earnings beat expectations"
    python main.py NVDA --model claude-sonnet-4-5-20250929
"""

from __future__ import annotations

import argparse
import sys

from src.core.orchestrator import ResearchTeam
from src.core.report import print_report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Run the Investment Guru Research Team analysis",
    )
    parser.add_argument(
        "ticker",
        type=str,
        help="Stock ticker symbol (e.g. AAPL, TSLA, NVDA)",
    )
    parser.add_argument(
        "--context",
        type=str,
        default="",
        help="Additional context or recent news to consider",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Claude model to use (default: claude-sonnet-4-5-20250929)",
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=6,
        help="Max concurrent agent threads (default: 6)",
    )
    args = parser.parse_args(argv)

    team = ResearchTeam(model=args.model, max_workers=args.max_workers)

    from rich.console import Console

    console = Console()
    with console.status(
        f"[bold cyan]Analyzing {args.ticker.upper()} with 6 guru agents...",
        spinner="dots",
    ):
        report = team.analyze(args.ticker, context=args.context)

    print_report(report)


if __name__ == "__main__":
    main()
