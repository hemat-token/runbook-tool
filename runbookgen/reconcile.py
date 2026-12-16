"""Rekonsiliasi scan baru dengan task tersimpan + manajemen manual (status, subtask). Tidak pernah menghapus task."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from typing import Optional

from .models import DONE_STATUSES, TASK_STATUSES, Task
from .planner import break_cycles
from .store import Session
from .util import now_iso

TRANSITIONS: dict[str, set[str]] = {
    "OPEN": {"IN_PROGRESS", "BLOCKED", "DEFERRED", "PENDING_VERIFICATION", "COMPLETED", "OBSOLETE"},
    "IN_PROGRESS": {"OPEN", "BLOCKED", "DEFERRED", "PENDING_VERIFICATION", "COMPLETED", "OBSOLETE"},
    "BLOCKED": {"OPEN", "IN_PROGRESS", "DEFERRED", "OBSOLETE"},
    "PENDING_VERIFICATION": {"OPEN", "IN_PROGRESS", "COMPLETED", "REOPENED", "OBSOLETE"},
    "COMPLETED": {"REOPENED"},
    "REOPENED": {"IN_PROGRESS", "BLOCKED", "DEFERRED", "PENDING_VERIFICATION", "COMPLETED", "OBSOLETE", "OPEN"},
    "DEFERRED": {"OPEN", "IN_PROGRESS", "OBSOLETE"},
    "OBSOLETE": {"REOPENED"},
}
ID_RE = re.compile(r"^RB-\d{6}(?:\.\d+)*$")


def parse_status(text: str) -> str:
    s = text.strip().upper().replace("-", "_").replace(" ", "_")
    if s not in TASK_STATUSES:
        raise ValueError(f"Status tidak dikenal: '{text}'. Pilihan: {', '.join(t.lower() for t in TASK_STATUSES)}")
    return s


def blocking_children(sess: Session, task_id: str) -> list[Task]:
    return [c for c in sess.children(task_id) if c.required and c.status not in DONE_STATUSES]


def set_status(sess: Session, task_id: str, new: str, reason: str = "", actor: str = "user", run_id: str = "") -> Task:
    if not ID_RE.match(task_id):
        raise ValueError(f"Format ID task tidak valid: {task_id}")
    t = sess.get_task(task_id)
    if t is None:
        raise LookupError(f"Task tidak ditemukan: {task_id}")
    new = parse_status(new)
    if new == t.status:
        raise ValueError(f"{task_id} sudah berstatus {new}")
    if new not in TRANSITIONS.get(t.status, set()):
        allowed = ", ".join(sorted(TRANSITIONS.get(t.status, set()))) or "-"
        raise ValueError(f"Transisi {t.status} -> {new} tidak diizinkan. Dari {t.status} hanya boleh ke: {allowed}")
    if new == "COMPLETED":
        blockers = blocking_children(sess, task_id)
        if blockers:
            raise ValueError(f"{task_id} tidak bisa COMPLETED: subtask wajib belum selesai ({', '.join(b.id for b in blockers)})")
    prev = t.status
    t.status, t.status_manual, t.updated_at = new, True, now_iso()
    if new in ("OPEN", "REOPENED", "IN_PROGRESS"):
        t.clean_runs = 0
    sess.save_task(t)
    sess.add_event(t.id, "STATUS_CHANGE", run_id=run_id, prev=prev, new=new, reason=reason or "perubahan manual", actor=actor)
    return t


def add_subtask(sess: Session, parent_id: str, title: str, description: str = "", required: bool = True, actor: str = "user") -> Task:
    parent = sess.get_task(parent_id)
    if parent is None:
        raise LookupError(f"Task induk tidak ditemukan: {parent_id}")
    if parent_id.count(".") >= 4:
        raise ValueError("Kedalaman subtask maksimum (5) tercapai")
    if not title.strip():
        raise ValueError("Judul subtask wajib diisi (--title)")
    parent.sub_seq += 1
    now = now_iso()
    child = Task(id=f"{parent_id}.{parent.sub_seq}", parent_id=parent_id, title=title.strip(), description=description.strip(),
                 priority=parent.priority, severity=parent.severity, category=parent.category, status="OPEN", confidence="HIGH",
                 required=required, manual=True, group=parent.group, tier=parent.tier, created_at=now, updated_at=now,
                 first_run=parent.last_run, last_run=parent.last_run, file=parent.file, line=parent.line)
    sess.save_task(child)
    sess.add_event(child.id, "SUBTASK_ADDED", prev="", new="OPEN", reason=f"subtask dari {parent_id}: {title.strip()[:120]}", actor=actor)
    if required and parent.status in ("COMPLETED", "PENDING_VERIFICATION"):
        prev = parent.status
        parent.status = "REOPENED"
        sess.add_event(parent_id, "REOPENED", prev=prev, new="REOPENED", reason=f"subtask wajib baru {child.id} ditambahkan", actor=actor)
    parent.updated_at = now
    sess.save_task(parent)
    return child


def _refresh(t: Task, d: Task, run_id: str, now: str) -> None:
    for name in ("title", "norm_message", "priority", "severity", "category", "confidence", "tool", "file", "line", "column", "symbol",
                 "class_name", "code", "locations", "occurrences", "possible_cause", "required_action", "verification", "context",
                 "source_logs", "group", "tier"):
        setattr(t, name, getattr(d, name))
    merged = list(dict.fromkeys(d.evidence + t.evidence))[:60]
    t.evidence = merged
    t.last_run, t.updated_at, t.clean_runs = run_id, now, 0


def reconcile(sess: Session, run_id: str, drafts: list[Task], complete: bool, logs_scanned: set[str], root: Optional[Path]) -> dict:
    now = now_iso()
    res = {k: [] for k in ("new", "existing", "reopened", "moved", "changed", "resolved_candidate", "completed", "obsolete", "unverified")}
    fp_map = sess.fp_map()
    existing = {t.id: t for t in sess.all_tasks() if not t.manual and t.parent_id is None}
    seen_ids: set[str] = set()
    matched: dict[str, Task] = {}  # fingerprint draft -> task
    unmatched: list[Task] = []

    def on_seen(t: Task, d: Task, change: str = "", reason: str = "") -> None:
        prev = t.status
        _refresh(t, d, run_id, now)
        if change:
            sess.add_event(t.id, change, run_id=run_id, prev=prev, new=prev, reason=reason, evidence="; ".join(d.evidence[:2]))
        if prev in ("COMPLETED", "OBSOLETE", "PENDING_VERIFICATION"):
            t.status = "REOPENED"
            sess.add_event(t.id, "REOPENED", run_id=run_id, prev=prev, new="REOPENED",
                           reason="masalah ditemukan lagi pada scan terbaru", evidence="; ".join(d.evidence[:2]))
            res["reopened"].append(t.id)
        if t.id not in res["moved"] and t.id not in res["changed"] and t.id not in res["reopened"]:
            res["existing"].append(t.id)
        seen_ids.add(t.id)

    for d in drafts:
        tid = fp_map.get(d.fingerprint)
        t = existing.get(tid) if tid else None
        if t is not None and t.id not in seen_ids:
            on_seen(t, d)
            matched[d.fingerprint] = t
        else:
            unmatched.append(d)

    # pencocokan longgar: MOVED (pesan sama, lokasi berbeda) lalu CHANGED (lokasi sama, pesan berbeda)
    def loose(kind: str) -> None:
        nonlocal unmatched
        old_idx: dict[tuple, list[Task]] = defaultdict(list)
        new_idx: dict[tuple, list[Task]] = defaultdict(list)
        key_old = (lambda t: (t.category, t.code or "", t.norm_message)) if kind == "moved" else \
                  (lambda t: (t.category, t.file or "", t.code or "", t.symbol or ""))
        for t in existing.values():
            if t.id not in seen_ids and (kind == "changed" or True):
                old_idx[key_old(t)].append(t)
        for d in unmatched:
            new_idx[key_old(d)].append(d)
        remaining = []
        for d in unmatched:
            k = key_old(d)
            olds, news = old_idx.get(k, []), new_idx.get(k, [])
            ok = len(olds) == 1 and len(news) == 1 and olds[0].id not in seen_ids
            if ok and kind == "moved" and olds[0].file == d.file:
                ok = False
            if ok and kind == "changed" and (not d.file or olds[0].norm_message == d.norm_message):
                ok = False
            if ok:
                t = olds[0]
                old_loc, old_msg = t.location, t.title
                on_seen(t, d, "MOVED" if kind == "moved" else "CHANGED",
                        f"lokasi {old_loc or '-'} -> {d.location or '-'}" if kind == "moved" else f"pesan berubah dari: {old_msg[:100]}")
                res[kind].append(t.id)
                if t.id in res["existing"]:
                    res["existing"].remove(t.id)
                matched[d.fingerprint] = t
                sess.add_fp(d.fingerprint, t.id)
            else:
                remaining.append(d)
        unmatched = remaining

    loose("moved")
    loose("changed")

    for d in unmatched:
        t = Task.from_dict(d.to_dict())
        t.id = sess.next_task_id()
        t.status, t.clean_runs = "OPEN", 0
        sess.add_event(t.id, "NEW", run_id=run_id, prev="", new="OPEN", reason="masalah baru terdeteksi",
                       evidence="; ".join(d.evidence[:2]))
        sess.add_fp(d.fingerprint, t.id)
        existing[t.id] = t
        matched[d.fingerprint] = t
        seen_ids.add(t.id)
        res["new"].append(t.id)
    for fp, t in matched.items():
        sess.add_fp(fp, t.id)

    # task lama yang tidak ditemukan
    for t in list(existing.values()):
        if t.id in seen_ids:
            continue
        if t.status in ("COMPLETED", "OBSOLETE", "BLOCKED", "DEFERRED"):
            continue
        covered = any(s in logs_scanned for s in t.source_logs)
        is_obsolete = False
        if complete and root is not None and t.file and not t.file.startswith(("/", "..")) and not re.match(r"^[A-Za-z]:", t.file):
            is_obsolete = not (root / t.file).exists()
        prev = t.status
        if complete and is_obsolete:
            t.status, t.updated_at = "OBSOLETE", now
            sess.add_event(t.id, "OBSOLETE", run_id=run_id, prev=prev, new="OBSOLETE", reason=f"file sumber {t.file} tidak ada lagi di project")
            res["obsolete"].append(t.id)
        elif complete and covered:
            t.clean_runs += 1
            t.updated_at = now
            if prev in ("OPEN", "IN_PROGRESS", "REOPENED"):
                t.status = "PENDING_VERIFICATION"
                sess.add_event(t.id, "RESOLVED_CANDIDATE", run_id=run_id, prev=prev, new=t.status,
                               reason="tidak ditemukan pada scan lengkap terbaru; menunggu verifikasi")
                res["resolved_candidate"].append(t.id)
            elif prev == "PENDING_VERIFICATION" and t.clean_runs >= 2:
                if blocking_children(sess, t.id):
                    pass
                else:
                    t.status = "COMPLETED"
                    sess.add_event(t.id, "COMPLETED", run_id=run_id, prev=prev, new="COMPLETED",
                                   reason=f"tidak ditemukan pada {t.clean_runs} scan lengkap berturut-turut")
                    res["completed"].append(t.id)
        else:
            res["unverified"].append(t.id)
        existing[t.id] = t

    # dependency + relasi (id stabil), lalu putus siklus
    fp_to_id = {fp: t.id for fp, t in matched.items()}
    fp_to_id.update(sess.fp_map())
    drafts_by_fp = {d.fingerprint: d for d in drafts}
    for fp, t in matched.items():
        d = drafts_by_fp[fp]
        t.dependencies = sorted({fp_to_id[x] for x in d.dep_fps if x in fp_to_id and fp_to_id[x] != t.id})
        t.relations = [{"type": r["type"], "target": fp_to_id[r["dst"]], "confidence": r["confidence"], "reason": r["reason"]}
                       for r in d.relations if r["dst"] in fp_to_id and not r.get("folded")]
    all_by_id = {t.id: t for t in sess.all_tasks()}
    all_by_id.update(existing)
    edges = {tid: set(t.dependencies) for tid, t in all_by_id.items() if t.status not in DONE_STATUSES}
    broken = break_cycles(edges)
    for b in broken:
        tk = all_by_id[b["from"]]
        tk.dependencies = [x for x in tk.dependencies if x != b["to"]]
        existing[tk.id] = tk
    for t in existing.values():
        t.dep_fps, t.rel_fps = [], []
        sess.save_task(t)
    res["broken_edges"] = broken
    return res
