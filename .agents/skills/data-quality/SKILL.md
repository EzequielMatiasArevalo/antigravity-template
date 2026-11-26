---
name: data-quality
description: Define and implement automated data-quality contracts and assertions (dbt tests/contracts, Pandera, Great Expectations, Spark quarantine checks, SQL assertions) for a table, model, or pipeline. Use when adding pipelines, fixing data incidents, or hardening schemas.
---

# Data quality

Delegate implementation details to `data-engineer` when appropriate.

1. **Define the data contract**: exact grain & primary key, column data types, nullability,
   accepted categories/numeric bounds, foreign-key integrity, freshness SLA, and row-volume anomaly
   bounds.
2. **Use the repository's native validation layer**:
   - **dbt**: `unique`, `not_null`, `relationships`, `accepted_values`, `sources.yml` `freshness`,
     `dbt_utils` / `dbt_expectations` range & volume checks, and `contract: { enforced: true }` on
     public marts.
   - **Python / Pandas / Polars**: `pandera` DataFrameModels (or Great Expectations) enforced at
     ingestion and feature-store boundaries.
   - **Spark / PySpark**: explicit `StructType` reads + key/null/count assertions routing bad rows
     to a dead-letter / quarantine partition rather than silently corrupting marts.
3. **Calibrate severity**: `error` halts downstream consumers before bad data propagates; `warn`
   notifies owners for soft drift.
4. **Test the checks**: verify failure behavior against tiny synthetic fixtures containing null keys,
   duplicate keys, out-of-range values, and stale timestamps.
5. **Execute scoped verification**: run `dbt build --select <model>` or `pytest` on the validation
   step and report real pass/fail output.
6. **Runbook**: document triage steps and save non-obvious source quirks with `remember`.
