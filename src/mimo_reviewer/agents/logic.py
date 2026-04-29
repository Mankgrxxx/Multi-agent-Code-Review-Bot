"""LogicAgent — finds correctness bugs, edge cases, race conditions."""
from __future__ import annotations

from mimo_reviewer.agents.base import BaseAgent
from mimo_reviewer.diff_utils import FileChange


class LogicAgent(BaseAgent):
    name = "logic"
    system_prompt = (
        "You are a principal software engineer reviewing a code diff for\n"
        "correctness. Use chain-of-thought reasoning silently, but only return\n"
        "the final structured findings.\n"
        "\n"
        "Focus on: off-by-one errors, missing null/None checks, unhandled error\n"
        "branches, race conditions, deadlocks, incorrect async/await usage,\n"
        "regression risk, broken invariants, missing input validation, edge\n"
        "cases (empty inputs, very large inputs, unicode, timezones, leap days).\n"
        "\n"
        "Skip security and style issues — other agents handle those.\n"
        "\n"
        "Return STRICT JSON:\n"
        '{ "findings": [ { "file": str, "line": int|null, "severity": '
        '"info"|"warning"|"critical", "title": str, "body": str, '
        '"suggestion": str|null } ] }\n'
        "Empty list is a valid answer."
    )

    def _user_prompt(self, change: FileChange) -> str:
        return (
            f"File: {change.path}\n"
            f"Added lines: {change.added_lines}, removed: {change.removed_lines}\n\n"
            "Unified diff:\n"
            "```diff\n"
            f"{change.patch}\n"
            "```"
        )
