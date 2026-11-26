# Workspace Guide for Google Antigravity

This is a **meta-workspace**: a Google Antigravity harness (subagents, skills, hooks, rules,
plugins, dynamic workflows, and external memory) that wraps one or more product repositories
mounted as **git submodules under `repo/`**. It serves Software Engineering, Machine Learning,
Data Science, Data Engineering, GenAI/Agentic Systems, and Infrastructure-as-Code (IaC) work
across the **Antigravity CLI (`agy`)**, **Antigravity IDE**, and **Antigravity 2.0**.

## Layout

| Path | Purpose |
|---|---|
| `repo/<name>/` | Cloned repositories (git submodules). Treat each as its own project with its own conventions. |
| `memory/repos/<name>/` | Durable agent memory for one repo. `MEMORY.md` is the index. |
| `memory/MEMORY.md` | Workspace-wide memory (cross-repo facts, team preferences). |
| `memory/repos.json` | Registry of cloned repos (name, url, branch, stack, dates, `head_at_memory`). |
| `.agents/rules/` | Glob-triggered modular rules. Domain rules load by file glob; `repo-<name>.md` loads when touching `**/repo/<name>/**`. |
| `.agents/skills/` | On-demand workflows & slash commands: `clone-repo`, `refresh-repo-memory`, `remove-repo`, `sync-repos`, `remember`, `tdd`, `commit`, `pr-prep`, `parallel-review`, `iac-change`, `ml-experiment`, `llm-eval`, `eda`, `data-quality`, `security-audit`, `incident-triage`, `adr`, `validate-workspace`. |
| `.agents/plugins/workspace-agents/` | Bundled specialist subagents + auto-generated per-repo experts (`repo-<name>-expert`). |
| `.agents/plugins/workspace-mcp/` | Optional workspace MCP servers plugin (ships disabled; enable in Customizations). |
| `.agents/hooks.json` & `.agents/hooks/` | Lifecycle guardrails (`SessionStart`, `PreToolUse`, `PostToolUse`) for command safety, secret/lockfile protection, and auto-formatting. |
| `docs/` | Workflows playbook (`docs/workflows.md`), Antigravity recommendations (`docs/recommendations.md`), and ADRs (`docs/adr/`). |

## Working on a repo under `repo/`

1. **Read its memory first**: `memory/repos/<name>/MEMORY.md` (the matching
   `.agents/rules/repo-<name>.md` auto-loads when you touch files under `repo/<name>/` and
   summarizes key commands).
2. Run commands **inside the repo directory** (`cd repo/<name> && ...` or `git -C repo/<name> ...`)
   using *that repo's* toolchain (`pyproject.toml`, `package.json`, `Makefile`, `dbt_project.yml`, etc.).
3. The repo's own `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, or `CONTRIBUTING.md`, if present, take
   precedence over generic rules in this workspace.
4. Commits go **inside the submodule** on a feature branch. Never commit on the submodule's
   default branch, and never force-push. Bumping the submodule pointer in this workspace is a
   separate, explicit commit (`chore(repo): bump <name>`).
5. When you learn something non-obvious and durable about a repo, save it with the `remember`
   skill (into `memory/repos/<name>/`). Do not store what the code, README, or git history
   already says.

New repo? Use **`/clone-repo <git-url> [name] [branch]`**. It adds the submodule, detects the
stack, scaffolds durable memory, creates the glob-scoped rule and `repo-<name>-expert` subagent,
registers the subagent live via `define_subagent`, and runs `repo-cartographer` for deep analysis.

## Engineering principles (all domains)

- **Plan, then change.** For non-trivial work: explore → plan with acceptance criteria (`/plan` or
  `/grill-me`) → implement in small slices → verify → independent review.
- **Tests are the contract.** Write or update tests with every behavior change; run the narrowest
  relevant test first, then the fast suite. Never weaken an assertion to make a test pass.
- **Verify before claiming done.** Run lint, type checks, and tests and report actual output. If
  something could not be run, state what and why.
- **Small, reviewable diffs.** One concern per commit; Conventional Commits messages.
- **No secrets in code, logs, memory, artifacts, or prompts.** Use environment variables and secret
  managers. `.env*`, `*.tfstate*`, keys, and cloud credentials are blocked on both read and write
  by `.agents/hooks/protect_files.py` and `.agents/hooks/guard_command.py`; never bypass them.
- **Sandbox-friendly, auto-approvable commands.** Prefer direct binary invocations (`git -C ...`,
  `uv run pytest ...`, `terraform -chdir=... validate`) over `$(...)` substitutions, `eval`, or
  `sudo` so Antigravity's prefix-based permission cache works cleanly inside the sandbox.
- **Reproducibility.** Pin dependencies (lockfiles), seed randomness, version datasets/prompts/models,
  and record how results were produced.
- **Least privilege, reversible actions.** Prefer dry-runs (`terraform plan`, `bq query --dry_run`,
  `--check`). Applying infrastructure, deleting data, or pushing to shared branches requires a human.

## Domain playbooks (details live in `.agents/rules/` and `.agents/skills/`)

- **Python / ML / DS**: `uv` envs, `ruff` lint+format, `mypy`/`pyright`, `pytest`. Keep notebooks
  exploratory; promote reusable logic into `src/` with tests. Track experiments (params, data
  version, metrics, seed, commit). Skills: `ml-experiment`, `eda`, `data-quality`, `tdd`.
- **GenAI / LLM / Agents**: Structured outputs (JSON Schema / Pydantic), versioned prompts,
  offline eval gates before prompt/model updates, prompt-injection & PII defenses, Antigravity
  Python SDK (`google-antigravity`) for programmatic orchestration. Skill: `llm-eval`.
- **IaC (Terraform/OpenTofu, AWS/GCP)**: `fmt` → `init -backend=false` + `validate` → `tflint` →
  security scan (`checkov`/`trivy config`) → `plan` (human-approved). **Never `apply`/`destroy`
  from Antigravity.** Skill: `iac-change`.
- **TypeScript / Node**: Lockfile chooses package manager (`pnpm`/`yarn`/`bun`/`npm`), `strict: true`,
  `tsc --noEmit`, eslint/biome, prettier, vitest/jest.
- **SQL / dbt / Spark**: `dbt build --select <model>+` or `state:modified+`, `sqlfluff`, key &
  relationship tests, no `SELECT *` in marts, partition-aware idempotent Spark jobs.
- **Containers & CI/CD**: Pinned multi-stage Dockerfiles, non-root runtime user, least-privilege CI
  permissions, OIDC workload identity instead of long-lived keys.

## Subagents & multi-agent orchestration

Invoke a specialist via `invoke_subagent`, fan out concurrent checks via `run_workflow` (see
`/parallel-review`), or recommend `/swarm` / `/teamwork` for multi-worker collaboration:

| Subagent | Use for |
|---|---|
| `repo-cartographer` | Read-only deep analysis of a repo (used by `clone-repo` and `refresh-repo-memory`). |
| `repo-<name>-expert` | Questions, plans, or tasks scoped to one cloned repo under `repo/<name>/`. |
| `architect` | System/data/ML/cloud design options, trade-offs, Mermaid diagrams, and ADR drafts. |
| `code-reviewer` | Independent review of a diff before commit/PR (`Blocking / Should fix / Nit`). |
| `security-auditor` | Secrets, injection, AuthN/AuthZ, IAM, dependencies, ML/LLM & IaC security risks. |
| `test-engineer` | Test strategy, missing unit/integration/data/IaC tests, and fixing flaky tests. |
| `debugger` | Root-cause loop: reproduce → isolate → hypothesize → verify → fix → regression test. |
| `iac-engineer` | Terraform/OpenTofu modules on AWS/GCP and risk-scored `plan` reviews. |
| `ml-engineer` | Reproducible training/serving pipelines, feature parity, MLOps, model cards. |
| `data-scientist` | EDA, statistical inference, A/B experiment design, forecasting, causal caveats. |
| `data-engineer` | SQL, dbt, Spark/PySpark, Airflow/Dagster orchestration, warehouse cost & contracts. |
| `ai-agent-engineer` | GenAI/LLM apps, RAG, structured outputs, evals, MCP tools, Antigravity SDK. |
| `devops-sre` | Docker, CI/CD pipelines, Kubernetes/Helm, OpenTelemetry/SLOs, incident response. |
| `performance-profiler` | CPU/memory profiling, SQL/warehouse query plans, Spark skew, latency tuning. |
| `finops-cost-reviewer` | Cloud, warehouse (BigQuery/Snowflake), GPU, and LLM token cost review. |
| `docs-writer` | READMEs, runbooks, API docs, model cards, and onboarding guides. |

Delegate broad exploration and independent reviews; keep tightly-coupled edits in one workspace
context (or isolate parallel authors with `Workspace: "share"` / `"branch"`). Reviews should always
come from an agent that did not write the code.

## Commands quick reference

```bash
scripts/bootstrap.sh                        # first-time setup (submodules, scripts, pre-commit, validation)
python3 scripts/validate_workspace.py       # verify Antigravity rules, skills, agents, hooks & plugins
git submodule update --init --recursive     # fetch all cloned repos
git submodule foreach 'git status -sb'      # status across repos
pre-commit run --all-files                  # workspace lint & secret checks
```
