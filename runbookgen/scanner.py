"""Scanner: hanya menemukan file log dan mengumpulkan fakta struktur project. Tidak menganalisis isi."""
from __future__ import annotations

import fnmatch
import os
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from .config import Config
from .languages import EXT_LANG, manifest_for
from .logid import has_name_hint, sniff
from .reader import detect_encoding, read_head_tail
from .util import sha256_file

LOG_DIR_HINTS = {"build", "target", "logs", "log", "reports", "testing", "coverage", "dist", ".dart_tool",
                 ".pytest_cache", "cmakefiles", ".github", ".gitlab", "out"}
STRUCTURED = {"sarif", "junit", "checkstyle", "eslint", "jsonl"}
MAX_INDEX = 300_000


@dataclass
class LogFile:
    path: Path
    rel: str
    size: int
    mtime: float
    fmt: str
    encoding: str
    sha256: str = ""


@dataclass
class ScanResult:
    logs: list[LogFile] = field(default_factory=list)
    manifest: list[dict] = field(default_factory=list)
    ext_counts: Counter = field(default_factory=Counter)
    manifests: list[tuple[str, str]] = field(default_factory=list)  # (rel, nama file)
    source_index: dict[str, list[str]] = field(default_factory=dict)
    files_seen: int = 0
    complete: bool = True
    warnings: list[str] = field(default_factory=list)


class Scanner:
    def __init__(self, root: Path, cfg: Config, output_dir: Optional[Path] = None, extra_paths: Optional[list[Path]] = None,
                 deep: bool = False, progress: Optional[Callable[[str], None]] = None):
        self.root = root
        self.cfg = cfg
        self.output_real = output_dir.resolve() if output_dir else None
        self.extra_paths = extra_paths or []
        self.deep = deep
        self.progress = progress
        self.excluded = set(cfg["excluded_dirs"]) - set(cfg["included_dirs"])
        self.globs = list(cfg["excluded_globs"])
        self.exts = {e.lower() for e in cfg["included_extensions"]}
        self.hints = [h.lower() for h in cfg["log_name_hints"]]
        self.max_depth = 64 if deep else int(cfg["max_depth"])
        mult = 5 if deep else 1
        self.max_text = int(cfg["max_file_size_mb"]) * 1024 * 1024 * mult
        self.max_struct = int(cfg["structured_max_file_size_mb"]) * 1024 * 1024 * mult
        self.max_manifest = int(cfg["max_manifest_entries"])
        self.res = ScanResult()
        self._hashes: dict[str, str] = {}
        self._seen_files = 0

    # ---- helpers
    def _note(self, rel: str, status: str, reason: str = "", **extra) -> None:
        if len(self.res.manifest) < self.max_manifest:
            self.res.manifest.append({"path": rel, "status": status, "reason": reason, **extra})

    def _dir_excluded(self, name: str, rel: str, real: Path) -> bool:
        if self.output_real is not None and real == self.output_real:
            return True
        if name in self.excluded:
            return True
        return any(fnmatch.fnmatch(rel, g) for g in self.globs)

    # ---- walk
    def scan(self) -> ScanResult:
        self._walk(self.root, "", explicit=False)
        for extra in self.extra_paths:
            label = f"ext:{extra.name}"
            if extra.is_file():
                self._consider_path(extra, label, extra.name, explicit=True)
            elif extra.is_dir():
                self._walk(extra, label + "/", explicit=True)
            else:
                self.res.warnings.append(f"Path log tambahan tidak ditemukan: {extra}")
                self.res.complete = False
        self.res.logs.sort(key=lambda lf: lf.rel)
        return self.res

    def _walk(self, base: Path, prefix: str, explicit: bool) -> None:
        stack: list[tuple[str, int]] = [(str(base), 0)]
        while stack:
            current, depth = stack.pop()
            try:
                with os.scandir(current) as it:
                    entries = sorted(it, key=lambda e: e.name)
            except OSError as exc:
                self._note(prefix + os.path.relpath(current, base).replace(os.sep, "/"), "unreadable_dir", str(exc))
                self.res.complete = False
                continue
            subdirs = []
            for e in entries:
                rel = prefix + os.path.relpath(e.path, base).replace(os.sep, "/")
                try:
                    if e.is_symlink():
                        self._note(rel, "skipped", "symlink tidak diikuti")
                        continue
                    if e.is_dir(follow_symlinks=False):
                        low = e.name.lower()
                        mf = manifest_for(e.name) if low.endswith((".xcodeproj", ".xcworkspace")) else None
                        if mf:
                            self.res.manifests.append((rel, e.name))
                        if not explicit and self._dir_excluded(e.name, rel, Path(e.path).resolve()):
                            continue
                        if depth + 1 > self.max_depth:
                            msg = f"Batas kedalaman ({self.max_depth}) tercapai di {rel}"
                            if msg not in self.res.warnings and len(self.res.warnings) < 20:
                                self.res.warnings.append(msg)
                            continue
                        subdirs.append((e.path, depth + 1))
                    elif e.is_file(follow_symlinks=False):
                        self._consider_path(Path(e.path), rel, e.name, explicit)
                except OSError as exc:
                    self._note(rel, "unreadable", str(exc))
                    self.res.complete = False
            stack.extend(reversed(subdirs))

    # ---- per file
    def _consider_path(self, path: Path, rel: str, name: str, explicit: bool) -> None:
        res = self.res
        res.files_seen += 1
        if self.progress and res.files_seen % 2000 == 0:
            self.progress(f"  … {res.files_seen} file diperiksa, {len(res.logs)} log ditemukan")
        ext = os.path.splitext(name)[1].lower()
        if ext in EXT_LANG and not explicit:
            res.ext_counts[ext] += 1
            if len(res.source_index) < MAX_INDEX:
                res.source_index.setdefault(name, []).append(rel)
        if manifest_for(name) and not explicit:
            res.manifests.append((rel, name))
        if not explicit and ext not in self.exts and not (self.deep and ext not in EXT_LANG):
            return
        try:
            st = path.stat()
        except OSError as exc:
            self._note(rel, "unreadable", str(exc))
            res.complete = False
            return
        if st.st_size == 0:
            return
        parent = os.path.basename(os.path.dirname(rel)).lower()
        hint = has_name_hint(os.path.splitext(name)[0], self.hints) or parent in LOG_DIR_HINTS
        try:
            head, tail = read_head_tail(path, st.st_size)
        except PermissionError as exc:
            self._note(rel, "unreadable", f"izin baca ditolak: {exc}")
            res.complete = False
            return
        except OSError as exc:
            self._note(rel, "unreadable", str(exc))
            res.complete = False
            return
        if b"\x00" in head[:512] and not head.startswith((b"\xff\xfe", b"\xfe\xff")) and head[1:2] != b"\x00":
            return  # biner
        enc = detect_encoding(head)
        try:
            head_s = head.decode(enc, errors="replace")
            tail_s = tail.decode(enc, errors="replace")
        except LookupError:
            enc = "utf-8"
            head_s, tail_s = head.decode(enc, errors="replace"), tail.decode(enc, errors="replace")
        fmt = sniff(head_s, tail_s, ext, hint)
        if fmt is None and explicit and ext not in (".json", ".xml", ".sarif", ".jsonl", ".html", ".htm"):
            fmt = "text"  # file yang ditunjuk pengguna secara eksplisit dipercaya
        if fmt is None:
            if ext in (".xml",) and "<!ENTITY" in head_s:
                self._note(rel, "skipped", "XML memuat deklarasi ENTITY, ditolak demi keamanan")
            return
        limit = self.max_struct if fmt in STRUCTURED else self.max_text
        if fmt == "html":
            limit = self.max_struct
        if st.st_size > limit:
            self._note(rel, "too_large", f"{st.st_size} byte melebihi batas {limit}", format=fmt, size=st.st_size)
            res.complete = False
            return
        try:
            digest = sha256_file(path)
        except OSError as exc:
            self._note(rel, "unreadable", str(exc))
            res.complete = False
            return
        if self.cfg["duplicate_detection"]["hash_duplicates"] and digest in self._hashes:
            self._note(rel, "duplicate", f"isi identik dengan {self._hashes[digest]}", sha256=digest, size=st.st_size)
            return
        self._hashes[digest] = rel
        res.logs.append(LogFile(path=path, rel=rel, size=st.st_size, mtime=st.st_mtime, fmt=fmt, encoding=enc, sha256=digest))
        self._note(rel, "candidate", "", format=fmt, size=st.st_size, sha256=digest, mtime=st.st_mtime)
