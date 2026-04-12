from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable
from urllib.parse import urlparse

from solve.models.plan import PlanResult
from solve.models.policy import SolvePolicy
from solve.models.rr import AttackPoint, RRDocument


@dataclass
class EnforcementDecision:
    allowed: bool
    selected_tools: list[str]
    blocked_reasons: list[str] = field(default_factory=list)
    review_required: bool = False


class PolicyEnforcer:
    def __init__(self, policy: SolvePolicy, rr: RRDocument) -> None:
        self.policy = policy
        self.rr = rr

    def _category_block_reason(self, category: str) -> str | None:
        for key, value in self.policy.policy_enforcer.category_blocks.items():
            if key.lower() == category.lower() and not value.auto_execute:
                return value.reason
        return None

    def _has_keyword(self, values: Iterable[str], keywords: list[str]) -> bool:
        lowered = [item.lower() for item in keywords]
        for value in values:
            text = value.lower()
            for keyword in lowered:
                if keyword in text:
                    return True
        return False

    def _host_allowed(self, candidate_url: str, base_url: str, scope_host: str) -> bool:
        candidate_host = (urlparse(candidate_url).hostname or "").lower()
        base_host = (urlparse(base_url).hostname or "").lower()
        scope_host = scope_host.lower()
        rules = self.policy.policy_enforcer.target_rules

        if rules.allow_same_host_only and candidate_host and base_host and candidate_host != base_host:
            return False
        if rules.allow_subdomain_scope_only and candidate_host and scope_host:
            return candidate_host == scope_host or candidate_host.endswith(f".{scope_host}")
        return True

    def enforce(self, ap: AttackPoint, plan: PlanResult) -> EnforcementDecision:
        allowed_tools = []
        blocked_reasons: list[str] = []
        review_required = False
        enforcer = self.policy.policy_enforcer

        category_block_reason = self._category_block_reason(ap.category)
        if category_block_reason:
            return EnforcementDecision(
                allowed=False,
                selected_tools=[],
                blocked_reasons=[f"category blocked: {category_block_reason}"],
            )

        for tool in plan.selected_tools:
            if tool in enforcer.blocked_tools:
                blocked_reasons.append(f"tool blocked by policy: {tool}")
                continue
            if tool not in enforcer.allowed_tools:
                blocked_reasons.append(f"tool not allowed by policy: {tool}")
                continue
            allowed_tools.append(tool)

        if not allowed_tools:
            blocked_reasons.append("no allowed tools remain after policy enforcement")

        methods_to_check = [ap.request_sample.method or ap.method]
        urls_to_check = [ap.request_sample.url or ap.url, ap.url]
        for probe in plan.probes:
            if probe.method:
                methods_to_check.append(probe.method)
            if probe.target_url:
                urls_to_check.append(probe.target_url)

        for method in methods_to_check:
            upper = method.upper()
            if upper not in enforcer.http_rules.allowed_methods:
                blocked_reasons.append(f"method not allowed: {upper}")
            if upper in enforcer.http_rules.blocked_methods:
                blocked_reasons.append(f"method blocked: {upper}")
            if upper in enforcer.http_rules.review_required_methods:
                review_required = True

        if self._has_keyword(urls_to_check, enforcer.path_rules.blocked_keywords):
            blocked_reasons.append("blocked sensitive path keyword detected")
        if self._has_keyword(urls_to_check, enforcer.path_rules.review_required_keywords):
            review_required = True

        scope_host = str(self.rr.target.get("subdomain") or "")
        base_url = ap.request_sample.url or ap.url
        for url in urls_to_check:
            if url and not self._host_allowed(url, base_url, scope_host):
                blocked_reasons.append(f"target out of scope: {url}")

        allowed = not blocked_reasons and not review_required
        if review_required and not blocked_reasons:
            blocked_reasons.append("probe requires manual review under current policy")

        return EnforcementDecision(
            allowed=allowed,
            selected_tools=allowed_tools,
            blocked_reasons=blocked_reasons,
            review_required=review_required,
        )

