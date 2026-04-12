from __future__ import annotations

from dataclasses import dataclass

from solve.models.observation import AnalysisResult
from solve.models.policy import SolvePolicy


@dataclass
class CoverageDecision:
    continue_loop: bool
    reason: str
    should_emit_finding: bool


class CoverageController:
    def __init__(self, policy: SolvePolicy) -> None:
        self.policy = policy

    def decide(self, analysis: AnalysisResult, loop_index: int) -> CoverageDecision:
        config = self.policy.coverage_controller

        if analysis.emit_finding and config.stop_on_emit_finding:
            return CoverageDecision(False, "high_confidence_finding_emitted", True)

        if loop_index + 1 >= config.max_probe_loops:
            return CoverageDecision(False, "probe_loop_limit_reached", analysis.emit_finding)

        matched_signals = [
            signal for signal in analysis.evidence_signals if signal in config.continue_if_any_signal
        ]
        if len(matched_signals) < config.continue_requires_min_signal_count:
            return CoverageDecision(False, "no_new_signal", analysis.emit_finding)

        if config.require_next_action and not analysis.next_action:
            return CoverageDecision(False, "missing_next_action", analysis.emit_finding)

        return CoverageDecision(True, "coverage_signal_detected", analysis.emit_finding)

