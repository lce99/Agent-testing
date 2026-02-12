"""Pretty-print a TeamReport using rich."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from src.core.models import Signal, TeamReport

_SIGNAL_EMOJI = {
    Signal.STRONG_BUY: "[bold green]STRONG BUY[/]",
    Signal.BUY: "[green]BUY[/]",
    Signal.HOLD: "[yellow]HOLD[/]",
    Signal.SELL: "[red]SELL[/]",
    Signal.STRONG_SELL: "[bold red]STRONG SELL[/]",
}

_CONFIDENCE_BAR_WIDTH = 20


def _confidence_bar(value: float) -> str:
    filled = int(value * _CONFIDENCE_BAR_WIDTH)
    return f"[green]{'█' * filled}[/][dim]{'░' * (_CONFIDENCE_BAR_WIDTH - filled)}[/] {value:.0%}"


def print_report(report: TeamReport) -> None:
    """Render *report* to the terminal."""
    console = Console()

    # ── Header ──────────────────────────────────────────────
    header = Text.assemble(
        ("Investment Research Report: ", "bold"),
        (report.ticker, "bold cyan"),
    )
    console.print()
    console.rule(header)
    console.print()

    # ── Individual analyses table ───────────────────────────
    table = Table(
        title="Guru Agent Analyses",
        show_lines=True,
        expand=True,
    )
    table.add_column("Guru", style="bold cyan", width=18)
    table.add_column("Philosophy", width=30)
    table.add_column("Signal", justify="center", width=14)
    table.add_column("Confidence", justify="center", width=28)
    table.add_column("Key Points", width=50)

    for a in report.analyses:
        key_points = ""
        if a.catalysts:
            key_points += "[green]Catalysts:[/] " + ", ".join(a.catalysts[:2]) + "\n"
        if a.risks:
            key_points += "[red]Risks:[/] " + ", ".join(a.risks[:2])

        table.add_row(
            a.agent_name,
            a.philosophy,
            _SIGNAL_EMOJI.get(a.signal, str(a.signal)),
            _confidence_bar(a.confidence),
            key_points.strip(),
        )

    console.print(table)
    console.print()

    # ── Signal distribution ─────────────────────────────────
    dist = report.signal_distribution
    dist_text = "  ".join(f"{k}: {v}" for k, v in sorted(dist.items()))
    console.print(
        Panel(
            f"Signal Distribution: {dist_text}\n"
            f"Bullish Ratio: {report.bullish_ratio:.0%}",
            title="Signal Summary",
            border_style="blue",
        )
    )
    console.print()

    # ── Consensus ───────────────────────────────────────────
    consensus_text = (
        f"Signal: {_SIGNAL_EMOJI[report.consensus_signal]}  |  "
        f"Confidence: {_confidence_bar(report.consensus_confidence)}"
    )
    console.print(
        Panel(consensus_text, title="Team Consensus", border_style="bold magenta")
    )
    console.print()

    # ── Individual reasoning (collapsed panels) ─────────────
    for a in report.analyses:
        console.print(
            Panel(
                a.reasoning,
                title=f"{a.agent_name} – Detailed Reasoning",
                border_style="dim",
                expand=False,
            )
        )

    # ── Executive summary ───────────────────────────────────
    console.print()
    console.print(
        Panel(
            report.summary,
            title="Executive Summary",
            border_style="bold green",
        )
    )
    console.print()
