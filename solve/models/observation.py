from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolObservation:
    tool: str
    status: str
    summary: str
    signals: list[str] = field(default_factory=list)
    status_code: int | None = None
    response_snippet: str | None = None
    artifacts: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool": self.tool,
            "status": self.status,
            "summary": self.summary,
            "signals": self.signals,
            "status_code": self.status_code,
            "response_snippet": self.response_snippet,
            "artifacts": self.artifacts,
            "error": self.error,
        }


@dataclass
class ObservationBundle:
    ap_id: str
    category: str
    loop_index: int
    selected_tools: list[str]
    tool_observations: list[ToolObservation]
    aggregate_signals: list[str]
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ap_id": self.ap_id,
            "category": self.category,
            "loop_index": self.loop_index,
            "selected_tools": self.selected_tools,
            "aggregate_signals": self.aggregate_signals,
            "tool_observations": [item.to_dict() for item in self.tool_observations],
            "metadata": self.metadata,
        }


@dataclass
class AnalysisResult:
    ap_id: str
    verdict: str
    confidence: float
    summary: str
    evidence_signals: list[str]
    next_action: str | None
    emit_finding: bool
    reproduction_hints: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AnalysisResult":
        return cls(
            ap_id=str(data.get("ap_id", "")),
            verdict=str(data.get("verdict", "normal")),
            confidence=float(data.get("confidence", 0.0)),
            summary=str(data.get("summary", "")),
            evidence_signals=[str(item) for item in data.get("evidence_signals", [])],
            next_action=data.get("next_action"),
            emit_finding=bool(data.get("emit_finding", False)),
            reproduction_hints=[str(item) for item in data.get("reproduction_hints", [])],
            metadata=dict(data.get("metadata") or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "ap_id": self.ap_id,
            "verdict": self.verdict,
            "confidence": self.confidence,
            "summary": self.summary,
            "evidence_signals": self.evidence_signals,
            "next_action": self.next_action,
            "emit_finding": self.emit_finding,
            "reproduction_hints": self.reproduction_hints,
            "metadata": self.metadata,
        }

