"""Research team orchestrator – runs guru agents and synthesises results."""

from __future__ import annotations

import concurrent.futures
import json

import anthropic

from src.agents.buffett import BuffettAgent
from src.agents.dalio import DalioAgent
from src.agents.graham import GrahamAgent
from src.agents.lynch import LynchAgent
from src.agents.soros import SorosAgent
from src.agents.wood import WoodAgent
from src.core.base_agent import BaseGuruAgent
from src.core.models import AgentAnalysis, Signal, TeamReport

# Numeric weights used when computing the consensus signal.
_SIGNAL_WEIGHT: dict[Signal, float] = {
    Signal.STRONG_BUY: 2.0,
    Signal.BUY: 1.0,
    Signal.HOLD: 0.0,
    Signal.SELL: -1.0,
    Signal.STRONG_SELL: -2.0,
}

ALL_AGENTS: list[type[BaseGuruAgent]] = [
    BuffettAgent,
    DalioAgent,
    WoodAgent,
    LynchAgent,
    SorosAgent,
    GrahamAgent,
]


class ResearchTeam:
    """Orchestrates the full guru research pipeline."""

    def __init__(
        self,
        *,
        agents: list[type[BaseGuruAgent]] | None = None,
        model: str | None = None,
        max_workers: int = 6,
    ) -> None:
        agent_classes = agents or ALL_AGENTS
        self.agents = [cls(model=model) for cls in agent_classes]
        self.max_workers = max_workers
        self.client = anthropic.Anthropic()
        self.model = model or "claude-sonnet-4-5-20250929"

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def analyze(self, ticker: str, context: str = "") -> TeamReport:
        """Run all guru agents in parallel and return a unified report."""

        analyses = self._run_agents(ticker, context)
        consensus_signal, consensus_confidence = self._compute_consensus(analyses)
        summary = self._generate_summary(ticker, analyses, consensus_signal)

        return TeamReport(
            ticker=ticker.upper(),
            analyses=analyses,
            consensus_signal=consensus_signal,
            consensus_confidence=consensus_confidence,
            summary=summary,
        )

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _run_agents(self, ticker: str, context: str) -> list[AgentAnalysis]:
        """Execute every agent concurrently."""
        results: list[AgentAnalysis] = []

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=self.max_workers,
        ) as pool:
            future_to_agent = {
                pool.submit(agent.analyze, ticker, context): agent
                for agent in self.agents
            }
            for future in concurrent.futures.as_completed(future_to_agent):
                agent = future_to_agent[future]
                try:
                    results.append(future.result())
                except Exception as exc:
                    # Surface a degraded-but-present entry so the report
                    # still includes this guru even on failure.
                    results.append(
                        AgentAnalysis(
                            agent_name=agent.guru_name,
                            philosophy=agent.philosophy,
                            signal=Signal.HOLD,
                            confidence=0.0,
                            reasoning=f"Analysis failed: {exc}",
                        )
                    )
        return results

    @staticmethod
    def _compute_consensus(analyses: list[AgentAnalysis]) -> tuple[Signal, float]:
        """Confidence-weighted vote across agents."""
        if not analyses:
            return Signal.HOLD, 0.0

        weighted_sum = sum(
            _SIGNAL_WEIGHT[a.signal] * a.confidence for a in analyses
        )
        total_confidence = sum(a.confidence for a in analyses)

        if total_confidence == 0:
            return Signal.HOLD, 0.0

        avg_score = weighted_sum / total_confidence

        if avg_score >= 1.5:
            signal = Signal.STRONG_BUY
        elif avg_score >= 0.5:
            signal = Signal.BUY
        elif avg_score > -0.5:
            signal = Signal.HOLD
        elif avg_score > -1.5:
            signal = Signal.SELL
        else:
            signal = Signal.STRONG_SELL

        avg_confidence = total_confidence / len(analyses)
        return signal, round(avg_confidence, 2)

    def _generate_summary(
        self,
        ticker: str,
        analyses: list[AgentAnalysis],
        consensus: Signal,
    ) -> str:
        """Use Claude to produce a Korean executive summary."""

        analyses_json = json.dumps(
            [a.model_dump() for a in analyses],
            ensure_ascii=False,
            indent=2,
        )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=(
                "You are a senior investment strategist summarising a multi-guru "
                "research team's analysis. Write a concise executive summary in "
                "Korean. Highlight agreements, disagreements, and the overall "
                "consensus. Keep it under 500 words."
            ),
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Ticker: {ticker}\n"
                        f"Consensus Signal: {consensus.value}\n\n"
                        f"Individual Analyses:\n{analyses_json}\n\n"
                        "Write a Korean executive summary for the investment committee."
                    ),
                }
            ],
        )
        return response.content[0].text
