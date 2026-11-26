---
name: sync-repos
description: Show status across all repo/ submodules or update them safely from upstream, flagging repositories whose agent memory has become stale. Use when the user asks to sync, update, pull, or check status of cloned repos.
---

# Sync repos

Determine the requested mode (`status` by default, or `update [name]`).

## `status` mode (read-only, sandbox-safe)

```bash
git submodule status
git submodule foreach --quiet 'echo "== $name ($(git rev-parse --abbrev-ref HEAD))"; git status -sb | head -n 5'
```

## `update` mode (requires network access)

1. Run `status` first. If any target submodule has uncommitted changes, warn the user and confirm
   before fetching/merging.
2. Run the submodule update (re-run this single step with `BypassSandbox: true` if the sandbox
   blocks network access):
   ```bash
   git submodule update --init --recursive --remote --merge -- [repo/<name>]
   ```
   Never pass `--force` and never discard local work. Stop immediately and report if a merge
   conflict occurs.
3. Compare each updated repo's new `HEAD` against `head_at_memory` in `memory/repos.json`. Flag a
   repo for `/refresh-repo-memory <name>` if it advanced by > 20 commits or modified manifests/CI:
   `git -C repo/<name> diff --stat <head_at_memory>..HEAD -- '*.toml' 'package.json' '*.tf' 'dbt_project.yml' Makefile .github`

## Output

Render a Markdown table:
`Repo | Branch | Memory SHA → Current SHA | Working Tree | Memory Stale?`

Remind the user that recording updated submodule pointers in the workspace is a separate commit
(`chore(repo): bump submodules`) performed only on request.
