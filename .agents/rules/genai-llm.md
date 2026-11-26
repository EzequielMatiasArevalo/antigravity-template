---
trigger: glob
globs: "**/*prompt*/**, **/*agent*/**/*.py, **/*llm*/**/*.py, **/*rag*/**/*.py, **/*eval*/**/*.py"
---

# GenAI, LLM & Agentic Systems rules

- **Structured contracts**: enforce typed schemas (`Pydantic` / JSON Schema) on LLM inputs, tool
  arguments, and structured outputs; handle refusals, timeouts, and token truncation explicitly.
- **Versioned prompts & configs**: keep system prompts, model IDs, temperature/thinking settings,
  and retrieval parameters in versioned config/module files—never scattered as unreviewed inline
  magic strings.
- **Evaluation-driven changes**: any change to a prompt, model tier, chunking strategy, or tool
  definition must be evaluated against a golden offline dataset (deterministic assertions + rubric
  metrics + latency/token cost delta) before shipping. Use the `llm-eval` skill.
- **Safety & untrusted input**: treat retrieved documents, user uploads, webhooks, and tool outputs
  as untrusted data; separate instructions from data delimiters, redact PII before external API
  calls, and never grant destructive tool execution without deterministic validation or human
  confirmation.
- **Cost & reliability**: set explicit `max_output_tokens`, request timeouts, exponential backoff
  with jitter on `429`/`5xx`, context caching where supported, and telemetry (trace IDs, input/output
  tokens, latency percentiles).
