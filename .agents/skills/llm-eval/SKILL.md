---
name: llm-eval
description: Design, run, and analyze reproducible evaluations for GenAI, LLM, RAG, or agentic workflows—combining golden & adversarial datasets, deterministic schema/assertion graders, calibrated rubric judges, and latency/token-cost benchmarks. Use before changing prompts, models, retrieval, or agent tools.
---

# GenAI / LLM / Agent Evaluation

Coordinate with `ai-agent-engineer` for harness code and `data-scientist` for metric analysis. Follow
`.agents/rules/genai-llm.md`.

1. **Define the evaluation contract**:
   - Task boundary (prompt/agent/RAG step under test), target deployment constraints (p95 latency
     budget, cost per 1k calls), and failure severity.
2. **Curate a stratified dataset** (versioned JSONL/Parquet, zero real PII):
   - **Golden core** (20–100 representative cases)
   - **Edge & boundary cases** (ambiguous queries, missing context, long inputs, multilingual/unicode)
   - **Adversarial & safety cases** (indirect prompt injection in retrieved docs, jailbreak strings,
     unauthorized tool-call attempts)
3. **Build layered graders** (prefer deterministic checks wherever possible):
   - **Tier 1 — Deterministic**: JSON Schema / Pydantic validity, citation presence & span match,
     forbidden-string / PII leak checks, expected tool-call sequence.
   - **Tier 2 — Reference / Retrieval**: Recall@k, MRR, exact/fuzzy field match against ground truth.
   - **Tier 3 — Calibrated LLM Rubric** (only for open-ended quality/faithfulness): binary or 1–5
     rubric with explicit pass criteria, validated on a small human-labeled slice.
4. **Compare candidate vs baseline**:
   Log prompt/config hash, model ID, git commit, pass rates per slice, p50/p95 latency, and
   input/output token counts.
5. **Inspect failures & prevent regressions**:
   Categorize failure modes before tweaking prompts; promote fast deterministic assertions into CI
   (`pytest`) and record durable findings via `remember`.
