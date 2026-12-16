"""Normalisasi diagnostic: redaksi, klasifikasi, resolusi lokasi, fingerprint, dan agregasi per fingerprint."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .categories import classify
from .models import ACTIONABLE_SEVERITIES, Diagnostic
from .redact import Redactor
from .source import SourceResolver
from .util import normalize_message, sha1_text, strip_ansi


def make_fingerprint(d: Diagnostic) -> str:
    if d.kind == "test" and (d.symbol or d.class_name):
        parts = ["test", d.category, d.file or d.class_name or "", d.symbol or ""]  # tanpa tool: pytest & unittest = satu test
    else:
        parts = [d.tool, d.category, d.code or "", normalize_message(d.message), d.file or "", d.symbol or ""]
    return sha1_text("|".join(parts))[:16]


class Normalizer:
    def __init__(self, resolver: Optional[SourceResolver], redactor: Redactor):
        self.resolver = resolver
        self.redact = redactor

    def process(self, d: Diagnostic) -> Diagnostic:
        d.message = self.redact(strip_ansi(d.message))[:2000]
        d.raw_message = self.redact(strip_ansi(d.raw_message))[:2000]
        d.severity = d.severity.upper()
        if not d.category:
            d.category = classify(d.kind, d.severity, d.message, d.code)
        if d.file:
            res = self.resolver.resolve(d.file) if self.resolver else None
            if res:
                d.file, match = res
                d.file_resolved = True
                d.extra["file_match"] = match
                func, cls, ctx = self.resolver.locate(d.file, d.line)
                d.symbol = d.symbol or func
                d.class_name = d.class_name or cls
                d.context = [[n, self.redact(t)] for n, t in ctx]
                if d.category in ("UNRESOLVED_REFERENCE", "MISSING_SYMBOL"):
                    d.extra["imports"] = [self.redact(x) for x in self.resolver.imports(d.file)]
            else:
                d.file_resolved = False
        d.fingerprint = make_fingerprint(d)
        return d


@dataclass
class Finding:
    fingerprint: str
    primary: Diagnostic
    count: int = 1
    evidence: list = field(default_factory=list)
    locations: list = field(default_factory=list)
    logs: set = field(default_factory=set)
    folded: list = field(default_factory=list)       # ringkasan gejala yang dilipat ke finding ini
    folded_into: list = field(default_factory=list)  # bila finding ini sendiri adalah gejala

    @property
    def symptom(self) -> bool:
        return bool(self.primary.extra.get("symptom"))


class Aggregator:
    """Streaming: menjaga memori terbatas walau diagnostic berjumlah besar."""

    def __init__(self, max_occurrences: int, max_diagnostics: int):
        self.max_occ = max_occurrences
        self.max_diag = max_diagnostics
        self.findings: dict[str, Finding] = {}
        self.diagnostics: list[Diagnostic] = []
        self.total = 0
        self.truncated = False
        self.by_severity: dict[str, int] = {}

    def add(self, d: Diagnostic) -> None:
        self.total += 1
        d.id = f"DIAG-{self.total:04d}"
        self.by_severity[d.severity] = self.by_severity.get(d.severity, 0) + 1
        ev = f"{d.source_log}:{d.source_log_line}" if d.source_log_line else d.source_log
        f = None
        if d.severity in ACTIONABLE_SEVERITIES:
            f = self.findings.get(d.fingerprint)
            if f is None:
                f = Finding(fingerprint=d.fingerprint, primary=d)
                self.findings[d.fingerprint] = f
            else:
                f.count += 1
                d.context = []  # konteks hanya disimpan untuk kemunculan pertama
            if len(f.evidence) < self.max_occ and ev not in f.evidence:
                f.evidence.append(ev)
            loc = f"{d.file}:{d.line}" if d.file and d.line else (d.file or "")
            if loc and loc not in f.locations and len(f.locations) < self.max_occ:
                f.locations.append(loc)
            f.logs.add(d.source_log)
        if len(self.diagnostics) < self.max_diag:
            self.diagnostics.append(d)
        else:
            self.truncated = True
