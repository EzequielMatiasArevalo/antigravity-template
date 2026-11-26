---
name: remember
description: Save a durable, non-obvious fact to agent memory—either a specific repo's memory (memory/repos/<name>/) or workspace-wide memory (memory/). Use when the user says "remember", when a subagent reports Memory candidates, or after discovering a verified command, a trap, or a design rationale.
---

# Remember

Determine the target scope from the user's request or active task:
- Named repo in `memory/repos.json` (or a fact specific to `repo/<name>/`) → `memory/repos/<name>/`
- Cross-repo convention, team preference, or shared platform fact → `memory/` (`memory/MEMORY.md`)

Steps:
1. **Filter for durability**: save only facts that are durable and **not** obvious from reading code,
   `README.md`, or recent `git log`. Good candidates: verified build/test commands & prerequisites,
   subtle environment traps, architectural rationale, service owners, external runbook/dashboard
   links. If the item does not belong in memory, explain why briefly and stop.
2. **Zero secrets or PII**: refuse and explain if the input contains credentials, tokens, private
   keys, customer records, or PII. (For personal agent behavior corrections across all projects,
   also mention Antigravity's `/learn` slash command when appropriate.)
3. **Deduplicate**: read the target `MEMORY.md` and related fact files first. Update an existing
   fact in place rather than duplicating it, and delete facts proven obsolete.
4. **Write**:
   - Minor additions fit as bullets in an existing category file (`commands.md`, `gotchas.md`,
     `conventions.md`, `domain.md`).
   - Distinct topics get a dedicated `<kebab-slug>.md`:
     ```markdown
     ---
     name: <kebab-slug>
     description: <one-line summary used to judge relevance>
     metadata:
       type: commands | architecture | conventions | gotcha | decision | domain | reference | feedback
       source: curated
       updated: <YYYY-MM-DD>
     ---

     <Body. Include **Why:** and **How to apply:** for decisions and feedback.>
     ```
     Add `- [Title](<kebab-slug>.md): <one-line hook>` to the target `MEMORY.md`.
5. Set `source: curated` and update `updated: YYYY-MM-DD` (always ISO dates, never relative words).
6. If the fact changes day-to-day commands in `repo/<name>`, also update the "Key commands" section
   in `.agents/rules/repo-<name>.md` (and change `<!-- source: auto -->` to
   `<!-- source: curated -->`).
7. Confirm in one concise line what was saved and link the file.
