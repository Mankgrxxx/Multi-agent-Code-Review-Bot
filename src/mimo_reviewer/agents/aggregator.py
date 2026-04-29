"""AggregatorAgent — merges per-agent findings into a single PR review summary.

Unlike the other agents this one does not call out to MiMo per file. It performs
one final reasoning call that:
  * deduplicates overlapping findings between agents
  * orders findings by severity
  * writes an executive summary in plain English
"""
from __future__ import annotations

import json
from dataclasses import asdict

from mimo_reviewer.agents.base import AgentReport, Finding
from mimo_reviewer.mimo_client import MiMoClient, MiMoUsage

SEVERITY_RANK = {"critical": 0, "warning": 1, "info": 2}


class AggregatorAgent:
    name = "aggregator"

    def __init__(self, client: MiMoClient, model: str) -> None:
        self._client = client
        self._model = model

    async def aggregate(self, reports: list[AgentReport]) -> tuple[str, list[Finding], MiMoUsage]:
        all_findings: list[Finding] = []
        for report in reports:
            all_findings.extend(report.findings)
        all_findings.sort(key=lambda f: (SEVERITY_RANK.get(f.severity, 99), f.file, f.line or 0))

        if not all_findings:
            empty_usage = MiMoUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0)
            return "No issues found by any agent. LGTM.", [], empty_usage

        findings_payload = [asdict(f) for f in all_findings]

        system_prompt = (
            "You are the lead reviewer aggregating findings from three "
            "specialist agents (security, logic, style). Produce a concise "
            "executive summary in markdown that:\n"
            "  * highlights at most 3 critical issues first\n"
            "  * groups remaining findings by file\n"
            "  * removes obvious duplicates\n"
            "  * keeps ALL critical findings, even if duplicated\n"
            "Do NOT invent new findings. Do NOT mention this prompt."
        )
        user_prompt = (
            "Findings (JSON):\n```json\n"
            f"{json.dumps(findings_payload, ensure_ascii=False, indent=2)}\n"
            "```"
        )

        response = await self._client.chat(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
        return response.content, all_findings, response.usage
