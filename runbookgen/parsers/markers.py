"""Penanda status build dan statistik test dari baris log (dipisah dari pembentukan diagnostic)."""
from __future__ import annotations

import re

_SUCCESS = re.compile(r"^(?:\[INFO\] )?BUILD SUCCESS(?:FUL)?\b|^Build succeeded\b|^Finished [`']?\w+[`']? profile|"
                      r"^Compilation finished successfully|^Found 0 errors\b|^\[100%\] Built target", re.I)
_FAILURE = re.compile(r"^(?:\[INFO\] )?BUILD FAIL(?:ED|URE)\b|^FAILURE: Build failed|^Build FAILED\b|^error: could not compile|"
                      r"^Found [1-9]\d* errors?\b|^ninja: build stopped|^FAILED: |^make(?:\[\d+\])?: \*\*\* .*Error \d+|"
                      r"^npm (?:ERR!|error) code ", re.I)
_EXIT = re.compile(r"(?:exit(?:ed)?|returned)(?: with)?(?: exit)?(?: code| status)\s*[:=]?\s*(?P<code>\d+)", re.I)
_PYTEST_SUM = re.compile(r"^=+ (?P<body>.*\b(?:passed|failed|error|errors|skipped)\b.*) in [\d.]+s.*=+$|^(?P<body2>\d+ (?:passed|failed).*) in [\d.]+s$")
_MVN_SUM = re.compile(r"^(?:\[(?:INFO|ERROR|WARNING)\] )?Tests run: (?P<run>\d+), Failures: (?P<f>\d+), Errors: (?P<e>\d+), Skipped: (?P<s>\d+)\s*$")
_JEST = re.compile(r"^Tests:\s+(?P<body>.*\btotal\b.*)$")
_COUNT = re.compile(r"(\d+) (passed|failed|errors?|skipped|total)")


_GATE_WORDS = ("build", "finish", "found ", "ninja", "fail", "make", "npm ", "tests", "passed", "error", "skipped", "exit", "return",
               "compil", "built target")


class Markers:
    """Kumpulkan penanda per log. Dipanggil untuk setiap baris."""

    def __init__(self):
        self.items: list = []
        self.stats = {"total": 0, "failed": 0, "skipped": 0}
        self._have_stats = False
        self.exit_code = None

    def feed(self, no: int, line: str) -> None:
        low = line.lower()
        for w in _GATE_WORDS:
            if w in low:
                break
        else:
            return
        s = line.strip()
        if not s:
            return
        if _SUCCESS.match(s):
            self.items.append({"kind": "success", "line": no, "text": s[:160]})
        elif _FAILURE.match(s):
            self.items.append({"kind": "failure", "line": no, "text": s[:160]})
        m = _EXIT.search(s)
        if m and len(s) < 220:
            self.exit_code = int(m["code"])
            self.items.append({"kind": "exit_code", "line": no, "text": s[:160], "code": int(m["code"])})
        m = _MVN_SUM.match(s)
        if m:
            self.stats = {"total": int(m["run"]), "failed": int(m["f"]) + int(m["e"]), "skipped": int(m["s"])}
            self._have_stats = True
            return
        m = _PYTEST_SUM.match(s)
        body = m and (m["body"] or m["body2"])
        if not body:
            m = _JEST.match(s)
            body = m and m["body"]
        if body:
            counts = {k.rstrip("s") if k.startswith("error") else k: int(n) for n, k in _COUNT.findall(body)}
            failed = counts.get("failed", 0) + counts.get("error", 0)
            passed = counts.get("passed", 0)
            skipped = counts.get("skipped", 0)
            total = counts.get("total") or (passed + failed + skipped)
            self.stats = {"total": total, "failed": failed, "skipped": skipped}
            self._have_stats = True

    def test_stats(self):
        return self.stats if self._have_stats else None
