---
trigger: glob
globs: "**/*spark*/**/*.py, **/jobs/**/*.py, **/pipelines/**/*.py"
---

# Spark / PySpark rules

- Use the DataFrame API / Spark SQL rather than RDDs or row-by-row Python UDFs; if custom Python
  vectorization is unavoidable, use Arrow-backed `pandas_udf` with explicit return schemas.
- Define explicit `StructType` schemas on all production reads (never rely on `inferSchema=True`
  in production pipelines).
- Never call `.collect()` or `.toPandas()` on unbounded DataFrames; aggregate, sample, or apply
  explicit `.limit(N)` first.
- Partition writes by low-cardinality query predicates (e.g., date); compact or coalesce to avoid
  small-file explosions; `broadcast()` verified small dimension tables; inspect key skew on joins.
- Make every job idempotent (dynamic partition overwrite or Delta/Iceberg `MERGE`), parameterized
  by logical run date, and unit-testable locally with a lightweight `SparkSession` (`local[2]`).
