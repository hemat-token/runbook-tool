from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
FIXTURES = Path(__file__).resolve().parent / "fixtures"

from runbookgen.config import Config  # noqa: E402
from runbookgen.parsers import parse_log  # noqa: E402
from runbookgen.scanner import LogFile  # noqa: E402
from runbookgen.logid import sniff  # noqa: E402


def fixture_log(name: str, fmt: str | None = None) -> LogFile:
    path = FIXTURES / name
    head = path.read_text(encoding="utf-8", errors="replace")[:65536]
    f = fmt or sniff(head, "", path.suffix.lower(), True) or "text"
    return LogFile(path=path, rel=name, size=path.stat().st_size, mtime=0, fmt=f, encoding="utf-8")


def parse_fixture(name: str, fmt: str | None = None):
    res = parse_log(fixture_log(name, fmt), Config())
    assert res.error is None, res.error
    return res


class TempDir:
    """Context manager direktori sementara."""

    def __enter__(self) -> Path:
        self._d = tempfile.mkdtemp(prefix="rbtest-")
        return Path(self._d)

    def __exit__(self, *exc):
        shutil.rmtree(self._d, ignore_errors=True)


def mkproject(base: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return base
