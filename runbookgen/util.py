"""Fungsi pembantu kecil tanpa state."""
from __future__ import annotations

import hashlib
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
_ABS_PATH_RE = re.compile(r"(?:[A-Za-z]:)?[\\/](?:[^\s\\/:'\"`<>|]+[\\/])+([^\s\\/:'\"`<>|]+)")
_HEX_RE = re.compile(r"0x[0-9a-fA-F]{4,}")
_UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
_DUR_RE = re.compile(r"\b\d+(?:\.\d+)?\s?(?:ms|sec|secs|seconds|s)\b")
_WS_RE = re.compile(r"\s+")


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text) if "\x1b" in text else text


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def sha1_text(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()


def atomic_write_text(path: Path, text: str) -> None:
    """Tulis lewat file sementara lalu os.replace agar tidak pernah setengah jadi."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def clean_path(raw: str) -> str:
    """Bersihkan path dari diagnostic: file://, kutip, backslash."""
    p = raw.strip().strip("'\"`")
    if p.startswith("file://"):
        p = p[len("file://"):]
        if re.match(r"^/[A-Za-z]:", p):
            p = p[1:]
    p = p.replace("\\", "/")
    return p


def normalize_message(msg: str) -> str:
    """Normalisasi pesan agar stabil lintas mesin/baris untuk fingerprint."""
    s = strip_ansi(msg)
    s = _ABS_PATH_RE.sub(r"<path>/\1", s)
    s = _HEX_RE.sub("0xADDR", s)
    s = _UUID_RE.sub("<uuid>", s)
    s = _DUR_RE.sub("<t>", s)
    s = _WS_RE.sub(" ", s).strip().lower()
    return s[:300]


def md_inline(text: str, limit: int = 300) -> str:
    t = _WS_RE.sub(" ", str(text)).strip().replace("`", "'")
    if len(t) > limit:
        t = t[: limit - 1] + "…"
    return f"`{t}`" if t else ""


def md_fence(text: str, lang: str = "") -> str:
    longest = 0
    run = 0
    for ch in text:
        run = run + 1 if ch == "`" else 0
        longest = max(longest, run)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{lang}\n{text.rstrip()}\n{fence}"
