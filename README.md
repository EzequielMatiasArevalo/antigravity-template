# antigravity-template

A reusable **Google Antigravity meta-workspace** for Software Engineering, Machine Learning,
Data Science, Data Engineering, GenAI/Agentic Systems, and Infrastructure-as-Code (IaC).
Product repositories are mounted as **git submodules under `repo/`**, and each one gets its
own **durable agent memory**, **glob-scoped rule**, and **expert subagent** generated
automatically—without polluting the product repositories.

Works seamlessly across **Antigravity CLI (`agy`)**, **Antigravity IDE**, and **Antigravity 2.0**.

## Quick start

```bash
git clone <this-template> my-workspace && cd my-workspace
scripts/bootstrap.sh          # submodules, permissions, validation, pre-commit
agy                           # start Antigravity CLI (or open folder in Antigravity IDE / 2.0)
```

Inside Antigravity:

```text
/clone-repo git@github.com:org/forecasting.git            # add a repo + generate memory, rule & expert
/clone-repo https://github.com/org/infra.git infra main    # custom name and branch
/sync-repos status                                         # status of all cloned repos
/refresh-repo-memory forecasting                           # update memory after upstream changes
/parallel-review forecasting                               # fan-out multi-agent diff review via run_workflow
```

## What `/clone-repo` does

```mermaid
flowchart LR
  A["git url"] --> B["clone_repo.sh<br/>git submodule add -> repo/name"]
  B --> C["detect_stack.py<br/>languages, tools, commands, CI, IaC, ML & GenAI libs"]
  C --> D["scaffold_memory.py"]
  D --> E["memory/repos/name/*.md"]
  D --> F[".agents/rules/repo-name.md<br/>globs: **/repo/name/**"]
  D --> G[".agents/plugins/workspace-agents/agents/repo-name-expert.md"]
  D --> H["memory/repos.json"]
  G --> J["define_subagent<br/>active immediately without restart"]
  C --> I["repo-cartographer subagent<br/>deep read-only analysis"]
  I --> E
```

- **Memory** (`memory/repos/<name>/`): overview, commands, architecture, conventions,
  gotchas, domain. One fact per file, indexed by `MEMORY.md`.
- **Glob-scoped rule** (`.agents/rules/repo-<name>.md`): auto-loads a concise summary whenever
  Antigravity touches files matching `**/repo/<name>/**`.
- **Expert subagent** `repo-<name>-expert`: bundled in `.agents/plugins/workspace-agents/agents/`
  for future sessions **and** registered live via `define_subagent` so it works immediately.
- **Refresh-safe**: generated files carry `source: auto`; once curated they become
  `source: curated` and `/refresh-repo-memory` preserves them.
- **Clean submodules**: zero agent config files are written inside `repo/<name>/`.

## Contents

| Area | Items |
|---|---|
| **Root Guide** (`AGENTS.md`) | Always-on workspace rules, submodule workflow, engineering principles, and delegation table |
| **Specialist Subagents** (`.agents/plugins/workspace-agents/agents/`) | `repo-cartographer`, `architect`, `code-reviewer`, `security-auditor`, `test-engineer`, `debugger`, `iac-engineer`, `ml-engineer`, `data-scientist`, `data-engineer`, `ai-agent-engineer` *(new)*, `devops-sre` *(new)*, `performance-profiler` *(new)*, `finops-cost-reviewer` *(new)*, `docs-writer`, plus generated `repo-<name>-expert` |
| **Skills & Slash Commands** (`.agents/skills/`) | `clone-repo`, `refresh-repo-memory`, `remove-repo`, `sync-repos`, `remember`, `tdd`, `commit`, `pr-prep` *(new)*, `parallel-review` *(new)*, `iac-change`, `ml-experiment`, `llm-eval` *(new)*, `eda`, `data-quality`, `security-audit` *(new)*, `incident-triage` *(new)*, `adr`, `validate-workspace` *(new)* |
| **Modular Rules** (`.agents/rules/`) | `python`, `notebooks`, `typescript`, `terraform`, `sql-dbt`, `spark`, `memory`, `containers-ci` *(new)*, `genai-llm` *(new)*, plus generated `repo-<name>` |
| **Lifecycle Hooks** (`.agents/hooks.json` + `.agents/hooks/`) | `guard_command.py` (blocks destructive/exfiltrating commands, gates risky mutations, auto-allows safe local lint/test commands), `protect_files.py` (blocks reading secrets/state/keys and writing secrets/state/lockfiles/git internals), `format_on_edit.py` (ruff, terraform/tofu fmt, prettier/biome, sqlfluff), `session_start.py` (workspace repo & memory snapshot) |
| **MCP Plugin Template** (`.agents/plugins/workspace-mcp/`) | Ships disabled (`"disabled": true`); configure and toggle on in Customizations (`customization://workspace-mcp`) for Terraform, AWS Docs, and GitHub MCP servers |
| **Docs & Recommendations** (`docs/`) | `docs/workflows.md` (domain playbooks), `docs/recommendations.md` (Antigravity CLI/IDE/2.0 settings, `/swarm`, `run_workflow`, sandbox & Generative UI tips), `docs/adr/` |

## Requirements

`git`, `python3 >= 3.11` (all hooks, validators, and onboarding scripts use only the Python
standard library). Optional tools used automatically when installed: `agy`, `uv`, `ruff`,
`terraform`/`tofu`, `tflint`, `checkov`/`trivy`, `node` + package manager, `dbt`, `sqlfluff`,
`pre-commit`.

## Conventions

- Work inside `repo/<name>/` on feature branches; Conventional Commits; pushing and PR creation
  require human approval.
- IaC: Antigravity may run `fmt`, `validate`, `tflint`, and security scans, and `plan` with
  approval. **Never `apply` or `destroy`** (enforced by both rules and `PreToolUse` hooks).
- Personal overrides: `AGENTS.local.md`, `GEMINI.local.md`, `.agents/local/` (gitignored).
- See `AGENTS.md` for agent instructions, `docs/workflows.md` for domain workflows, and
  `docs/recommendations.md` for Antigravity best practices.

## License

GPL-3.0. See [LICENSE](LICENSE).
