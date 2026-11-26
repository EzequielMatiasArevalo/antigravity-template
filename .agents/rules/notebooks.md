---
trigger: glob
globs: "**/*.ipynb, **/notebooks/**"
---

# Notebook rules (Data Science / ML)

- Notebooks are for **exploration, diagnostics, and communication**, not production pipelines.
  Any function or transform reused twice moves into a tested module under `src/` and is imported.
- Top markdown/code cell: objective, data sources (with snapshot/partition date or version),
  environment (`uv run jupyter ...`), and explicit random seeds.
- Must execute cleanly top-to-bottom on a fresh kernel without hidden state.
- Strip large outputs before committing; never commit raw data samples containing PII or secrets.
- Follow `nbstripout` or `jupytext` pairing (`.py:percent`) when configured in the repo so git
  diffs stay readable.
- Every chart needs a descriptive title, labeled axes with units, and a one-line takeaway in
  markdown (or deliver interactive exploration as an Antigravity HTML artifact when helpful).
