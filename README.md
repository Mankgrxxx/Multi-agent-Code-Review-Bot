# MiMo Code Reviewer

A multi-agent AI code review bot powered by **Xiaomi MiMo V2.5**. Drop it on a
GitHub repo and every PR gets reviewed by 3 specialist agents
(security, logic, style) plus a 4th aggregator agent that produces the final
summary comment.

> Built specifically as a real-world workload for the
> [Xiaomi MiMo Orbit 100T Token Creator Incentive Program](https://100t.xiaomimimo.com/).
> Each PR review consumes ~5K–15K tokens of `mimo-v2-pro` and `mimo-v2-flash`.

---

## Why MiMo?

* **`mimo-v2-pro`** — 1M context window means we can fit even very large diffs
  in a single call. Deep-thinking mode gives high-quality reasoning for the
  Logic and Security agents.
* **`mimo-v2-flash`** — fast + cheap, perfect for the Style agent which needs
  many small calls.
* **`mimo-v2-omni`** — multimodal, optional, used to interpret screenshots /
  diagrams attached to PR descriptions.
* OpenAI-compatible API → drop-in replacement for any OpenAI SDK or for tools
  like Claude Code, Cursor, OpenClaw.

## Architecture

```mermaid
flowchart LR
    PR[GitHub PR webhook] --> Fetch[Fetch unified diff]
    Fetch --> Split[Split into per-file FileChange]
    Split -->|parallel| Sec[SecurityAgent<br/>mimo-v2-pro]
    Split -->|parallel| Logic[LogicAgent<br/>mimo-v2-pro]
    Split -->|parallel| Style[StyleAgent<br/>mimo-v2-flash]
    Sec --> Agg[AggregatorAgent<br/>mimo-v2-pro]
    Logic --> Agg
    Style --> Agg
    Agg --> Comment[Post single review comment to PR]
```

Every agent emits structured JSON `{file, line, severity, title, body, suggestion}`.
The aggregator deduplicates, ranks by severity, and produces a clean markdown
summary that gets posted as a single PR comment — no review noise.

## Token economics

| Stage              | Model            | Avg tokens / file |
|--------------------|------------------|-------------------|
| Security agent     | `mimo-v2-pro`    | ~1,800            |
| Logic agent        | `mimo-v2-pro`    | ~1,800            |
| Style agent        | `mimo-v2-flash`  | ~600              |
| Aggregator         | `mimo-v2-pro`    | ~1,200 / PR (one-shot) |

Typical PR (5 files changed) ≈ **22K tokens**. A medium open-source repo
receiving ~50 PRs / month ≈ **~1.1M tokens / month / repo**. Indexing 100 such
repos in a CI bot deployment ≈ **~110M tokens / month** — exactly the kind of
sustained, high-signal usage the 100T program is meant for.

## Quickstart

```bash
git clone https://github.com/Mankgrxxx/Multi-agent-Code-Review-Bot.git
cd Multi-agent-Code-Review-Bot
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

cp .env.example .env
# edit .env and set XIAOMI_API_KEY (get one at https://platform.xiaomimimo.com)

# review a local diff
mimo-review review-diff examples/sample.diff

# review a public GitHub PR
mimo-review review-pr https://github.com/<owner>/<repo>/pull/<n>

# run the webhook server
uvicorn mimo_reviewer.webhook:app --reload --port 8000
```

## Configuration

All configuration is via environment variables (or a `.env` file):

| Variable                     | Default                              | Purpose                          |
|------------------------------|--------------------------------------|----------------------------------|
| `XIAOMI_API_KEY`             | _(required)_                         | MiMo API key                     |
| `XIAOMI_API_BASE`            | `https://api.xiaomimimo.com/v1`      | API base URL                     |
| `GITHUB_TOKEN`               | _(required for PR posting)_          | GitHub token with `pull_request` scope |
| `GITHUB_WEBHOOK_SECRET`      | _(empty)_                            | HMAC secret for webhook payloads |
| `REVIEWER_MODEL_REASONING`   | `mimo-v2-pro`                        | Model used by Security/Logic/Aggregator |
| `REVIEWER_MODEL_FAST`        | `mimo-v2-flash`                      | Model used by Style              |
| `REVIEWER_MODEL_MULTIMODAL`  | `mimo-v2-omni`                       | Reserved for future image-aware review |

## Integrations

* **Claude Code / Cursor / OpenClaw** — point your tool's OpenAI-compatible
  base URL at `https://api.xiaomimimo.com/v1` and use any of the model IDs
  above. The agents in this repo work as-is; just swap `XIAOMI_API_KEY` in.
* **GitHub Actions** — see `examples/github-action.yml` (planned) for a
  drop-in workflow that runs `mimo-review review-pr ${{ github.event.pull_request.html_url }}`.

## Sample output

See [`examples/sample-review-output.md`](examples/sample-review-output.md) for
a full review against [`examples/sample.diff`](examples/sample.diff). Real
runs cost ~5–6K tokens for that fixture.

## Development

```bash
pip install -e ".[dev]"
pytest          # unit tests (no API key required — uses a stub MiMo client)
ruff check .    # linting
```

## License

MIT — see [LICENSE](./LICENSE).
