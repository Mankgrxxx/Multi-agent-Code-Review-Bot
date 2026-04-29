import json

import pytest

from mimo_reviewer.agents import LogicAgent, SecurityAgent, StyleAgent
from mimo_reviewer.diff_utils import parse_diff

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
async def test_security_agent_parses_findings(stub_client_factory):
    response = json.dumps(
        {
            "findings": [
                {
                    "file": "app.py",
                    "line": 2,
                    "severity": "critical",
                    "title": "SQL injection",
                    "body": "String concatenation builds the SQL query.",
                    "suggestion": "Use parameterised queries.",
                }
            ]
        }
    )
    client = stub_client_factory([response])
    agent = SecurityAgent(client=client, model="mimo-v2-pro")  # type: ignore[arg-type]
    changes = parse_diff(SAMPLE_DIFF)

    report = await agent.run(changes)

    assert report.agent == "security"
    assert len(report.findings) == 1
    assert report.findings[0].severity == "critical"
    assert report.usage is not None
    assert report.usage.total_tokens == 150


@pytest.mark.asyncio
async def test_logic_agent_handles_empty_findings(stub_client_factory):
    client = stub_client_factory([json.dumps({"findings": []})])
    agent = LogicAgent(client=client, model="mimo-v2-pro")  # type: ignore[arg-type]
    changes = parse_diff(SAMPLE_DIFF)

    report = await agent.run(changes)

    assert report.findings == []
    assert client.calls[0]["model"] == "mimo-v2-pro"


@pytest.mark.asyncio
async def test_style_agent_handles_invalid_json(stub_client_factory):
    client = stub_client_factory(["not json at all"])
    agent = StyleAgent(client=client, model="mimo-v2-flash")  # type: ignore[arg-type]
    changes = parse_diff(SAMPLE_DIFF)

    report = await agent.run(changes)

    assert report.findings == []
