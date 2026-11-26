---
trigger: glob
globs: "**/*.tf, **/*.tfvars, **/*.hcl, **/terragrunt.hcl"
---

# Terraform / OpenTofu rules (AWS, GCP, cloud-agnostic)

- **Workflow**: `fmt -recursive` → `init -backend=false` + `validate` → `tflint` → security scan
  (`checkov -d .` or `trivy config .`) → `plan` (human-approved). **Never run `apply`, `destroy`,
  `state rm/mv/push`, or `import` without explicit human instruction.** Hooks hard-block
  `apply`/`destroy`.
- **Structure**: reusable modules in `modules/<name>` with `variables.tf`, `outputs.tf`,
  `versions.tf`, and `README.md`; environments (`envs/dev|stg|prod`) compose modules without
  duplicating resource logic.
- **Versions & lockfiles**: pin `required_version` and provider constraints (`~>` minor) in
  `versions.tf`; commit `.terraform.lock.hcl` (updated via `init -upgrade`, never hand-edited).
- **State**: remote backend with locking (S3 + `use_lockfile`/DynamoDB, or GCS). Never commit or
  read `*.tfstate*` into agent context.
- **Variables & secrets**: typed variables with `description` and `validation` blocks where
  meaningful; mark secrets `sensitive = true` and source from AWS Secrets Manager / GCP Secret
  Manager—never commit plaintext secrets in `*.tfvars`.
- **Naming & FinOps tags/labels**: consistent `<org>-<env>-<component>`; mandatory tags (AWS
  `default_tags`) / labels (GCP) for `owner`, `env`, `cost-center`, and `managed-by=terraform`.
- **Security defaults**: encryption at rest (KMS/CMEK), public access blocked (S3 Block Public
  Access, GCS uniform bucket-level access + public access prevention), least-privilege IAM (no
  `*:*`, no GCP primitive roles `roles/owner|editor`), OIDC / Workload Identity Federation over
  static keys, no `0.0.0.0/0` ingress outside explicit public load balancers.
- **Stateful replacements**: any `-/+` replacement on stateful resources (RDS/Cloud SQL, buckets,
  disks, KMS keys) must be highlighted prominently with mitigation (`moved {}`, `lifecycle`,
  `prevent_destroy`). Prefer `for_each` over `count`.
