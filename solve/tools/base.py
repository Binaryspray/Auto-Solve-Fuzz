from __future__ import annotations

from abc import ABC, abstractmethod

from solve.models.observation import ToolObservation
from solve.models.plan import ProbeDefinition
from solve.models.rr import AttackPoint, RRDocument


class BaseTool(ABC):
    name: str

    @abstractmethod
    def run(self, rr: RRDocument, ap: AttackPoint, probe: ProbeDefinition, loop_index: int) -> ToolObservation:
        raise NotImplementedError

