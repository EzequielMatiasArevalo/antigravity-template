---
name: validate-workspace
description: Validate this Antigravity meta-workspace—checking AGENTS.md, .agents/rules/ byte caps and glob syntax, .agents/skills/ frontmatter, .agents/hooks.json and hook smoke tests, .agents/plugins/ strict validation, and memory/repos.json integrity. Use after adding or editing workspace customizations.
---

# Validate Antigravity Workspace

Run the workspace validation suite from the repository root:

1. **Run deterministic structural & hook smoke checks**:
   ```bash
   python3 scripts/validate_workspace.py
   ```
2. **Run Antigravity plugin loader checks** (if `agy` is on `PATH`):
   ```bash
   agy plugin validate .agents/plugins/workspace-agents --strict --json
   agy plugin validate .agents/plugins/workspace-mcp --json
   ```
3. **Run lint & formatting checks on workspace Python scripts** (if `ruff` is on `PATH`):
   ```bash
   ruff check .agents scripts && ruff format --check .agents scripts
   ```
4. **Report**: summarize rule, skill, subagent, plugin, and hook status, and fix any reported errors
   or warnings before finishing.
