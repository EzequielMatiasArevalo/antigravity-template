#!/usr/bin/env python3
"""Antigravity SessionStart hook: inject a concise snapshot of cloned repos and memory state."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]


def sh(cwd: Path, *args: str) -> str:
    try:
        return subprocess.run(
            args, cwd=cwd, capture_output=True, text=True, timeout=10
        ).stdout.rstrip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def resolve_root(payload: dict) -> Path:
    for wp in payload.get("workspacePaths") or []:
        cand = Path(wp)
        if (cand / "AGENTS.md").exists() or (cand / ".agents").is_dir():
            return cand
    return DEFAULT_ROOT


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}

    root = resolve_root(payload)
    lines = ["## Workspace snapshot (from .agents/hooks/session_start.py)"]
    registry = root / "memory" / "repos.json"
    repos: list[dict] = []
    if registry.exists():
        try:
            repos = json.loads(registry.read_text(encoding="utf-8")).get("repos", [])
        except json.JSONDecodeError:
            lines.append("- WARNING: `memory/repos.json` is not valid JSON.")

    status: dict[str, str] = {}
    for line in sh(root, "git", "submodule", "status").splitlines():
        if not line.strip():
            continue
        flag, rest = line[:1], line[1:].split()
        if len(rest) >= 2:
            status[rest[1]] = {
                " ": "ok",
                "+": "pointer-changed",
                "-": "not-initialized",
                "U": "conflict",
            }.get(flag, flag)

    if not repos and not status:
        lines.append("- No repos cloned yet. Use `/clone-repo <git-url>` to onboard one.")

    for r in repos:
        rname = r["name"]
        rpath = r.get("path", f"repo/{rname}")
        mem = root / "memory" / "repos" / rname / "MEMORY.md"
        head_mem = r.get("head_at_memory", "")
        cur_head = sh(root / rpath, "git", "rev-parse", "--short", "HEAD") if (root / rpath).is_dir() else ""
        stale_note = ""
        if mem.exists() and head_mem and cur_head and head_mem != cur_head:
            stale_note = f" (HEAD `{cur_head}` != memory `{head_mem}`; consider `/refresh-repo-memory {rname}`)"
        mem_state = f"yes{stale_note}" if mem.exists() else f"MISSING (run `/refresh-repo-memory {rname}`)"
        lines.append(
            f"- **{rname}** ({', '.join(r.get('stack', [])) or 'unknown stack'}) "
            f"`{rpath}`: submodule `{status.get(rpath, 'missing')}`, "
            f"memory {mem_state}, subagent `repo-{rname}-expert`"
        )

    orphan = sorted(set(status) - {r.get("path", f"repo/{r['name']}") for r in repos})
    for p in orphan:
        lines.append(f"- `{p}` is a submodule without memory. Run `/refresh-repo-memory {Path(p).name}`.")
    if status and any(v == "not-initialized" for v in status.values()):
        lines.append("- Uninitialized submodules detected: run `git submodule update --init --recursive`.")

    print(
        json.dumps(
            {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": "\n".join(lines),
                        }
                    }
                ]
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
