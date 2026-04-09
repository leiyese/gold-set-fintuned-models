import tempfile
from pathlib import Path
from cli import run

with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "a.txt"
    result = run({str(p): "x"}, ["--dry-run"])
    assert result["dry_run"] is True
    assert not p.exists()
