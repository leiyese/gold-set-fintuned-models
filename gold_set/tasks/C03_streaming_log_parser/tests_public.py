import tempfile
from pathlib import Path
from parser import count_errors
from stats import error_ratio

with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "app.log"
    p.write_text("INFO ok\nERROR boom\nINFO done\n", encoding="utf-8")
    assert count_errors(str(p)) == 1
    assert abs(error_ratio(str(p)) - (1 / 3)) < 1e-9
