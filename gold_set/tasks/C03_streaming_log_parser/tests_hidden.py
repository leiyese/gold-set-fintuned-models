import builtins
import tempfile
from pathlib import Path
from parser import count_errors

with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "big.log"
    p.write_text("\n".join(["INFO x"] * 100 + ["ERROR y"] * 10), encoding="utf-8")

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
