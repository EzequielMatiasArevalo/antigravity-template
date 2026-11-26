#!/usr/bin/env python3
"""Antigravity PreToolUse guard for `run_command`.

Enforces three tiers over `toolCall.args.CommandLine`:
  1. DENY: destructive, irreversible, privilege-escalating, or secret-exfiltrating commands.
  2. FORCE_ASK: high-blast-radius mutations (submodule hard resets, cluster/cloud deletes).
  3. ALLOW: single, unchained read-only / lint / test commands safe for fast inner loops.
  4. ASK (default): defers to Antigravity's permission prompt and "Always Allow" cache.
"""
from __future__ import annotations

import json
import re
import sys

DENY: list[tuple[str, str]] = [
    (
        r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\s+(/|~|\$HOME|\.\.?/?)(\s|$)",
        "Recursive force-delete of a root, home, or parent path is blocked.",
    ),
    (
        r"\b(terraform|tofu|terragrunt)\b[^|;&]*\b(apply|destroy)\b",
        "IaC apply/destroy must be run by a human or CI pipeline, never by the agent.",
    ),
    (
        r"\b(terraform|tofu)\b[^|;&]*\bstate\s+(rm|push|mv)\b",
        "Terraform/OpenTofu state mutation must be executed by a human.",
    ),
    (
        r"\bgit\s+push\b[^|;&]*(\s--force(?!-with-lease)\b|\s-f\b)",
        "Force push is blocked. Use a feature branch or --force-with-lease with human approval.",
    ),
    (
        r"\bgit\s+push\b[^|;&]*\b(origin\s+)?(main|master|develop|release[/\w-]*)\b(\s|$)",
        "Direct push to a protected branch is blocked. Push a feature branch and open a PR/MR.",
    ),
    (
        r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+TABLE)\b",
        "Destructive SQL is blocked. Author a reviewed migration file instead.",
    ),
    (
        r"\b(cat|less|more|head|tail|bat|cp|scp|curl\b.*-d\s*@)\b[^|;&]*"
        r"(\.env(?!\.(example|sample|template))\b|\.tfstate\b|id_rsa|id_ed25519|\.pem\b|\.key\b|"
        r"credentials\.json|service-account[^\s]*\.json|\.aws/credentials|\.config/gcloud)",
        "Reading or exfiltrating secret/state/credential files via shell commands is blocked.",
    ),
    (
        r"\bprintenv\s*($|[|;&>])|(^|[|;&]\s*)env\s*($|[|;&>])",
        "Dumping the entire environment can leak secrets. Inspect specific non-secret variables only.",
    ),
    (
        r"(curl|wget)[^|]*\|\s*(ba|z|da|k)?sh\b",
        "Piping remote scripts directly into a shell is blocked.",
    ),
    (r"\bchmod\s+(-R\s+)?777\b", "World-writable permissions (chmod 777) are blocked."),
    (r"(^|[|;&]\s*)sudo\b", "Privilege escalation via sudo is blocked."),
]

FORCE_ASK: list[tuple[str, str]] = [
    (
        r"\bgit\s+(reset\s+--hard|clean\s+-[a-zA-Z]*f)\b.*\brepo/",
        "Destructive git operation inside a repo/ submodule requires explicit confirmation.",
    ),
    (
        r"\bkubectl\b[^|;&]*\b(delete|drain|apply|patch|replace)\b",
        "Kubernetes cluster mutation requires explicit human confirmation.",
    ),
    (
        r"\b(aws\s+s3\s+rm\b[^|;&]*--recursive|gsutil\s+(-m\s+)?rm\s+-r|gcloud\b[^|;&]*\bdelete\b)",
        "Cloud resource or recursive storage deletion requires explicit human confirmation.",
    ),
    (
        r"\bdbt\b[^|;&]*--full-refresh\b",
        "dbt --full-refresh can rebuild large incremental warehouse tables; confirm first.",
    ),
]

CHAIN_METACHARS = re.compile(r"[;&|`><]|\$\(|\n")

SAFE_SINGLE_PREFIXES: tuple[str, ...] = (
    "git status",
    "git diff",
    "git log",
    "git show",
    "git branch",
    "git submodule status",
    "git ls-files",
    "git rev-parse",
    "uv run pytest",
    "uv run ruff",
    "uv run mypy",
    "uv run pyright",
    "uv tree",
    "pytest",
    "ruff check",
    "ruff format --check",
    "mypy",
    "pyright",
    "terraform fmt",
    "terraform validate",
    "terraform providers",
    "tofu fmt",
    "tofu validate",
    "tflint",
    "checkov",
    "trivy config",
    "npm test",
    "npm run lint",
    "npm run test",
    "npm run typecheck",
    "pnpm test",
    "pnpm lint",
    "pnpm typecheck",
    "npx tsc --noEmit",
    "npx eslint",
    "npx prettier --check",
    "npx vitest run",
    "dbt compile",
    "dbt parse",
    "dbt ls",
    "sqlfluff lint",
    "pre-commit run",
    "python3 scripts/validate_workspace.py",
    "agy plugin validate",
)


def emit(decision: str, reason: str = "") -> int:
    out: dict[str, str] = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out))
    return 0


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return emit("ask")

    args = ((payload.get("toolCall") or {}).get("args")) or {}
    cmd = (args.get("CommandLine") or "").strip()
    if not cmd:
        return emit("ask")

    for pattern, reason in DENY:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            return emit("deny", f"Blocked by .agents/hooks/guard_command.py: {reason}")

    for pattern, reason in FORCE_ASK:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            return emit("force_ask", reason)

    if not CHAIN_METACHARS.search(cmd):
        if any(cmd == p or cmd.startswith(p + " ") for p in SAFE_SINGLE_PREFIXES):
            return emit("allow")

    return emit("ask")


if __name__ == "__main__":
    sys.exit(main())
