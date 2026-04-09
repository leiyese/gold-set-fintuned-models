from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]
TASKS_ROOT = ROOT / "gold_set" / "tasks"
MANIFEST_PATH = ROOT / "gold_set" / "manifest.json"


def _w(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(content).lstrip("\n"), encoding="utf-8")


def build_tasks() -> list[dict]:
    return [
        {
            "task_id": "A01",
            "dir": "A01_slugify",
            "tier": "A",
            "type": "function",
            "title": "Slugify text to URL-safe ASCII form",
            "difficulty": "easy",
            "prompt": """
            Implement `slugify(text: str) -> str`.

            Requirements:
            - Lowercase all letters.
            - Keep only ASCII letters and digits as-is.
            - Treat every non-ASCII-letter/digit character as a separator.
            - Collapse repeated separators into a single `-`.
            - Trim leading/trailing `-`.
            - Return empty string if no ASCII alphanumeric characters remain.
            """,
            "seed_files": {
                "solution.py": """
                def slugify(text: str) -> str:
                    raise NotImplementedError("implement me")
                """,
            },
            "reference_files": {
                "solution.py": """
                import re

                def slugify(text: str) -> str:
                    chars = []
                    for ch in text.lower():
                        if ("a" <= ch <= "z") or ("0" <= ch <= "9"):
                            chars.append(ch)
                        else:
                            chars.append("-")
                    slug = "".join(chars)
                    slug = re.sub(r"-+", "-", slug).strip("-")
                    return slug
                """,
            },
            "tests_public": """
            from solution import slugify

            assert slugify("Hello, World!") == "hello-world"
            assert slugify("  multiple---separators___here ") == "multiple-separators-here"
            assert slugify("A B C") == "a-b-c"
            """,
            "tests_hidden": """
            from solution import slugify

            assert slugify("___") == ""
            assert slugify("Café au lait") == "caf-au-lait"
            assert slugify("----abc----") == "abc"
            assert slugify("Version 2.0.1") == "version-2-0-1"
            """,
            "tests_stress": """
            from solution import slugify

            inputs = [
                "x",
                "___a___b___",
                "A__B__C__D",
                "你好 hello *** world 123",
                "-----",
            ]
            for text in inputs:
                out = slugify(text)
                assert "--" not in out
                assert out == out.strip("-")
                for ch in out:
                    assert ch == "-" or ch.isdigit() or ("a" <= ch <= "z")
            """,
        },
        {
            "task_id": "A02",
            "dir": "A02_merge_ranges",
            "tier": "A",
            "type": "function",
            "title": "Merge integer ranges with adjacency",
            "difficulty": "easy",
            "prompt": """
            Implement `merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]`.

            Requirements:
            - Input ranges can be unsorted.
            - Merge overlaps and adjacency (e.g., (1,3) and (4,5) should merge).
            - Return sorted, non-overlapping ranges.
            - Raise ValueError if any range has start > end.
            """,
            "seed_files": {
                "solution.py": """
                def merge_ranges(ranges):
                    raise NotImplementedError("implement me")
                """,
            },
            "reference_files": {
                "solution.py": """
                def merge_ranges(ranges):
                    if not ranges:
                        return []
                    normalized = []
                    for start, end in ranges:
                        if start > end:
                            raise ValueError("invalid range")
                        normalized.append((start, end))
                    normalized.sort()
                    out = [normalized[0]]
                    for start, end in normalized[1:]:
                        cur_start, cur_end = out[-1]
                        if start <= cur_end + 1:
                            out[-1] = (cur_start, max(cur_end, end))
                        else:
                            out.append((start, end))
                    return out
                """,
            },
            "tests_public": """
            from solution import merge_ranges

            assert merge_ranges([(5, 7), (1, 2), (2, 4)]) == [(1, 7)]
            assert merge_ranges([(1, 1), (3, 3)]) == [(1, 1), (3, 3)]
            """,
            "tests_hidden": """
            from solution import merge_ranges

            assert merge_ranges([]) == []
            assert merge_ranges([(1, 3), (5, 8), (4, 4)]) == [(1, 8)]
            assert merge_ranges([(10, 12), (1, 2), (3, 3), (8, 9)]) == [(1, 3), (8, 12)]

            try:
                merge_ranges([(3, 1)])
                raise AssertionError("Expected ValueError")
            except ValueError:
                pass
            """,
            "tests_stress": """
            from solution import merge_ranges

            data = [(i, i) for i in range(100)]
            merged = merge_ranges(data)
            assert merged == [(0, 99)]
            """,
        },
        {
            "task_id": "A03",
            "dir": "A03_rolling_window_mean",
            "tier": "A",
            "type": "function",
            "title": "Compute rolling window means",
            "difficulty": "medium",
            "prompt": """
            Implement `rolling_window_mean(values: list[float], window: int) -> list[float]`.

            Requirements:
            - Return mean for every contiguous full window.
            - Raise ValueError when window <= 0 or window > len(values).
            - Preserve floating precision (standard float division).
            """,
            "seed_files": {
                "solution.py": """
                def rolling_window_mean(values, window):
                    raise NotImplementedError("implement me")
                """,
            },
            "reference_files": {
                "solution.py": """
                def rolling_window_mean(values, window):
                    if window <= 0 or window > len(values):
                        raise ValueError("invalid window")
                    out = []
                    running = sum(values[:window])
                    out.append(running / window)
                    for i in range(window, len(values)):
                        running += values[i] - values[i - window]
                        out.append(running / window)
                    return out
                """,
            },
            "tests_public": """
            from solution import rolling_window_mean

            assert rolling_window_mean([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]
            assert rolling_window_mean([5, 5, 5], 3) == [5.0]
            """,
            "tests_hidden": """
            from solution import rolling_window_mean

            result = rolling_window_mean([1.0, 2.0, 10.0, 2.0], 3)
            assert result == [13.0 / 3.0, 14.0 / 3.0]

            for bad in [0, -1, 5]:
                try:
                    rolling_window_mean([1, 2, 3], bad)
                    raise AssertionError("Expected ValueError")
                except ValueError:
                    pass
            """,
            "tests_stress": """
            from solution import rolling_window_mean

            values = [float(i) for i in range(1000)]
            out = rolling_window_mean(values, 50)
            assert len(out) == 951
            assert abs(out[0] - 24.5) < 1e-9
            assert abs(out[-1] - 974.5) < 1e-9
            """,
        },
        {
            "task_id": "A04",
            "dir": "A04_semver_compare",
            "tier": "A",
            "type": "function",
            "title": "Compare semantic versions",
            "difficulty": "medium",
            "prompt": """
            Implement `semver_compare(a: str, b: str) -> int`.

            Return:
            - -1 if a < b
            -  0 if a == b
            -  1 if a > b

            Rules:
            - Support MAJOR.MINOR.PATCH and optional pre-release (e.g. 1.2.3-alpha.1).
            - Ignore build metadata after `+`.
            - A release version has higher precedence than its pre-release.
            - For pre-release identifiers:
              - compare dot-separated identifiers left-to-right
              - numeric identifiers compare numerically
              - numeric identifiers have lower precedence than non-numeric
              - if all equal so far, shorter identifier list has lower precedence
            """,
            "seed_files": {
                "solution.py": """
                def semver_compare(a: str, b: str) -> int:
                    raise NotImplementedError("implement me")
                """,
            },
            "reference_files": {
                "solution.py": """
                def _parse(v: str):
                    v = v.split("+", 1)[0]
                    if "-" in v:
                        core, pre = v.split("-", 1)
                        pre_parts = pre.split(".")
                    else:
                        core = v
                        pre_parts = []
                    major, minor, patch = [int(x) for x in core.split(".")]
                    return (major, minor, patch), pre_parts

                def _cmp_pre(a_parts, b_parts):
                    if not a_parts and not b_parts:
                        return 0
                    if not a_parts:
                        return 1
                    if not b_parts:
                        return -1
                    for a, b in zip(a_parts, b_parts):
                        a_is_num = a.isdigit()
                        b_is_num = b.isdigit()
                        if a_is_num and b_is_num:
                            ai, bi = int(a), int(b)
                            if ai < bi:
                                return -1
                            if ai > bi:
                                return 1
                        elif a_is_num and not b_is_num:
                            return -1
                        elif not a_is_num and b_is_num:
                            return 1
                        else:
                            if a < b:
                                return -1
                            if a > b:
                                return 1
                    if len(a_parts) < len(b_parts):
                        return -1
                    if len(a_parts) > len(b_parts):
                        return 1
                    return 0

                def semver_compare(a: str, b: str) -> int:
                    a_core, a_pre = _parse(a)
                    b_core, b_pre = _parse(b)
                    if a_core < b_core:
                        return -1
                    if a_core > b_core:
                        return 1
                    return _cmp_pre(a_pre, b_pre)
                """,
            },
            "tests_public": """
            from solution import semver_compare

            assert semver_compare("1.0.0", "1.0.0-alpha") == 1
            assert semver_compare("1.2.3", "1.10.0") == -1
            assert semver_compare("2.0.0", "2.0.0") == 0
            """,
            "tests_hidden": """
            from solution import semver_compare

            assert semver_compare("1.0.0-alpha.1", "1.0.0-alpha.beta") == -1
            assert semver_compare("1.0.0-alpha.2", "1.0.0-alpha.10") == -1
            assert semver_compare("1.0.0+build.1", "1.0.0+build.2") == 0
            assert semver_compare("1.0.0-rc.1", "1.0.0") == -1
            """,
            "tests_stress": """
            from solution import semver_compare

            pairs = [
                ("1.0.0-alpha", "1.0.0-alpha.1", -1),
                ("1.0.0-beta", "1.0.0-beta.2", -1),
                ("1.0.0-rc.1", "1.0.0-rc.1", 0),
                ("3.2.1", "3.2.0", 1),
            ]
            for a, b, exp in pairs:
                assert semver_compare(a, b) == exp
            """,
        },
        {
            "task_id": "B01",
            "dir": "B01_invoice_rounding",
            "tier": "B",
            "type": "repo_patch",
            "title": "Fix Decimal rounding in invoicing",
            "difficulty": "medium",
            "prompt": """
            Fix the invoice math bugs:
            - Rounding should happen at the final line level, not per unit.
            - Tax should use ROUND_HALF_UP.
            - Keep all monetary operations in Decimal.
            """,
            "seed_files": {
                "pricing.py": """
                from decimal import Decimal, ROUND_HALF_UP

                def line_total(unit_price: str, qty: int, discount_pct: int) -> Decimal:
                    price = Decimal(unit_price)
                    discounted = price * (Decimal(100 - discount_pct) / Decimal(100))
                    # BUG: this rounds per unit before multiplication
                    return discounted.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * qty
                """,
                "invoice.py": """
                from decimal import Decimal
                from pricing import line_total

                def invoice_total(lines, tax_pct: int) -> Decimal:
                    subtotal = sum(
                        line_total(item["unit_price"], item["qty"], item["discount_pct"])
                        for item in lines
                    )
                    # BUG: default quantize rounding is bankers rounding
                    tax = (subtotal * Decimal(tax_pct) / Decimal(100)).quantize(Decimal("0.01"))
                    return subtotal + tax
                """,
            },
            "reference_files": {
                "pricing.py": """
                from decimal import Decimal, ROUND_HALF_UP

                def line_total(unit_price: str, qty: int, discount_pct: int) -> Decimal:
                    price = Decimal(unit_price)
                    discounted = price * (Decimal(100 - discount_pct) / Decimal(100))
                    total = discounted * Decimal(qty)
                    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                """,
                "invoice.py": """
                from decimal import Decimal, ROUND_HALF_UP
                from pricing import line_total

                def invoice_total(lines, tax_pct: int) -> Decimal:
                    subtotal = sum(
                        (
                            line_total(item["unit_price"], item["qty"], item["discount_pct"])
                            for item in lines
                        ),
                        Decimal("0.00"),
                    )
                    tax = (subtotal * Decimal(tax_pct) / Decimal(100)).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    )
                    return subtotal + tax
                """,
            },
            "tests_public": """
            from decimal import Decimal
            from invoice import invoice_total

            lines = [{"unit_price": "1.00", "qty": 3, "discount_pct": 0}]
            assert invoice_total(lines, 10) == Decimal("3.30")
            """,
            "tests_hidden": """
            from decimal import Decimal
            from pricing import line_total
            from invoice import invoice_total

            assert line_total("0.335", 3, 0) == Decimal("1.01")
            lines = [
                {"unit_price": "2.99", "qty": 2, "discount_pct": 10},
                {"unit_price": "0.335", "qty": 3, "discount_pct": 0},
            ]
            assert invoice_total(lines, 7) == Decimal("6.84")
            """,
            "tests_stress": """
            from decimal import Decimal
            from invoice import invoice_total

            lines = [{"unit_price": "0.01", "qty": 1000, "discount_pct": 0}]
            total = invoice_total(lines, 5)
            assert total == Decimal("10.50")
            """,
        },
        {
            "task_id": "B02",
            "dir": "B02_retry_backoff",
            "tier": "B",
            "type": "repo_patch",
            "title": "Fix retry semantics and capped backoff",
            "difficulty": "medium",
            "prompt": """
            Fix `request_with_retry`:
            - Retry only `TransientError`.
            - `attempts` must be >= 1.
            - Exponential backoff must be capped at `max_delay`.
            - Preserve final exception behavior.
            """,
            "seed_files": {
                "client.py": """
                import time

                class TransientError(Exception):
                    pass

                class PermanentError(Exception):
                    pass

                def request_with_retry(send, attempts=3, base_delay=0.1, max_delay=1.0, sleep=time.sleep):
                    delay = base_delay
                    for i in range(attempts):
                        try:
                            return send()
                        except Exception:
                            if i == attempts - 1:
                                raise
                            sleep(delay)
                            delay *= 2
                """,
            },
            "reference_files": {
                "client.py": """
                import time

                class TransientError(Exception):
                    pass

                class PermanentError(Exception):
                    pass

                def request_with_retry(send, attempts=3, base_delay=0.1, max_delay=1.0, sleep=time.sleep):
                    if attempts < 1:
                        raise ValueError("attempts must be >= 1")
                    delay = base_delay
                    for i in range(attempts):
                        try:
                            return send()
                        except TransientError:
                            if i == attempts - 1:
                                raise
                            sleep(min(delay, max_delay))
                            delay *= 2
                """,
            },
            "tests_public": """
            from client import request_with_retry, TransientError, PermanentError

            sleeps = []
            state = {"n": 0}
            def send():
                state["n"] += 1
                if state["n"] == 1:
                    raise TransientError("temp")
                return "ok"
            assert request_with_retry(send, attempts=3, base_delay=0.1, sleep=sleeps.append) == "ok"
            assert sleeps == [0.1]

            def bad():
                raise PermanentError("perm")
            try:
                request_with_retry(bad, attempts=3, sleep=sleeps.append)
                raise AssertionError("Expected PermanentError")
            except PermanentError:
                pass
            """,
            "tests_hidden": """
            from client import request_with_retry, TransientError

            sleeps = []
            state = {"n": 0}
            def send():
                state["n"] += 1
                raise TransientError("again")
            try:
                request_with_retry(send, attempts=4, base_delay=0.5, max_delay=0.6, sleep=sleeps.append)
                raise AssertionError("Expected TransientError")
            except TransientError:
                pass
            assert sleeps == [0.5, 0.6, 0.6]

            try:
                request_with_retry(lambda: "x", attempts=0)
                raise AssertionError("Expected ValueError")
            except ValueError:
                pass
            """,
            "tests_stress": """
            from client import request_with_retry, TransientError

            sleeps = []
            state = {"n": 0}
            def send():
                state["n"] += 1
                if state["n"] < 8:
                    raise TransientError("flaky")
                return 42
            assert request_with_retry(send, attempts=8, base_delay=0.01, max_delay=0.02, sleep=sleeps.append) == 42
            assert max(sleeps) <= 0.02
            """,
        },
        {
            "task_id": "B03",
            "dir": "B03_lru_cache",
            "tier": "B",
            "type": "repo_patch",
            "title": "Implement true LRU cache behavior",
            "difficulty": "hard",
            "prompt": """
            Fix cache behavior:
            - Enforce capacity with LRU eviction.
            - `get` should refresh recency.
            - Updating existing keys should refresh recency.
            """,
            "seed_files": {
                "cache.py": """
                class LRUCache:
                    def __init__(self, capacity: int):
                        self.capacity = capacity
                        self.store = {}

                    def get(self, key):
                        return self.store.get(key)

                    def put(self, key, value):
                        self.store[key] = value
                """,
                "service.py": """
                from cache import LRUCache

                _cache = LRUCache(capacity=2)

                def fetch(key, loader):
                    value = _cache.get(key)
                    if value is not None:
                        return value
                    value = loader(key)
                    _cache.put(key, value)
                    return value
                """,
            },
            "reference_files": {
                "cache.py": """
                from collections import OrderedDict

                class LRUCache:
                    def __init__(self, capacity: int):
                        if capacity < 1:
                            raise ValueError("capacity must be >= 1")
                        self.capacity = capacity
                        self.store = OrderedDict()

                    def get(self, key):
                        if key not in self.store:
                            return None
                        value = self.store.pop(key)
                        self.store[key] = value
                        return value

                    def put(self, key, value):
                        if key in self.store:
                            self.store.pop(key)
                        elif len(self.store) >= self.capacity:
                            self.store.popitem(last=False)
                        self.store[key] = value
                """,
                "service.py": """
                from cache import LRUCache

                _cache = LRUCache(capacity=2)

                def fetch(key, loader):
                    value = _cache.get(key)
                    if value is not None:
                        return value
                    value = loader(key)
                    _cache.put(key, value)
                    return value
                """,
            },
            "tests_public": """
            from cache import LRUCache

            c = LRUCache(2)
            c.put("a", 1)
            c.put("b", 2)
            assert c.get("a") == 1
            c.put("c", 3)
            assert c.get("b") is None
            """,
            "tests_hidden": """
            from cache import LRUCache

            c = LRUCache(2)
            c.put("x", 1)
            c.put("y", 2)
            assert c.get("x") == 1  # refresh x
            c.put("z", 3)          # should evict y
            assert c.get("y") is None
            assert c.get("x") == 1
            assert c.get("z") == 3

            c.put("x", 9)          # update existing and refresh recency
            c.put("q", 4)          # should evict z
            assert c.get("z") is None
            assert c.get("x") == 9
            """,
            "tests_stress": """
            from cache import LRUCache

            c = LRUCache(3)
            for i in range(100):
                c.put(i, i)
            # only last 3 should survive in some order but retrievable
            assert c.get(99) == 99
            assert c.get(98) == 98
            assert c.get(97) == 97
            """,
        },
        {
            "task_id": "C01",
            "dir": "C01_dry_run_flag",
            "tier": "C",
            "type": "cli_agent",
            "title": "Honor --dry-run in file mutation runner",
            "difficulty": "medium",
            "prompt": """
            CLI-agent style task:
            - Search call chain from CLI arguments to writer.
            - Ensure `--dry-run` prevents writes and returns clear metadata.
            - Keep default behavior unchanged when dry_run=False.
            """,
            "seed_files": {
                "runner.py": """
                def apply_changes(path_to_content: dict[str, str], dry_run: bool = False):
                    written = 0
                    for path, content in path_to_content.items():
                        # BUG: dry_run ignored
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(content)
                        written += 1
                    return {"written": written, "dry_run": dry_run}
                """,
                "cli.py": """
                import argparse
                from runner import apply_changes

                def build_parser():
                    p = argparse.ArgumentParser()
                    p.add_argument("--dry-run", action="store_true")
                    return p

                def run(paths: dict[str, str], argv=None):
                    args = build_parser().parse_args(argv or [])
                    return apply_changes(paths, dry_run=args.dry_run)
                """,
            },
            "reference_files": {
                "runner.py": """
                def apply_changes(path_to_content: dict[str, str], dry_run: bool = False):
                    written = 0
                    for path, content in path_to_content.items():
                        if dry_run:
                            continue
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(content)
                        written += 1
                    return {"written": written, "dry_run": dry_run, "requested": len(path_to_content)}
                """,
                "cli.py": """
                import argparse
                from runner import apply_changes

                def build_parser():
                    p = argparse.ArgumentParser()
                    p.add_argument("--dry-run", action="store_true")
                    return p

                def run(paths: dict[str, str], argv=None):
                    args = build_parser().parse_args(argv or [])
                    return apply_changes(paths, dry_run=args.dry_run)
                """,
            },
            "tests_public": """
            import tempfile
            from pathlib import Path
            from cli import run

            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "a.txt"
                result = run({str(p): "x"}, ["--dry-run"])
                assert result["dry_run"] is True
                assert not p.exists()
            """,
            "tests_hidden": """
            import tempfile
            from pathlib import Path
            from cli import run

            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "a.txt"
                out = run({str(p): "hello"}, [])
                assert p.read_text(encoding="utf-8") == "hello"
                assert out["written"] == 1

            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "b.txt"
                out = run({str(p): "world"}, ["--dry-run"])
                assert not p.exists()
                assert out["written"] == 0
            """,
            "tests_stress": """
            import tempfile
            from pathlib import Path
            from cli import run

            with tempfile.TemporaryDirectory() as td:
                payload = {str(Path(td) / f"{i}.txt"): str(i) for i in range(200)}
                out = run(payload, ["--dry-run"])
                assert out["written"] == 0
                assert all(not Path(p).exists() for p in payload)
            """,
        },
        {
            "task_id": "C02",
            "dir": "C02_deterministic_allocator",
            "tier": "C",
            "type": "cli_agent",
            "title": "Make shard allocation deterministic and duplicate-safe",
            "difficulty": "hard",
            "prompt": """
            CLI-agent style task:
            - Fix allocator nondeterminism and accidental shard deduplication.
            - Preserve duplicate shard IDs.
            - Deterministic tie-breaker: lowest load, then lexical worker name.
            - Return each worker shard list sorted for stable output.
            """,
            "seed_files": {
                "allocator.py": """
                def allocate(shards, workers):
                    buckets = {w: [] for w in workers}
                    load = {w: 0 for w in workers}
                    for shard in set(shards):  # BUG: deduplicates and randomizes
                        target = min(load, key=load.get)  # BUG: unstable tie-break
                        buckets[target].append(shard)
                        load[target] += 1
                    return buckets
                """,
            },
            "reference_files": {
                "allocator.py": """
                def allocate(shards, workers):
                    buckets = {w: [] for w in workers}
                    load = {w: 0 for w in workers}
                    for shard in sorted(shards):
                        target = sorted(workers, key=lambda w: (load[w], w))[0]
                        buckets[target].append(shard)
                        load[target] += 1
                    for worker in buckets:
                        buckets[worker].sort()
                    return buckets
                """,
            },
            "tests_public": """
            from allocator import allocate

            out = allocate([3, 1, 2], ["w2", "w1"])
            assert out == {"w2": [2], "w1": [1, 3]} or out == {"w1": [1, 3], "w2": [2]}
            """,
            "tests_hidden": """
            from allocator import allocate

            workers = ["b", "a"]
            shards = [2, 2, 1, 3]
            out1 = allocate(shards, workers)
            out2 = allocate(shards, workers)
            assert out1 == out2
            assigned = sorted(out1["a"] + out1["b"])
            assert assigned == [1, 2, 2, 3]  # duplicates preserved
            """,
            "tests_stress": """
            from allocator import allocate

            workers = [f"w{i}" for i in range(5)]
            shards = list(range(1000))
            out = allocate(shards, workers)
            total = sum(len(v) for v in out.values())
            assert total == 1000
            max_len = max(len(v) for v in out.values())
            min_len = min(len(v) for v in out.values())
            assert max_len - min_len <= 1
            """,
        },
        {
            "task_id": "C03",
            "dir": "C03_streaming_log_parser",
            "tier": "C",
            "type": "cli_agent",
            "title": "Stream log parsing instead of full-file read",
            "difficulty": "medium",
            "prompt": """
            CLI-agent style task:
            - Replace full-file reads with streaming line iteration.
            - Preserve existing behavior for counting ERROR lines.
            - Keep API unchanged.
            """,
            "seed_files": {
                "parser.py": """
                def count_errors(path: str) -> int:
                    with open(path, "r", encoding="utf-8") as f:
                        text = f.read()  # BUG: loads full file
                    return sum(1 for line in text.splitlines() if "ERROR" in line)
                """,
                "stats.py": """
                from parser import count_errors

                def error_ratio(path: str) -> float:
                    with open(path, "r", encoding="utf-8") as f:
                        total = sum(1 for _ in f)
                    if total == 0:
                        return 0.0
                    return count_errors(path) / total
                """,
            },
            "reference_files": {
                "parser.py": """
                def count_errors(path: str) -> int:
                    count = 0
                    with open(path, "r", encoding="utf-8") as f:
                        for line in f:
                            if "ERROR" in line:
                                count += 1
                    return count
                """,
                "stats.py": """
                from parser import count_errors

                def error_ratio(path: str) -> float:
                    with open(path, "r", encoding="utf-8") as f:
                        total = sum(1 for _ in f)
                    if total == 0:
                        return 0.0
                    return count_errors(path) / total
                """,
            },
            "tests_public": """
            import tempfile
            from pathlib import Path
            from parser import count_errors
            from stats import error_ratio

            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "app.log"
                p.write_text("INFO ok\\nERROR boom\\nINFO done\\n", encoding="utf-8")
                assert count_errors(str(p)) == 1
                assert abs(error_ratio(str(p)) - (1 / 3)) < 1e-9
            """,
            "tests_hidden": """
            import builtins
            import tempfile
            from pathlib import Path
            from parser import count_errors

            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "big.log"
                p.write_text("\\n".join(["INFO x"] * 100 + ["ERROR y"] * 10), encoding="utf-8")

                real_open = builtins.open
                class GuardFile:
                    def __init__(self, f):
                        self._f = f
                    def __iter__(self):
                        return iter(self._f)
                    def __enter__(self):
                        self._f.__enter__()
                        return self
                    def __exit__(self, exc_type, exc, tb):
                        return self._f.__exit__(exc_type, exc, tb)
                    def __getattr__(self, name):
                        return getattr(self._f, name)
                    def read(self, *args, **kwargs):
                        if (not args and not kwargs) or (args and args[0] == -1):
                            raise AssertionError("Do not read full file into memory")
                        return self._f.read(*args, **kwargs)

                def guarded_open(*args, **kwargs):
                    return GuardFile(real_open(*args, **kwargs))

                builtins.open = guarded_open
                try:
                    assert count_errors(str(p)) == 10
                finally:
                    builtins.open = real_open
            """,
            "tests_stress": """
            import tempfile
            from pathlib import Path
            from parser import count_errors

            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "huge.log"
                lines = []
                for i in range(50000):
                    lines.append("ERROR fail" if i % 250 == 0 else "INFO ok")
                p.write_text("\\n".join(lines), encoding="utf-8")
                assert count_errors(str(p)) == 200
            """,
        },
    ]


def main() -> None:
    tasks = build_tasks()
    manifest_entries = []

    for task in tasks:
        task_dir = TASKS_ROOT / task["dir"]
        task_dir.mkdir(parents=True, exist_ok=True)

        _w(task_dir / "prompt.txt", task["prompt"])
        _w(task_dir / "tests_public.py", task["tests_public"])
        _w(task_dir / "tests_hidden.py", task["tests_hidden"])
        _w(task_dir / "tests_stress.py", task["tests_stress"])

        for rel, content in task["seed_files"].items():
            _w(task_dir / "seed" / rel, content)
        for rel, content in task["reference_files"].items():
            _w(task_dir / "reference" / rel, content)

        task_json = {
            "task_id": task["task_id"],
            "tier": task["tier"],
            "type": task["type"],
            "title": task["title"],
            "difficulty": task["difficulty"],
            "prompt": "prompt.txt",
            "seed_dir": "seed",
            "public_test": "tests_public.py",
            "hidden_test": "tests_hidden.py",
            "stress_test": "tests_stress.py",
            "reference_dir": "reference",
            "scorer": "python_script",
            "provenance": {
                "origin": "curated_synthetic",
                "created_at": "2026-04-09",
                "contamination_safe_after": "2026-04-09",
            },
        }
        _w(task_dir / "task.json", json.dumps(task_json, indent=2))

        manifest_entries.append(
            {
                "task_id": task["task_id"],
                "tier": task["tier"],
                "type": task["type"],
                "title": task["title"],
                "difficulty": task["difficulty"],
                "task_dir": f"tasks/{task['dir']}",
                "prompt": "prompt.txt",
                "seed_dir": "seed",
                "public_test": "tests_public.py",
                "hidden_test": "tests_hidden.py",
                "stress_test": "tests_stress.py",
                "reference_dir": "reference",
                "scorer": "python_script",
                "provenance": task_json["provenance"],
            }
        )

    manifest = {
        "version": "0.1.0",
        "created_at": "2026-04-09",
        "anchor_task_ids": ["A01", "A02", "A03", "A04", "B01", "C01"],
        "rotation_policy": {
            "frozen_anchor": True,
            "rotation_cadence": "quarterly",
            "recommended_unseen_rotation_size": 2,
        },
        "tasks": manifest_entries,
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {len(tasks)} tasks to {TASKS_ROOT}")
    print(f"Wrote manifest to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
