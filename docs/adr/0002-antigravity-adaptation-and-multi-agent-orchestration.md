# 0002. Native Google Antigravity customization layout and multi-agent orchestration

- **Status**: Accepted
- **Date**: 2026-11-26
- **Scope**: workspace

## Context

Migrating the multi-repo engineering template from Claude Code (`.claude/`) to Google Antigravity
(`agy` CLI, Antigravity IDE, Antigravity 2.0) requires adapting to Antigravity's native
discovery, rule-budgeting, plugin validation, camelCase JSON lifecycle hooks, and multi-agent
execution primitives (`invoke_subagent`, `define_subagent`, `run_workflow`, `/swarm`).

## Options considered

1. **Import everything into a single global user plugin (`~/.gemini/config/plugins/`)**: works on
   one machine, but isn't version-controlled with the team workspace and leaks repo-scoped rules
   globally.
2. **Hybrid `.agents/` workspace layout** (chosen):
   - Root `AGENTS.md` for universal workspace instructions (recognized by Antigravity and other
     coding agents without duplicate rule injection).
   - `.agents/rules/*.md` with `trigger: glob` and expanded comma-separated `globs` for
     domain-specific and `repo-<name>` context within the 24 KB / 20k-token rule budget.
   - `.agents/skills/<name>/SKILL.md` at top level so every workflow is directly invokable as a
     `/<name>` slash command without plugin prefixing.
   - `.agents/hooks.json` + `.agents/hooks/*.py` speaking Antigravity's `camelCase` stdin/stdout
     contract (`SessionStart`, `PreToolUse` on `run_command` and `read_file|edit_file|write_file`,
     `PostToolUse` auto-formatting) to replace both Claude hooks and `settings.json` allow/ask/deny
     lists.
   - `.agents/plugins/workspace-agents/` (enabled by default, validated by `agy plugin validate
     --strict`) to bundle specialist and generated `repo-<name>-expert` subagents, paired with
     `define_subagent` during `/clone-repo` for zero-restart availability.
   - `.agents/plugins/workspace-mcp/` (`"disabled": true` by default) to ship optional MCP server
     definitions cleanly without bloating prompt tool schemas when unused.
   - `run_workflow` scripts (e.g. `parallel-review`) for deterministic parallel multi-agent reviews.

## Decision

We adopt **Option 2** and add `scripts/validate_workspace.py` (plus `/validate-workspace`) to
continuously verify frontmatter, byte caps, hook contracts, and plugin manifests.

## Consequences

- Positive: Zero-config team sharing via git; immediate `/<skill>` slash commands; strict
  secret/state protection across both `read_file` and `run_command`; zero-restart repo onboarding;
  parallel multi-agent reviews via `run_workflow`.
- Negative / mitigations: Antigravity hook JSON differs from Claude Code's exit-code contract, so
  `scripts/validate_workspace.py` runs synthetic hook smoke tests during `bootstrap.sh`.
