"""Struktur data inti. Tidak ada logika bisnis di sini."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any, Optional

SEVERITY_ORDER = ["FATAL", "ERROR", "WARNING", "DEPRECATED", "INFO", "NOTE", "HINT", "NOTICE", "DEBUG", "SKIPPED"]
SEVERITY_RANK = {s: i for i, s in enumerate(SEVERITY_ORDER)}
ACTIONABLE_SEVERITIES = {"FATAL", "ERROR", "WARNING", "DEPRECATED"}
ERROR_SEVERITIES = {"FATAL", "ERROR"}

PRIORITIES = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
PRIORITY_RANK = {p: i for i, p in enumerate(PRIORITIES)}

TASK_STATUSES = ["OPEN", "IN_PROGRESS", "BLOCKED", "PENDING_VERIFICATION", "COMPLETED", "REOPENED", "DEFERRED", "OBSOLETE"]
ACTIVE_STATUSES = {"OPEN", "IN_PROGRESS", "BLOCKED", "PENDING_VERIFICATION", "REOPENED"}
DONE_STATUSES = {"COMPLETED", "OBSOLETE"}

RELATIONS = ["CAUSED_BY", "POSSIBLY_CAUSED_BY", "DEPENDS_ON", "RELATED_TO", "INDEPENDENT"]
CONFIDENCE_RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def _from_dict(cls, data: dict[str, Any]):
    known = {f.name for f in fields(cls)}
    return cls(**{k: v for k, v in data.items() if k in known})


@dataclass
class Diagnostic:
    tool: str
    severity: str
    message: str
    category: str = ""
    kind: str = "compiler"  # compiler | runtime | test | lint | security | build
    file: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None
    code: Optional[str] = None
    source_log: str = ""
    source_log_line: Optional[int] = None
    raw_message: str = ""
    id: str = ""
    fingerprint: str = ""
    symbol: Optional[str] = None
    class_name: Optional[str] = None
    file_resolved: Optional[bool] = None
    context: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Diagnostic":
        return _from_dict(cls, data)


@dataclass
class Task:
    id: str = ""
    parent_id: Optional[str] = None
    fingerprint: str = ""
    norm_message: str = ""
    title: str = ""
    description: str = ""
    priority: str = "MEDIUM"
    severity: str = "ERROR"
    category: str = "UNKNOWN_ERROR"
    status: str = "OPEN"
    confidence: str = "HIGH"
    tool: str = ""
    file: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None
    symbol: Optional[str] = None
    class_name: Optional[str] = None
    code: Optional[str] = None
    locations: list = field(default_factory=list)
    occurrences: int = 1
    possible_cause: str = ""
    required_action: list = field(default_factory=list)
    verification: list = field(default_factory=list)
    evidence: list = field(default_factory=list)
    context: list = field(default_factory=list)
    dependencies: list = field(default_factory=list)  # id task yang harus selesai lebih dulu
    relations: list = field(default_factory=list)
    source_logs: list = field(default_factory=list)
    group: str = "other"
    tier: int = 2
    first_run: str = ""
    last_run: str = ""
    clean_runs: int = 0
    created_at: str = ""
    updated_at: str = ""
    required: bool = True
    manual: bool = False
    status_manual: bool = False
    sub_seq: int = 0
    # hanya dipakai pada draft sebelum rekonsiliasi (fingerprint task lain)
    dep_fps: list = field(default_factory=list)
    rel_fps: list = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        return _from_dict(cls, data)

    @property
    def location(self) -> str:
        if not self.file:
            return ""
        out = self.file
        if self.line:
            out += f":{self.line}"
            if self.column:
                out += f":{self.column}"
        return out


@dataclass
class Relation:
    src: str  # fingerprint
    type: str
    dst: str  # fingerprint
    confidence: str
    reason: str
    folded: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
