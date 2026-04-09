from __future__ import annotations

import math
from statistics import mean, median
from typing import Any

from .types import SampleOutcome


def estimate_pass_at_k(n: int, c: int, k: int) -> float | None:
    if n < k:
        return None
    if n - c < k:
        return 1.0
    prod = 1.0
    for i in range(n - c + 1, n + 1):
        prod *= 1.0 - (k / float(i))
    return 1.0 - prod


def _first_success_index(outcomes: list[SampleOutcome]) -> int | None:
    for idx, outcome in enumerate(outcomes):
        if outcome.hidden_pass:
            return idx
    return None


def aggregate_task(task_id: str, tier: str, outcomes: list[SampleOutcome], ks: list[int]) -> dict[str, Any]:
    n = len(outcomes)
    c = sum(1 for x in outcomes if x.hidden_pass)
    first = outcomes[0] if outcomes else None
    first_success_idx = _first_success_index(outcomes)
    pass_k = {f"pass@{k}": estimate_pass_at_k(n, c, k) for k in ks}

    elapsed_to_success = None
    attempts_to_success = None
    tokens_to_success = None
    cost_to_success = None
    if first_success_idx is not None:
        winner = outcomes[first_success_idx]
        elapsed_to_success = winner.elapsed_seconds
        attempts_to_success = first_success_idx + 1
        tokens_to_success = winner.telemetry.get("token_input", 0) + winner.telemetry.get(
            "token_output", 0
        )
        cost_to_success = winner.telemetry.get("cost_usd")

    rework_churn = 0
    if first_success_idx is not None and first_success_idx + 1 < len(outcomes):
        for followup in outcomes[first_success_idx + 1 :]:
            rework_churn += int(followup.telemetry.get("churn_lines", 0) or 0)

    return {
        "task_id": task_id,
        "tier": tier,
        "samples_evaluated": n,
        "resolved": c > 0,
        "first_sample_pass": bool(first.hidden_pass) if first else False,
        "public_first_sample_pass": bool(first.public_pass) if first else False,
        "regression": bool(first.public_pass and not first.hidden_pass) if first else False,
        "robust": any(x.stress_pass for x in outcomes if x.stress_pass is not None),
        "flaky": any(x.flaky for x in outcomes if x.hidden_pass),
        "timeouts": sum(1 for x in outcomes if x.timed_out),
        "syntax_violations": sum(x.syntax_errors for x in outcomes),
        "lint_violations": sum(1 for x in outcomes if x.lint_failed),
        "type_violations": sum(1 for x in outcomes if x.typecheck_failed),
        "hidden_pass_count": c,
        "pass_k": pass_k,
        "elapsed_to_success_seconds": elapsed_to_success,
        "attempts_to_success": attempts_to_success,
        "tokens_to_success": tokens_to_success,
        "cost_usd_to_success": cost_to_success,
        "rework_churn_lines_after_first_pass": rework_churn,
    }


def summarize(
    task_rows: list[dict[str, Any]],
    ks: list[int],
    metadata: dict[str, Any] | None = None,
    product_impact: dict[str, Any] | None = None,
) -> dict[str, Any]:
    metadata = metadata or {}
    total = len(task_rows)
    resolved_rows = [r for r in task_rows if r["resolved"]]
    first_pass_rows = [r for r in task_rows if r["first_sample_pass"]]
    robust_rows = [r for r in task_rows if r["robust"]]
    flaky_rows = [r for r in task_rows if r["flaky"]]
    regressions = [r for r in task_rows if r["regression"]]

    pass_k_summary: dict[str, float | None] = {}
    for k in ks:
        vals = [r["pass_k"].get(f"pass@{k}") for r in task_rows]
        vals = [v for v in vals if v is not None]
        pass_k_summary[f"pass@{k}"] = mean(vals) if vals else None

    elapsed_vals = [r["elapsed_to_success_seconds"] for r in resolved_rows if r["elapsed_to_success_seconds"] is not None]
    attempts_vals = [r["attempts_to_success"] for r in resolved_rows if r["attempts_to_success"] is not None]
    token_vals = [r["tokens_to_success"] for r in resolved_rows if r["tokens_to_success"] is not None]
    cost_vals = [r["cost_usd_to_success"] for r in resolved_rows if isinstance(r["cost_usd_to_success"], (int, float))]
    rework_vals = [r["rework_churn_lines_after_first_pass"] for r in task_rows]

    by_tier: dict[str, dict[str, Any]] = {}
    for tier in sorted({r["tier"] for r in task_rows}):
        rows = [r for r in task_rows if r["tier"] == tier]
        by_tier[tier] = {
            "tasks": len(rows),
            "resolved_rate": (sum(1 for r in rows if r["resolved"]) / len(rows)) if rows else 0.0,
            "pass@1": (sum(1 for r in rows if r["first_sample_pass"]) / len(rows)) if rows else 0.0,
            "robust_rate": (sum(1 for r in rows if r["robust"]) / len(rows)) if rows else 0.0,
        }

    summary = {
        "metadata": metadata,
        "task_count": total,
        "correctness": {
            "resolved_rate": (len(resolved_rows) / total) if total else 0.0,
            "pass@1": (len(first_pass_rows) / total) if total else 0.0,
            "pass@k": pass_k_summary,
        },
        "robustness": {
            "robust_rate": (len(robust_rows) / total) if total else 0.0,
            "flake_rate_on_resolved": (len(flaky_rows) / len(resolved_rows)) if resolved_rows else 0.0,
        },
        "efficiency": {
            "mean_seconds_to_success": mean(elapsed_vals) if elapsed_vals else None,
            "median_attempts_to_success": median(attempts_vals) if attempts_vals else None,
            "mean_tokens_per_solved_task": mean(token_vals) if token_vals else None,
            "mean_cost_usd_per_solved_task": mean(cost_vals) if cost_vals else None,
        },
        "output_quality": {
            "regression_count": len(regressions),
            "syntax_violations_total": sum(r["syntax_violations"] for r in task_rows),
            "lint_violations_total": sum(r["lint_violations"] for r in task_rows),
            "type_violations_total": sum(r["type_violations"] for r in task_rows),
            "mean_rework_churn_lines_after_first_pass": mean(rework_vals) if rework_vals else 0.0,
        },
        "by_tier": by_tier,
    }
    if product_impact:
        summary["product_impact"] = product_impact
    return summary

