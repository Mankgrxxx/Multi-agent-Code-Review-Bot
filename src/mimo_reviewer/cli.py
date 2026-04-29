"""CLI entrypoint: review a local diff file or a GitHub PR URL."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click
from rich.console import Console

from mimo_reviewer.config import settings
from mimo_reviewer.formatting import render_review
from mimo_reviewer.github_adapter import GitHubAdapter, parse_pr_url
from mimo_reviewer.orchestrator import ReviewOrchestrator

console = Console()


@click.group()
def main() -> None:
    """MiMo Code Reviewer CLI."""


@main.command("review-diff")
@click.argument("diff_file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def review_diff_cmd(diff_file: Path) -> None:
    """Review a unified diff stored in DIFF_FILE."""
    diff_text = diff_file.read_text(encoding="utf-8")
    asyncio.run(_run_diff(diff_text))


@main.command("review-pr")
@click.argument("pr_url", type=str)
def review_pr_cmd(pr_url: str) -> None:
    """Review a GitHub PR by URL (https://github.com/owner/repo/pull/N)."""
    pr = parse_pr_url(pr_url)
    gh = GitHubAdapter(token=settings.github_token)
    diff_text = gh.fetch_diff(pr)
    asyncio.run(_run_diff(diff_text))


async def _run_diff(diff_text: str) -> None:
    if not settings.xiaomi_api_key:
        console.print(
            "[red]XIAOMI_API_KEY is not set.[/red] "
            "Get one at https://platform.xiaomimimo.com and put it in .env."
        )
        sys.exit(2)
    orchestrator = ReviewOrchestrator()
    result = await orchestrator.review_diff(diff_text)
    console.print(render_review(result))


if __name__ == "__main__":
    main()
