"""Base class for investment guru agents."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod

import anthropic

from src.core.models import AgentAnalysis, Signal

_SIGNAL_PARSE_MAP = {
    "strong_buy": Signal.STRONG_BUY,
    "buy": Signal.BUY,
    "hold": Signal.HOLD,
    "sell": Signal.SELL,
    "strong_sell": Signal.STRONG_SELL,
}


class BaseGuruAgent(ABC):
    """Abstract base class that every guru agent must implement."""

    model: str = "claude-sonnet-4-5-20250929"

    def __init__(self, *, model: str | None = None) -> None:
        self.client = anthropic.Anthropic()
        if model:
            self.model = model

    # ------------------------------------------------------------------
    # Abstract interface – each guru fills these in
    # ------------------------------------------------------------------

    @property
    @abstractmethod
    def guru_name(self) -> str:
        """Human-readable name, e.g. 'Warren Buffett'."""

    @property
    @abstractmethod
    def philosophy(self) -> str:
        """One-line investment philosophy."""

    @abstractmethod
    def _build_system_prompt(self) -> str:
        """Return the full system prompt that embodies this guru's style."""

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(self, ticker: str, context: str = "") -> AgentAnalysis:
        """Run the guru's analysis on *ticker* and return structured output."""

        system_prompt = self._build_system_prompt()
        user_message = self._build_user_message(ticker, context)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

        return self._parse_response(response.content[0].text)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _build_user_message(self, ticker: str, context: str) -> str:
        parts = [
            f"Analyze the stock **{ticker}** from the perspective of {self.guru_name}.",
            "Return your analysis as JSON with these fields:",
            "- signal: one of strong_buy | buy | hold | sell | strong_sell",
            "- confidence: float 0-1",
            "- reasoning: detailed explanation",
            "- key_metrics: dict of metric_name -> value/comment",
            "- risks: list of risk strings",
            "- catalysts: list of catalyst strings",
            "",
            "Return ONLY valid JSON, no markdown fences.",
        ]
        if context:
            parts.insert(1, f"\nAdditional context:\n{context}\n")
        return "\n".join(parts)

    def _parse_response(self, raw: str) -> AgentAnalysis:
        """Best-effort parse of the LLM JSON response."""
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
        cleaned = cleaned.strip()

        data = json.loads(cleaned)

        signal_str = data.get("signal", "hold").lower().strip()
        signal = _SIGNAL_PARSE_MAP.get(signal_str, Signal.HOLD)

        return AgentAnalysis(
            agent_name=self.guru_name,
            philosophy=self.philosophy,
            signal=signal,
            confidence=float(data.get("confidence", 0.5)),
            reasoning=data.get("reasoning", ""),
            key_metrics=data.get("key_metrics", {}),
            risks=data.get("risks", []),
            catalysts=data.get("catalysts", []),
        )
