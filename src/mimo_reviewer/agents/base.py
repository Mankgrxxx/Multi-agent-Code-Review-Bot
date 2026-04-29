"""Base classes shared by every review agent."""
from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Literal

from mimo_reviewer.diff_utils import FileChange
from mimo_reviewer.mimo_client import MiMoClient, MiMoUsage

Severity = Literal["info", "warning", "critical"]


@dataclass
class Finding:
    file: str
    line: int | None
    severity: Severity
    title: str
    body: str
    suggestion: str | None = None


@dataclass
class AgentReport:
    agent: str
    findings: list[Finding] = field(default_factory=list)
    usage: MiMoUsage | None = None
    raw_response: str = ""


class BaseAgent(ABC):
    """All review agents follow the same interface: run(changes) -> AgentReport."""

    name: str = "base"
    system_prompt: str = ""

    def __init__(self, client: MiMoClient, model: str) -> None:
        self._client = client
        self._model = model

    @abstractmethod
    def _user_prompt(self, change: FileChange) -> str: ...

    async def review_file(self, change: FileChange) -> AgentReport:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": self._user_prompt(change)},
        ]
        response = await self._client.chat(
            model=self._model,
            messages=messages,
            temperature=0.1,
            response_format={"type": "json_object"},
        )
        findings = self._parse_findings(response.content, change.path)
        return AgentReport(
            agent=self.name,
            findings=findings,
            usage=response.usage,
            raw_response=response.content,
        )

    async def run(self, changes: list[FileChange]) -> AgentReport:
        merged = AgentReport(agent=self.name)
        total_prompt = total_completion = total_total = 0
        for change in changes:
            report = await self.review_file(change)
            merged.findings.extend(report.findings)
            if report.usage is not None:
                total_prompt += report.usage.prompt_tokens
                total_completion += report.usage.completion_tokens
                total_total += report.usage.total_tokens
        merged.usage = MiMoUsage(
            prompt_tokens=total_prompt,
            completion_tokens=total_completion,
            total_tokens=total_total,
        )
        return merged

    def _parse_findings(self, content: str, file_path: str) -> list[Finding]:
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            return []
        raw_findings = data.get("findings", [])
        if not isinstance(raw_findings, list):
            return []
        result: list[Finding] = []
        for item in raw_findings:
            if not isinstance(item, dict):
                continue
            severity = item.get("severity", "info")
            if severity not in ("info", "warning", "critical"):
                severity = "info"
            line_value = item.get("line")
            line: int | None
            if isinstance(line_value, int):
                line = line_value
            elif isinstance(line_value, str) and line_value.isdigit():
                line = int(line_value)
            else:
                line = None
            result.append(
                Finding(
                    file=item.get("file", file_path),
                    line=line,
                    severity=severity,
                    title=str(item.get("title", "")).strip() or "(no title)",
                    body=str(item.get("body", "")).strip(),
                    suggestion=item.get("suggestion"),
                )
            )
        return result
