from __future__ import annotations

from typing import Any

from solve.models.policy import SolvePolicy
from solve.models.rr import AttackPoint


def _category_default(policy: SolvePolicy, category: str) -> dict[str, Any]:
    for key, value in policy.policy_context.category_defaults.items():
        if key.lower() == category.lower():
            return {
                "preferred_tools": value.preferred_tools,
                "preferred_probe_style": value.preferred_probe_style,
            }
    return {}


def build_policy_context(policy: SolvePolicy, ap: AttackPoint) -> dict[str, Any]:
    return {
        "purpose": policy.policy_context.purpose,
        "allowed_issue_categories": policy.policy_context.allowed_issue_categories,
        "planning_defaults": policy.policy_context.planning_defaults,
        "disallowed_mutations": policy.policy_context.disallowed_mutations,
        "category_defaults": {
            ap.category: _category_default(policy, ap.category),
        },
    }

