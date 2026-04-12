from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from solve.models.rr import AttackPoint


@dataclass
class SolveOutcome:
    attack_point: AttackPoint
    status: str
    verdict: str
    confidence: float
    summary: str
    selected_tools: list[str] = field(default_factory=list)
    evidence_signals: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    reproduction_hints: list[str] = field(default_factory=list)
    blocked_reasons: list[str] = field(default_factory=list)
    hypothesis: str | None = None
    probe_plan: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SRVulnerability:
    finding_id: str
    ap_id: str
    type: str
    payload: str
    test_result: str
    verdict: str
    confidence: float
    selected_tools: list[str] = field(default_factory=list)
    evidence_signals: list[str] = field(default_factory=list)
    reproduction_steps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "finding_id": self.finding_id,
            "ap_id": self.ap_id,
            "type": self.type,
            "payload": self.payload,
            "test_result": self.test_result,
            "verdict": self.verdict,
            "confidence": self.confidence,
            "selected_tools": self.selected_tools,
            "evidence_signals": self.evidence_signals,
            "reproduction_steps": self.reproduction_steps,
        }


@dataclass
class ProgramInfo:
    platform: str
    program_name: str
    scope: list[str]
    report_template: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "platform": self.platform,
            "program_name": self.program_name,
            "scope": self.scope,
            "report_template": self.report_template,
        }


@dataclass
class SRDocument:
    project_id: str
    bbp: dict[str, Any]
    target: dict[str, Any]
    scope: dict[str, Any]
    selected_attack_points: list[AttackPoint]
    vulnerabilities: list[SRVulnerability]
    program_info: ProgramInfo

    def to_dict(self) -> dict[str, Any]:
        return {
            "project_id": self.project_id,
            "bbp": self.bbp,
            "target": self.target,
            "scope": self.scope,
            "selected_attack_points": [ap.to_dict() for ap in self.selected_attack_points],
            "vulnerabilities": [item.to_dict() for item in self.vulnerabilities],
            "program_info": self.program_info.to_dict(),
        }
