from __future__ import annotations

import json
import shlex
import subprocess
from typing import Any

from solve.agents.base import BaseAgentAdapter
from solve.models.observation import AnalysisResult, ObservationBundle
from solve.models.plan import PlanResult
from solve.util.json_extract import extract_json_object


class ClaudeCLIAdapter(BaseAgentAdapter):
    name = "claude"

    def __init__(self, command_template: str = "claude -p {prompt}") -> None:
        self.command_template = command_template

    def _run_prompt(self, prompt: str) -> dict[str, Any]:
        if "{prompt}" in self.command_template:
            command = [
                prompt if part == "{prompt}" else part
                for part in shlex.split(self.command_template)
            ]
            completed = subprocess.run(command, text=True, capture_output=True, check=True)
        else:
            command = shlex.split(self.command_template)
            completed = subprocess.run(command, input=prompt, text=True, capture_output=True, check=True)
        return extract_json_object(completed.stdout)

    def plan(
        self,
        ap_context: dict[str, Any],
        policy_context: dict[str, Any],
        previous_analysis: AnalysisResult | None = None,
    ) -> PlanResult:
        prompt = (
            "Return only a single JSON object that matches the solve plan contract.\n"
            f"policy_context={json.dumps(policy_context, ensure_ascii=False)}\n"
            f"ap_context={json.dumps(ap_context, ensure_ascii=False)}\n"
        )
        if previous_analysis:
            prompt += f"previous_analysis={json.dumps(previous_analysis.to_dict(), ensure_ascii=False)}\n"
        return PlanResult.from_dict(self._run_prompt(prompt))

    def analyze(
        self,
        observation_bundle: ObservationBundle,
        policy_context: dict[str, Any],
    ) -> AnalysisResult:
        prompt = (
            "Return only a single JSON object that matches the solve analysis contract.\n"
            f"policy_context={json.dumps(policy_context, ensure_ascii=False)}\n"
            f"observation_bundle={json.dumps(observation_bundle.to_dict(), ensure_ascii=False)}\n"
        )
        return AnalysisResult.from_dict(self._run_prompt(prompt))
