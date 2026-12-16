"""Orkestrasi alur kerja: scan -> parse -> normalisasi -> analisis -> rekonsiliasi -> laporan. Tidak berisi logika parsing."""
from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from . import PARSER_VERSION
from .buildstatus import determine_status
from .cache import LogCache
from .config import Config
from .detect import ProjectInfo, detect_project
from .models import Diagnostic, Task
from .normalize import Aggregator, Normalizer
from .parsers import parse_log
from .planner import build_graph
from .reconcile import reconcile
from .redact import Redactor
from .render import Report, should_use_sub_runbooks
from .render.ai import render_ai_task
from .render.html import render_html
from .render.markdown import render_runbook, render_subrunbooks, render_summary
from .rootcause import analyze as analyze_relations
from .scanner import Scanner
from .source import SourceResolver
from .store import IntegrityError, Session, Store
from .taskgen import build_drafts
from .util import atomic_write_text, now_iso, stamp

ALL_FORMATS = {"markdown", "json", "html", "ai"}


class ProjectMismatch(RuntimeError):
    pass


@dataclass
class Options:
    project: Path
    cfg: Config
    out_dir: Path
    formats: set = field(default_factory=lambda: set(ALL_FORMATS))
    deep: bool = False
    only_errors: bool = False
    only_warnings: bool = False
    build_exit_code: Optional[int] = None
    redact: bool = True
    use_cache: bool = True
    sub_runbooks: Optional[bool] = None
    extra_logs: list = field(default_factory=list)
    actor: str = "scan"
    rebind: bool = False


@dataclass
class Analysis:
    project: ProjectInfo
    scan: object
    aggregator: Aggregator
    relations: list
    drafts: list
    build: dict
    markers: dict
    logs_info: list
    test_stats: Optional[dict]
    complete: bool
    warnings: list
    redactions: int = 0


def make_visible(opts_only_errors: bool, opts_only_warnings: bool, cfg: Config) -> Callable[[Task], bool]:
    allowed = {s.upper() for s in cfg["severity_filter"]}
    if opts_only_errors:
        allowed = {"ERROR", "FATAL"}
    elif opts_only_warnings:
        allowed = {"WARNING", "DEPRECATED"}
    if not allowed:
        return lambda t: True
    return lambda t: t.manual or t.severity in allowed


def analyze(opts: Options, log: Callable[[str], None]) -> Analysis:
    cfg = opts.cfg
    root = opts.project.resolve()
    log(f"Memindai {root} …")
    scan = Scanner(root, cfg, output_dir=opts.out_dir, extra_paths=opts.extra_logs, deep=opts.deep, progress=log).scan()
    info = detect_project(root, scan)
    log(f"  {len(scan.logs)} log ditemukan; bahasa: {', '.join(l['name'] for l in info.languages[:4]) or '-'}; "
        f"build system: {', '.join(sorted({b['name'] for b in info.build_systems})[:4]) or '-'}")
    redactor = Redactor(opts.redact and cfg["redaction"]["enabled"], cfg["redaction"]["extra_patterns"])
    resolver = SourceResolver(root, scan.source_index, int(cfg["source_context_lines"]), int(cfg["max_source_file_kb"]))
    norm = Normalizer(resolver, redactor)
    agg = Aggregator(int(cfg["duplicate_detection"]["max_occurrences_per_finding"]), int(cfg["max_diagnostics"]))
    cache = LogCache(opts.out_dir / ".cache" / "logcache.sqlite") if opts.use_cache else None
    markers: dict = {}
    logs_info: list = []
    warnings = list(scan.warnings) + list(cfg.warnings)
    complete = scan.complete
    stats_candidates: list = []
    flag = f"{PARSER_VERSION}:{int(redactor.enabled)}:{','.join(sorted(cfg['disabled_parsers']))}"
    for i, lf in enumerate(scan.logs, 1):
        log(f"  [{i}/{len(scan.logs)}] {lf.rel} ({lf.fmt}, {lf.size} byte)")
        key = f"{lf.sha256}:{flag}"
        cached = cache.get(key) if cache else None
        if cached is not None:
            diags = [Diagnostic.from_dict(x) for x in cached["diags"]]
            for d in diags:
                d.source_log = lf.rel
            mk, stats, err = cached["markers"], cached.get("stats"), None
        else:
            parsed = parse_log(lf, cfg)
            diags, mk, stats, err = parsed.diags, parsed.markers, parsed.test_stats, parsed.error
            if not err:
                for d in diags:
                    d.message, d.raw_message = redactor(d.message), redactor(d.raw_message)
                if cache and len(diags) <= 50000:
                    cache.put(key, {"diags": [d.to_dict() for d in diags], "markers": mk, "stats": stats})
        if err:
            warnings.append(f"Gagal membaca {lf.rel}: {err}")
            complete = False
            logs_info.append({"path": lf.rel, "sha256": lf.sha256, "size": lf.size, "format": lf.fmt, "diagnostics": 0, "status": "error", "error": err})
            continue
        for d in diags:
            agg.add(norm.process(d))
        markers[lf.rel] = mk
        if stats:
            stats_candidates.append(stats)
        logs_info.append({"path": lf.rel, "sha256": lf.sha256, "size": lf.size, "format": lf.fmt, "diagnostics": len(diags), "status": "parsed"})
    if cache:
        cache.close()
    if agg.truncated:
        warnings.append(f"Daftar diagnostic dipotong pada {cfg['max_diagnostics']} entri (total {agg.total}); pengelompokan tetap memakai seluruh diagnostic.")
    findings = agg.findings
    relations = analyze_relations(findings)
    build = determine_status(findings, markers, opts.build_exit_code)
    bcmd, tcmd = info.primary_commands()
    drafts = build_drafts(findings, relations, bcmd, tcmd, "", now_iso())
    stats = max(stats_candidates, key=lambda s: s["total"]) if stats_candidates else None
    return Analysis(info, scan, agg, relations, drafts, build, markers, logs_info, stats, complete, warnings, redactor.count)


# ---------------------------------------------------------------- pemulihan (Existing Runbook Discovery)
_MARK = re.compile(r"<!--rb:(\{.*?\})-->")


def discover(store: Store, out_dir: Path) -> dict:
    return {
        "runbook_md": (out_dir / "RUNBOOK.md").is_file(),
        "database": store.exists(),
        "backups": len(store.list_backups()),
    }


def recover_if_needed(store: Store, out_dir: Path, log: Callable[[str], None]) -> Optional[str]:
    """DB hilang tetapi ada backup/RUNBOOK.md: pulihkan, bukan memulai dari nol."""
    if store.exists():
        return None
    if store.list_backups():
        src = store.restore("latest")
        log(f"Database hilang; dipulihkan dari backup {src.name}")
        return f"dipulihkan dari backup {src.name}"
    md = out_dir / "RUNBOOK.md"
    if md.is_file():
        items = []
        for m in _MARK.finditer(md.read_text(encoding="utf-8", errors="replace")):
            try:
                items.append(json.loads(m.group(1)))
            except ValueError:
                continue
        if items:
            shutil.copy2(md, out_dir / f"RUNBOOK.md.orig-{stamp()}")
            with store.session() as sess:
                top = 0
                for it in items:
                    tid = it.get("id", "")
                    if not re.match(r"^RB-\d{6}$", tid):
                        continue
                    top = max(top, int(tid[3:]))
                    t = Task(id=tid, fingerprint=it.get("fp", ""), title=it.get("title", ""), priority=it.get("priority", "MEDIUM"),
                             severity=it.get("severity", "ERROR"), category=it.get("category", "UNKNOWN_ERROR"),
                             status=it.get("status", "OPEN"), file=it.get("file"), line=it.get("line"), created_at=now_iso(), updated_at=now_iso())
                    sess.save_task(t)
                    if t.fingerprint:
                        sess.add_fp(t.fingerprint, t.id)
                    sess.add_event(t.id, "IMPORTED", prev="", new=t.status, reason="diimpor dari RUNBOOK.md lama karena database hilang", actor="recovery")
                sess.set_meta("next_task_seq", top + 1)
            log(f"Database hilang; {len(items)} task diimpor dari RUNBOOK.md lama (detail dilengkapi saat ditemukan lagi)")
            return f"diimpor {len(items)} task dari RUNBOOK.md"
    return None


# ---------------------------------------------------------------- scan lengkap
def _bound_check(sess: Session, root: Path, rebind: bool) -> None:
    bound = sess.get_meta("project_root")
    if bound and bound != str(root) and not rebind:
        raise ProjectMismatch(f"Database ini milik project lain ({bound}). Pakai --output berbeda atau --rebind-project bila project dipindah.")
    sess.set_meta("project_root", str(root))


def run_full(opts: Options, log: Callable[[str], None]) -> dict:
    store = Store(opts.out_dir, int(opts.cfg["history"]["max_backups"]))
    root = opts.project.resolve()
    disc = discover(store, opts.out_dir)
    recovered = recover_if_needed(store, opts.out_dir, log)
    started = now_iso()
    try:
        an = analyze(opts, log)
    except Exception as exc:  # scan gagal di tengah: catat sebagai run tidak lengkap, jangan ubah task
        with store.session() as sess:
            _bound_check(sess, root, opts.rebind)
            run_id, seq = sess.next_run_id()
            sess.save_run(run_id, seq, started, now_iso(), "incomplete", "UNKNOWN",
                          {"error": f"{type(exc).__name__}: {exc}", "complete": False, "seen": [], "new": [], "existing": []})
        raise
    with store.session() as sess:
        _bound_check(sess, root, opts.rebind)
        run_id, seq = sess.next_run_id()
        for d in an.drafts:
            d.first_run = d.last_run = run_id
        logs_scanned = {li["path"] for li in an.logs_info if li["status"] == "parsed"}
        delta = reconcile(sess, run_id, an.drafts, an.complete, logs_scanned, root)
        status = "complete" if an.complete else "partial"
        tasks = sess.all_tasks()
        graph = build_graph(tasks)
        seen = sorted(set(delta["new"] + delta["existing"] + delta["reopened"] + delta["moved"] + delta["changed"]))
        data = {"started_at": started, "complete": an.complete, "warnings": an.warnings, "logs": an.logs_info,
                "diagnostic_count": an.aggregator.total, "by_severity": an.aggregator.by_severity,
                "finding_count": len(an.aggregator.findings), "build_status": an.build, "test_stats": an.test_stats,
                "seen": seen, "discovery": disc, "recovered": recovered, "redactions": an.redactions,
                **{k: v for k, v in delta.items() if k != "broken_edges"}}
        sess.save_run(run_id, seq, started, now_iso(), status, an.build["status"], data)
        sess.set_meta("project_info", an.project.to_dict())
        sess.set_meta("last_build", an.build)
        sess.set_meta("last_graph", graph)
        sess.set_meta("last_run_id", run_id)
    ck_dir = opts.out_dir / "checkpoints"
    atomic_write_text(ck_dir / f"{run_id}.json", json.dumps({"run": run_id, "status": status, **data}, indent=2, ensure_ascii=False))
    files = sorted(ck_dir.glob("RUN-*.json"))
    for old in files[: max(0, len(files) - int(opts.cfg["history"]["max_checkpoint_files"]))]:
        old.unlink(missing_ok=True)
    write_reports(opts, an, delta)
    return {"run_id": run_id, "status": status, "delta": delta, "analysis": an, "recovered": recovered}


# ---------------------------------------------------------------- laporan dari database
def build_report(opts: Options, sess: Session) -> Report:
    tasks = sess.all_tasks()
    graph = build_graph(tasks)  # selalu dihitung ulang dari task tersimpan agar konsisten dengan status terbaru
    active = sum(1 for t in tasks if t.parent_id is None and t.status not in ("COMPLETED", "OBSOLETE"))
    return Report(tasks=tasks, runs=sess.runs(), events=sess.events(), project=sess.get_meta("project_info", {"name": opts.project.name}),
                  build=sess.get_meta("last_build", {"status": "UNKNOWN", "certainty": "uncertain", "note": "Belum ada scan"}),
                  graph=graph, cfg=opts.cfg, generated_at=now_iso(), run_id=sess.get_meta("last_run_id", ""),
                  visible=make_visible(opts.only_errors, opts.only_warnings, opts.cfg),
                  sub_mode=should_use_sub_runbooks(opts.cfg, active, opts.sub_runbooks))


def _rotate_markdown(out: Path, keep: int) -> None:
    md = out / "RUNBOOK.md"
    if not md.is_file():
        return
    bdir = out / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(md, bdir / f"RUNBOOK-{stamp()}.md")
    olds = sorted(bdir.glob("RUNBOOK-*.md"))
    for o in olds[: max(0, len(olds) - keep)]:
        o.unlink(missing_ok=True)


def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report:
    store = Store(opts.out_dir)
    out = opts.out_dir
    with store.reader() as sess:
        if sess is None:
            raise IntegrityError("Database task belum ada")
        rep = build_report(opts, sess)
    fm = opts.formats
    if "markdown" in fm:
        _rotate_markdown(out, int(opts.cfg["history"]["max_backups"]))
        atomic_write_text(out / "RUNBOOK.md", render_runbook(rep))
        atomic_write_text(out / "SUMMARY.md", render_summary(rep, delta))
        sub_dir = out / "runbooks"
        if rep.sub_mode:
            for name, text in render_subrunbooks(rep).items():
                atomic_write_text(sub_dir / name, text)
        elif sub_dir.is_dir():
            for f in sub_dir.glob("*.md"):  # hanya hapus berkas yang kita buat sendiri
                if "generated by runbookgen" in f.read_text(encoding="utf-8", errors="replace")[:300]:
                    f.unlink()
    if "json" in fm:
        atomic_write_text(out / "dependency-graph.json", json.dumps(rep.graph, indent=2, ensure_ascii=False))
        atomic_write_text(out / "history.json", json.dumps({"runs": rep.runs, "events": rep.events[-5000:]}, indent=2, ensure_ascii=False))
        if an is not None:
            agg = an.aggregator
            atomic_write_text(out / "diagnostics.json", json.dumps({
                "run": rep.run_id, "project": an.project.to_dict(), "build_status": an.build, "total": agg.total,
                "truncated": agg.truncated, "by_severity": agg.by_severity,
                "diagnostics": [d.to_dict() for d in agg.diagnostics],
                "findings": [{"fingerprint": f.fingerprint, "count": f.count, "evidence": f.evidence, "locations": f.locations,
                              "folded_into": f.folded_into, "category": f.primary.category} for f in agg.findings.values()],
                "relations": [r.to_dict() for r in an.relations],
            }, indent=2, ensure_ascii=False))
            atomic_write_text(out / "scan-manifest.json", json.dumps({
                "run": rep.run_id, "complete": an.complete, "files_seen": an.scan.files_seen, "logs": an.logs_info,
                "entries": an.scan.manifest, "warnings": an.warnings}, indent=2, ensure_ascii=False))
    if "html" in fm:
        atomic_write_text(out / "reports" / "report.html", render_html(rep))
    if "ai" in fm:
        atomic_write_text(out / "ai-task.md", render_ai_task(rep))
    return rep


# ---------------------------------------------------------------- perbandingan run
def compare_runs(sess: Session, target: str) -> dict:
    runs = sess.runs()
    if len(runs) < 2:
        raise ValueError("Perbandingan butuh minimal dua run")
    latest = runs[-1]
    if target == "previous":
        prev = runs[-2]
    else:
        match = [r for r in runs if r["id"] == target.upper()]
        if not match:
            raise ValueError(f"Run tidak ditemukan: {target}")
        prev = match[0]
    tasks = {t.id: t for t in sess.all_tasks()}
    a, b = set(prev["data"].get("seen", [])), set(latest["data"].get("seen", []))
    def split(ids):
        return {"errors": sorted(i for i in ids if i in tasks and tasks[i].severity in ("ERROR", "FATAL")),
                "warnings": sorted(i for i in ids if i in tasks and tasks[i].severity in ("WARNING", "DEPRECATED"))}
    return {
        "from": prev["id"], "to": latest["id"], "new": split(b - a), "resolved": split(a - b), "persisting": split(a & b),
        "reappeared": latest["data"].get("reopened", []),
        "build_status": {"from": prev["build_status"], "to": latest["build_status"]},
        "test_stats": {"from": prev["data"].get("test_stats"), "to": latest["data"].get("test_stats")},
    }
