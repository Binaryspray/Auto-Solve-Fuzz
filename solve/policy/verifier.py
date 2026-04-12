from __future__ import annotations

from dataclasses import dataclass, field

from solve.models.observation import AnalysisResult
from solve.models.policy import SolvePolicy


@dataclass
class VerificationResult:
    passed: bool
    reasons: list[str] = field(default_factory=list)


class Verifier:
    def __init__(self, policy: SolvePolicy) -> None:
        self.policy = policy

    def verify(self, analysis: AnalysisResult) -> VerificationResult:
        config = self.policy.verifier
        reasons: list[str] = []
        if analysis.confidence < config.min_confidence_to_emit:
            reasons.append(
                f"confidence below threshold: {analysis.confidence:.2f} < {config.min_confidence_to_emit:.2f}"
            )
        if len(analysis.evidence_signals) < config.min_evidence_signals_to_emit:
            reasons.append("not enough evidence signals")
        if config.require_structured_summary and not analysis.summary.strip():
            reasons.append("missing structured summary")
        if config.require_reproduction_hints and not analysis.reproduction_hints:
            reasons.append("missing reproduction hints")
        return VerificationResult(passed=not reasons, reasons=reasons)

