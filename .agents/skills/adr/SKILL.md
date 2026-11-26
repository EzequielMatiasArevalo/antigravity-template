---
name: adr
description: Draft an Architecture Decision Record (ADR) capturing problem context, evaluated options, trade-offs, decision, and consequences. Use when choosing between architectures, tools, schemas, or cloud patterns, or when asked to record a technical decision.
---

# Architecture Decision Record (ADR)

Apply this to `<decision title> [repo-name]`:

1. **Target directory**: use `repo/<name>/docs/adr/` (or `docs/decisions/`, `adr/`) when the
   decision is scoped to one repository that maintains ADRs; otherwise use `docs/adr/` in this
   meta-workspace for cross-repo or platform decisions.
2. **Sequence number**: next integer after the highest existing ADR in that folder, zero-padded to
   4 digits (`NNNN-kebab-title.md`).
3. **Authoring**: start from `docs/adr/0000-template.md`. For complex trade-offs, invoke the
   `architect` subagent first. Present at least 2 realistic alternatives plus the "do nothing / keep
   status quo" baseline where applicable, with concrete pros, cons, cost, and operational risks.
4. **Lifecycle status**: set initial status to `Proposed`. Only a human marks an ADR `Accepted`.
5. **Superseding**: if replacing an earlier ADR, update the prior ADR's status to
   `Superseded by NNNN`.
6. **Memory index**: once drafted or accepted, record a one-line pointer via `remember` (`type:
   decision`) in the corresponding repo or workspace memory.
