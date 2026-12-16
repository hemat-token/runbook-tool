"""Driver parsing: memilih parser sesuai format log dan menjalankannya secara streaming."""
from __future__ import annotations

import html as htmllib
import re
from dataclasses import dataclass, field
from typing import Iterator, Optional

from ..config import Config
from ..reader import iter_lines
from ..scanner import LogFile
from ..util import strip_ansi
from .markers import Markers
from .structured import PARSERS as STRUCTURED_PARSERS
from .text import TEXT_PARSERS, line_may_match


@dataclass
class ParsedLog:
    diags: list = field(default_factory=list)
    markers: list = field(default_factory=list)
    test_stats: Optional[dict] = None
    error: Optional[str] = None


def available_parsers() -> list[str]:
    return [p.name for p in TEXT_PARSERS] + list(STRUCTURED_PARSERS) + ["html"]


def _html_lines(path, encoding: str) -> Iterator[tuple[int, str]]:
    text = path.read_text(encoding=encoding, errors="replace")
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", text)
    text = re.sub(r"(?i)<br\s*/?>|</(?:p|div|li|tr|pre|h\d)>", "\n", text)
    text = htmllib.unescape(re.sub(r"<[^>]+>", " ", text))
    for no, line in enumerate(text.splitlines(), 1):
        yield no, line.strip()[:4000]


def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog:
    disabled = set(cfg["disabled_parsers"])
    parsers = [cls() for cls in TEXT_PARSERS if cls.name not in disabled]
    markers = Markers()
    result = ParsedLog()
    stateful = [p for p in parsers if type(p).busy is not False]  # parser dengan blok multi-baris
    gate = line_may_match if use_gate else None
    idle = True  # tidak ada parser di tengah blok multi-baris; baris yang dilewati tidak mengubah state
    for no, raw in lines:
        line = strip_ansi(raw)
        markers.feed(no, line)
        if gate and idle and not gate(line):
            continue
        for p in parsers:
            out, consumed = p.feed(no, line)
            if out:
                result.diags.extend(out)
            if consumed:
                break
        idle = True
        for p in stateful:
            if p.busy:
                idle = False
                break
    for p in parsers:
        result.diags.extend(p.finish())
    result.markers = markers.items
    result.test_stats = markers.test_stats()
    return result


def parse_log(lf: LogFile, cfg: Config) -> ParsedLog:
    """Parse satu log. Kegagalan satu log tidak boleh menghentikan analisis: dikembalikan sebagai error."""
    try:
        if lf.fmt in STRUCTURED_PARSERS:
            if lf.fmt in cfg["disabled_parsers"]:
                return ParsedLog(error=f"parser {lf.fmt} dinonaktifkan")
            diags, stats = STRUCTURED_PARSERS[lf.fmt](lf.path, lf.encoding)
            res = ParsedLog(diags=diags, test_stats=stats or None)
            for i, d in enumerate(res.diags):
                if not d.source_log_line:
                    d.source_log_line = i + 1 if lf.fmt not in ("jsonl",) else d.source_log_line
        elif lf.fmt == "html":
            res = _parse_text(_html_lines(lf.path, lf.encoding), cfg)
        else:
            res = _parse_text(iter_lines(lf.path, lf.encoding), cfg)
    except Exception as exc:  # noqa: BLE001 - satu log rusak tidak boleh menjatuhkan seluruh scan
        return ParsedLog(error=f"{type(exc).__name__}: {exc}")
    for d in res.diags:
        d.source_log = lf.rel
    return res
