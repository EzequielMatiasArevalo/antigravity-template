---
name: eda
description: Structured exploratory data analysis of a dataset, table, or query—profiling schema quality, distributions, temporal dynamics, relationships, and leakage risks with reproducible code and optional interactive Antigravity visualizations. Use when exploring or profiling data.
---

# Exploratory data analysis (EDA)

Delegate statistical depth to `data-scientist` when needed.

1. **Question & grain**: clarify what decision, pipeline, or model this informs, and define the exact
   entity grain (what one row represents).
2. **Safe bounded loading**: sample or push aggregations down to the warehouse first (always run a
   dry-run cost estimate such as `bq query --dry_run` on large BigQuery tables). Prefer `duckdb` or
   `polars` for local Parquet/CSV files. Mask or aggregate PII—never print raw PII into chat.
3. **Data hygiene profile**: row/column counts, inferred vs expected types, null rates, duplicate
   primary keys, cardinality, min/quantiles/max, impossible values, and category drift.
4. **Distributions & balance**: numeric skewness/outliers, top-k + long-tail categoricals, target
   distribution/imbalance.
5. **Temporal structure** (when timestamped): date range, missing intervals, weekly/annual
   seasonality, trend shifts, structural breaks, and late-arriving records.
6. **Relationships & leakage**: target associations, key segment breakdowns, and suspiciously
   predictive or post-outcome columns.
7. **Deliverables**:
   - A clean script or top-to-bottom notebook reproducing every number.
   - Optionally, in Antigravity 2.0 / IDE, render a compact interactive HTML summary widget
     (following the `generative_ui` skill) when interactive filtering or distribution comparison
     helps the user inspect slices.
   - 5–10 prioritized findings, each pairing **evidence → implication → concrete next action**
     (data-quality rule, feature candidate, modeling split rule, or domain question).
