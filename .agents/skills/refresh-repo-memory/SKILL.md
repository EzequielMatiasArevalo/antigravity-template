---
name: refresh-repo-memory
description: Re-analyze an existing repo under repo/<name> (or --all registered repos) and update its agent memory, glob rule, and expert subagent without losing curated facts. Use after upstream changes, when memory is stale or missing, or when SessionStart reports an orphan submodule.
---

# Refresh repo memory

Apply this to the target `<name>` (or `--all` for every repository in `memory/repos.json`). Run from
the workspace root.

When `--all` is requested and there are multiple repos in `memory/repos.json`, consider fanning out
the read-only `repo-cartographer` passes concurrently using `run_workflow` (`parallel(...)`) before
merging updates in the main workspace.

For each target `<name>`:

1. Ensure the submodule is checked out: `git submodule update --init -- repo/<name>`.
2. Inspect upstream delta since memory was last generated: read `head_at_memory` from
   `memory/repos.json`, then run:
   `git -C repo/<name> log --oneline <head_at_memory>..HEAD | head -n 50` and
   `git -C repo/<name> diff --stat <head_at_memory>..HEAD | tail -n 5`.
3. Run deterministic stack detection:
   `mkdir -p .agents/tmp && python3 .agents/skills/clone-repo/scripts/detect_stack.py repo/<name> > .agents/tmp/detect-<name>.json`
4. Regenerate only `source: auto` files (preserving all `source: curated` files):
   `python3 .agents/skills/clone-repo/scripts/scaffold_memory.py --name <name> --detect .agents/tmp/detect-<name>.json --refresh`
5. Delegate deep delta review to `repo-cartographer` via `invoke_subagent`, passing the commit range
   from step 2 so it focuses on changed modules, commands, and workflows.
6. **Merge thoughtfully**: update curated facts that are now outdated, add newly discovered facts,
   remove obsolete entries, and keep `memory/repos/<name>/MEMORY.md` in sync.
7. Clean up `.agents/tmp/detect-<name>.json`, run `python3 scripts/validate_workspace.py`, and
   report a concise summary of updated memory files and any open questions.

If `repo/<name>` exists as a submodule on disk but is missing from `memory/repos.json` (orphan
submodule), look up its URL via `git config -f .gitmodules submodule.<name>.url` and run steps 3–7
without `--refresh` (plus `define_subagent` for `repo-<name>-expert`).
