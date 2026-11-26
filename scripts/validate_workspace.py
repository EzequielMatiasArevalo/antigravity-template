#!/usr/bin/env python3
"""Validate Antigravity workspace rules, skills, subagents, plugins, hooks, and memory registry.

Stdlib-only (Python >= 3.11). Run from anywhere inside the workspace:
  python3 scripts/validate_workspace.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RULE_MAX_BYTES = 24_000
VALID_TRIGGERS = {"always_on", "glob", "model_decision", "manual"}
VALID_AGENT_TOOLS = {
    "read_file",
    "edit_file",
    "write_file",
    "run_command",
    "manage_task",
    "search_web",
}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    raw = text[4:end]
    body = text[end + 5 :]
    meta: dict[str, str] = {}
    current_key: str | None = None
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")) and ":" in line:
            k, v = line.split(":", 1)
            current_key = k.strip()
            meta[current_key] = v.strip().strip('"').strip("'")
        elif current_key and line.startswith((" ", "\t")):
            meta[current_key] = (meta[current_key] + " " + line.strip()).strip()
    return meta, body


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors: list[str] = []
    warnings: list[str] = []

    def err(msg: str) -> None:
        errors.append(msg)

    def warn(msg: str) -> None:
        warnings.append(msg)

    # 1. Root AGENTS.md check
    agents_md = root / "AGENTS.md"
    if not agents_md.exists():
        err("Missing root AGENTS.md")
    elif agents_md.stat().st_size > RULE_MAX_BYTES:
        err(f"AGENTS.md exceeds {RULE_MAX_BYTES} bytes ({agents_md.stat().st_size})")

    # 2. Rules (.agents/rules/*.md)
    rules_dir = root / ".agents" / "rules"
    rule_files = sorted(rules_dir.glob("*.md")) if rules_dir.is_dir() else []
    for rf in rule_files:
        size = rf.stat().st_size
        if size > RULE_MAX_BYTES:
            err(f"{rf.relative_to(root)}: {size} bytes exceeds {RULE_MAX_BYTES} cap")
        parsed = parse_frontmatter(rf.read_text(encoding="utf-8"))
        if not parsed:
            err(f"{rf.relative_to(root)}: missing YAML frontmatter")
            continue
        meta, _ = parsed
        trig = meta.get("trigger", "")
        if trig not in VALID_TRIGGERS:
            err(f"{rf.relative_to(root)}: invalid trigger {trig!r} (expected {sorted(VALID_TRIGGERS)})")
        if trig == "glob":
            globs = meta.get("globs", "")
            if not globs:
                err(f"{rf.relative_to(root)}: trigger 'glob' requires 'globs'")
            elif "{" in globs or "}" in globs:
                err(f"{rf.relative_to(root)}: expand brace patterns in globs ({globs!r})")
        if trig == "model_decision" and not meta.get("description"):
            err(f"{rf.relative_to(root)}: trigger 'model_decision' requires 'description'")

    # 3. Skills (.agents/skills/*/SKILL.md)
    skills_dir = root / ".agents" / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    for sd in skill_dirs:
        sm = sd / "SKILL.md"
        if not sm.exists():
            err(f"{sd.relative_to(root)}: missing SKILL.md")
            continue
        parsed = parse_frontmatter(sm.read_text(encoding="utf-8"))
        if not parsed:
            err(f"{sm.relative_to(root)}: missing YAML frontmatter")
            continue
        meta, _ = parsed
        if meta.get("name") != sd.name:
            err(f"{sm.relative_to(root)}: frontmatter name {meta.get('name')!r} != folder {sd.name!r}")
        if not meta.get("description"):
            err(f"{sm.relative_to(root)}: missing non-empty description")

    # 4. Hooks (.agents/hooks.json)
    hooks_json = root / ".agents" / "hooks.json"
    if not hooks_json.exists():
        err("Missing .agents/hooks.json")
    else:
        try:
            hdata = json.loads(hooks_json.read_text(encoding="utf-8"))
            for hname, hcfg in hdata.items():
                if not isinstance(hcfg, dict):
                    err(f".agents/hooks.json[{hname}]: must be an object")
                    continue
                for ev in ("PreToolUse", "PostToolUse"):
                    for grp in hcfg.get(ev, []):
                        if "matcher" not in grp or "hooks" not in grp:
                            err(f".agents/hooks.json[{hname}.{ev}]: missing matcher or hooks")
                        for h in grp.get("hooks", []):
                            cmd = h.get("command", "")
                            m = re.search(r"\./hooks/[\w.-]+\.py", cmd)
                            if m and not (root / ".agents" / m.group(0)).exists():
                                err(f".agents/hooks.json[{hname}.{ev}]: missing script {m.group(0)}")
                for ev in ("SessionStart", "PreInvocation", "PostInvocation", "Stop"):
                    for h in hcfg.get(ev, []):
                        cmd = h.get("command", "")
                        m = re.search(r"\./hooks/[\w.-]+\.py", cmd)
                        if m and not (root / ".agents" / m.group(0)).exists():
                            err(f".agents/hooks.json[{hname}.{ev}]: missing script {m.group(0)}")
        except json.JSONDecodeError as exc:
            err(f".agents/hooks.json: invalid JSON: {exc}")

    # 5. Plugins & Subagents (.agents/plugins/*)
    plugins_dir = root / ".agents" / "plugins"
    agent_count = 0
    if plugins_dir.is_dir():
        for pd in sorted(p for p in plugins_dir.iterdir() if p.is_dir()):
            pj = pd / "plugin.json"
            if not pj.exists():
                err(f"{pd.relative_to(root)}: missing plugin.json")
                continue
            try:
                pdata = json.loads(pj.read_text(encoding="utf-8"))
                logo = pdata.get("logo")
                if logo and not (pd / logo).exists():
                    err(f"{pj.relative_to(root)}: logo {logo!r} does not exist")
            except json.JSONDecodeError as exc:
                err(f"{pj.relative_to(root)}: invalid JSON: {exc}")

            mcp_cfg = pd / "mcp_config.json"
            if mcp_cfg.exists():
                try:
                    mdata = json.loads(mcp_cfg.read_text(encoding="utf-8"))
                    if "mcpServers" not in mdata or not isinstance(mdata["mcpServers"], dict):
                        err(f"{mcp_cfg.relative_to(root)}: top-level 'mcpServers' object required")
                except json.JSONDecodeError as exc:
                    err(f"{mcp_cfg.relative_to(root)}: invalid JSON: {exc}")

            agents_sub = pd / "agents"
            if agents_sub.is_dir():
                for af in sorted(agents_sub.glob("*.md")):
                    agent_count += 1
                    parsed = parse_frontmatter(af.read_text(encoding="utf-8"))
                    if not parsed:
                        err(f"{af.relative_to(root)}: missing YAML frontmatter")
                        continue
                    meta, _ = parsed
                    if meta.get("name") != af.stem:
                        err(f"{af.relative_to(root)}: name {meta.get('name')!r} != stem {af.stem!r}")
                    if not meta.get("description"):
                        err(f"{af.relative_to(root)}: missing description")
                    if meta.get("subagent") != "true":
                        warn(f"{af.relative_to(root)}: expected subagent: true")
                    raw_tools = meta.get("tools", "").strip("[]")
                    tools = [t.strip() for t in raw_tools.split(",") if t.strip()]
                    if not tools:
                        err(f"{af.relative_to(root)}: explicit tools list required")
                    unknown = set(tools) - VALID_AGENT_TOOLS
                    if unknown:
                        err(f"{af.relative_to(root)}: unknown tools {sorted(unknown)}")

    # 6. Memory registry check
    reg_file = root / "memory" / "repos.json"
    if not reg_file.exists():
        err("Missing memory/repos.json")
    else:
        try:
            reg = json.loads(reg_file.read_text(encoding="utf-8"))
            for r in reg.get("repos", []):
                rname = r.get("name", "")
                if not (root / "memory" / "repos" / rname / "MEMORY.md").exists():
                    warn(f"memory/repos.json[{rname}]: missing memory/repos/{rname}/MEMORY.md")
        except json.JSONDecodeError as exc:
            err(f"memory/repos.json: invalid JSON: {exc}")

    # 7. Smoke-test hooks on synthetic payloads
    guard_cmd = root / ".agents" / "hooks" / "guard_command.py"
    if guard_cmd.exists():
        res = subprocess.run(
            [sys.executable, str(guard_cmd)],
            input=json.dumps(
                {
                    "hookEventName": "PreToolUse",
                    "toolCall": {"id": "t1", "name": "run_command", "args": {"CommandLine": "terraform apply"}},
                }
            ),
            capture_output=True,
            text=True,
            timeout=5,
        )
        try:
            out = json.loads(res.stdout or "{}")
            if out.get("decision") != "deny":
                err(f"guard_command.py failed to deny 'terraform apply' (got {out!r})")
        except json.JSONDecodeError:
            err(f"guard_command.py emitted invalid JSON: {res.stdout!r}")

    protect = root / ".agents" / "hooks" / "protect_files.py"
    if protect.exists():
        res = subprocess.run(
            [sys.executable, str(protect)],
            input=json.dumps(
                {
                    "hookEventName": "PreToolUse",
                    "workspacePaths": [str(root)],
                    "toolCall": {"id": "t2", "name": "read_file", "args": {"Path": str(root / ".env")}},
                }
            ),
            capture_output=True,
            text=True,
            timeout=5,
        )
        try:
            out = json.loads(res.stdout or "{}")
            if out.get("decision") != "deny":
                err(f"protect_files.py failed to deny reading .env (got {out!r})")
        except json.JSONDecodeError:
            err(f"protect_files.py emitted invalid JSON: {res.stdout!r}")

    summary = (
        f"Validated Antigravity workspace: {len(rule_files)} rules, {len(skill_dirs)} skills, "
        f"{agent_count} subagents, {len(warnings)} warning(s), {len(errors)} error(s)."
    )
    print(summary)
    for w in warnings:
        print(f"  WARN:  {w}")
    for e in errors:
        print(f"  ERROR: {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
