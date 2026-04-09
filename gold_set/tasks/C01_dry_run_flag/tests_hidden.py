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
