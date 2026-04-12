from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from solve.util.simple_yaml import load_yaml_file


def _mapping(data: Any) -> dict[str, Any]:
    return dict(data or {})


def _list(data: Any) -> list[Any]:
    return list(data or [])


@dataclass
class CategoryDefault:
    preferred_tools: list[str] = field(default_factory=list)
    preferred_probe_style: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CategoryDefault":
        return cls(
            preferred_tools=[str(item) for item in _list(data.get("preferred_tools"))],
            preferred_probe_style=[str(item) for item in _list(data.get("preferred_probe_style"))],
        )


@dataclass
class PolicyContextConfig:
    purpose: str
    allowed_issue_categories: list[str]
    planning_defaults: dict[str, Any]
    disallowed_mutations: list[str]
    category_defaults: dict[str, CategoryDefault]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PolicyContextConfig":
        return cls(
            purpose=str(data.get("purpose", "")),
            allowed_issue_categories=[str(item) for item in _list(data.get("allowed_issue_categories"))],
            planning_defaults=_mapping(data.get("planning_defaults")),
            disallowed_mutations=[str(item) for item in _list(data.get("disallowed_mutations"))],
            category_defaults={
                str(key): CategoryDefault.from_dict(_mapping(value))
                for key, value in _mapping(data.get("category_defaults")).items()
            },
        )


@dataclass
class HttpRules:
    allowed_methods: list[str]
    blocked_methods: list[str]
    review_required_methods: list[str]
    max_requests_per_probe: int
    max_retries_per_probe: int
    follow_redirects: bool
    allow_file_upload: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HttpRules":
        return cls(
            allowed_methods=[str(item).upper() for item in _list(data.get("allowed_methods"))],
            blocked_methods=[str(item).upper() for item in _list(data.get("blocked_methods"))],
            review_required_methods=[str(item).upper() for item in _list(data.get("review_required_methods"))],
            max_requests_per_probe=int(data.get("max_requests_per_probe", 1)),
            max_retries_per_probe=int(data.get("max_retries_per_probe", 0)),
            follow_redirects=bool(data.get("follow_redirects", False)),
            allow_file_upload=bool(data.get("allow_file_upload", False)),
        )


@dataclass
class PathRules:
    blocked_keywords: list[str]
    review_required_keywords: list[str]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PathRules":
        return cls(
            blocked_keywords=[str(item) for item in _list(data.get("blocked_keywords"))],
            review_required_keywords=[str(item) for item in _list(data.get("review_required_keywords"))],
        )


@dataclass
class TargetRules:
    allow_same_host_only: bool
    allow_subdomain_scope_only: bool
    allow_private_network_targets: bool
    allow_custom_callback_domains: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TargetRules":
        return cls(
            allow_same_host_only=bool(data.get("allow_same_host_only", True)),
            allow_subdomain_scope_only=bool(data.get("allow_subdomain_scope_only", True)),
            allow_private_network_targets=bool(data.get("allow_private_network_targets", False)),
            allow_custom_callback_domains=bool(data.get("allow_custom_callback_domains", False)),
        )


@dataclass
class AuthRules:
    allow_identity_switching: bool
    allow_token_forgery_attempts: bool
    allow_session_reuse_across_users: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AuthRules":
        return cls(
            allow_identity_switching=bool(data.get("allow_identity_switching", False)),
            allow_token_forgery_attempts=bool(data.get("allow_token_forgery_attempts", False)),
            allow_session_reuse_across_users=bool(data.get("allow_session_reuse_across_users", False)),
        )


@dataclass
class CategoryBlock:
    auto_execute: bool
    reason: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CategoryBlock":
        return cls(auto_execute=bool(data.get("auto_execute", True)), reason=str(data.get("reason", "")))


@dataclass
class PolicyEnforcerConfig:
    purpose: str
    allowed_tools: list[str]
    blocked_tools: list[str]
    http_rules: HttpRules
    path_rules: PathRules
    target_rules: TargetRules
    auth_rules: AuthRules
    category_blocks: dict[str, CategoryBlock]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PolicyEnforcerConfig":
        return cls(
            purpose=str(data.get("purpose", "")),
            allowed_tools=[str(item) for item in _list(data.get("allowed_tools"))],
            blocked_tools=[str(item) for item in _list(data.get("blocked_tools"))],
            http_rules=HttpRules.from_dict(_mapping(data.get("http_rules"))),
            path_rules=PathRules.from_dict(_mapping(data.get("path_rules"))),
            target_rules=TargetRules.from_dict(_mapping(data.get("target_rules"))),
            auth_rules=AuthRules.from_dict(_mapping(data.get("auth_rules"))),
            category_blocks={
                str(key): CategoryBlock.from_dict(_mapping(value))
                for key, value in _mapping(data.get("category_blocks")).items()
            },
        )


@dataclass
class CoverageControllerConfig:
    purpose: str
    max_probe_loops: int
    stop_on_emit_finding: bool
    require_next_action: bool
    continue_if_any_signal: list[str]
    continue_requires_min_signal_count: int
    stop_conditions: list[str]
    downgrade_rules: dict[str, Any]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CoverageControllerConfig":
        return cls(
            purpose=str(data.get("purpose", "")),
            max_probe_loops=int(data.get("max_probe_loops", 1)),
            stop_on_emit_finding=bool(data.get("stop_on_emit_finding", True)),
            require_next_action=bool(data.get("require_next_action", True)),
            continue_if_any_signal=[str(item) for item in _list(data.get("continue_if_any_signal"))],
            continue_requires_min_signal_count=int(data.get("continue_requires_min_signal_count", 1)),
            stop_conditions=[str(item) for item in _list(data.get("stop_conditions"))],
            downgrade_rules=_mapping(data.get("downgrade_rules")),
        )


@dataclass
class VerifierConfig:
    min_confidence_to_emit: float
    min_evidence_signals_to_emit: int
    require_structured_summary: bool
    require_reproduction_hints: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VerifierConfig":
        return cls(
            min_confidence_to_emit=float(data.get("min_confidence_to_emit", 0.75)),
            min_evidence_signals_to_emit=int(data.get("min_evidence_signals_to_emit", 1)),
            require_structured_summary=bool(data.get("require_structured_summary", True)),
            require_reproduction_hints=bool(data.get("require_reproduction_hints", True)),
        )


@dataclass
class OutputsConfig:
    sr_include: list[str]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "OutputsConfig":
        return cls(sr_include=[str(item) for item in _list(data.get("sr_include"))])


@dataclass
class SolvePolicy:
    version: int
    solve: dict[str, Any]
    policy_context: PolicyContextConfig
    policy_enforcer: PolicyEnforcerConfig
    coverage_controller: CoverageControllerConfig
    verifier: VerifierConfig
    outputs: OutputsConfig

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SolvePolicy":
        return cls(
            version=int(data.get("version", 1)),
            solve=_mapping(data.get("solve")),
            policy_context=PolicyContextConfig.from_dict(_mapping(data.get("policy_context"))),
            policy_enforcer=PolicyEnforcerConfig.from_dict(_mapping(data.get("policy_enforcer"))),
            coverage_controller=CoverageControllerConfig.from_dict(_mapping(data.get("coverage_controller"))),
            verifier=VerifierConfig.from_dict(_mapping(data.get("verifier"))),
            outputs=OutputsConfig.from_dict(_mapping(data.get("outputs"))),
        )

    @classmethod
    def from_path(cls, path: Path) -> "SolvePolicy":
        return cls.from_dict(load_yaml_file(path))
