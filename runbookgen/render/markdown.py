"""RUNBOOK.md, sub-runbook, dan SUMMARY.md: semuanya diregenerasi dari database task."""
from __future__ import annotations

import json
from collections import Counter

from ..models import ACTIVE_STATUSES, DONE_STATUSES, PRIORITIES, Task
from ..util import md_fence, md_inline
from . import GENERATED, GROUP_FILES, GROUP_TITLES, Report


def _cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")[:160]


def _marker(t: Task) -> str:
    data = {"id": t.id, "fp": t.fingerprint, "status": t.status, "priority": t.priority, "severity": t.severity,
            "category": t.category, "title": t.title[:200], "file": t.file, "line": t.line}
    return "<!--rb:" + json.dumps(data, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("--", "\\u002d\\u002d") + "-->"


def task_line(t: Task, rep: Report, link: str = "") -> str:
    loc = f" — {md_inline(t.location)}" if t.location else ""
    ref = f"[{t.id}]({link}#{t.id.lower().replace('.', '')})" if link else t.id
    return f"- {ref} **[{t.priority}]** `{t.status}` {t.category}: {md_inline(t.title, 140)}{loc}"


def task_block(t: Task, rep: Report) -> str:
    anchor = t.id.lower().replace(".", "")
    out = [f'<a id="{anchor}"></a>', f"### {t.id} — {_cell(t.title)[:110]}", _marker(t), ""]
    out.append(f"- **Priority:** {t.priority}   **Severity:** {t.severity}   **Category:** {t.category}")
    out.append(f"- **Status:** {t.status}   **Confidence:** {t.confidence}   **Tool:** {t.tool or '-'}")
    if t.parent_id:
        out.append(f"- **Parent:** {t.parent_id}")
    if t.location:
        extra = ""
        if t.symbol or t.class_name:
            extra = " (" + ", ".join(x for x in (f"class {t.class_name}" if t.class_name else "", f"fungsi {t.symbol}" if t.symbol else "") if x) + ")"
        out.append(f"- **Location:** {md_inline(t.location)}{extra}")
    out.append(f"- **Problem:** {md_inline(t.title, 400)}")
    if t.description:
        out.append(f"- **Description:** {t.description}")
    if t.occurrences > 1:
        others = ", ".join(md_inline(l) for l in t.locations[:8])
        out.append(f"- **Occurrences:** {t.occurrences} (masalah yang sama; lokasi: {others}{' …' if len(t.locations) > 8 else ''})")
    if t.evidence:
        out.append("- **Evidence:** " + ", ".join(md_inline(e) for e in t.evidence[:6]) + (" …" if len(t.evidence) > 6 else ""))
    if t.possible_cause:
        out.append(f"- **Possible Cause:** {t.possible_cause}")
    if t.required_action:
        out.append("- **Required Action:**")
        out.extend(f"  {i}. {a}" for i, a in enumerate(t.required_action, 1))
    if t.verification:
        out.append("- **Verification:**")
        out.extend(f"  {i}. {a}" for i, a in enumerate(t.verification, 1))
    deps = [f"{d} ({rep.by_id[d].status})" if d in rep.by_id else d for d in t.dependencies]
    out.append(f"- **Dependencies:** {', '.join(deps) if deps else 'tidak ada'}")
    rels = [f"{r['type']} {r['target']} [{r['confidence']}] — {r['reason']}" for r in t.relations[:6]]
    if rels:
        out.append("- **Relations:** " + "; ".join(rels))
    kids = rep.children_of(t.id)
    if kids:
        out.append("- **Subtasks:** " + ", ".join(f"{k.id} (`{k.status}`{'' if k.required else ', opsional'})" for k in kids))
    out.append(f"- **First seen:** {t.first_run or '-'}   **Last seen:** {t.last_run or '-'}")
    if t.context:
        out.append("")
        out.append(md_fence("\n".join(f"{n:>5} | {txt}" for n, txt in t.context)))
    return "\n".join(out) + "\n"


def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str:
    out = [f"## {title}", ""]
    if not tasks:
        return "\n".join(out + ["_Tidak ada._", ""])
    for t in tasks:
        if detailed and cap[0] > 0 and not group_links:
            out.append(task_block(t, rep))
            cap[0] -= 1
        else:
            link = f"runbooks/{GROUP_FILES.get(t.group, 'environment.md')}" if group_links else ""
            out.append(task_line(t, rep, link))
    out.append("")
    return "\n".join(out)


def render_runbook(rep: Report) -> str:
    top = [t for t in rep.top_level()]
    vis = sorted((t for t in top if rep.visible(t)), key=rep.sort_key)
    counts = rep.counts_by_status()
    total = len(top)
    done = counts.get("COMPLETED", 0) + counts.get("OBSOLETE", 0)
    pct = f"{100 * done // total}%" if total else "-"
    cap = [int(rep.cfg["markdown_max_detailed"])]
    p = rep.project
    out = ["# RUNBOOK", "", GENERATED, ""]
    out += ["## Project Summary", "",
            f"- **Project:** {p.get('name', '-')}",
            "- **Bahasa:** " + (", ".join(f"{l['name']} ({l['files']})" for l in p.get("languages", [])[:8]) or "tidak terdeteksi"),
            "- **Build system:** " + (", ".join(sorted({b['name'] for b in p.get('build_systems', [])})) or "tidak terdeteksi"),
            f"- **Status build terakhir:** {rep.build.get('status', 'UNKNOWN')} ({rep.build.get('certainty', 'uncertain')}) — {rep.build.get('note', '')}",
            f"- **Run terakhir:** {rep.run_id or '-'}   **Dibuat:** {rep.generated_at}", ""]
    out += ["## Current Progress", "", f"Selesai/tidak relevan: **{done} dari {total}** task ({pct}).", "",
            "| Status | Jumlah |", "|---|---|"]
    out += [f"| {s} | {n} |" for s, n in sorted(counts.items())] or ["| - | 0 |"]
    out.append("")
    detailed = not rep.sub_mode
    active = [t for t in vis if t.status in ACTIVE_STATUSES]
    out.append(_section("Critical Tasks", [t for t in active if t.priority == "CRITICAL"], rep, detailed, rep.sub_mode, cap))
    out.append(_section("Open Tasks", [t for t in active if t.status in ("OPEN", "REOPENED") and t.priority != "CRITICAL"], rep, detailed, rep.sub_mode, cap))
    out.append(_section("In Progress", [t for t in active if t.status == "IN_PROGRESS" and t.priority != "CRITICAL"], rep, detailed, rep.sub_mode, cap))
    out.append(_section("Blocked Tasks", [t for t in active if t.status == "BLOCKED" and t.priority != "CRITICAL"], rep, detailed, rep.sub_mode, cap))
    out.append(_section("Pending Verification", [t for t in active if t.status == "PENDING_VERIFICATION" and t.priority != "CRITICAL"], rep, detailed, rep.sub_mode, cap))
    out.append(_section("Completed Tasks", [t for t in vis if t.status == "COMPLETED"], rep, False, False, cap))
    out.append(_section("Deferred Tasks", [t for t in vis if t.status == "DEFERRED"], rep, False, False, cap))
    out.append(_section("Obsolete Tasks", [t for t in vis if t.status == "OBSOLETE"], rep, False, False, cap))
    out += ["## Parent and Subtasks", ""]
    parents = [t for t in top if rep.children_of(t.id)]
    if not parents:
        out += ["_Belum ada subtask._", ""]
    for t in parents:
        out.append(f"- **{t.id}** `{t.status}` {md_inline(t.title, 100)}")
        stack = [(c, 1) for c in reversed(rep.children_of(t.id))]
        while stack:
            c, depth = stack.pop()
            out.append("  " * depth + f"- {c.id} `{c.status}`{'' if c.required else ' (opsional)'} {md_inline(c.title, 100)}")
            stack.extend((k, depth + 1) for k in reversed(rep.children_of(c.id)))
    out.append("")
    out += ["## Recent Changes", ""]
    if rep.events:
        out += ["| Waktu | Task | Perubahan | Status | Alasan |", "|---|---|---|---|---|"]
        for e in reversed(rep.events[-30:]):
            out.append(f"| {e['ts']} | {e['task_id']} | {e['change_type']} | {_cell(e['prev_status'] or '-')} → {_cell(e['new_status'] or '-')} | {_cell(e['reason'])} |")
    else:
        out.append("_Belum ada perubahan._")
    out += ["", "## Historical Runs", ""]
    if rep.runs:
        out += ["| Run | Waktu | Lengkap? | Status build | Diagnostic | Baru | Masih ada |", "|---|---|---|---|---|---|---|"]
        for r in reversed(rep.runs[-15:]):
            d = r["data"]
            out.append(f"| {r['id']} | {r['finished_at']} | {r['status']} | {r['build_status']} | {d.get('diagnostic_count', '-')} | {len(d.get('new', []))} | {len(d.get('existing', []))} |")
    else:
        out.append("_Belum ada run._")
    out += ["", "## Next Recommended Actions", ""]
    ready = [rep.by_id[i] for i in rep.graph.get("ready", []) if i in rep.by_id and rep.by_id[i].status in ACTIVE_STATUSES and rep.visible(rep.by_id[i])]
    if ready:
        out.append("Kerjakan berurutan (task tanpa dependency yang belum selesai):")
        out.append("")
        out += [f"{i}. {t.id} **[{t.priority}]** {t.category}: {md_inline(t.title, 100)}" for i, t in enumerate(ready[:10], 1)]
    else:
        out.append("Tidak ada task aktif yang siap dikerjakan.")
    cmds = [c for b in p.get("build_systems", [])[:1] for c in (b["build_cmd"], b["test_cmd"])]
    out += ["", "Setelah perbaikan, jalankan ulang build/test" + (": " + " ; ".join(f"`{c}`" for c in cmds) if cmds else "") +
            " lalu jalankan `runbook` lagi agar status task diperbarui."]
    if rep.graph.get("has_cycles"):
        out += ["", f"> Peringatan: {len(rep.graph['broken_edges'])} siklus dependency diputus otomatis (lihat dependency-graph.json)."]
    return "\n".join(out).rstrip() + "\n"


def render_subrunbooks(rep: Report) -> dict:
    files = {}
    top = [t for t in rep.top_level() if rep.visible(t)]
    for group, fname in GROUP_FILES.items():
        mine = sorted((t for t in top if t.group == group), key=rep.sort_key)
        out = [f"# Runbook: {GROUP_TITLES[group]}", "", GENERATED,
               "Status dikelola oleh satu database task; ringkasan ada di [RUNBOOK.md](../RUNBOOK.md).", ""]
        if not mine:
            out.append("_Tidak ada task._")
        for t in mine:
            out.append(task_block(t, rep) if t.status not in DONE_STATUSES else task_line(t, rep))
            out.append("")
        files[fname] = "\n".join(out).rstrip() + "\n"
    return files


def render_summary(rep: Report, delta: dict) -> str:
    top = rep.top_level()
    active = [t for t in top if t.status in ACTIVE_STATUSES]
    out = ["# SUMMARY", "", GENERATED, "",
           f"- Project: **{rep.project.get('name', '-')}**",
           f"- Run: **{rep.run_id or '-'}** pada {rep.generated_at}",
           f"- Status build: **{rep.build.get('status', 'UNKNOWN')}** ({rep.build.get('certainty', 'uncertain')}) — {rep.build.get('note', '')}",
           f"- Task aktif: **{len(active)}** dari {len(top)} total", ""]
    by_p = Counter(t.priority for t in active)
    out += ["## Berdasarkan prioritas", "", "| Priority | Aktif |", "|---|---|"] + [f"| {p} | {by_p.get(p, 0)} |" for p in PRIORITIES if by_p.get(p)]
    if not by_p:
        out.append("| - | 0 |")
    by_c = Counter(t.category for t in active)
    out += ["", "## Berdasarkan kategori", "", "| Kategori | Aktif |", "|---|---|"] + [f"| {c} | {n} |" for c, n in by_c.most_common()]
    if not by_c:
        out.append("| - | 0 |")
    if delta:
        out += ["", "## Perubahan pada run ini", ""]
        for k in ("new", "existing", "reopened", "moved", "changed", "resolved_candidate", "completed", "obsolete", "unverified"):
            out.append(f"- {k}: {len(delta.get(k, []))}")
    out += ["", "## Task teratas", ""]
    for t in sorted(active, key=rep.sort_key)[:10]:
        out.append(task_line(t, rep))
    return "\n".join(out).rstrip() + "\n"
