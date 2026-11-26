---
name: parallel-review
description: Run a concurrent multi-specialist pre-PR review (code-reviewer, security-auditor, test-engineer, plus optional iac-engineer and finops-cost-reviewer) using Antigravity's dynamic run_workflow engine, and synthesize one prioritized merge verdict. Use before committing large changes or opening a PR.
---

# Parallel Multi-Agent Review (`run_workflow`)

Use Antigravity's `run_workflow` tool to fan out independent specialist reviews simultaneously over a
repository or workspace diff, then synthesize a deduplicated **Merge Readiness Report**.

## Steps

1. **Resolve scope**:
   - Determine `repo_path` (`repo/<name>` for a submodule, or `.` for the meta-workspace) and
     `base_ref` (e.g., `origin/main` or `HEAD` for uncommitted changes).
   - Check touched file extensions (`git -C <repo_path> diff --name-only <base_ref>`) to see if
     Terraform/IaC, SQL/dbt/Spark, or ML/GenAI files changed (`include_iac`, `include_finops`).
2. **Execute the workflow script**:
   Read `.agents/skills/parallel-review/scripts/parallel_review_workflow.py` (and the `run-workflow`
   builtin skill if needed), then call `run_workflow`:
   - `ScriptPath`: `"<abs-workspace-path>/.agents/skills/parallel-review/scripts/parallel_review_workflow.py"`
   - `Description`: `"Parallel code, security, and test review"`
   - `Args`:
     ```json
     {
       "repo_path": "repo/<name>",
       "base_ref": "",
       "include_iac": false,
       "include_finops": false
     }
     ```
3. **Synthesize findings**:
   - Deduplicate overlapping findings across reviewers.
   - Group into **Blocking**, **Should Fix**, and **Nit / Follow-up**, preserving `file:line`
     references and concrete fixes.
   - End with a clear **Merge Verdict** (`READY`, `READY WITH FOLLOW-UPS`, or `CHANGES REQUIRED`).
