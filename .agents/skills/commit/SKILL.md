---
name: commit
description: Prepare a clean Conventional Commit inside a repo/ submodule (or in the meta-workspace): verify branch, run checks, review diff, stage intentionally, and craft the commit message. Use when the user asks to commit changes.
---

# Commit

Commits belong **inside the target submodule** (`git -C repo/<name> ...`) unless the changes are to
the meta-workspace itself (`.agents/`, `AGENTS.md`, `memory/`, `docs/`, `scripts/`, or submodule
pointers).

1. **Branch check**: inside a submodule, if `HEAD` is on the default branch (`main`, `master`,
   `develop`), switch to a feature branch first:
   `git -C repo/<name> switch -c <type>/<short-slug>`.
2. **Verify**: run the repository's lint, typecheck, and fast tests (from
   `memory/repos/<name>/commands.md`; or `python3 scripts/validate_workspace.py` for workspace
   changes). Do not commit broken code unless explicitly instructed by the user (and note it in the
   commit body if so).
3. **Independent review**: for non-trivial diffs, invoke `code-reviewer` (or `/parallel-review`) and
   resolve any **Blocking** findings first.
4. **Stage intentionally**: stage explicit paths (`git add <paths>`), never blind `git add -A`.
   Inspect `git diff --cached --stat` and `git diff --cached` to ensure zero secrets, `.tfstate`,
   unstripped notebook outputs, or unintended artifacts are staged.
5. **Conventional Commit message**:
   `<type>(<scope>): <imperative summary <= 72 chars>`
   Allowed `<type>`: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`,
   `data`, `model`, `infra`. Explain *why* in the body, note `BREAKING CHANGE:` when applicable, and
   include issue/ADR references.
6. **Commit locally**: never push unless explicitly requested by the user.
7. **Submodule pointer note**: if a submodule `HEAD` advanced, remind the user that bumping the
   pointer in the meta-workspace is a separate workspace commit (`chore(repo): bump <name>`).
