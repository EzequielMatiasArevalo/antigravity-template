---
name: ml-experiment
description: Design, execute, and document a reproducible ML or forecasting experiment (baseline comparison, leakage-free splits, tracked params/data/seed/metrics, error analysis). Use for model training, feature experiments, hyperparameter tuning, or backtesting.
---

# ML experiment

Coordinate with `data-scientist` for experimental design/statistical evaluation and `ml-engineer`
for reproducible pipeline code.

1. **Hypothesis & decision**: state `"Changing <X> will improve <primary metric M> on <segment S> by
   >= <delta> without degrading <guardrail G>, because <mechanism>."`
2. **Experimental setup** (consult `memory/repos/<name>/`):
   - Dataset source + immutable **version** (table snapshot, partition date, DVC hash).
   - Split strategy: strictly time-aware / rolling-origin backtest folds for temporal & forecasting
     problems; entity-grouped splits where user/item leakage is possible.
   - Primary metric, guardrail metrics (latency, calibration, slice fairness), and **mandatory
     baseline** (naive, seasonal naive, heuristic, or current production model).
3. **Leakage audit**: confirm every feature is computable strictly at prediction timestamp `t` with
   zero target or post-event aggregation leakage.
4. **Configuration & determinism**: store hyperparameters in versioned config files (not hardcoded
   in scripts), seed all RNGs, and record the repository git commit SHA.
5. **Smoke run -> full run**: verify end-to-end on a tiny sample first, then execute the full run
   logging params, metrics, artifacts, dataset version, and commit SHA to the repo's tracker
   (MLflow, W&B, Vertex AI, or SageMaker Experiments).
6. **Evaluate**: report metric deltas vs baseline with confidence intervals or cross-fold variance,
   slice performance across key segments, and inspect top error/residual modes.
7. **Record**: write a concise experiment report (in the repo's `experiments/` folder or a
   conversation Markdown artifact) and save durable dataset/model gotchas via `remember`.

Never train on unapproved raw PII, and never overwrite production-aliased model registry versions.
