---
trigger: glob
globs: "**/Dockerfile, **/Dockerfile.*, **/compose*.yml, **/compose*.yaml, **/docker-compose*.yml, **/.github/workflows/*.yml, **/.github/workflows/*.yaml, **/.gitlab-ci.yml, **/cloudbuild.yaml"
---

# Containers & CI/CD rules

- **Dockerfiles**: use multi-stage builds; pin base image versions/digests (never `:latest`);
  install dependencies from lockfiles in a cached layer before copying source; run the runtime
  container as a non-root `USER`; maintain a strict `.dockerignore` excluding `.git`, `.env*`,
  `.venv`, `node_modules`, and credentials.
- **No secrets in layers**: never pass secrets via `ARG` or `ENV` at build time; use BuildKit
  secret mounts (`--mount=type=secret`) and runtime secret injection.
- **CI/CD security**: declare minimal `permissions:` (`contents: read` by default in GitHub
  Actions); pin third-party actions to full commit SHAs or verified tags; authenticate to AWS/GCP
  via OIDC / Workload Identity Federation rather than long-lived static keys.
- **Pipeline design**: fast fail order (`lint` + `typecheck` + `secret-scan` → `unit-tests` →
  `integration/build` → `plan/deploy`); gate production deployments and `terraform apply` behind
  protected environments and human approval.
