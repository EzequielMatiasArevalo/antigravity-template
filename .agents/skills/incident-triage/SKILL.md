---
name: incident-triage
description: Structured production incident and broken-pipeline triage workflow—assessing blast radius, reconstructing timeline, proposing safe reversible mitigations before deep debugging, and drafting a blameless postmortem. Use during outages, data incidents, broken CI/CD, or failing jobs.
---

# Incident Triage & Postmortem

Stay calm, minimize blast radius first, and never run destructive or production-mutating commands
without explicit human approval.

1. **Stabilize & scope blast radius**:
   - What user-facing service, SLA, data mart, or model is impacted, and since when (UTC + local)?
   - Check recent changes first: `git -C repo/<name> log --oneline --since="48 hours ago"`, recent
     deploys, config flips, or upstream schema changes. Consult `memory/repos/<name>/gotchas.md`.
2. **Mitigate before root-causing** (propose options for human execution):
   - Can impact be stopped immediately via rollback, feature-flag disable, traffic shift, or pausing
     a downstream DAG so bad data does not propagate?
3. **Isolate & verify root cause**:
   - Delegate code/pipeline reproduction to `debugger` and infra/CI inspection to `devops-sre` or
     `data-engineer`.
   - Require a minimal reproduction and regression test for any code fix.
4. **Recovery & backfill checklist**:
   - For data/ML incidents, list downstream tables/features/models affected and exact idempotent
     backfill + `/data-quality` verification steps.
5. **Blameless postmortem & memory**:
   - Produce a concise postmortem (Summary, Impact, Timeline, Root Cause, What Went Well, Action
     Items with owners/tests) and persist durable operational lessons with `remember`.
