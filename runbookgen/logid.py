"""Identifikasi apakah sebuah file adalah log/laporan yang bisa diparse, berdasar isi (bukan hanya nama)."""
from __future__ import annotations

import re
from typing import Optional

_TEXT_SIGS = [re.compile(p, re.I | re.M) for p in (
    r"^\S[^\n]*?:\d+(?::\d+)?:? (?:fatal error|error|warning)\b",
    r"^[ew]: .*\.kts?",
    r"^> Task :",
    r"^BUILD (?:SUCCESSFUL|FAILED|SUCCESS|FAILURE)",
    r"^Traceback \(most recent call last\)",
    r"^(?:FAILED|ERROR) \S+\.py",
    r"^\[(?:ERROR|WARNING|INFO)\]",
    r"^(?:error|warning)(?:\[E\d+\])?: ",
    r"^\s*--> \S+:\d+:\d+",
    r"error TS\d+",
    r"(?:error|warning) (?:CS|FS|BC|NU|MSB|LNK|C)\d+",
    r"^--- FAIL:",
    r"^=+ .*(?:passed|failed).* =+$",
    r"npm (?:ERR!|error) ",
    r"^\s*(?:error|warning|info) • ",
    r"^\[(?:error|warn)\] ",
    r"Tests run:.*Failures:",
    r"^(?:ERROR|FATAL|CRITICAL)\b[: ]",
    r"undefined reference to",
)]


def text_signature_score(text: str) -> int:
    return sum(1 for rx in _TEXT_SIGS if rx.search(text))


def _strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "\n", text)


def has_name_hint(name: str, hints: list[str]) -> bool:
    low = name.lower()
    return any(h in low for h in hints)


def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]:
    """Kembalikan format ('text','sarif','junit','checkstyle','eslint','jsonl','html') atau None."""
    stripped = head.lstrip()
    first = stripped[:1]
    if ext in (".json", ".sarif", ".jsonl") or first in ("{", "["):
        low = head.lower()
        if '"runs"' in head and ("sarif" in low or '"driver"' in head):
            return "sarif"
        if first == "[" and '"filePath"' in head and '"messages"' in head:
            return "eslint"
        lines = [ln for ln in head.splitlines()[:5] if ln.strip()]
        if (ext == ".jsonl" or (len(lines) >= 2 and all(ln.lstrip().startswith("{") for ln in lines))) and \
                ('"level"' in head or '"severity"' in head) and ('"message"' in head or '"msg"' in head):
            return "jsonl"
        return None
    if ext == ".xml" or stripped.startswith("<?xml") or stripped.startswith("<testsuite") or stripped.startswith("<checkstyle"):
        if "<!ENTITY" in head:
            return None
        if "<testsuite" in head:
            return "junit"
        if "<checkstyle" in head:
            return "checkstyle"
        return None
    if ext in (".html", ".htm"):
        text = _strip_tags(head + "\n" + tail)
        return "html" if text_signature_score(text) > 0 else None
    if ext in (".log", ".out", ".err", ""):
        return "text"
    sample = head + "\n" + tail
    if text_signature_score(sample) > 0 or name_hint:
        return "text"
    return None
