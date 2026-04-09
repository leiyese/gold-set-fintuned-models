import argparse
from runner import apply_changes

def build_parser():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    return p

def run(paths: dict[str, str], argv=None):
    args = build_parser().parse_args(argv or [])
    return apply_changes(paths, dry_run=args.dry_run)
