---
name: iac-change
description: Safe workflow for Terraform/OpenTofu changes on AWS or GCP—covering design, module implementation, static & security checks, FinOps review, and human-approved plan risk summary. Never applies. Use for any infrastructure change or plan review.
---

# IaC change

Follow `.agents/rules/terraform.md`. Delegate module design/review depth to `iac-engineer`, security
checks to `security-auditor`, and cost impact to `finops-cost-reviewer`.

1. **Scope**: identify the repo (`repo/<name>`), target environment(s), and root module directory
   from `memory/repos/<name>/`. Confirm the target environment if ambiguous; treat `prod` as
   strictly read-only unless explicitly instructed.
2. **Design**: list resources to add, modify, move, or destroy; IAM and network exposure changes;
   and state/data-loss risks. For major architectural changes, consult `architect` or draft an ADR.
3. **Implement**: build composable modules with typed & validated variables, mandatory tags/labels,
   encryption at rest, least-privilege IAM, and `moved {}` blocks for refactors.
4. **Static & security checks** (sandbox-safe, no cloud credentials required):
   ```bash
   terraform fmt -recursive
   terraform -chdir=<dir> init -backend=false && terraform -chdir=<dir> validate
   tflint --chdir=<dir> --recursive
   checkov -d <dir> --quiet || trivy config <dir>
   ```
5. **Plan** (requires human approval + cloud/backend access):
   Run `terraform -chdir=<dir> plan -out=tfplan -lock-timeout=60s` and inspect
   `terraform -chdir=<dir> show -no-color tfplan` without printing sensitive outputs.
6. **Risk summary for human sign-off**:
   - Resource counts: **add / change / destroy / replace (`-/+`)**
   - **Stateful replacements** (databases, buckets, disks, KMS keys) → **STOP** and propose
     `moved {}`, `lifecycle`, or migration steps
   - IAM policy broadening, public access changes, security-group / firewall rule openings
   - Cost-relevant changes (instance tiers, NAT gateways, cross-AZ/region egress, managed clusters)
7. **Hand-off**: `apply` and `destroy` are hard-blocked by `.agents/hooks/guard_command.py`. Hand
   off the exact CI workflow or CLI command + checklist for human execution.
