---
name: security-audit
description: Run a comprehensive read-only security, secret, dependency, container, ML/LLM, and IaC audit on a repo/ submodule or the entire workspace, producing a severity-ranked remediation report. Use before major releases, onboarding untrusted code, or periodic security reviews.
---

# Security & Supply-Chain Audit

Target: `repo/<name>` or the full workspace. Strictly read-only; never print secret values.

1. **Automated scanners** (run whichever tools are installed locally inside the sandbox):
   - Secrets: `gitleaks detect --source <target> --no-banner --redact`
   - Python deps: `uv run pip-audit` or `pip-audit` (when Python project present)
   - Node deps: `<pm> audit --prod` (when lockfile present, if network/offline advisories available)
   - IaC / Containers / CI: `checkov -d <target> --quiet` or `trivy config <target>`
2. **Deep code & architecture review**:
   Delegate to `security-auditor` via `invoke_subagent` (or fan out per package via `run_workflow`
   on large monorepos) covering:
   - AuthN/AuthZ boundaries, IDOR, session/token handling
   - SQL, shell, template, SSRF, path traversal, and unsafe deserialization (`pickle`/`yaml.load`)
   - Cloud IAM least privilege, OIDC vs static keys, encryption, public storage/network ingress
   - GenAI/ML risks: prompt injection over untrusted inputs, unvalidated tool execution, PII in logs
3. **Deliverable**:
   For extensive multi-component audits, write a structured Markdown report in the conversation
   artifact directory summarizing:
   - **Executive Risk Posture** & coverage (tools run vs skipped)
   - **Findings Table** (`Severity | Category | Location | Exploit Scenario | Remediation`)
   - **Quick Wins (< 1 hour)** vs **Structural Hardening**
