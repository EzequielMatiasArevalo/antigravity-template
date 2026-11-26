# workspace-mcp

Optional team-shared MCP servers for this Antigravity workspace (adapted from `.mcp.json.example`).

## Why a disabled-by-default plugin?

In Google Antigravity, MCP servers are loaded from `~/.gemini/config/mcp_config.json` (global) or
from `plugins/<name>/mcp_config.json` (scoped). Shipping team MCP servers inside a workspace plugin
with `"disabled": true` keeps your prompt lean until you need those tools, and lets any developer
enable or disable the bundle live in **Skills & Customizations** (`customization://workspace-mcp`
or `agy plugin enable workspace-mcp`) without committing machine-local edits.

## Adding authenticated or remote Streamable HTTP MCP servers

- Never hard-code tokens or API keys in `mcp_config.json`.
- For remote servers, use Streamable HTTP (`"url": "https://.../mcp"`). For legacy SSE-only
  endpoints, bridge via `"command": "npx", "args": ["-y", "mcp-remote", "https://.../sse"]`.
- When referencing a secret placeholder `${MY_TOKEN}` in `headers` or `args`, declare it in the
  server's `variables` array (`[{"name": "MY_TOKEN", "title": "...", "description": "..."}]`) so
  each developer enters their credential securely in the Antigravity UI.
