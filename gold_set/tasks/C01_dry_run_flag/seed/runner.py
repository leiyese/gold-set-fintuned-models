def apply_changes(path_to_content: dict[str, str], dry_run: bool = False):
    written = 0
    for path, content in path_to_content.items():
        # BUG: dry_run ignored
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        written += 1
    return {"written": written, "dry_run": dry_run}
