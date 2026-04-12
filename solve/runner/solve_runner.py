from __future__ import annotations

from pathlib import Path
from typing import Any

from solve.agents import ClaudeCLIAdapter, CodexCLIAdapter, MockAgentAdapter
from solve.models import (
    AnalysisResult,
    ObservationBundle,
    PlanResult,
    ProgramInfo,
    RRDocument,
    SRDocument,
    SRVulnerability,
    SolveOutcome,
    SolvePolicy,
)
from solve.models.plan import ProbeDefinition
from solve.policy import CoverageController, PolicyEnforcer, Verifier, build_policy_context
from solve.storage import write_sr
from solve.tools import ToolRegistry


class SolveRunner:
    def __init__(
        self,
        rr_path: Path,
        policy_path: Path,
        output_path: Path,
        backend: str = "mock",
        claude_command_template: str = "claude -p {prompt}",
        codex_command_template: str = "codex exec {prompt}",
    ) -> None:
        self.rr_path = rr_path
        self.policy_path = policy_path
        self.output_path = output_path
        self.backend_name = backend
        self.rr = RRDocument.from_path(rr_path)
        self.policy = SolvePolicy.from_path(policy_path)
        self.policy_enforcer = PolicyEnforcer(self.policy, self.rr)
        self.coverage_controller = CoverageController(self.policy)
        self.verifier = Verifier(self.policy)
        self.tool_registry = ToolRegistry(
            allow_redirects=self.policy.policy_enforcer.http_rules.follow_redirects
        )
        self.agent = self._build_agent(
            backend=backend,
            claude_command_template=claude_command_template,
            codex_command_template=codex_command_template,
        )

    def _build_agent(self, backend: str, claude_command_template: str, codex_command_template: str):
        if backend == "claude":
            return ClaudeCLIAdapter(command_template=claude_command_template)
        if backend == "codex":
            return CodexCLIAdapter(command_template=codex_command_template)
        return MockAgentAdapter()

    def _build_ap_context(self, ap) -> dict[str, Any]:
        return {
            "project_id": self.rr.project_id,
            "scope": self.rr.scope,
            "target": self.rr.target,
            "ap_id": ap.ap_id,
            "url": ap.url,
            "method": ap.method,
            "category": ap.category,
            "priority": ap.priority,
            "evidence": {
                "source": ap.evidence.source,
                "raw": ap.evidence.raw,
                "llm_reasoning": ap.evidence.llm_reasoning,
            },
            "request_sample": {
                "url": ap.request_sample.url,
                "method": ap.request_sample.method,
                "headers": ap.request_sample.headers,
                "params": ap.request_sample.params,
                "response_status": ap.request_sample.response_status,
                "response_snippet": ap.request_sample.response_snippet,
                "body": ap.request_sample.body,
            },
        }

    def _blocked_outcome(self, ap, plan: PlanResult, reasons: list[str]) -> SolveOutcome:
        return SolveOutcome(
            attack_point=ap,
            status="blocked",
            verdict="blocked",
            confidence=0.0,
            summary="Probe execution was blocked by policy",
            selected_tools=plan.selected_tools,
            evidence_signals=[],
            notes=[],
            reproduction_hints=[],
            blocked_reasons=reasons,
            metadata={"backend": self.backend_name},
        )

    def _no_finding_outcome(
        self,
        ap,
        plan: PlanResult,
        analysis: AnalysisResult,
        reasons: list[str] | None = None,
    ) -> SolveOutcome:
        return SolveOutcome(
            attack_point=ap,
            status="no_finding",
            verdict=analysis.verdict,
            confidence=analysis.confidence,
            summary=analysis.summary,
            selected_tools=plan.selected_tools,
            evidence_signals=analysis.evidence_signals,
            notes=reasons or [],
            reproduction_hints=analysis.reproduction_hints,
            blocked_reasons=[],
            hypothesis=plan.hypothesis,
            probe_plan=plan.probe_plan,
            metadata={"backend": self.backend_name},
        )

    def _finding_outcome(self, ap, plan: PlanResult, analysis: AnalysisResult) -> SolveOutcome:
        return SolveOutcome(
            attack_point=ap,
            status="finding",
            verdict=analysis.verdict,
            confidence=analysis.confidence,
            summary=analysis.summary,
            selected_tools=plan.selected_tools,
            evidence_signals=analysis.evidence_signals,
            notes=[],
            reproduction_hints=analysis.reproduction_hints,
            blocked_reasons=[],
            hypothesis=plan.hypothesis,
            probe_plan=plan.probe_plan,
            metadata={"backend": self.backend_name},
        )

    def _default_probe(self, ap) -> ProbeDefinition:
        return ProbeDefinition(
            name="baseline",
            target_url=ap.request_sample.url or ap.url,
            method=ap.request_sample.method or ap.method,
            headers=dict(ap.request_sample.headers),
            params=dict(ap.request_sample.params),
            body=ap.request_sample.body,
            notes="fallback baseline probe",
        )

    def _execute_tools(self, ap, plan: PlanResult, loop_index: int) -> ObservationBundle:
        tool_observations = []
        aggregate_signals: list[str] = []
        probe = plan.probes[0] if plan.probes else self._default_probe(ap)

        for tool_name in plan.selected_tools:
            tool = self.tool_registry.get(tool_name)
            observation = tool.run(self.rr, ap, probe, loop_index)
            tool_observations.append(observation)
            for signal in observation.signals:
                if signal not in aggregate_signals:
                    aggregate_signals.append(signal)

        return ObservationBundle(
            ap_id=ap.ap_id,
            category=ap.category,
            loop_index=loop_index,
            selected_tools=list(plan.selected_tools),
            tool_observations=tool_observations,
            aggregate_signals=aggregate_signals,
            metadata={"project_id": self.rr.project_id},
        )

    def _run_ap(self, ap) -> SolveOutcome:
        ap_context = self._build_ap_context(ap)
        policy_context = build_policy_context(self.policy, ap)
        analysis: AnalysisResult | None = None
        latest_plan: PlanResult | None = None

        for loop_index in range(self.policy.coverage_controller.max_probe_loops):
            latest_plan = self.agent.plan(ap_context, policy_context, previous_analysis=analysis)
            decision = self.policy_enforcer.enforce(ap, latest_plan)
            latest_plan.selected_tools = decision.selected_tools
            if not decision.allowed:
                return self._blocked_outcome(ap, latest_plan, decision.blocked_reasons)

            bundle = self._execute_tools(ap, latest_plan, loop_index)
            analysis = self.agent.analyze(bundle, policy_context)
            coverage = self.coverage_controller.decide(analysis, loop_index)

            if coverage.should_emit_finding:
                verification = self.verifier.verify(analysis)
                if verification.passed:
                    return self._finding_outcome(ap, latest_plan, analysis)
                return self._no_finding_outcome(ap, latest_plan, analysis, verification.reasons)

            if not coverage.continue_loop:
                return self._no_finding_outcome(ap, latest_plan, analysis, [coverage.reason])

        if latest_plan is None or analysis is None:
            return SolveOutcome(
                attack_point=ap,
                status="error",
                verdict="error",
                confidence=0.0,
                summary="No plan or analysis could be produced",
                metadata={"backend": self.backend_name},
            )

        return self._no_finding_outcome(ap, latest_plan, analysis, ["probe_loop_limit_reached"])

    def _reportable_outcomes(self, outcomes: list[SolveOutcome]) -> list[SolveOutcome]:
        return [item for item in outcomes if item.status == "finding"]

    def _build_vulnerabilities(self, outcomes: list[SolveOutcome]) -> list[SRVulnerability]:
        vulnerabilities: list[SRVulnerability] = []
        for index, outcome in enumerate(self._reportable_outcomes(outcomes), start=1):
            payload = "; ".join(outcome.probe_plan) if outcome.probe_plan else (outcome.hypothesis or "")
            test_result = outcome.summary
            if outcome.blocked_reasons:
                test_result = f"{test_result} | blocked_reasons={'; '.join(outcome.blocked_reasons)}"
            reproduction_steps = outcome.reproduction_hints or outcome.probe_plan or outcome.notes
            vulnerabilities.append(
                SRVulnerability(
                    finding_id=f"finding_{index:03d}",
                    ap_id=outcome.attack_point.ap_id,
                    type=outcome.attack_point.category,
                    payload=payload,
                    test_result=test_result,
                    verdict=outcome.verdict,
                    confidence=outcome.confidence,
                    selected_tools=list(outcome.selected_tools),
                    evidence_signals=list(outcome.evidence_signals),
                    reproduction_steps=list(reproduction_steps),
                )
            )
        return vulnerabilities

    def run(self) -> SRDocument:
        outcomes = [self._run_ap(ap) for ap in self.rr.attack_points]
        vulnerabilities = self._build_vulnerabilities(outcomes)
        document = SRDocument(
            project_id=self.rr.project_id,
            bbp=self.rr.bbp,
            target=self.rr.target,
            scope=self.rr.scope,
            selected_attack_points=list(self.rr.attack_points),
            vulnerabilities=vulnerabilities,
            program_info=ProgramInfo(
                platform=str(self.rr.bbp.get("platform", "")),
                program_name=str(self.rr.bbp.get("name", "")),
                scope=[str(self.rr.scope.get("identifier", ""))],
                report_template=self.rr.scope.get("instruction"),
            ),
        )
        write_sr(self.output_path, document)
        return document
