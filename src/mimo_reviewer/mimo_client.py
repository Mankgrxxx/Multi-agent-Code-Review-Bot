"""Thin async client for the Xiaomi MiMo OpenAI-compatible API.

The MiMo open platform exposes an OpenAI-compatible /v1/chat/completions
endpoint at https://api.xiaomimimo.com/v1. We deliberately keep this client
small and dependency-free (only httpx) so it is easy to audit and to swap for
the official OpenAI SDK if preferred.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class MiMoUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class MiMoResponse:
    content: str
    model: str
    usage: MiMoUsage
    raw: dict[str, Any]


class MiMoClient:
    """Minimal async client for MiMo chat completions."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.xiaomimimo.com/v1",
        timeout: float = 120.0,
    ) -> None:
        if not api_key:
            raise ValueError("XIAOMI_API_KEY is required")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    async def chat(
        self,
        model: str,
        messages: list[dict[str, Any]],
        temperature: float = 0.2,
        max_tokens: int | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> MiMoResponse:
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if response_format is not None:
            payload["response_format"] = response_format

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self._base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

        choice = data["choices"][0]
        content = choice["message"]["content"] or ""
        usage_raw = data.get("usage", {})
        usage = MiMoUsage(
            prompt_tokens=usage_raw.get("prompt_tokens", 0),
            completion_tokens=usage_raw.get("completion_tokens", 0),
            total_tokens=usage_raw.get("total_tokens", 0),
        )
        return MiMoResponse(content=content, model=data.get("model", model), usage=usage, raw=data)
