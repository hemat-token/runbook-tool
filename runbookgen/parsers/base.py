"""Kontrak parser teks. Setiap parser memahami satu keluarga format diagnostic."""
from __future__ import annotations

from typing import Optional

from ..models import Diagnostic
from ..util import clean_path

NO: tuple = ([], False)  # (diagnostic, dikonsumsi?) -> tidak tertarik


class TextParser:
    name = "base"
    busy = False  # True bila parser sedang di tengah blok multi-baris dan harus melihat baris apa pun

    def feed(self, no: int, line: str) -> tuple:
        """Kembalikan (daftar Diagnostic, apakah baris ini dikonsumsi)."""
        return NO

    def finish(self) -> list:
        return []


def to_int(v: Optional[str]) -> Optional[int]:
    return int(v) if v not in (None, "") else None


def norm_sev(s: str) -> str:
    s = s.lower().strip()
    if s in ("fatal error", "fatal", "critical", "severe"):
        return "FATAL"
    if s in ("error", "e", "err"):
        return "ERROR"
    if s in ("warning", "warn", "w"):
        return "WARNING"
    if s in ("note", "remark"):
        return "NOTE"
    if s == "hint":
        return "HINT"
    if s == "info":
        return "INFO"
    return "ERROR"


def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line=None, column=None,
         code: Optional[str] = None, kind: str = "compiler", category: str = "", raw: Optional[str] = None,
         symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic:
    return Diagnostic(
        tool=tool, severity=severity, message=message.strip(), category=category, kind=kind,
        file=clean_path(file) if file else None, line=to_int(str(line)) if line is not None else None,
        column=to_int(str(column)) if column is not None else None, code=code, source_log_line=no,
        raw_message=(raw if raw is not None else message).strip(), symbol=symbol, class_name=class_name, extra=extra,
    )
