from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from goldset.types import TaskDefinition
from goldset.utils import read_json, write_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    manifest = read_json(Path(args.manifest))
    root = Path(args.manifest).parent
    rows = []
    for entry in manifest.get("tasks", []):
        task = TaskDefinition.from_manifest_entry(root, entry)
        rows.append(
            {
                "task_id": task.task_id,
                "sample_id": "candidate_1",
                "files": {},
                "metadata": {
                    "attempt": 1,
                    "elapsed_seconds": 0.0,
                    "token_input": 0,
                    "token_output": 0,
                    "cost_usd": 0.0,
                    "churn_lines": 0,
                },
            }
        )
    write_jsonl(Path(args.output), rows)
    print(f"Wrote candidate template: {args.output}")


if __name__ == "__main__":
    main()
