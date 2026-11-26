#!/usr/bin/env python3
"""Antigravity PreToolUse guard for `read_file`, `edit_file`, and `write_file`.

- Blocks BOTH reading and writing secrets, Terraform state, private keys, and cloud credentials.
- Blocks writing git internals (`.git/*`) and generated dependency lockfiles (regenerate via CLI).
- Allows normal operations inside workspace roots; prompts (`ask`) outside workspace roots.
"""
from __future__ import annotations

import fnmatch
import json
import os
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]

SECRET_OR_STATE_PATTERNS: list[tuple[str, str]] = [
    ("*/.env", "Secrets file (.env)"),
    ("*/.env.*", "Secrets file (.env.*; use .env.example for templates)"),
    ("*.tfstate", "Terraform state file"),
    ("*.tfstate.*", "Terraform state backup/lock file"),
    ("*.pem", "Private key / certificate material"),
    ("*.key", "Private key material"),
    ("*/id_rsa*", "SSH key material"),
    ("*/id_ed25519*", "SSH key material"),
    ("*credentials*.json", "Credentials file"),
    ("*service-account*.json", "Cloud service-account key file"),
    ("*/.aws/credentials", "AWS credentials file"),
    ("*/.config/gcloud/*", "GCP gcloud credentials/config"),
]

WRITE_ONLY_PROTECTED: list[tuple[str, str]] = [
    ("*/.git/*", "Git internals must not be edited directly"),
    ("*/uv.lock", "Lockfile: regenerate with `uv lock`"),
    ("*/poetry.lock", "Lockfile: regenerate with `poetry lock`"),
    ("*/pdm.lock", "Lockfile: regenerate with `pdm lock`"),
    ("*/package-lock.json", "Lockfile: regenerate with `npm install`"),
    ("*/pnpm-lock.yaml", "Lockfile: regenerate with `pnpm install`"),
    ("*/yarn.lock", "Lockfile: regenerate with `yarn install`"),
    ("*/bun.lock", "Lockfile: regenerate with `bun install`"),
    ("*/bun.lockb", "Lockfile: regenerate with `bun install`"),
    ("*/.terraform.lock.hcl", "Lockfile: regenerate with `terraform init -upgrade`"),
]

ALLOW_ENV_SUFFIXES = (".env.example", ".env.sample", ".env.template")


def emit(decision: str, reason: str = "") -> int:
    out: dict[str, str] = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out))
    return 0


def inside_any(target: Path, roots: list[Path]) -> bool:
    for r in roots:
        try:
            target.relative_to(r)
            return True
        except ValueError:
            continue
    return False


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return emit("ask")

    tc = payload.get("toolCall") or {}
    tool_name = (tc.get("name") or "").lower()
    args = tc.get("args") or {}
    raw_path = args.get("Path") or ""
    if not raw_path:
        return emit("ask")

    cwd = Path(payload.get("cwd") or DEFAULT_ROOT)
    resolved = Path(os.path.expanduser(raw_path))
    if not resolved.is_absolute():
        resolved = (cwd / resolved).resolve()
    else:
        resolved = Path(os.path.normpath(str(resolved)))
    norm = "/" + str(resolved).lstrip("/")

    if not norm.endswith(ALLOW_ENV_SUFFIXES):
        for pattern, reason in SECRET_OR_STATE_PATTERNS:
            if fnmatch.fnmatch(norm, pattern):
                return emit(
                    "deny",
                    f"Blocked by .agents/hooks/protect_files.py ({tool_name}): {reason}: {raw_path}",
                )

    if tool_name in {"edit_file", "write_file"}:
        for pattern, reason in WRITE_ONLY_PROTECTED:
            if fnmatch.fnmatch(norm, pattern):
                return emit(
                    "deny",
                    f"Blocked by .agents/hooks/protect_files.py ({tool_name}): {reason}: {raw_path}",
                )

    roots = [Path(wp).resolve() for wp in (payload.get("workspacePaths") or []) if wp]
    if not roots:
        roots = [DEFAULT_ROOT.resolve()]
    art_dir = payload.get("artifactDirectoryPath")
    if art_dir:
        roots.append(Path(art_dir).resolve())

    if inside_any(resolved, roots):
        return emit("allow")
    return emit("ask", f"File operation targets path outside workspace roots: {raw_path}")


if __name__ == "__main__":
    sys.exit(main())
