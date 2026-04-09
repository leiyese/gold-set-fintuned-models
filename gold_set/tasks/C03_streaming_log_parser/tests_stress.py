import tempfile
from pathlib import Path
from parser import count_errors

with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "huge.log"
    lines = []
    for i in range(50000):
        lines.append("ERROR fail" if i % 250 == 0 else "INFO ok")
    p.write_text("\n".join(lines), encoding="utf-8")
    assert count_errors(str(p)) == 200
