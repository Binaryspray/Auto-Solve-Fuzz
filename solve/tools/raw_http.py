from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from solve.models.observation import ToolObservation
from solve.models.plan import ProbeDefinition
from solve.models.rr import AttackPoint, RRDocument
from solve.tools.base import BaseTool


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        return None


class RawHttpRunnerTool(BaseTool):
    name = "raw_http_runner"

    def __init__(self, allow_redirects: bool = False, timeout: int = 10) -> None:
        self.allow_redirects = allow_redirects
        self.timeout = timeout

    def _build_url(self, probe: ProbeDefinition, ap: AttackPoint) -> str:
        base = probe.target_url or ap.request_sample.url or ap.url
        parsed = urlparse(base)
        params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        params.update({str(k): str(v) for k, v in (probe.params or {}).items()})
        return urlunparse(parsed._replace(query=urlencode(params, doseq=True)))

    def run(self, rr: RRDocument, ap: AttackPoint, probe: ProbeDefinition, loop_index: int) -> ToolObservation:
        url = self._build_url(probe, ap)
        method = (probe.method or ap.request_sample.method or ap.method or "GET").upper()
        headers = dict(ap.request_sample.headers)
        headers.update(probe.headers or {})
        body = None
        if probe.body is not None:
            if isinstance(probe.body, (dict, list)):
                body = json.dumps(probe.body).encode("utf-8")
                headers.setdefault("Content-Type", "application/json")
            elif isinstance(probe.body, str):
                body = probe.body.encode("utf-8")
            else:
                body = str(probe.body).encode("utf-8")

        request = Request(url=url, data=body, headers=headers, method=method)
        opener = build_opener() if self.allow_redirects else build_opener(_NoRedirectHandler)

        try:
            with opener.open(request, timeout=self.timeout) as response:
                payload = response.read(1024)
                snippet = payload.decode("utf-8", errors="replace")
                signals = []
                baseline_status = ap.request_sample.response_status
                baseline_snippet = (ap.request_sample.response_snippet or "").strip()
                if baseline_status is not None and baseline_status != response.status:
                    signals.append("status_code_delta")
                if baseline_snippet and snippet[:120] != baseline_snippet[:120]:
                    signals.append("response_shape_delta")
                if 500 <= response.status:
                    signals.append("new_error_pattern")
                return ToolObservation(
                    tool=self.name,
                    status="ok",
                    summary=f"{method} {url} -> {response.status}",
                    signals=signals,
                    status_code=response.status,
                    response_snippet=snippet[:240],
                    artifacts={"final_url": response.geturl(), "loop_index": loop_index},
                )
        except HTTPError as error:
            payload = error.read(1024).decode("utf-8", errors="replace")
            signals = ["new_error_pattern"]
            if ap.request_sample.response_status is not None and ap.request_sample.response_status != error.code:
                signals.append("status_code_delta")
            return ToolObservation(
                tool=self.name,
                status="http_error",
                summary=f"{method} {url} -> {error.code}",
                signals=signals,
                status_code=error.code,
                response_snippet=payload[:240],
                artifacts={"final_url": url, "loop_index": loop_index},
                error=str(error),
            )
        except URLError as error:
            return ToolObservation(
                tool=self.name,
                status="network_error",
                summary=f"{method} {url} failed",
                signals=[],
                artifacts={"final_url": url, "loop_index": loop_index},
                error=str(error),
            )

