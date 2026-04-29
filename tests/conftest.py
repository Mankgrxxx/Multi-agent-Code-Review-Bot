"""Shared pytest fixtures."""
from __future__ import annotations

import json
from collections.abc import Iterable

import pytest

from mimo_reviewer.mimo_client import MiMoResponse, MiMoUsage


class StubMiMoClient:
    """In-memory replacement for MiMoClient used in tests."""

    def __init__(self, responses: Iterable[str]) -> None:
        self._responses = list(responses)
        self.calls: list[dict] = []

    async def chat(self, model, messages, temperature=0.2, max_tokens=None, response_format=None):  # noqa: D401
        self.calls.append(
            {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "response_format": response_format,
            }
        )
        content = self._responses.pop(0) if self._responses else json.dumps({"findings": []})
        usage = MiMoUsage(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        return MiMoResponse(content=content, model=model, usage=usage, raw={})


@pytest.fixture
def stub_client_factory():
    return StubMiMoClient
