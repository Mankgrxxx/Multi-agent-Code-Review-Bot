"""Orchestrates the four agents end-to-end for a single PR diff."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass

from mimo_reviewer.agents import (
    AgentReport,
    AggregatorAgent,
    Finding,
    LogicAgent,
    SecurityAgent,
    StyleAgent,
)
from mimo_reviewer.config import settings
from mimo_reviewer.diff_utils import FileChange, filter_reviewable, parse_diff
from mimo_reviewer.mimo_client import MiMoClient, MiMoUsage


@dataclass
class ReviewResult:
    summary_markdown: str
    findings: list[Finding]
    per_agent: list[AgentReport]
    total_usage: MiMoUsage


class ReviewOrchestrator:
    def __init__(self, client: MiMoClient | None = None) -> None:
        self._client = client or MiMoClient(
            api_key=settings.xiaomi_api_key,
            base_url=settings.xiaomi_api_base,
        )
        reasoning = settings.reviewer_model_reasoning
        fast = settings.reviewer_model_fast
        self._security = SecurityAgent(self._client, reasoning)
        self._logic = LogicAgent(self._client, reasoning)
        self._style = StyleAgent(self._client, fast)
        self._aggregator = AggregatorAgent(self._client, reasoning)

    async def review_diff(self, diff_text: str) -> ReviewResult:
        changes = filter_reviewable(parse_diff(diff_text))
        return await self.review_changes(changes)

    async def review_changes(self, changes: list[FileChange]) -> ReviewResult:
        if not changes:
            empty_usage = MiMoUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0)
            return ReviewResult(
                summary_markdown="No reviewable changes in this PR.",
                findings=[],
                per_agent=[],
                total_usage=empty_usage,
            )

        sec_task = asyncio.create_task(self._security.run(changes))
        logic_task = asyncio.create_task(self._logic.run(changes))
        style_task = asyncio.create_task(self._style.run(changes))
        per_agent = await asyncio.gather(sec_task, logic_task, style_task)

        summary, findings, agg_usage = await self._aggregator.aggregate(list(per_agent))

        total = MiMoUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0)
        for report in per_agent:
            if report.usage is None:
                continue
            total.prompt_tokens += report.usage.prompt_tokens
            total.completion_tokens += report.usage.completion_tokens
            total.total_tokens += report.usage.total_tokens
        total.prompt_tokens += agg_usage.prompt_tokens
        total.completion_tokens += agg_usage.completion_tokens
        total.total_tokens += agg_usage.total_tokens

        return ReviewResult(
            summary_markdown=summary,
            findings=findings,
            per_agent=list(per_agent),
            total_usage=total,
        )
