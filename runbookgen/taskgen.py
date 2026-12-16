"""Pembuat draft task dari finding. Tidak menjalankan parsing dan tidak mengubah file."""
from __future__ import annotations

from .categories import meta_for
from .models import PRIORITY_RANK, Relation, Task
from .normalize import Finding
from .rootcause import compute_priority, dependents_count
from .util import normalize_message


def _confidence(f: Finding) -> str:
    p = f.primary
    if p.category == "UNKNOWN_ERROR":
        return "LOW"
    if p.tool == "Generic log pattern":
        return "MEDIUM"
    return "HIGH"


def build_drafts(findings: dict[str, Finding], relations: list[Relation], build_cmd: str, test_cmd: str, run_id: str, now: str) -> list[Task]:
    dep_count = dependents_count(relations)
    rels_by_src: dict[str, list[Relation]] = {}
    for r in relations:
        if not r.folded:
            rels_by_src.setdefault(r.src, []).append(r)
    drafts: list[Task] = []
    for fp, f in findings.items():
        if f.folded_into:  # gejala yang sudah dilipat ke penyebab spesifik bukan task terpisah
            continue
        p = f.primary
        meta = meta_for(p.category)
        verify = list(meta.verify)
        cmds = [c for c in (build_cmd, test_cmd) if c]
        if cmds:
            verify.append("Perintah verifikasi yang terdeteksi untuk project ini: " + " ; ".join(f"`{c}`" for c in cmds))
        actions = list(meta.actions)
        actions.append("Jangan menghapus fungsi, menonaktifkan test, atau memakai suppression hanya agar masalah ini hilang.")
        evidence = list(f.evidence)
        evidence.extend(f.folded)
        t = Task(
            fingerprint=fp, norm_message=normalize_message(p.message), title=p.message, priority=compute_priority(f, dep_count.get(fp, 0)),
            severity=p.severity, category=p.category, confidence=_confidence(f), tool=p.tool, file=p.file, line=p.line, column=p.column,
            symbol=p.symbol, class_name=p.class_name, code=p.code, locations=list(f.locations), occurrences=f.count,
            possible_cause=f"Hipotesis: {meta.cause}", required_action=actions, verification=verify, evidence=evidence[:60],
            context=p.context, source_logs=sorted(f.logs), group=meta.group, tier=meta.tier, first_run=run_id, last_run=run_id,
            created_at=now, updated_at=now,
        )
        t.rel_fps = [r.dst for r in rels_by_src.get(fp, [])]
        t.relations = [r.to_dict() for r in rels_by_src.get(fp, [])]
        t.dep_fps = [r.dst for r in rels_by_src.get(fp, [])
                     if r.type == "DEPENDS_ON" or (r.type in ("CAUSED_BY", "POSSIBLY_CAUSED_BY") and r.confidence in ("HIGH", "MEDIUM"))]
        drafts.append(t)
    drafts.sort(key=lambda t: (PRIORITY_RANK[t.priority], t.tier, t.file or "", t.line or 0, t.fingerprint))
    return drafts
