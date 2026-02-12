"""Data models for investment research agents."""

from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class Signal(str, Enum):
    """Investment signal from an agent."""

    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"


class AgentAnalysis(BaseModel):
    """Analysis result from a single guru agent."""

    agent_name: str = Field(description="Name of the investment guru agent")
    philosophy: str = Field(description="Core investment philosophy summary")
    signal: Signal = Field(description="Investment signal")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence level 0-1")
    reasoning: str = Field(description="Detailed reasoning for the signal")
    key_metrics: dict[str, str] = Field(
        default_factory=dict,
        description="Key metrics the guru focuses on",
    )
    risks: list[str] = Field(default_factory=list, description="Identified risks")
    catalysts: list[str] = Field(
        default_factory=list, description="Potential catalysts"
    )


class TeamReport(BaseModel):
    """Aggregated report from the entire research team."""

    ticker: str = Field(description="Stock ticker symbol")
    analyses: list[AgentAnalysis] = Field(description="Individual agent analyses")
    consensus_signal: Signal = Field(description="Team consensus signal")
    consensus_confidence: float = Field(
        ge=0.0, le=1.0, description="Consensus confidence"
    )
    summary: str = Field(description="Executive summary of team findings")

    @property
    def signal_distribution(self) -> dict[str, int]:
        dist: dict[str, int] = {}
        for a in self.analyses:
            dist[a.signal.value] = dist.get(a.signal.value, 0) + 1
        return dist

    @property
    def bullish_ratio(self) -> float:
        if not self.analyses:
            return 0.0
        bullish = sum(
            1 for a in self.analyses if a.signal in (Signal.STRONG_BUY, Signal.BUY)
        )
        return bullish / len(self.analyses)
