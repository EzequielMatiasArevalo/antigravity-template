---
trigger: glob
globs: "**/*.sql, **/dbt_project.yml, **/models/**/*.yml, **/models/**/*.yaml"
---

# SQL / dbt rules

- **dbt layering**: `staging` (1:1 with sources, rename/cast/light clean only) → `intermediate` →
  `marts` (business entities & metrics). Declare all raw tables in `sources.yml` with `freshness`.
- **Contracts & tests**: document every model in YAML; test primary keys (`unique` + `not_null`)
  and foreign keys (`relationships`); enforce model contracts (`contract: { enforced: true }`) on
  public marts. Use `dbt_utils` / `dbt_expectations` where installed.
- **SQL style**: follow `.sqlfluff` if present (otherwise lowercase keywords, trailing commas or
  repo convention); CTEs over nested subqueries; explicit column lists (no `SELECT *` outside
  staging source-import CTEs); always qualify columns in multi-table joins.
- **Execution scope**: run `dbt build --select <model>+` or `state:modified+`; never run
  `--full-refresh` against production incremental models without explicit human approval.
- **Incrementals**: always specify `unique_key`, `incremental_strategy`, and `on_schema_change`;
  account for late-arriving partitions with a lookback window.
- **Warehouse FinOps**: filter on partition/cluster keys (BigQuery `_PARTITIONTIME`/partition
  column, Snowflake clustering, Athena partitions); dry-run (`bq query --dry_run`) to estimate
  bytes scanned before running ad-hoc queries on large tables.
- **No destructive DDL/DML**: never execute `DROP` or `TRUNCATE` directly; write reversible
  migration scripts for human review.
