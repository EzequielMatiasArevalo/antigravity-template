# Workflows

How to combine Antigravity slash commands, skills, subagents, and dynamic workflows in this
template. `→` means "then".

## Onboard a repository
`/clone-repo <url> [name] [branch]` → review `memory/repos/<name>/` → commit the workspace.
Later: `/sync-repos update` → `/refresh-repo-memory <name>` when flagged stale (or
`/refresh-repo-memory --all` to fan out across all repos in parallel).

## Software engineering: feature or bug fix
1. Align on design & acceptance criteria: use `/plan` (or `/grill-me` when requirements have
   open trade-offs) and delegate deep exploration to `repo-<name>-expert`.
2. `/tdd <behavior>` in small, verifiable vertical slices.
3. Run `/parallel-review <name>` (fans out `code-reviewer`, `security-auditor`, and
   `test-engineer` concurrently via `run_workflow`) or invoke `code-reviewer` directly.
4. `/commit <name>`, then `/pr-prep <name>` to assemble verification evidence and draft PR body.
5. `/remember <name> <learning>` (or `/learn` for persistent personal workflow corrections).

Bug / regression: `debugger` (`reproduce → isolate → hypothesize → verify → fix → prevent`) → steps 3–5.
Production outage / broken pipeline: `/incident-triage <symptom>`.

## Machine learning
`/eda <data>` → `/ml-experiment <hypothesis>` (baseline, time-aware splits, tracked run) →
`ml-engineer` productionizes into `src/` with tests → `/data-quality` on features →
`/parallel-review` → `/commit`. Write a model card with `docs-writer`.

## GenAI / LLM / Agentic features
`ai-agent-engineer` designs structured schemas, prompts, and tool contracts → `/llm-eval <target>`
builds golden dataset + deterministic/rubric graders + prompt-injection checks →
`security-auditor` & `finops-cost-reviewer` check safety and token budget → `/commit`.

## Data science / analytics
`/eda` (with optional Antigravity Generative UI interactive charts) → `data-scientist` for
statistical tests, confidence intervals, and causal caveats → reproducible top-to-bottom
notebook + executive summary. Promote reused transforms to tested modules under `src/`.

## Data engineering (SQL / dbt / Spark)
`data-engineer` maps lineage and designs the change → `/data-quality <model>` →
`dbt build --select <model>+` (prompts for confirmation) → `performance-profiler` /
`finops-cost-reviewer` on large warehouse tables → `code-reviewer` → `/commit`.

## Infrastructure as Code (Terraform/OpenTofu, AWS/GCP)
`/iac-change <request>` → static checks (`fmt`, `validate`, `tflint`, `checkov`/`trivy`) +
`security-auditor` + `finops-cost-reviewer` → `plan` (human-approved) → risk & replacement
summary → **a human or CI applies**. Antigravity never runs `apply` or `destroy` (blocked by
`.agents/hooks/guard_command.py`).

## Security & supply-chain audit
`/security-audit [repo-name]` → runs secret scan (`gitleaks`), dependency audit (`pip-audit`,
`npm audit`), IaC scan (`checkov`/`trivy`), and code/IAM review via `security-auditor`.

## Architecture decisions
`architect` explores 2–3 viable options + trade-offs → `/adr <title>` drafts `Proposed` ADR →
human accepts → `/remember` records a pointer in repo/workspace memory.

## Guardrails at a glance

| Guard | Where |
|---|---|
| Hard-blocked commands (`deny`): `apply`/`destroy`, `state rm/mv/push`, force-push, push to `main`/`master`/`develop`/`release/*`, secret exfiltration, `curl \| sh`, `DROP`/`TRUNCATE`, `chmod 777`, `sudo` | `.agents/hooks/guard_command.py` (`PreToolUse` on `run_command`) |
| Always-confirm commands (`force_ask`): `git reset --hard` / `git clean -f` in `repo/`, `kubectl delete/apply/drain`, recursive cloud storage deletes | `.agents/hooks/guard_command.py` |
| Confirmation-gated commands (`ask`): `git push`, `terraform plan/init/import`, `dbt run/build/seed`, cloud CLIs (`aws`, `gcloud`, `bq`, `kubectl`, `helm`), package/image publishing | `.agents/hooks/guard_command.py` |
| Blocked file reads (`deny`): `.env*` (except `.example`/`.sample`/`.template`), `*.tfstate*`, `*.pem`, `*.key`, SSH keys, `*credentials*.json`, `*service-account*.json`, `~/.aws/credentials`, `~/.config/gcloud/**` | `.agents/hooks/protect_files.py` (`PreToolUse` on `read_file`) |
| Blocked file edits/writes (`deny`): all secret/state/key patterns above **plus** `.git/*` and lockfiles (`uv.lock`, `poetry.lock`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lock*`, `.terraform.lock.hcl`) | `.agents/hooks/protect_files.py` (`PreToolUse` on `edit_file\|write_file`) |
| Auto-formatting (`PostToolUse`): `ruff check --fix` + `ruff format`, `terraform`/`tofu fmt`, local `prettier`/`biome`, `sqlfluff fix` | `.agents/hooks/format_on_edit.py` |
| Session startup context (`SessionStart`): injects registered repos, submodule state, and missing/stale memory hints | `.agents/hooks/session_start.py` |

## Customizing per person & per team
- Personal instructions: `AGENTS.local.md` or `GEMINI.local.md` (gitignored).
- Team MCP servers: `.agents/plugins/workspace-mcp/mcp_config.json` (enable in Customizations:
  `customization://workspace-mcp`).
- Workspace health check: `/validate-workspace` or `python3 scripts/validate_workspace.py`.
