# Xiaomi MiMo 100T application form — copy text

Paste the appropriate sections directly into the form at
<https://100t.xiaomimimo.com>. English version goes first; an Indonesian
translation is included below for reference. Reviewers at Xiaomi mostly work
in Mandarin / English, so submit the **English** version.

---

## English (recommended)

### Project name
**MiMo Code Reviewer** — Multi-agent AI code review bot powered by Xiaomi MiMo V2.5

### Project URL / Evidence
- GitHub: <https://github.com/Mankgrxxx/Multi-agent-Code-Review-Bot>
- Sample review output: <https://github.com/Mankgrxxx/Multi-agent-Code-Review-Bot/blob/main/examples/sample-review-output.md>
- Architecture diagram and token economics: <https://github.com/Mankgrxxx/Multi-agent-Code-Review-Bot#architecture>

### Project description
MiMo Code Reviewer is a multi-agent code review bot that listens to GitHub
`pull_request` webhooks and posts a single, high-signal review comment on
every PR. Reviews are produced by three specialist agents running in
parallel — **Security**, **Logic**, **Style** — plus an **Aggregator** agent
that deduplicates and ranks findings into a final markdown summary.

The bot is built directly on the Xiaomi MiMo open platform
(`https://api.xiaomimimo.com/v1`):

- `mimo-v2-pro` is used by the Security, Logic, and Aggregator agents because
  its 1M context window and deep-thinking mode handle large diffs and
  cross-file reasoning correctly.
- `mimo-v2-flash` is used by the Style agent for cheap, high-throughput
  per-file calls.
- `mimo-v2-omni` is reserved for an upcoming feature that interprets
  screenshots and architecture diagrams attached to PR descriptions.

The codebase is OpenAI-compatible end-to-end, so it also works through
**Claude Code**, **Cursor**, and **OpenClaw** — the three editors and CLIs
explicitly supported by the MiMo open platform.

### Token consumption estimate
- Per PR (5 files): ~22,000 tokens (≈ 16K input + 6K output).
- A medium open-source repo (~50 PRs/month): ~1.1M tokens / month.
- Target deployment: 100 repos: **~110M tokens / month**, sustained.

### Why this project deserves the grant
1. **Real, recurring workload** — every PR triggers a review, so token usage
   scales linearly with developer activity instead of being a one-time stunt.
2. **Showcases all three modalities** — text reasoning today, multimodal
   (PR screenshots) next, and future TTS audio summaries of long PRs for
   accessibility / asynchronous review.
3. **Open source under MIT** — directly drives adoption of MiMo across the
   developer community: every team that installs the bot becomes a recurring
   MiMo API consumer.
4. **Integrates with the tooling you already support** — Claude Code, Cursor,
   and OpenClaw all work out of the box because the bot uses the
   OpenAI-compatible API surface.

### Roadmap
- **M1 (week 1)** — Public release of the four-agent pipeline (this submission).
- **M2 (week 2)** — GitHub App distribution + multi-tenant deployment.
- **M3 (week 3)** — `mimo-v2-omni` integration for screenshot-aware review.
- **M4 (week 4)** — `mimo-v2-tts` integration: spoken summaries of long PRs.

### Team / Author
Abdul Latif (`abdltfx@gmail.com`) — solo developer.

---

## Bahasa Indonesia (untuk referensi pribadi, jangan submit ini)

### Nama project
**MiMo Code Reviewer** — Bot review kode multi-agent berbasis Xiaomi MiMo V2.5

### Deskripsi
MiMo Code Reviewer adalah bot review kode multi-agent yang mendengarkan
webhook `pull_request` GitHub dan otomatis memposting satu komentar review
high-signal di setiap PR. Review dihasilkan tiga agent spesialis yang
berjalan paralel — **Security**, **Logic**, **Style** — plus satu agent
**Aggregator** yang merapikan & meranking finding jadi rangkuman markdown
final.

Project ini dibangun langsung di atas Xiaomi MiMo Open Platform
(`https://api.xiaomimimo.com/v1`):

- `mimo-v2-pro` dipakai oleh Security, Logic, dan Aggregator karena context
  window 1M dan deep-thinking-nya pas buat diff besar dan reasoning lintas-file.
- `mimo-v2-flash` dipakai Style agent untuk call per-file yang murah & cepat.
- `mimo-v2-omni` disiapkan buat fitur berikutnya: interpretasi screenshot &
  diagram arsitektur dari deskripsi PR.

Karena seluruhnya OpenAI-compatible, project ini langsung jalan di
**Claude Code**, **Cursor**, dan **OpenClaw** — tiga tool yang secara eksplisit
disupport MiMo open platform.

### Estimasi konsumsi token
- Per PR (5 file): ~22.000 token.
- Repo open-source ukuran sedang (~50 PR/bulan): ~1,1 juta token/bulan.
- Target deployment 100 repo: **~110 juta token/bulan**, berkelanjutan.

### Kenapa layak dapat grant
1. **Workload riil & berulang** — setiap PR memicu review, konsumsi token
   tumbuh linear sama aktivitas developer, bukan one-time stunt.
2. **Pakai semua modalitas MiMo** — text reasoning sekarang, multimodal
   (screenshot PR) berikutnya, dan TTS untuk rangkuman audio PR panjang.
3. **Open source MIT** — tiap tim yang install bot ini jadi recurring user
   MiMo API.
4. **Terintegrasi dengan tool yang kalian support** — Claude Code, Cursor,
   OpenClaw — out of the box.
