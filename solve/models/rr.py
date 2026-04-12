from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class AttackPointEvidence:
    source: str
    raw: str
    llm_reasoning: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AttackPointEvidence":
        return cls(
            source=str(data.get("source", "")),
            raw=str(data.get("raw", "")),
            llm_reasoning=data.get("llm_reasoning"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "raw": self.raw,
            "llm_reasoning": self.llm_reasoning,
        }


@dataclass
class RequestSample:
    url: str
    method: str
    headers: dict[str, str] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    response_status: int | None = None
    response_snippet: str | None = None
    body: Any | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RequestSample":
        return cls(
            url=str(data.get("url", "")),
            method=str(data.get("method", "GET")).upper(),
            headers={str(k): str(v) for k, v in (data.get("headers") or {}).items()},
            params=dict(data.get("params") or {}),
            response_status=data.get("response_status"),
            response_snippet=data.get("response_snippet"),
            body=data.get("body"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "method": self.method,
            "headers": self.headers,
            "params": self.params,
            "response_status": self.response_status,
            "response_snippet": self.response_snippet,
            "body": self.body,
        }


@dataclass
class AttackPoint:
    ap_id: str
    url: str
    method: str
    category: str
    priority: int
    evidence: AttackPointEvidence
    request_sample: RequestSample

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AttackPoint":
        raw_priority = data.get("priority", 3)
        try:
            priority = int(raw_priority)
        except (TypeError, ValueError):
            priority = 3
        return cls(
            ap_id=str(data.get("ap_id", "")),
            url=str(data.get("url", "")),
            method=str(data.get("method", "GET")).upper(),
            category=str(data.get("category", "")),
            priority=priority,
            evidence=AttackPointEvidence.from_dict(data.get("evidence") or {}),
            request_sample=RequestSample.from_dict(data.get("request_sample") or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "ap_id": self.ap_id,
            "url": self.url,
            "method": self.method,
            "category": self.category,
            "priority": self.priority,
            "evidence": self.evidence.to_dict(),
            "request_sample": self.request_sample.to_dict(),
        }


@dataclass
class RRDocument:
    project_id: str
    bbp: dict[str, Any]
    scope: dict[str, Any]
    target: dict[str, Any]
    attack_points: list[AttackPoint]
    created_at: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RRDocument":
        return cls(
            project_id=str(data.get("project_id", "")),
            bbp=dict(data.get("bbp") or {}),
            scope=dict(data.get("scope") or {}),
            target=dict(data.get("target") or {}),
            attack_points=[AttackPoint.from_dict(item) for item in data.get("attack_points", [])],
            created_at=str(data.get("created_at", "")),
        )

    @classmethod
    def from_path(cls, path: Path) -> "RRDocument":
        return cls.from_dict(json.loads(path.read_text(encoding="utf-8")))
