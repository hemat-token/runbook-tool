"""Konfigurasi (config.json) dengan default aman dan validasi tipe."""
from __future__ import annotations

import copy
import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "excluded_dirs": [
        ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", ".tox", ".nox", "vendor",
        "__pycache__", "cache", ".cache", ".gradle", ".idea", ".vscode", "tmp", "temp",
        ".mypy_cache", ".ruff_cache", "site-packages",
    ],
    "included_dirs": [],            # override: dipindai walaupun ada di excluded_dirs
    "excluded_globs": [],           # pola fnmatch pada path relatif
    "included_extensions": [".log", ".txt", ".out", ".err", ".json", ".jsonl", ".xml", ".html", ".htm", ".sarif"],
    "log_name_hints": ["build", "compile", "test", "lint", "junit", "report", "output", "gradle", "maven", "cmake",
                       "checkstyle", "sarif", "pipeline", "error", "stderr", "stdout", "analy", "diagnostic", "tsc",
                       "eslint", "pytest", "cargo", "make"],
    "max_file_size_mb": 100,
    "structured_max_file_size_mb": 50,
    "max_depth": 12,
    "disabled_parsers": [],
    "output_dir": None,
    "severity_filter": [],          # hanya memengaruhi tampilan laporan, bukan rekonsiliasi
    "duplicate_detection": {"hash_duplicates": True, "max_occurrences_per_finding": 50},
    "history": {"enabled": True, "max_backups": 10, "max_checkpoint_files": 200},
    "source_context_lines": 3,
    "max_source_file_kb": 2048,
    "max_diagnostics": 50000,
    "max_manifest_entries": 20000,
    "html_report": {"title": "Runbook Report", "max_tasks": 500},
    "markdown_max_detailed": 300,
    "redaction": {"enabled": True, "extra_patterns": []},
    "ai_export": {"max_tasks": 40},
    "sub_runbooks": "auto",         # auto | true | false
    "sub_runbook_threshold": 40,
}


class ConfigError(ValueError):
    pass


@dataclass
class Config:
    data: dict[str, Any] = field(default_factory=lambda: copy.deepcopy(DEFAULTS))
    warnings: list[str] = field(default_factory=list)
    source: str = "default"

    def __getitem__(self, key: str) -> Any:
        return self.data[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)


def _merge(base: dict[str, Any], override: dict[str, Any], path: str, warnings: list[str]) -> None:
    for key, value in override.items():
        full = f"{path}{key}"
        if key not in base:
            warnings.append(f"Kunci konfigurasi tidak dikenal diabaikan: {full}")
            continue
        default = base[key]
        if isinstance(default, dict):
            if not isinstance(value, dict):
                raise ConfigError(f"'{full}' harus berupa objek")
            _merge(default, value, full + ".", warnings)
            continue
        if default is None:
            if value is not None and not isinstance(value, str):
                raise ConfigError(f"'{full}' harus berupa string atau null")
        elif isinstance(default, bool):
            if not isinstance(value, bool):
                raise ConfigError(f"'{full}' harus berupa boolean")
        elif isinstance(default, list):
            if not isinstance(value, list):
                raise ConfigError(f"'{full}' harus berupa daftar")
        elif isinstance(default, (int, float)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ConfigError(f"'{full}' harus berupa angka")
        elif isinstance(default, str):
            if not isinstance(value, (str, bool)):
                raise ConfigError(f"'{full}' harus berupa string")
        base[key] = value


def default_config_path() -> Path:
    return Path(__file__).resolve().parent.parent / "config.json"


def load_config(explicit: str | None = None) -> Config:
    """Urutan: --config, $RUNBOOK_CONFIG, config.json di samping runbook.py, default bawaan."""
    path: Path | None = None
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise ConfigError(f"File konfigurasi tidak ditemukan: {explicit}")
    elif os.environ.get("RUNBOOK_CONFIG"):
        path = Path(os.environ["RUNBOOK_CONFIG"])
        if not path.is_file():
            raise ConfigError(f"RUNBOOK_CONFIG menunjuk file yang tidak ada: {path}")
    elif default_config_path().is_file():
        path = default_config_path()
    cfg = Config()
    if path is None:
        return cfg
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Gagal membaca konfigurasi {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError("Isi konfigurasi harus berupa objek JSON")
    _merge(cfg.data, raw, "", cfg.warnings)
    cfg.source = str(path)
    if cfg["sub_runbooks"] not in ("auto", True, False):
        raise ConfigError("'sub_runbooks' harus 'auto', true, atau false")
    return cfg
