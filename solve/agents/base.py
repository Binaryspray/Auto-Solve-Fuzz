from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from solve.models.observation import AnalysisResult, ObservationBundle
from solve.models.plan import PlanResult


class BaseAgentAdapter(ABC):
    name: str

    @abstractmethod
    def plan(
        self,
        ap_context: dict[str, Any],
        policy_context: dict[str, Any],
        previous_analysis: AnalysisResult | None = None,
    ) -> PlanResult:
        raise NotImplementedError

    @abstractmethod
    def analyze(
        self,
        observation_bundle: ObservationBundle,
        policy_context: dict[str, Any],
    ) -> AnalysisResult:
        raise NotImplementedError

