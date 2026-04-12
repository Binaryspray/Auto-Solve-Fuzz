from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProbeDefinition:
    name: str
    target_url: str | None = None
    method: str | None = None
    headers: dict[str, str] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    body: Any | None = None
    notes: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProbeDefinition":
        return cls(
            name=str(data.get("name", "probe")),
            target_url=data.get("target_url"),
            method=(str(data["method"]).upper() if data.get("method") else None),
            headers={str(k): str(v) for k, v in (data.get("headers") or {}).items()},
            params=dict(data.get("params") or {}),
            body=data.get("body"),
            notes=data.get("notes"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "target_url": self.target_url,
            "method": self.method,
            "headers": self.headers,
            "params": self.params,
            "body": self.body,
            "notes": self.notes,
        }


@dataclass
class PlanResult:
    ap_id: str
    category: str
    hypothesis: str
    selected_tools: list[str]
    probe_plan: list[str]
    stop_condition: str
    probes: list[ProbeDefinition] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PlanResult":
        return cls(
            ap_id=str(data.get("ap_id", "")),
            category=str(data.get("category", "")),
            hypothesis=str(data.get("hypothesis", "")),
            selected_tools=[str(item) for item in data.get("selected_tools", [])],
            probe_plan=[str(item) for item in data.get("probe_plan", [])],
            stop_condition=str(data.get("stop_condition", "")),
            probes=[ProbeDefinition.from_dict(item) for item in data.get("probes", [])],
            metadata=dict(data.get("metadata") or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "ap_id": self.ap_id,
            "category": self.category,
            "hypothesis": self.hypothesis,
            "selected_tools": self.selected_tools,
            "probe_plan": self.probe_plan,
            "stop_condition": self.stop_condition,
            "probes": [probe.to_dict() for probe in self.probes],
            "metadata": self.metadata,
        }

