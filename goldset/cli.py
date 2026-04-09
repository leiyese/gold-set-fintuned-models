from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

from .comparison import compare_summaries
from .runner import build_reference_submissions, evaluate_run
from .telemetry import compute_product_metrics


def _cmd_run(args: argparse.Namespace) -> int:
    summary = evaluate_run(
        manifest_path=Path(args.manifest),
        submissions_path=Path(args.submissions),
        config_path=Path(args.config) if args.config else None,
        output_root=Path(args.output_root) if args.output_root else None,
    )
    print(json.dumps(summary, indent=2))
    return 0


def _cmd_self_check(args: argparse.Namespace) -> int:
    manifest = Path(args.manifest)
    with tempfile.TemporaryDirectory(prefix="goldset_ref_") as td:
        submission_path = Path(td) / "reference_submissions.jsonl"
        build_reference_submissions(manifest, submission_path)
        summary = evaluate_run(
            manifest_path=manifest,
            submissions_path=submission_path,
            config_path=Path(args.config) if args.config else None,
            output_root=Path(args.output_root) if args.output_root else None,
        )
        resolved = summary["correctness"]["resolved_rate"]
        print(json.dumps(summary, indent=2))
        if resolved < 1.0:
            print("Self-check failed: reference solutions did not resolve all tasks.", file=sys.stderr)
            return 2
    return 0


def _cmd_compare(args: argparse.Namespace) -> int:
    result = compare_summaries(
        baseline_path=Path(args.baseline),
        candidate_path=Path(args.candidate),
        output_path=Path(args.output) if args.output else None,
    )
    print(json.dumps(result, indent=2))
    return 0


def _cmd_telemetry(args: argparse.Namespace) -> int:
    result = compute_product_metrics(Path(args.events))
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gold Set benchmark harness CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Evaluate submissions against the Gold Set.")
    p_run.add_argument("--manifest", required=True)
    p_run.add_argument("--submissions", required=True)
    p_run.add_argument("--config")
    p_run.add_argument("--output-root", default="reports")
    p_run.set_defaults(func=_cmd_run)

    p_self = sub.add_parser("self-check", help="Run reference solutions through the harness.")
    p_self.add_argument("--manifest", required=True)
    p_self.add_argument("--config")
    p_self.add_argument("--output-root", default="reports")
    p_self.set_defaults(func=_cmd_self_check)

    p_cmp = sub.add_parser("compare", help="Compare baseline and candidate summary files.")
    p_cmp.add_argument("--baseline", required=True)
    p_cmp.add_argument("--candidate", required=True)
    p_cmp.add_argument("--output")
    p_cmp.set_defaults(func=_cmd_compare)

    p_tel = sub.add_parser("telemetry", help="Compute product-impact metrics from event logs.")
    p_tel.add_argument("--events", required=True)
    p_tel.set_defaults(func=_cmd_telemetry)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
