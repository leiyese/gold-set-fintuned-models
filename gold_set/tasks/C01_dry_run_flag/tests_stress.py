import tempfile
from pathlib import Path
from cli import run

with tempfile.TemporaryDirectory() as td:
    payload = {str(Path(td) / f"{i}.txt"): str(i) for i in range(200)}
    out = run(payload, ["--dry-run"])
    assert out["written"] == 0
    assert all(not Path(p).exists() for p in payload)
