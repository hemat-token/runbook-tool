"""Parser format terstruktur: SARIF, JUnit XML, Checkstyle XML, ESLint JSON, JSONL."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .base import make, norm_sev


def _uri(u: str) -> str:
    return re.sub(r"^file:/{2,3}", "/", u) if u.startswith("file:") else u


def parse_sarif(path: Path, encoding: str) -> tuple[list, dict]:
    data = json.loads(path.read_text(encoding=encoding, errors="replace"))
    out: list = []
    for run in data.get("runs", []) or []:
        driver = ((run.get("tool") or {}).get("driver") or {})
        tool = driver.get("name") or "SARIF tool"
        rules = {}
        for i, r in enumerate(driver.get("rules") or []):
            rules[r.get("id")] = r
            rules[i] = r
        for res in run.get("results", []) or []:
            level = (res.get("level") or "warning").lower()
            sev = {"error": "ERROR", "warning": "WARNING", "note": "NOTE", "none": "INFO"}.get(level, "WARNING")
            rule_id = res.get("ruleId")
            rule = rules.get(rule_id) or rules.get((res.get("rule") or {}).get("index")) or {}
            props = {**(rule.get("properties") or {}), **(res.get("properties") or {})}
            tags = [str(t).lower() for t in props.get("tags", [])]
            security = "security" in tags or "security-severity" in props or \
                bool(re.search(r"codeql|semgrep|trivy|snyk|bandit|gosec|sonar|grype|checkov", tool, re.I))
            text = ((res.get("message") or {}).get("text")) or ((res.get("message") or {}).get("markdown")) or "(tanpa pesan)"
            loc = ((res.get("locations") or [{}])[0].get("physicalLocation") or {})
            uri = (loc.get("artifactLocation") or {}).get("uri")
            region = loc.get("region") or {}
            d = make(tool, sev, text, 0, file=_uri(uri) if uri else None, line=region.get("startLine"), column=region.get("startColumn"),
                     code=str(rule_id) if rule_id else None, kind="security" if security else "lint", raw=text)
            if security and sev in ("NOTE", "INFO"):
                d.severity = "WARNING"
            out.append(d)
    return out, {}


def _refuse_dtd(path: Path) -> None:
    with open(path, "rb") as f:
        head = f.read(65536)
    if b"<!ENTITY" in head or b"<!DOCTYPE" in head and b"[" in head.split(b"<!DOCTYPE", 1)[1][:2000]:
        raise ValueError("XML berisi DTD/ENTITY internal, ditolak demi keamanan")


def parse_junit(path: Path, encoding: str) -> tuple[list, dict]:
    _refuse_dtd(path)
    out: list = []
    total = failed = skipped = 0
    for _event, el in ET.iterparse(str(path), events=("end",)):
        if el.tag != "testcase":
            continue
        total += 1
        name = el.get("name") or "?"
        cls = el.get("classname") or ""
        file = el.get("file")
        fail = el.find("failure")
        err = el.find("error")
        skip = el.find("skipped")
        if skip is not None:
            skipped += 1
        bad = fail if fail is not None else err
        if bad is not None:
            failed += 1
            body = (bad.text or "").strip()
            text = bad.get("message") or (body.splitlines()[0] if body else "gagal")
            msg = f"Test gagal: {cls}.{name}" if cls else f"Test gagal: {name}"
            msg += f" - {text}" if text else ""
            d = make("JUnit XML", "ERROR", msg, 0, file=file, kind="test", symbol=name, class_name=cls or None,
                     raw=(bad.text or "").strip()[:1500] or msg)
            d.extra["junit_type"] = bad.get("type")
            out.append(d)
        el.clear()
    return out, {"total": total, "failed": failed, "skipped": skipped}


def parse_checkstyle(path: Path, encoding: str) -> tuple[list, dict]:
    _refuse_dtd(path)
    out: list = []
    current = None
    for event, el in ET.iterparse(str(path), events=("start", "end")):
        if event == "start" and el.tag == "file":
            current = el.get("name")
        elif event == "end" and el.tag == "error":
            sev = norm_sev(el.get("severity") or "error")
            out.append(make("Checkstyle", sev, el.get("message") or "(tanpa pesan)", 0, file=current, line=el.get("line"),
                            column=el.get("column"), code=el.get("source"), kind="lint", raw=el.get("message") or ""))
            el.clear()
    return out, {}


def parse_eslint(path: Path, encoding: str) -> tuple[list, dict]:
    data = json.loads(path.read_text(encoding=encoding, errors="replace"))
    out: list = []
    for item in data if isinstance(data, list) else []:
        file = item.get("filePath")
        for m in item.get("messages", []) or []:
            sev = "ERROR" if m.get("severity") == 2 or m.get("fatal") else "WARNING"
            out.append(make("ESLint", sev, m.get("message") or "(tanpa pesan)", 0, file=file, line=m.get("line"), column=m.get("column"),
                            code=m.get("ruleId"), kind="lint", raw=m.get("message") or ""))
    return out, {}


def parse_jsonl(path: Path, encoding: str) -> tuple[list, dict]:
    out: list = []
    with open(path, "r", encoding=encoding, errors="replace") as f:
        for no, line in enumerate(f, 1):
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            level = str(rec.get("level") or rec.get("severity") or "").lower()
            if level not in ("error", "fatal", "critical", "warn", "warning", "severe"):
                continue
            msg = str(rec.get("message") or rec.get("msg") or "")
            if not msg:
                continue
            d = make("JSON log", norm_sev(level), msg, no, file=rec.get("file") or rec.get("path"),
                     line=rec.get("line"), column=rec.get("column"), code=rec.get("code"), kind="build", raw=msg)
            out.append(d)
    return out, {}


PARSERS = {"sarif": parse_sarif, "junit": parse_junit, "checkstyle": parse_checkstyle, "eslint": parse_eslint, "jsonl": parse_jsonl}
