"""Redaksi token/password/credential sebelum masuk ke laporan atau database."""
from __future__ import annotations

import re
from typing import Iterable

PLACEHOLDER = "[REDACTED]"

_BUILTIN = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.S), PLACEHOLDER),
    (re.compile(r"(?i)\b(authorization\s*[:=]\s*(?:bearer|basic|token)\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1" + PLACEHOLDER),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-._~+/]{12,}=*"), "Bearer " + PLACEHOLDER),
    (re.compile(r"(?i)\b([\w.-]*(?:api[_-]?key|apikey|secret|token|passwd|password|pwd|private[_-]?key|access[_-]?key)[\w.-]*)(\s*[=:]\s*)(?!\[REDACTED\])(\"[^\"]*\"|'[^']*'|[^\s,;&\"']+)"),
     r"\1\2" + PLACEHOLDER),
    (re.compile(r"(?i)([a-z][a-z0-9+.\-]*://[^/\s:@]+:)[^@\s/]+@"), r"\1" + PLACEHOLDER + "@"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), PLACEHOLDER),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"), PLACEHOLDER),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"), PLACEHOLDER),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), PLACEHOLDER),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), PLACEHOLDER),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"), PLACEHOLDER),
]


class Redactor:
    def __init__(self, enabled: bool = True, extra_patterns: Iterable[str] = ()):
        self.enabled = enabled
        self.rules = list(_BUILTIN)
        for p in extra_patterns:
            self.rules.append((re.compile(p), PLACEHOLDER))
        self.count = 0

    def __call__(self, text: str) -> str:
        if not self.enabled or not text:
            return text
        out = text
        for rx, repl in self.rules:
            out, n = rx.subn(repl, out)
            self.count += n
        return out
