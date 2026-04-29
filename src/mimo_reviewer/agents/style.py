"""StyleAgent — finds style, naming, dead-code, and complexity issues."""
from __future__ import annotations

from mimo_reviewer.agents.base import BaseAgent
from mimo_reviewer.diff_utils import FileChange


class StyleAgent(BaseAgent):
    name = "style"
    system_prompt = (
        "You are a code-style reviewer. Comment only on style, naming,\n"
        "readability, dead code, oversized functions, unclear comments, and\n"
        "minor refactors. Be opinionated but kind.\n"
        "\n"
        "Do NOT comment on security or correctness — other agents handle those.\n"
        "Prefer at most 5 findings per file; pick the highest-signal ones.\n"
        "\n"
        "Return STRICT JSON:\n"
        '{ "findings": [ { "file": str, "line": int|null, "severity": '
        '"info"|"warning"|"critical", "title": str, "body": str, '
        '"suggestion": str|null } ] }'
    )

    def _user_prompt(self, change: FileChange) -> str:
        return (
            f"File: {change.path}\n\n"
            "Unified diff:\n"
            "```diff\n"
            f"{change.patch}\n"
            "```"
        )
