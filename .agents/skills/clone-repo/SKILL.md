---
name: clone-repo
description: Add a git repository to this workspace as a submodule under repo/<name> and automatically generate its agent memory (memory/repos/<name>/), a glob-scoped rule (.agents/rules/repo-<name>.md), and a repo expert subagent (repo-<name>-expert). Use when the user wants to clone, add, import, onboard, or integrate a repository.
---

# Clone repo and generate its memory

Apply this workflow to `<git-url|local-path> [name] [branch]` from the user's request. If no URL or
path was given, ask for it first—never guess.

Run all commands from the workspace root. Let `SK=.agents/skills/clone-repo/scripts`.

## 1. Add the submodule

```bash
bash .agents/skills/clone-repo/scripts/clone_repo.sh <url> [name] [branch]
```
- Note: cloning a remote repository requires network access; if the terminal sandbox blocks network
  access, re-run only `clone_repo.sh` with `BypassSandbox: true` while keeping subsequent local
  analysis steps sandboxed.
- On success the final line prints `OK name=<name> path=repo/<name> branch=... commit=...`. Use that
  resolved `<name>` in all subsequent steps.
- On exit code `66` (already exists), stop and offer `/refresh-repo-memory <name>`.
- On authentication failure, instruct the user to configure SSH keys or a git credential helper.
  Never embed tokens in URLs (`clone_repo.sh` rejects them).

## 2. Detect the stack (deterministic, read-only)

```bash
mkdir -p .agents/tmp && python3 .agents/skills/clone-repo/scripts/detect_stack.py repo/<name> > .agents/tmp/detect-<name>.json
```

## 3. Scaffold memory, glob rule, expert subagent, and registry

```bash
python3 .agents/skills/clone-repo/scripts/scaffold_memory.py --name <name> --detect .agents/tmp/detect-<name>.json --url <url> [--branch <branch>]
```
This creates:
- `memory/repos/<name>/{MEMORY,overview,commands,architecture,conventions,gotchas,domain}.md`
- `.agents/rules/repo-<name>.md` (`trigger: glob`, `globs: "**/repo/<name>/**"`)
- `.agents/plugins/workspace-agents/agents/repo-<name>-expert.md`
- Updated `memory/repos.json`

## 4. Register `repo-<name>-expert` live for the current session

Read `.agents/plugins/workspace-agents/agents/repo-<name>-expert.md` and call `define_subagent` with:
- `Name`: `"repo-<name>-expert"`
- `Description`: the frontmatter `description`
- `SystemPrompt`: the markdown body
- `EnableWriteTools`: `true`

This makes `repo-<name>-expert` immediately invokable in the current conversation without restarting
Antigravity!

## 5. Deep analysis (`repo-cartographer` subagent)

Delegate to `repo-cartographer` via `invoke_subagent`:
> Analyze `repo/<name>`. Read stack detection JSON at `.agents/tmp/detect-<name>.json`. Return the
> markdown report using your exact standard H2 sections.

For very large repositories (> 5,000 files or monorepos), you may fan out parallel cartographer
passes per top-level package using `run_workflow` (`parallel(...)`) and merge their findings.

## 6. Curate memory, rule, and expert description

Populate `memory/repos/<name>/` from the cartographer report:

| Report section | Target file |
|---|---|
| `Overview` | `overview.md` (replace `_pending analysis_`) |
| `Commands` | `commands.md` (distinguish `verified-from` vs `inferred`) |
| `Architecture` | `architecture.md` (include a Mermaid diagram when helpful) |
| `Conventions` | `conventions.md` |
| `Gotchas` & `Open Questions` | `gotchas.md` |
| `Domain` & `Ownership & Links` | `domain.md` |

Rules:
- Change `source: auto` to `source: curated` (or `<!-- source: auto -->` to
  `<!-- source: curated -->` in rule/agent files) on every file you curate so future
  `/refresh-repo-memory` runs preserve your edits.
- Keep each fact file under ~80 lines; split extra topics into new files and index them in
  `memory/repos/<name>/MEMORY.md`.
- Update `.agents/rules/repo-<name>.md` "Key commands" with verified commands and a one-line
  purpose (keep under ~40 lines).
- Refine `description` in `.agents/plugins/workspace-agents/agents/repo-<name>-expert.md` with the
  repo's concrete domain & stack.
- **Never** write secrets, tokens, private `.env` hostnames, customer data, or PII into memory.

## 7. Optional command verification & cleanup

Ask the user if they want to run the repo's setup + fast test command to verify `commands.md`. Then
clean up and validate:

```bash
rm -f .agents/tmp/detect-<name>.json && python3 scripts/validate_workspace.py && git status --short
```

Report: `<name>`, `repo/<name>`, branch & commit, detected stack, generated files, open questions,
and suggested workspace commit (do not commit unless asked):
`git add .gitmodules repo/<name> memory/ .agents/rules/repo-<name>.md .agents/plugins/workspace-agents/agents/repo-<name>-expert.md && git commit -m "feat(repo): add <name> submodule with agent memory"`
