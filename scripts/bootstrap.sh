#!/usr/bin/env bash
# First-time setup after cloning this Antigravity meta-workspace.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT"

echo "==> Initializing submodules"
if [[ -f .gitmodules ]]; then
  git submodule update --init --recursive
else
  echo "  (no .gitmodules yet)"
fi

echo "==> Making hook, skill, and workspace scripts executable"
chmod +x .agents/hooks/*.py .agents/skills/*/scripts/* scripts/*.sh scripts/*.py 2>/dev/null || true

echo "==> Checking tools"
for t in agy git python3 uv ruff terraform tofu tflint checkov trivy node pnpm dbt sqlfluff pre-commit; do
  if command -v "$t" >/dev/null 2>&1; then
    printf '  ok       %s\n' "$t"
  else
    printf '  missing  %s\n' "$t"
  fi
done

python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' \
  || { echo "ERROR: python3 >= 3.11 is required by hooks and scripts (tomllib)"; exit 1; }

echo "==> Validating Antigravity workspace customizations"
python3 scripts/validate_workspace.py

if command -v agy >/dev/null 2>&1; then
  echo "==> Validating workspace-agents plugin (--strict)"
  agy plugin validate .agents/plugins/workspace-agents --strict
  echo "==> Validating workspace-mcp plugin"
  agy plugin validate .agents/plugins/workspace-mcp
fi

if command -v pre-commit >/dev/null 2>&1 && [[ -d .git ]]; then
  echo "==> Installing pre-commit hooks"
  pre-commit install
fi

echo "==> Registered repos"
python3 - <<'EOF'
import json, pathlib
reg = json.loads(pathlib.Path("memory/repos.json").read_text())["repos"]
print("\n".join(f"  - {r['name']:20} {r['path']}  [{', '.join(r['stack'])}]" for r in reg) or "  (none yet; use /clone-repo <url>)")
EOF

echo "Done. Start Antigravity CLI with: agy (or open this folder in Antigravity IDE / Antigravity 2.0)"
