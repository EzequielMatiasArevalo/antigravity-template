---
name: tdd
description: Test-driven development loop (red -> green -> refactor) for Python, TypeScript, SQL/dbt, or Terraform changes. Use when implementing a feature or fixing a bug whose behavior can be specified with automated tests.
---

# TDD loop

Apply this loop to the behavior or bug described by the user:

1. **Context**: identify the target repository (`repo/<name>`), read `memory/repos/<name>/commands.md`
   for exact single-test and fast-suite commands, and inspect existing nearby tests.
2. **Specify**: write concise acceptance criteria as observable behaviors (happy path, boundaries,
   error/invalid inputs). For bugs, start with a test that reproduces the exact failure.
3. **Red**: write the smallest failing test. Run *only* that test and confirm it fails **for the
   expected behavioral reason** (not a syntax, fixture, or import error).
4. **Green**: implement the minimal production code needed to make the test pass. Re-run the single
   test, then the module's test file.
5. **Refactor**: clean up naming, duplication, and types while keeping tests green. Run lint,
   formatter check, and typechecker.
6. **Repeat** steps 3–5 for each remaining acceptance criterion.
7. **Verify**: run the repository's fast test suite and report exact commands + pass/fail output.

Stack quick reference:
- **Python**: `uv run pytest path/to/test_x.py -k test_name -x -q`
- **TypeScript**: `<pm> vitest run path/to/x.test.ts -t "name"` or `<pm> jest path -t "name"`
- **dbt**: add generic/singular test, then `dbt build --select <model>`
- **Terraform / OpenTofu**: add `*.tftest.hcl` with `command = plan` assertions, then `terraform test`

Never weaken or delete an existing assertion to get green. Ask the user if an existing test appears
to encode outdated requirements.
