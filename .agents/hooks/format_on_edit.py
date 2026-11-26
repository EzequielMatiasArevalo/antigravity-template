#!/usr/bin/env python3
"""Antigravity PostToolUse auto-formatter for `edit_file` and `write_file`.

Formats the touched file using the repo's pinned formatter when installed (ruff, terraform/tofu,
prettier/biome, sqlfluff). Always returns `{}` on stdout per Antigravity's PostToolUse contract
so formatting never blocks or fails a file edit.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]


def project_root(p: Path, markers: tuple[str, ...]) -> Path | None:
    for parent in [p.parent, *p.parents]:
        if any((parent / m).exists() for m in markers):
            return parent
    return None


def run_quiet(cmd: list[str], cwd: Path) -> None:
    try:
        subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=45)
    except (OSError, subprocess.TimeoutExpired):
        pass


def commands_for(path: Path) -> tuple[list[list[str]], Path]:
    ext = path.suffix.lower()
    if ext in {".py", ".pyi"}:
        root = project_root(path, ("pyproject.toml", "ruff.toml", ".ruff.toml")) or path.parent
        if shutil.which("ruff"):
            base = ["ruff"]
        elif shutil.which("uv") and (root / "pyproject.toml").exists():
            base = ["uv", "run", "--quiet", "ruff"]
        else:
            return [], root
        return [
            [*base, "check", "--fix", "--quiet", str(path)],
            [*base, "format", "--quiet", str(path)],
        ], root

    if ext in {".tf", ".tfvars"} or path.name.endswith(".tftest.hcl"):
        tool = shutil.which("terraform") or shutil.which("tofu")
        return ([[tool, "fmt", str(path)]] if tool else []), path.parent

    if ext in {
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        ".mjs",
        ".cjs",
        ".json",
        ".css",
        ".scss",
        ".md",
        ".yaml",
        ".yml",
        ".html",
        ".vue",
        ".svelte",
    }:
        root = project_root(path, ("package.json",))
        if not root:
            return [], path.parent
        biome = root / "node_modules" / ".bin" / "biome"
        prettier = root / "node_modules" / ".bin" / "prettier"
        if biome.exists() and ((root / "biome.json").exists() or (root / "biome.jsonc").exists()):
            return [[str(biome), "format", "--write", str(path)]], root
        if prettier.exists():
            return [[str(prettier), "--write", "--log-level", "warn", str(path)]], root
        return [], root

    if ext == ".sql":
        root = project_root(path, (".sqlfluff", "dbt_project.yml"))
        if root and (root / ".sqlfluff").exists() and shutil.which("sqlfluff"):
            return [["sqlfluff", "fix", "--force", "--quiet", str(path)]], root
        return [], path.parent

    return [], path.parent


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("{}")
        return 0

    args = ((payload.get("toolCall") or {}).get("args")) or {}
    fp = args.get("Path") or ""
    if fp:
        path = Path(fp)
        if not path.is_absolute():
            cwd = Path(payload.get("cwd") or DEFAULT_ROOT)
            path = cwd / path
        if path.exists():
            cmds, cwd = commands_for(path)
            for cmd in cmds:
                run_quiet(cmd, cwd)

    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
