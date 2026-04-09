from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from goldset.runner import build_reference_submissions


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    out = build_reference_submissions(Path(args.manifest), Path(args.output))
    print(f"Wrote reference submissions: {out}")


if __name__ == "__main__":
    main()
