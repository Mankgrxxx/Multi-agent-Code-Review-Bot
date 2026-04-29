import json

import pytest

from mimo_reviewer.orchestrator import ReviewOrchestrator

SAMPLE_DIFF = """diff --git a/app.py b/app.py
index e69de29..b6fc4c6 100644
--- a/app.py
+++ b/app.py
@@ -0,0 +1,5 @@
+def login(user, password):
+    query = "SELECT * FROM users WHERE u='" + user + "' AND p='" + password + "'"
+    db.execute(query)
+    return True
+
"""


@pytest.mark.asyncio
async def test_orchestrator_aggregates_three_agents(stub_client_factory):
    sec = json.dumps(
        {
            "findings": [
                {
                    "file": "app.py",
                    "line": 2,
                    "severity": "critical",
                    "title": "SQL injection",
                    "body": "Query is built via string concatenation.",
                    "suggestion": "Use parameterised queries.",
                }
            ]
        }
    )
    logic = json.dumps(
        {
            "findings": [
                {
                    "file": "app.py",
                    "line": 4,
                    "severity": "warning",
                    "title": "Unconditional True return",
                    "body": "login() always returns True regardless of DB result.",
                    "suggestion": None,
                }
            ]
        }
    )
    style = json.dumps({"findings": []})
    aggregator_summary = (
        "## Critical: SQL injection in app.py:2\nFix by using parameterised queries."
    )

    client = stub_client_factory([sec, logic, style, aggregator_summary])
    orch = ReviewOrchestrator(client=client)  # type: ignore[arg-type]

    result = await orch.review_diff(SAMPLE_DIFF)

    assert "SQL injection" in result.summary_markdown
    assert len(result.findings) == 2
    severities = {f.severity for f in result.findings}
    assert "critical" in severities
    assert result.total_usage.total_tokens > 0
