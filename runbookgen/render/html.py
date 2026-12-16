"""Laporan HTML mandiri (tanpa sumber eksternal). Semua teks dari log di-escape."""
from __future__ import annotations

from html import escape

from ..models import ACTIVE_STATUSES
from . import Report

CSS = """body{font-family:system-ui,sans-serif;margin:1.5rem;color:#1b1f23}table{border-collapse:collapse;width:100%}
th,td{border:1px solid #d0d7de;padding:.35rem .5rem;text-align:left;vertical-align:top;font-size:.9rem}th{background:#f6f8fa}
.CRITICAL{color:#fff;background:#b60205}.HIGH{background:#fbca04}.MEDIUM{background:#fef2c0}.LOW{background:#e1e4e8}.INFO{background:#e1e4e8}
.tag{padding:0 .4rem;border-radius:3px;font-size:.8rem}code,pre{background:#f6f8fa;padding:.1rem .3rem;border-radius:3px}
pre{padding:.5rem;overflow:auto}input{padding:.3rem;margin:.5rem 0;width:20rem}details{margin:.3rem 0}"""
JS = """document.getElementById('q').addEventListener('input',function(e){var v=e.target.value.toLowerCase();
document.querySelectorAll('tbody tr').forEach(function(r){r.style.display=r.textContent.toLowerCase().indexOf(v)<0?'none':''})});"""


def render_html(rep: Report) -> str:
    cfg = rep.cfg["html_report"]
    tasks = sorted((t for t in rep.top_level() if rep.visible(t)), key=rep.sort_key)[: int(cfg["max_tasks"])]
    active = [t for t in rep.top_level() if t.status in ACTIVE_STATUSES]
    rows = []
    for t in tasks:
        ctx = ""
        if t.context:
            ctx = "<pre>" + escape("\n".join(f"{n:>5} | {x}" for n, x in t.context)) + "</pre>"
        actions = "".join(f"<li>{escape(a)}</li>" for a in t.required_action)
        rows.append(
            f"<tr><td>{escape(t.id)}</td><td><span class='tag {escape(t.priority)}'>{escape(t.priority)}</span></td>"
            f"<td>{escape(t.status)}</td><td>{escape(t.category)}</td>"
            f"<td><details><summary>{escape(t.title[:140])}</summary><p>Lokasi: <code>{escape(t.location or '-')}</code></p>"
            f"<p>Bukti: {escape(', '.join(t.evidence[:6]))}</p><p>{escape(t.possible_cause)}</p><ol>{actions}</ol>{ctx}</details></td>"
            f"<td>{escape(', '.join(t.dependencies) or '-')}</td></tr>")
    title = escape(str(cfg["title"]))
    return f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body>
<h1>{title}</h1>
<p>Project <b>{escape(str(rep.project.get('name', '-')))}</b> — run {escape(rep.run_id or '-')} — {escape(rep.generated_at)}</p>
<p>Status build: <b>{escape(str(rep.build.get('status', 'UNKNOWN')))}</b> ({escape(str(rep.build.get('certainty', 'uncertain')))}). {escape(str(rep.build.get('note', '')))}</p>
<p>Task aktif: <b>{len(active)}</b> dari {len(rep.top_level())}</p>
<input id="q" placeholder="Filter task (teks, prioritas, status)…" aria-label="Filter">
<table><thead><tr><th>ID</th><th>Priority</th><th>Status</th><th>Kategori</th><th>Masalah</th><th>Dependencies</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<script>{JS}</script></body></html>
"""
