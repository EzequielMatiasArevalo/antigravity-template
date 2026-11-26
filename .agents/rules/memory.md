---
trigger: glob
globs: "**/memory/**"
---

# Memory rules

- One fact per file with frontmatter (`name`, `description`, `metadata.type`: `repo-overview |
  architecture | commands | conventions | gotcha | decision | domain | reference | feedback`).
- `MEMORY.md` is the index: one line per fact, `- [Title](file.md): one-line hook`. Keep it under
  150 lines.
- Store only durable, non-obvious knowledge: verified commands, architectural rationale, traps,
  owners, and external runbooks. Do not duplicate code, READMEs, or git history.
- Convert relative dates to absolute ISO dates (`YYYY-MM-DD`). Delete facts proven wrong; update
  in place rather than duplicating.
- **Never** store secrets, tokens, credentials, real `.env` values, customer data, or PII.
