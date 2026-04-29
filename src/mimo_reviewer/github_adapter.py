"""Thin adapter around PyGithub for fetching PR diffs and posting reviews."""
from __future__ import annotations

from dataclasses import dataclass

import httpx
from github import Github


@dataclass
class PRRef:
    owner: str
    repo: str
    number: int


def parse_pr_url(url: str) -> PRRef:
    """Parse https://github.com/<owner>/<repo>/pull/<n> into a PRRef."""
    cleaned = url.strip().rstrip("/")
    parts = cleaned.split("/")
    if len(parts) < 7 or parts[2] != "github.com" or parts[5] != "pull":
        raise ValueError(f"Not a valid GitHub PR URL: {url}")
    return PRRef(owner=parts[3], repo=parts[4], number=int(parts[6]))


class GitHubAdapter:
    def __init__(self, token: str) -> None:
        self._token = token
        self._gh = Github(token) if token else None

    def fetch_diff(self, pr: PRRef) -> str:
        """Fetch the unified diff for a PR via GitHub's REST API."""
        url = f"https://api.github.com/repos/{pr.owner}/{pr.repo}/pulls/{pr.number}"
        headers = {"Accept": "application/vnd.github.v3.diff"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        resp = httpx.get(url, headers=headers, timeout=30.0, follow_redirects=True)
        resp.raise_for_status()
        return resp.text

    def post_review_comment(self, pr: PRRef, body: str) -> None:
        """Post the aggregated review summary as a single PR comment."""
        if self._gh is None:
            raise RuntimeError("GITHUB_TOKEN not configured; cannot post comments")
        repo = self._gh.get_repo(f"{pr.owner}/{pr.repo}")
        issue = repo.get_issue(number=pr.number)
        issue.create_comment(body)
