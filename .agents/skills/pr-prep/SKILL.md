---
name: pr-prep
description: Prepare a Pull or Merge Request for a repo/ submodule (or workspace): verify branch & checks, audit diff, summarize blast radius & rollback plan, and draft a crisp PR description before optional human-approved push/PR creation. Use when preparing or opening a PR/MR.
---

# Pull / Merge Request Preparation

Apply this workflow to `repo/<name>` (or the workspace root if changes are meta-workspace changes):

1. **Branch & rebase sanity**:
   - Confirm `HEAD` is on a feature branch (never `main`/`master`/`develop`).
   - Inspect commit log and diff against base (`git -C repo/<name> log --oneline origin/<base>..HEAD`,
     `git -C repo/<name> diff --stat origin/<base>...HEAD`).
2. **Verification evidence**:
   - Run the repository's lint, typecheck, and test commands from `memory/repos/<name>/commands.md`.
   - Record exact commands run and pass/fail counts. Never claim a check passed if it wasn't run.
3. **Quality & security gate**:
   - Run `/parallel-review <name>` (or `code-reviewer` + `security-auditor` when security-sensitive
     paths changed) and ensure zero unresolved **Blocking** issues.
4. **Draft the PR/MR package**:
   Produce a copy-pasteable PR title (Conventional Commits format) and Markdown body containing:
   - **Summary & Motivation** (2–4 bullets: *what* and *why*)
   - **Key Changes** (grouped by module/concern)
   - **Verification & Test Plan** (exact commands and results)
   - **Risk, Migration & Rollback** (DB migrations, feature flags, IaC plan summary, backward
     compatibility)
5. **Human-gated push / PR creation**:
   Ask the user before running `git push -u origin <branch>` or `gh pr create --draft` / `glab mr
   create --draft`.
