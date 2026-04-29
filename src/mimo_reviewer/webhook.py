"""FastAPI webhook server for GitHub PR events.

Configure GitHub to POST `pull_request` events here. On `opened` /
`synchronize` we fetch the diff, run the orchestrator, and post a single
aggregated review comment.
"""
from __future__ import annotations

import hashlib
import hmac
import logging

from fastapi import FastAPI, Header, HTTPException, Request

from mimo_reviewer.config import settings
from mimo_reviewer.formatting import render_review
from mimo_reviewer.github_adapter import GitHubAdapter, PRRef
from mimo_reviewer.orchestrator import ReviewOrchestrator

log = logging.getLogger("mimo_reviewer.webhook")
app = FastAPI(title="MiMo Code Reviewer Webhook", version="0.1.0")

_orchestrator: ReviewOrchestrator | None = None
_github: GitHubAdapter | None = None


def _orch() -> ReviewOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = ReviewOrchestrator()
    return _orchestrator


def _gh() -> GitHubAdapter:
    global _github
    if _github is None:
        _github = GitHubAdapter(token=settings.github_token)
    return _github


def _verify_signature(secret: str, body: bytes, signature_header: str | None) -> None:
    if not secret:
        return  # signature verification disabled for local dev
    if not signature_header or not signature_header.startswith("sha256="):
        raise HTTPException(status_code=401, detail="missing signature")
    expected = (
        "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    )
    if not hmac.compare_digest(expected, signature_header):
        raise HTTPException(status_code=401, detail="bad signature")


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhooks/github")
async def github_webhook(
    request: Request,
    x_github_event: str = Header(default=""),
    x_hub_signature_256: str | None = Header(default=None),
) -> dict[str, str]:
    body = await request.body()
    _verify_signature(settings.github_webhook_secret, body, x_hub_signature_256)

    if x_github_event != "pull_request":
        return {"status": "ignored", "reason": f"event={x_github_event}"}

    payload = await request.json()
    action = payload.get("action")
    if action not in {"opened", "synchronize", "reopened"}:
        return {"status": "ignored", "reason": f"action={action}"}

    pr = PRRef(
        owner=payload["repository"]["owner"]["login"],
        repo=payload["repository"]["name"],
        number=payload["number"],
    )
    log.info("Reviewing %s/%s#%s (%s)", pr.owner, pr.repo, pr.number, action)

    diff = _gh().fetch_diff(pr)
    result = await _orch().review_diff(diff)
    body_md = render_review(result)
    _gh().post_review_comment(pr, body_md)
    return {
        "status": "reviewed",
        "pr": f"{pr.owner}/{pr.repo}#{pr.number}",
        "tokens": str(result.total_usage.total_tokens),
    }
