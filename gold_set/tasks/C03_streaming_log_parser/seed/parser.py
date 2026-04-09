def count_errors(path: str) -> int:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()  # BUG: loads full file
    return sum(1 for line in text.splitlines() if "ERROR" in line)
