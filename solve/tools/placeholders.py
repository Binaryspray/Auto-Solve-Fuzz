from __future__ import annotations

from dataclasses import dataclass

from solve.models.observation import ToolObservation
from solve.models.plan import ProbeDefinition
from solve.models.rr import AttackPoint, RRDocument
from solve.tools.base import BaseTool
from solve.tools.raw_http import RawHttpRunnerTool


@dataclass
class PlaceholderTool(BaseTool):
    name: str
    label: str

    def run(self, rr: RRDocument, ap: AttackPoint, probe: ProbeDefinition, loop_index: int) -> ToolObservation:
        return ToolObservation(
            tool=self.name,
            status="skipped",
            summary=f"{self.label} placeholder is not implemented yet",
            signals=[],
            artifacts={"loop_index": loop_index, "probe": probe.to_dict()},
        )


class BurpAdapterTool(PlaceholderTool):
    def __init__(self) -> None:
        super().__init__(name="burp_adapter", label="Burp adapter")


class BrowserRunnerTool(PlaceholderTool):
    def __init__(self) -> None:
        super().__init__(name="browser_runner", label="Browser runner")


class TemplateScannerTool(PlaceholderTool):
    def __init__(self) -> None:
        super().__init__(name="template_scanner", label="Template scanner")


class ResponseDiffTool(PlaceholderTool):
    def __init__(self) -> None:
        super().__init__(name="response_diff", label="Response diff")


class TokenAuthInspectorTool(PlaceholderTool):
    def __init__(self) -> None:
        super().__init__(name="auth_inspector", label="Token/Auth inspector")


class SurfaceExplorerTool(PlaceholderTool):
    def __init__(self) -> None:
        super().__init__(name="surface_explorer", label="Schema/Surface explorer")


class ToolRegistry:
    def __init__(self, allow_redirects: bool = False) -> None:
        raw_http = RawHttpRunnerTool(allow_redirects=allow_redirects)
        self._tools: dict[str, BaseTool] = {
            "raw_http_runner": raw_http,
            "raw_http": raw_http,
            "burp_adapter": BurpAdapterTool(),
            "burp_replay": BurpAdapterTool(),
            "browser_runner": BrowserRunnerTool(),
            "browser_automation": BrowserRunnerTool(),
            "template_scanner": TemplateScannerTool(),
            "response_diff": ResponseDiffTool(),
            "session_diff_runner": ResponseDiffTool(),
            "auth_inspector": TokenAuthInspectorTool(),
            "token_auth_inspector": TokenAuthInspectorTool(),
            "surface_explorer": SurfaceExplorerTool(),
            "schema_surface_explorer": SurfaceExplorerTool(),
        }

    def get(self, name: str) -> BaseTool:
        return self._tools.get(name, PlaceholderTool(name=name, label=name))

