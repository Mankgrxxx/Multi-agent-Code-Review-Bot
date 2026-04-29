"""SecurityAgent — finds vulnerabilities, secret leaks, unsafe deserialisation, etc."""
from __future__ import annotations

from mimo_reviewer.agents.base import BaseAgent
from mimo_reviewer.diff_utils import FileChange


class SecurityAgent(BaseAgent):
    name = "security"
    system_prompt = (
        "You are a senior application security engineer reviewing a code diff.\n"
        "Focus exclusively on security issues: SQL/command injection, XSS, SSRF,\n"
        "insecure deserialisation, hard-coded secrets/credentials, weak crypto,\n"
        "missing authn/authz checks, path traversal, unsafe regex, and dependency\n"
        "vulnerabilities.\n"
        "\n"
        "Ignore style, performance, or general-design issues — those are handled by\n"
        "other agents.\n"
        "\n"
        "Return STRICT JSON with this shape:\n"
        '{ "findings": [ { "file": str, "line": int|null, "severity": '
        '"info"|"warning"|"critical", "title": str, "body": str, '
        '"suggestion": str|null } ] }\n'
        "If you find nothing, return { \"findings\": [] }.\n"
        "Only emit findings you are confident are real security issues — do not\n"
        "speculate."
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
