---
name: remove-repo
description: Remove a repository submodule from repo/<name> and archive (or optionally keep) its agent memory while cleaning up its glob rule and expert subagent. Use when the user asks to remove, drop, or detach a cloned repo.
disable-model-invocation: true
---

# Remove repo

Apply this to `<name> [--keep-memory]`. Removing a submodule is destructive, so **always inspect and
confirm with the user first**:

1. Check for uncommitted or unpushed commits inside `repo/<name>`:
   - `git -C repo/<name> status --short`
   - `git -C repo/<name> log --branches --not --remotes --oneline`
   Show any dirty or unpushed work clearly and ask the user to confirm before proceeding.

2. Once confirmed, deinitialize and remove the submodule:
   ```bash
   git submodule deinit -f -- repo/<name>
   git rm -f repo/<name>
   rm -rf .git/modules/<name>
   ```
   *(If `.git` is a gitfile because this workspace is itself a worktree, resolve the common git dir
   first via `git rev-parse --git-common-dir` and remove `<common-dir>/modules/<name>`.)*

3. Handle memory and workspace customizations:
   - Default: move `memory/repos/<name>/` to `memory/archive/<name>-<YYYY-MM-DD>/` so institutional
     knowledge is preserved if the repo is re-added later.
   - If `--keep-memory` was requested: keep `memory/repos/<name>/` in place.
   - Always delete `.agents/rules/repo-<name>.md` and
     `.agents/plugins/workspace-agents/agents/repo-<name>-expert.md`, and remove `<name>` from
     `memory/repos.json`.

4. Run `python3 scripts/validate_workspace.py` and `git status --short`, then suggest the workspace
   commit message `chore(repo): remove <name> submodule` (do not commit unless asked).
