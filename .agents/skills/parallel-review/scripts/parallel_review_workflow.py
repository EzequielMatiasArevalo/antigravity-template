# ruff: noqa: F704, F821
"""Antigravity dynamic `run_workflow` script for concurrent multi-specialist diff review.

Invoked via the `run_workflow` tool by the `parallel-review` skill:
  Args = {
    "repo_path": "repo/<name>" | ".",
    "base_ref": "origin/main" | "",
    "include_iac": bool,
    "include_finops": bool,
  }
"""
import json

repo_path = (args or {}).get("repo_path", ".")
base_ref = (args or {}).get("base_ref", "")
include_iac = bool((args or {}).get("include_iac", False))
include_finops = bool((args or {}).get("include_finops", False))

diff_hint = (
    f"`git -C {repo_path} diff --merge-base {base_ref}`"
    if base_ref
    else f"`git -C {repo_path} diff HEAD` (and `git -C {repo_path} status --short`)"
)

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "reviewer": {"type": "string"},
        "verdict": {"type": "string", "enum": ["pass", "warn", "block"]},
        "blocking": {"type": "array", "items": {"type": "string"}},
        "should_fix": {"type": "array", "items": {"type": "string"}},
        "nits": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["reviewer", "verdict", "blocking", "should_fix", "nits", "summary"],
}

specs = [
    {
        "role": f"Code review ({repo_path})",
        "type_name": "code-reviewer",
        "prompt": (
            f"Review changes in `{repo_path}` using {diff_hint}. Read repo memory under "
            f"`memory/repos/` if applicable. Do not edit files. Return structured findings."
        ),
    },
    {
        "role": f"Security audit ({repo_path})",
        "type_name": "security-auditor",
        "prompt": (
            f"Audit changes in `{repo_path}` using {diff_hint} for secrets, injection, AuthN/AuthZ, "
            f"supply-chain, ML/LLM, and cloud/IaC risks. Read-only. Never echo secret values."
        ),
    },
    {
        "role": f"Test coverage check ({repo_path})",
        "type_name": "test-engineer",
        "prompt": (
            f"Inspect changes in `{repo_path}` using {diff_hint} in read-only mode (do not edit "
            f"files). Identify missing unit/regression/edge-case tests and flaky patterns."
        ),
    },
]

if include_iac:
    specs.append(
        {
            "role": f"IaC review ({repo_path})",
            "type_name": "iac-engineer",
            "prompt": (
                f"Review Terraform/OpenTofu/IaC changes in `{repo_path}` using {diff_hint} in "
                f"read-only mode. Flag stateful replacements, IAM/network exposure, and module hygiene."
            ),
        }
    )

if include_finops:
    specs.append(
        {
            "role": f"FinOps cost review ({repo_path})",
            "type_name": "finops-cost-reviewer",
            "prompt": (
                f"Review `{repo_path}` changes using {diff_hint} for cloud, warehouse query, Spark, "
                f"GPU, or LLM token cost traps. Read-only."
            ),
        }
    )

phase("Parallel Specialist Reviews")
results = await parallel(
    specs,
    lambda s: agent(
        s["prompt"],
        schema=REVIEW_SCHEMA,
        role=s["role"],
        type_name=s["type_name"],
        workspace="inherit",
    ),
)

for r in results:
    log(f"[{r['reviewer']}] verdict={r['verdict']} blocking={len(r['blocking'])}: {r['summary']}")

print(json.dumps({"repo_path": repo_path, "reviews": results}, indent=2))
