from parser import count_errors

def error_ratio(path: str) -> float:
    with open(path, "r", encoding="utf-8") as f:
        total = sum(1 for _ in f)
    if total == 0:
        return 0.0
    return count_errors(path) / total
