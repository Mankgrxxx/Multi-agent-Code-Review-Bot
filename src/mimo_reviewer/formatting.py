"""Render ReviewResult into a markdown comment body suitable for GitHub."""
from __future__ import annotations

from mimo_reviewer.agents import Finding
from mimo_reviewer.orchestrator import ReviewResult

SEVERITY_BADGE = {
    "critical": "🔴 critical",
    "warning": "🟡 warning",
    "info": "🔵 info",
}


def render_review(result: ReviewResult) -> str:
    lines: list[str] = []
    lines.append("## 🤖 MiMo Code Reviewer")
    lines.append("")
    lines.append(result.summary_markdown.strip())
    lines.append("")

    if result.findings:
        lines.append("### Detailed findings")
        lines.append("")
        for finding in result.findings:
            lines.append(_render_finding(finding))
            lines.append("")

    lines.append("---")
    usage = result.total_usage
    lines.append(
        f"_Powered by Xiaomi MiMo V2.5 · "
        f"agents: security · logic · style · aggregator · "
        f"prompt: {usage.prompt_tokens:,} tok · "
        f"completion: {usage.completion_tokens:,} tok · "
        f"total: {usage.total_tokens:,} tok_"
    )
    return "\n".join(lines)


def _render_finding(f: Finding) -> str:
    badge = SEVERITY_BADGE.get(f.severity, f.severity)
    location = f"`{f.file}`"
    if f.line is not None:
        location += f":{f.line}"
    parts = [f"**{badge}** — {location} — **{f.title}**", "", f.body]
    if f.suggestion:
        parts.append("")
        parts.append("**Suggestion:**")
        parts.append("```")
        parts.append(f.suggestion)
        parts.append("```")
    return "\n".join(parts)
