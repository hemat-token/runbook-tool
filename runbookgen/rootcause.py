"""Analisis akar masalah dan prioritas. Membedakan fakta (bukti log) dari dugaan (confidence)."""
from __future__ import annotations

import os
import re
from collections import defaultdict

from .languages import EXT_LANG
from .models import CONFIDENCE_RANK, ERROR_SEVERITIES, Relation
from .normalize import Finding

COMPILE_CATS = {"SYNTAX_ERROR", "TYPE_MISMATCH", "UNRESOLVED_REFERENCE", "MISSING_SYMBOL", "NULLABILITY", "COMPILATION_ERROR"}
ENV_ROOTS = {"DISK_SPACE", "MEMORY_ERROR", "PERMISSION_ERROR"}
_STOP = {"could", "not", "find", "resolve", "module", "package", "error", "version", "dependency", "artifact", "library", "import",
         "cannot", "found", "named", "requirement", "matching", "distribution", "satisfies", "gradle", "maven", "with", "from",
         "that", "this", "the", "for", "and", "failed", "unable", "none", "null", "jar", "pom", "central", "repository", "project",
         "unresolved", "reference", "symbol", "class", "variable", "name", "function", "method", "defined", "declared"}
_IMPORT_LINE = re.compile(r"\b(?:import|using|require|from|use|include|#include|extern crate)\b")
MAX_RELATIONS = 5000


def _tokens(msg: str) -> set[str]:
    return {t for t in re.findall(r"[a-z][a-z0-9_]{3,}", msg.lower()) if t not in _STOP}


_FAMILY = {"C": "c", "C++": "c", "Objective-C": "c", "Objective-C++": "c", "Java": "jvm", "Kotlin": "jvm", "Scala": "jvm",
           "JavaScript": "js", "TypeScript": "js"}


def _family(path) -> str:
    """Keluarga bahasa dari ekstensi file; kosong bila tidak diketahui."""
    lang = EXT_LANG.get(os.path.splitext(path or "")[1].lower())
    return _FAMILY.get(lang, lang or "")


def _is_error(f: Finding) -> bool:
    return f.primary.severity in ERROR_SEVERITIES


def analyze(findings: dict[str, Finding]) -> list[Relation]:
    rels: list[Relation] = []
    seen: set[tuple[str, str, str]] = set()

    def add(src, typ, dst, conf, reason, folded=False):
        if src == dst or len(rels) >= MAX_RELATIONS or (src, typ, dst) in seen:
            return
        seen.add((src, typ, dst))
        rels.append(Relation(src, typ, dst, conf, reason, folded))

    items = list(findings.values())
    real = [f for f in items if not f.symptom]
    by_cat: dict[str, list[Finding]] = defaultdict(list)
    for f in real:
        by_cat[f.primary.category].append(f)

    # 0) gejala (ringkasan kegagalan tool) dilipat ke penyebab spesifik bila ada
    for s in (f for f in items if f.symptom):
        cat = s.primary.category
        if cat == "COMPILATION_ERROR":
            cands = [f for f in real if _is_error(f) and (
                (f.primary.category in COMPILE_CATS and f.primary.file) or f.primary.category in ("LINKER_ERROR", "MISSING_DEPENDENCY"))]
            same_log = [f for f in cands if s.primary.source_log in f.logs]
            cands = same_log or cands
        elif cat in ("MISSING_DEPENDENCY", "LINKER_ERROR", "TEST_FAILURE"):
            cands = by_cat.get(cat, [])
        else:
            cands = []
        if not cands:
            continue
        line = f"[ringkasan tool] {s.evidence[0] if s.evidence else ''} {s.primary.message[:160]}".strip()
        for c in cands[:10]:
            if len(c.folded) < 3:
                c.folded.append(line)
            add(s.fingerprint, "CAUSED_BY", c.fingerprint, "HIGH", "Gejala/ringkasan kegagalan tool yang sama dengan diagnostic spesifik", True)
            s.folded_into.append(c.fingerprint)

    # 1) dependency hilang -> referensi/kompilasi yang menyebut dependency itu
    deps = by_cat.get("MISSING_DEPENDENCY", [])[:50]
    if deps:
        dep_tokens = [(d, _tokens(d.primary.message + " " + str(d.primary.extra.get("dep", "")))) for d in deps]
        for f in real:
            if f.primary.category not in ("UNRESOLVED_REFERENCE", "MISSING_SYMBOL") or not f.primary.file:
                continue
            msg = f.primary.message.lower()
            msg_words = _tokens(f.primary.message)
            imports = [t.lower() for _, t in f.primary.context if _IMPORT_LINE.search(t)] + [x.lower() for x in f.primary.extra.get("imports", [])]
            for d, toks in dep_tokens:
                if d is f or not toks:
                    continue
                hit = [ln for ln in imports if any(t in ln for t in toks)]
                if hit and any(w in ln for ln in hit for w in msg_words):
                    add(f.fingerprint, "CAUSED_BY", d.fingerprint, "HIGH", "File mengimpor simbol yang disebut error dari paket dependency yang gagal ditemukan")
                elif hit:
                    add(f.fingerprint, "POSSIBLY_CAUSED_BY", d.fingerprint, "MEDIUM", "File mengimpor paket dari dependency yang gagal ditemukan")
                elif any(t in msg for t in toks):
                    add(f.fingerprint, "POSSIBLY_CAUSED_BY", d.fingerprint, "MEDIUM", "Nama pada pesan error cocok dengan dependency yang gagal ditemukan")

    # 2) masalah lingkungan -> error sesudahnya pada log yang sama (hanya dugaan lemah)
    for env in (f for f in real if f.primary.category in ENV_ROOTS and _is_error(f)):
        n = 0
        for f in real:
            if f is env or not _is_error(f) or f.primary.source_log != env.primary.source_log:
                continue
            if (f.primary.source_log_line or 0) > (env.primary.source_log_line or 0):
                add(f.fingerprint, "POSSIBLY_CAUSED_BY", env.fingerprint, "LOW", "Muncul setelah masalah lingkungan pada log yang sama")
                n += 1
                if n >= 200:
                    break

    # 3) jaringan -> dependency tidak ditemukan
    for net in by_cat.get("NETWORK_ERROR", []):
        for d in deps:
            same = d.primary.source_log == net.primary.source_log
            before = (net.primary.source_log_line or 0) <= (d.primary.source_log_line or 0)
            add(d.fingerprint, "POSSIBLY_CAUSED_BY", net.fingerprint, "MEDIUM" if same and before else "LOW",
                "Kegagalan jaringan pada log yang sama" if same else "Kegagalan jaringan terdeteksi di log lain")

    # 4) error sintaks -> error lain di file yang sama setelah baris sintaks
    syn_by_file: dict[str, list[Finding]] = defaultdict(list)
    for f in by_cat.get("SYNTAX_ERROR", []):
        if f.primary.file and f.primary.line:
            syn_by_file[f.primary.file].append(f)
    if syn_by_file:
        for f in real:
            p = f.primary
            if not _is_error(f) or not p.file or p.file not in syn_by_file or p.category == "SYNTAX_ERROR":
                continue
            for s in syn_by_file[p.file]:
                if (p.line or 0) >= (s.primary.line or 0):
                    add(f.fingerprint, "POSSIBLY_CAUSED_BY", s.fingerprint, "MEDIUM", "Error sintaks sebelumnya pada file yang sama sering memicu error berantai")
                    break

    # 5) test baru bisa diverifikasi setelah kompilasi beres
    compile_roots = [f for f in real if f.primary.category in COMPILE_CATS and _is_error(f) and f.primary.file][:10]
    if compile_roots:
        for t in by_cat.get("TEST_FAILURE", []) + by_cat.get("TEST_TIMEOUT", []):
            fam = _family(t.primary.file)
            for c in compile_roots:
                if not fam or _family(c.primary.file) != fam:
                    continue  # lintas bahasa tidak diasumsikan saling menghalangi
                add(t.fingerprint, "DEPENDS_ON", c.fingerprint, "MEDIUM", "Test baru bisa diverifikasi setelah kompilasi berhasil")
    return rels


def dependents_count(rels: list[Relation]) -> dict[str, int]:
    cnt: dict[str, set[str]] = defaultdict(set)
    for r in rels:
        if r.folded or r.type in ("RELATED_TO", "DEPENDS_ON") or CONFIDENCE_RANK[r.confidence] > CONFIDENCE_RANK["MEDIUM"]:
            continue
        cnt[r.dst].add(r.src)
    return {k: len(v) for k, v in cnt.items()}


_MEDIUM_CATS = {"DEPRECATED_API", "NULLABILITY", "DEPENDENCY_CONFLICT", "MISSING_DEPENDENCY", "TYPE_MISMATCH", "UNRESOLVED_REFERENCE",
                "MISSING_SYMBOL", "LINKER_ERROR", "CONFIGURATION_ERROR", "ENVIRONMENT_ERROR", "NETWORK_ERROR", "RESOURCE_ERROR",
                "TEST_FAILURE", "TEST_TIMEOUT", "SYNTAX_ERROR", "PERMISSION_ERROR"}


def compute_priority(f: Finding, dependents: int) -> str:
    """Prioritas berdasarkan dampak (kategori, jumlah masalah yang bergantung padanya), bukan hanya severity pesan."""
    p = f.primary
    cat, sev = p.category, p.severity
    err = sev in ERROR_SEVERITIES
    if sev == "FATAL":
        return "CRITICAL"
    if cat == "SECURITY_VULNERABILITY":
        return "CRITICAL" if err else "HIGH"
    if err and cat in ("DISK_SPACE", "MEMORY_ERROR"):
        return "CRITICAL"
    if err and dependents >= 5:
        return "CRITICAL"
    if err:
        return "HIGH"
    if cat in _MEDIUM_CATS:
        return "MEDIUM"
    return "LOW"
