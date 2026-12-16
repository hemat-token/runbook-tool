"""Source location resolver: memetakan path di diagnostic ke file project dan membaca konteks terbatas."""
from __future__ import annotations

import os
import re
from collections import OrderedDict
from pathlib import Path
from typing import Optional

from .util import clean_path

_PY_DEF = re.compile(r"^(\s*)(?:async\s+)?def\s+(\w+)")
_PY_CLASS = re.compile(r"^(\s*)class\s+(\w+)")
_FUNC_RES = [
    re.compile(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.<>?]+\.)?(\w+)\s*\("),                      # Kotlin
    re.compile(r"\bfunc\s+(?:\([^)]*\)\s*)?(\w+)\s*[(\[<]"),                               # Go, Swift
    re.compile(r"\bfn\s+(\w+)\s*[(<]"),                                                    # Rust
    re.compile(r"\bfunction\s*\*?\s*(\w+)\s*\("),                                          # JS/TS/PHP
    re.compile(r"\bdef\s+(\w+)"),                                                          # Ruby/Scala
    re.compile(r"^\s*(?:(?:public|private|protected|internal|static|final|abstract|override|virtual|async|synchronized|inline|suspend|open)\s+)*"
                r"[\w<>\[\],.?*&:\s]+?\s+(\w+)\s*\([^;{]*\)\s*(?:const\s*)?(?:throws [\w.,\s]+)?\s*\{?\s*$"),  # Java/C/C#/C++
]
_CLASS_RES = [re.compile(r"\b(?:class|interface|object|struct|enum|trait|impl)\s+(\w+)")]
_IMPORT_LINE = re.compile(r"^\s*(?:import|using|from|use|require|#include|extern crate)\b")
_KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "else", "do", "try", "when", "synchronized", "sizeof", "new"}
SOURCE_EXT = {".py", ".kt", ".kts", ".java", ".go", ".rs", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".c", ".h", ".cpp", ".cc", ".cxx",
              ".hpp", ".cs", ".swift", ".php", ".rb", ".scala", ".dart", ".lua"}


class SourceResolver:
    def __init__(self, root: Path, index: dict[str, list[str]], context_lines: int = 3, max_kb: int = 2048):
        self.root = root.resolve()
        self.index = index
        self.ctx = context_lines
        self.max_bytes = max_kb * 1024
        self._exists: dict[str, bool] = {}
        self._lru: "OrderedDict[str, Optional[list[str]]]" = OrderedDict()
        self._resolved: dict[str, Optional[tuple[str, str]]] = {}
        self._located: dict[tuple, tuple] = {}

    # ---- path
    def resolve(self, raw: str) -> Optional[tuple[str, str]]:
        """Kembalikan (path relatif project, jenis kecocokan) atau None bila bukan file project."""
        if raw in self._resolved:
            return self._resolved[raw]
        res = self._resolve(raw)
        if len(self._resolved) < 50000:
            self._resolved[raw] = res
        return res

    def _under_root(self, p: Path) -> Optional[str]:
        try:
            return p.resolve().relative_to(self.root).as_posix()
        except (ValueError, OSError):
            return None

    def _is_file(self, rel: str) -> bool:
        if rel not in self._exists:
            self._exists[rel] = (self.root / rel).is_file()
        return self._exists[rel]

    def _resolve(self, raw: str) -> Optional[tuple[str, str]]:
        p = clean_path(raw)
        if not p or p.startswith(("<", "(")):
            return None
        is_abs = p.startswith("/") or bool(re.match(r"^[A-Za-z]:/", p))
        if is_abs:
            if re.match(r"^[A-Za-z]:/", p) and os.name != "nt":
                rel = None
            else:
                rel = self._under_root(Path(p))
            if rel and self._is_file(rel):
                return rel, "exact"
        else:
            norm = os.path.normpath(p).replace("\\", "/")
            if not norm.startswith(".."):
                if self._is_file(norm):
                    return norm, "exact"
        parts = [x for x in re.split(r"/+", p) if x and x not in (".", "..")]
        if not parts:
            return None
        cands = self.index.get(parts[-1], [])
        if not cands:
            return None
        best, best_len, tie = None, 0, False
        for c in cands:
            cparts = c.split("/")
            n = 0
            while n < len(cparts) and n < len(parts) and cparts[-1 - n] == parts[-1 - n]:
                n += 1
            if n > best_len:
                best, best_len, tie = c, n, False
            elif n == best_len and n > 0:
                tie = True
        if best and not tie:
            return best, "suffix"
        return None

    # ---- isi file
    def _lines(self, rel: str) -> Optional[list[str]]:
        if rel in self._lru:
            self._lru.move_to_end(rel)
            return self._lru[rel]
        lines: Optional[list[str]] = None
        try:
            full = self.root / rel
            if full.stat().st_size <= self.max_bytes:
                lines = full.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = None
        self._lru[rel] = lines
        if len(self._lru) > 16:
            self._lru.popitem(last=False)
        return lines

    def imports(self, rel: str) -> list[str]:
        lines = self._lines(rel)
        if not lines:
            return []
        return [ln.strip()[:200] for ln in lines[:300] if _IMPORT_LINE.match(ln)][:40]

    def locate(self, rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], list]:
        """Kembalikan (fungsi, kelas, konteks). Heuristik; None bila informasi tidak cukup. Hasil di-memo per (file, baris)."""
        key = (rel, line)
        hit = self._located.get(key)
        if hit is not None:
            return hit
        res = self._locate(rel, line)
        if len(self._located) < 50000:
            self._located[key] = res
        return res

    def _locate(self, rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], list]:
        lines = self._lines(rel)
        if not lines or not line or line < 1 or line > len(lines):
            return None, None, []
        lo, hi = max(1, line - self.ctx), min(len(lines), line + self.ctx)
        context = [[n, lines[n - 1][:300]] for n in range(lo, hi + 1)]
        ext = os.path.splitext(rel)[1].lower()
        if ext not in SOURCE_EXT:
            return None, None, context
        if ext == ".py":
            func, cls = self._python_scope(lines, line)
        else:
            func, cls = self._brace_scope(lines, line)
        return func, cls, context

    @staticmethod
    def _python_scope(lines: list[str], line: int) -> tuple[Optional[str], Optional[str]]:
        target = lines[line - 1]
        indent = len(target) - len(target.lstrip())
        if not target.strip():
            return None, None
        func = cls = None
        cur = indent
        for i in range(line - 1, max(0, line - 400), -1):
            text = lines[i - 1] if i - 1 < len(lines) else ""
            if not text.strip():
                continue
            ind = len(text) - len(text.lstrip())
            if i == line:
                m = _PY_DEF.match(text)
                if m and func is None:
                    func = m.group(2)
                    cur = ind
                continue
            if ind < cur:
                m = _PY_DEF.match(text)
                if m and func is None:
                    func, cur = m.group(2), ind
                    continue
                m = _PY_CLASS.match(text)
                if m and cls is None:
                    cls, cur = m.group(2), ind
                    continue
                cur = min(cur, ind)
        return func, cls

    @staticmethod
    def _brace_scope(lines: list[str], line: int) -> tuple[Optional[str], Optional[str]]:
        depth = 0
        func = cls = None
        first = lines[line - 1]
        # kurung buka pada baris target tidak menutup apa pun; mulai dari akhir baris target
        depth += first.count("}") - first.count("{")
        for i in range(line - 1, max(0, line - 400), -1):
            text = lines[i - 1]
            if i != line:
                depth += text.count("}") - text.count("{")
            if depth < 0:
                header = " ".join(lines[max(0, i - 3):i])  # beberapa baris sampai '{'
                header_line = text if "{" in text else header
                for chunk in (text, header_line):
                    if cls is None:
                        for rx in _CLASS_RES:
                            m = rx.search(chunk)
                            if m:
                                cls = m.group(1)
                                break
                    if func is None:
                        for rx in _FUNC_RES:
                            m = rx.search(chunk)
                            if m and m.group(1) not in _KEYWORDS and not re.search(r"\b(?:class|interface|enum|struct|object)\b", chunk.split(m.group(1))[0]):
                                func = m.group(1)
                                break
                depth = 0
                if func and cls:
                    break
        return func, cls
