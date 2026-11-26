# Google Antigravity Recommendations & Best Practices

This guide covers how to get the most out of **Google Antigravity** (`agy` CLI, Antigravity IDE,
Antigravity 2.0, and the Python SDK) with this meta-workspace.

---

## 1. Choosing the Right Orchestration Mode

Antigravity provides four distinct ways to scale agent work beyond a single turn. Pick the
lightest mechanism that matches the task topology:

| Mechanism | When to use | Workspace isolation | Cost / Overhead |
|---|---|---|---|
| **Single Agent (Main Thread)** | Tightly coupled edits across 1–4 files, quick TDD loops, interactive Q&A | Current workspace | Lowest |
| **`invoke_subagent` (`.agents/plugins/workspace-agents/`)** | Delegating one bounded specialist task (`repo-cartographer`, `code-reviewer`, `debugger`, `repo-<name>-expert`) without cluttering main context | `inherit` (readers/reviewers) or `share` / `branch` (isolated authors) | Low–Medium |
| **`run_workflow` (Dynamic Python Orchestration)** | Deterministic fan-out / map-reduce / staged pipelines in Python (`parallel(...)`, `pipeline(...)`), e.g. `/parallel-review` or `/refresh-repo-memory --all` | Per-agent `inherit`, `share`, or `branch` | Medium (structured JSON schema outputs) |
| **`/swarm` or `/teamwork`** | Large multi-component features where autonomous workers coordinate via a shared message board with dedicated verifiers | `share` or `branch` per author; `inherit` for verifiers | High (quota-intensive; reserve for large parallel work) |

---

## 2. Built-in Antigravity Slash Commands Worth Using Daily

Alongside this repository's workspace skills (`/clone-repo`, `/tdd`, `/iac-change`,
`/parallel-review`, etc.), recommend and use Antigravity's native slash commands:

- **`/plan`**: Switch into structured step-by-step planning before touching multi-file or
  cross-repo code.
- **`/grill-me`**: Interactive architecture/design interview where the agent asks targeted
  questions to resolve ambiguity before writing a line of code.
- **`/boost`**: Deep-reasoning, multi-perspective mode with rigorous verification for thorny
  algorithms, tricky distributed bugs, or high-stakes designs.
- **`/goal`**: Long-running autonomous execution mode (e.g., migrating a test suite or fixing a
  long list of lint/type errors) that keeps iterating until acceptance criteria are verified.
- **`/swarm` / `/teamwork`**: Multi-agent board collaboration for large cross-module initiatives.
- **`/schedule` / `/automation`**: Create cron-scheduled background automations (`sidecar.json`),
  such as weekday morning `/sync-repos status` + PR health digests.
- **`/learn`**: Persist a correction or personal workflow preference after guiding the agent.
- **`/compact`**: Summarize conversation context during long sessions so the context window stays
  sharp and fast.

---

## 3. Recommended Antigravity Settings & Sandbox Posture

In **Antigravity 2.0 / IDE Settings** (or `~/.gemini/antigravity-cli/settings.json` for `agy`):

1. **Terminal Sandbox**: Keep **Enabled** (`proceed-in-sandbox` or `agy --sandbox`).
   - Standard sandbox mode auto-runs safe local commands (`pytest`, `ruff`, `git status`,
     `terraform validate`) without interrupting you, while blocking unexpected network access and
     writes outside the workspace.
   - Only elevate the specific command that genuinely requires network/cloud access (`git fetch`,
     `git submodule add`, `terraform plan`, `gh pr create`), never an entire `&&` chain.
2. **Prefix-Matchable Commands**:
   - Antigravity's "Always Allow" cache generalizes by binary + subcommand prefix (e.g.,
     `uv run pytest`, `git -C`).
   - Avoid wrapping commands in `$(...)`, `eval`, `env VAR=1 ...`, or `bash -c "..."` unless
     necessary, as shell wrappers disable prefix-matching and force re-approval.
3. **Non-Workspace File Access**: Set to **`ask`** or **`deny`**. All repos in this template live
   under `repo/<name>/`, so normal work never needs parent-directory access.
4. **CLI Non-Interactive & CI Usage**:
   - Run headless checks in scripts or CI with:
     `agy -p "Run /parallel-review forecasting" --output-format json --json-schema schema.json`
   - Control reasoning depth per session with `agy --effort medium|high|xhigh`.

---

## 4. Context Budget & Customization Hygiene

- **24 KB Per-Rule Cap & 20,000-Token Rules Budget**: Antigravity caps each rule file at
  `24,000` bytes and shares a `20,000`-token budget across always-on rules. Keep `AGENTS.md`
  concise and keep `.agents/rules/repo-<name>.md` under ~40 lines—put deep details in
  `memory/repos/<name>/*.md` so they load progressively on demand.
- **Glob Rules Formatting**: In `.agents/rules/*.md`, always use `trigger: glob` with a single
  comma-separated `globs` string, expanded braces (`**/*.ts, **/*.tsx`, never `**/*.{ts,tsx}`),
  and `**/` prefixes (`**/repo/<name>/**`). Run `python3 scripts/validate_workspace.py` to check
  automatically.
- **MCP Server Scoping**: Keep heavy or credentialed MCP servers inside disabled-by-default
  plugins (like `.agents/plugins/workspace-mcp/`) rather than global `mcp_config.json` when only
  specific workspaces need them. Every active MCP server injects tool schemas into the prompt.

---

## 5. Generative UI & Artifacts for Data, ML, and IaC

When working in **Antigravity 2.0** or **Antigravity IDE**:

- **Interactive Inline Widgets (`<agent-embed>`)**: During `/eda`, `/ml-experiment`, or
  `/iac-change`, ask the agent for an interactive HTML widget (using Antigravity's allowlisted
  Tailwind runtime and theme CSS variables `--card`, `--foreground`, `--chart-1..6`) to explore
  forecasting residuals, threshold trade-off curves, or Terraform resource blast radius inline!
- **Markdown Artifacts**: Extensive audit reports (`/security-audit`), architecture comparisons,
  and experiment logs belong in conversation artifacts (`<appDataDir>/brain/<conversation-id>/`)
  with Mermaid diagrams (`flowchart LR`, `sequenceDiagram`, `erDiagram`, `xychart-beta`).

---

## 6. Scheduled Automations Recipes

Use `/automation` (or `/schedule`) to set up recurring workspace maintenance in
`~/.gemini/config/sidecars/<id>/sidecar.json`:

- **Weekday Repo Sync & Stale-Memory Check** (`CRON_TZ=America/Santiago 0 9 * * 1-5`):
  Runs `/sync-repos status` across `repo/*`, checks commits ahead of `head_at_memory` in
  `memory/repos.json`, and posts a concise summary of repos needing `/refresh-repo-memory`.
- **Weekly Dependency & Secret Audit** (`CRON_TZ=America/Santiago 0 10 * * 1`):
  Runs `/security-audit` across active repos and highlights new CVEs or IaC misconfigurations.

---

## 7. Programmatic Pipelines with the Antigravity Python SDK

For custom batch evaluations, repo migrations, or CI gates written in Python, use the official
`google-antigravity` SDK (`pip install google-antigravity`) alongside this workspace's memory
files (`memory/repos/<name>/`) to spawn read-only or sandboxed `Agent(LocalAgentConfig(...))`
instances with streaming tool-call telemetry.
