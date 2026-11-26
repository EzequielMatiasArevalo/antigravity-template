# workspace-agents

Workspace-scoped Antigravity plugin bundling specialist subagents under `agents/`:

- **Core Engineering**: `repo-cartographer`, `architect`, `code-reviewer`, `security-auditor`,
  `test-engineer`, `debugger`, `performance-profiler`, `docs-writer`
- **Data, ML & GenAI**: `ml-engineer`, `data-scientist`, `data-engineer`, `ai-agent-engineer`
- **Cloud, IaC, SRE & FinOps**: `iac-engineer`, `devops-sre`, `finops-cost-reviewer`
- **Per-Repo Experts**: `repo-<name>-expert` (generated automatically by `/clone-repo` and
  `/refresh-repo-memory`)

Enabled automatically when opening this workspace in Antigravity CLI (`agy`), Antigravity IDE, or
Antigravity 2.0. Validate anytime with `agy plugin validate .agents/plugins/workspace-agents --strict`.
