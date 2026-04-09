from __future__ import annotations

from pathlib import Path
from typing import Any

from .utils import read_json, write_json


def _delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return b - a


def compare_summaries(baseline_path: Path, candidate_path: Path, output_path: Path | None = None) -> dict[str, Any]:
    base = read_json(baseline_path)
    cand = read_json(candidate_path)

    result = {
        "baseline": str(baseline_path),
        "candidate": str(candidate_path),
        "delta": {
            "correctness": {
                "resolved_rate": _delta(base["correctness"]["resolved_rate"], cand["correctness"]["resolved_rate"]),
                "pass@1": _delta(base["correctness"]["pass@1"], cand["correctness"]["pass@1"]),
            },
            "robustness": {
                "robust_rate": _delta(base["robustness"]["robust_rate"], cand["robustness"]["robust_rate"]),
                "flake_rate_on_resolved": _delta(
                    base["robustness"]["flake_rate_on_resolved"],
                    cand["robustness"]["flake_rate_on_resolved"],
                ),
            },
            "efficiency": {
                "mean_seconds_to_success": _delta(
                    base["efficiency"]["mean_seconds_to_success"],
                    cand["efficiency"]["mean_seconds_to_success"],
                ),
                "mean_cost_usd_per_solved_task": _delta(
                    base["efficiency"]["mean_cost_usd_per_solved_task"],
                    cand["efficiency"]["mean_cost_usd_per_solved_task"],
                ),
            },
            "output_quality": {
                "regression_count": _delta(
                    float(base["output_quality"]["regression_count"]),
                    float(cand["output_quality"]["regression_count"]),
                ),
                "syntax_violations_total": _delta(
                    float(base["output_quality"]["syntax_violations_total"]),
                    float(cand["output_quality"]["syntax_violations_total"]),
                ),
            },
        },
    }

    if output_path:
        write_json(output_path, result)
    return result

