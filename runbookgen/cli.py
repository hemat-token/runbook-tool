"""CLI: hanya mengatur alur kerja. Logika ada di modul lain."""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Optional

from . import __version__
from .config import Config, ConfigError, load_config
from .models import ACTIVE_STATUSES
from .pipeline import ALL_FORMATS, Options, ProjectMismatch, build_report, compare_runs, run_full, write_reports
from .reconcile import ID_RE, add_subtask, set_status
from .render.markdown import task_block
from .store import IntegrityError, Store

EXIT_OK, EXIT_FINDINGS, EXIT_USAGE, EXIT_ERROR, EXIT_INTEGRITY = 0, 1, 2, 3, 4
log = logging.getLogger("runbook")

EPILOG = """Exit code: 0 selesai tanpa task aktif CRITICAL/HIGH; 1 selesai tetapi masih ada task CRITICAL/HIGH
(tambahkan --exit-zero untuk selalu 0); 2 kesalahan penggunaan/konfigurasi; 3 kesalahan I/O atau internal;
4 masalah integritas database. Letakkan path project sebelum opsi --history."""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="runbook", description="Ubah log build/compile/test menjadi runbook tugas perbaikan (read-only terhadap project).",
                                epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", nargs="?", help="Path project yang dianalisis")
    p.add_argument("--version", action="version", version=f"runbook {__version__}")
    g = p.add_argument_group("pemindaian")
    g.add_argument("--deep", action="store_true", help="Pindai lebih dalam: batas kedalaman/ukuran dilonggarkan dan semua ekstensi disniff")
    g.add_argument("--max-depth", type=int, metavar="N", help="Kedalaman maksimum scan direktori")
    g.add_argument("--max-file-size", type=int, metavar="MB", help="Ukuran maksimum file log (MB)")
    g.add_argument("--exclude-dir", action="append", default=[], metavar="NAMA", help="Tambah direktori yang dikecualikan (bisa berulang)")
    g.add_argument("--include-dir", action="append", default=[], metavar="NAMA", help="Paksa direktori ikut dipindai walau ada di daftar pengecualian")
    g.add_argument("--log-file", action="append", default=[], metavar="PATH", help="Tambah file/direktori log di luar project (hanya dibaca)")
    g.add_argument("--build-exit-code", type=int, metavar="N", help="Exit code proses build yang menghasilkan log (membuat status build terkonfirmasi)")
    g.add_argument("--config", metavar="FILE", help="Path config.json")
    g.add_argument("--no-cache", action="store_true", help="Jangan memakai cache hasil parse")
    g.add_argument("--no-redact", action="store_true", help="Matikan redaksi token/password (tidak disarankan)")
    o = p.add_argument_group("output")
    o.add_argument("--output", metavar="DIR", help="Direktori output (default ./output/<nama-project>)")
    o.add_argument("--allow-output-in-project", action="store_true", help="Izinkan output berada di dalam project target")
    o.add_argument("--format", default="all", metavar="LIST", help="all atau daftar: markdown,json,html,ai")
    o.add_argument("--only-errors", action="store_true", help="Tampilkan hanya task error pada laporan (rekonsiliasi tetap memakai semua)")
    o.add_argument("--only-warnings", action="store_true", help="Tampilkan hanya task warning pada laporan")
    o.add_argument("--export-ai", action="store_true", help="Pastikan ai-task.md dibuat")
    o.add_argument("--sub-runbooks", dest="sub_runbooks", action="store_true", default=None, help="Paksa pemisahan sub-runbook")
    o.add_argument("--no-sub-runbooks", dest="sub_runbooks", action="store_false", help="Matikan pemisahan sub-runbook")
    o.add_argument("--exit-zero", action="store_true", help="Selalu exit 0 bila analisis berhasil")
    v = p.add_argument_group("verbositas")
    v.add_argument("--verbose", "-v", action="store_true", help="Tampilkan detail proses")
    v.add_argument("--quiet", "-q", action="store_true", help="Hanya tampilkan error")
    m = p.add_argument_group("manajemen task (tanpa scan)")
    m.add_argument("--status", nargs=2, metavar=("ID", "STATUS"), help="Ubah status task, mis. --status RB-000001 completed")
    m.add_argument("--add-subtask", metavar="ID", help="Tambah subtask ke task (butuh --title)")
    m.add_argument("--title", help="Judul subtask")
    m.add_argument("--description", default="", help="Deskripsi subtask")
    m.add_argument("--optional", action="store_true", help="Subtask tidak wajib untuk menyelesaikan task induk")
    m.add_argument("--show", metavar="ID", help="Tampilkan detail satu task")
    m.add_argument("--history", nargs="?", const="", metavar="ID", help="Tanpa ID: riwayat run. Dengan ID: riwayat perubahan task")
    m.add_argument("--compare", metavar="RUN", nargs="?", const="previous", help="Bandingkan run terbaru dengan 'previous' atau ID run")
    m.add_argument("--reconcile", action="store_true", help="Validasi integritas database dan regenerasi laporan dari database (tanpa scan)")
    m.add_argument("--checkpoint", action="store_true", help="Tampilkan checkpoint run terakhir")
    m.add_argument("--restore-backup", nargs="?", const="latest", metavar="FILE", help="Pulihkan database dari backup (default: terbaru)")
    m.add_argument("--rebind-project", action="store_true", help="Izinkan database dipakai untuk path project yang berubah")
    m.add_argument("--reason", default="", help="Alasan perubahan manual (dicatat di riwayat)")
    m.add_argument("--actor", default="user", help="Nama pelaku perubahan manual")
    return p


def _setup_logging(verbose: bool, quiet: bool) -> None:
    level = logging.ERROR if quiet else (logging.DEBUG if verbose else logging.INFO)
    logging.basicConfig(level=level, format="%(message)s", stream=sys.stderr, force=True)


def _parse_formats(text: str) -> set:
    parts = {x.strip().lower() for x in text.split(",") if x.strip()}
    if "all" in parts:
        return set(ALL_FORMATS)
    alias = {"md": "markdown", "markdown": "markdown", "json": "json", "html": "html", "ai": "ai"}
    bad = parts - set(alias)
    if bad or not parts:
        raise ValueError(f"Format tidak dikenal: {', '.join(sorted(bad)) or '(kosong)'}. Pilihan: all, markdown, json, html, ai")
    return {alias[x] for x in parts}


def _resolve_output(args, cfg: Config, project: Path) -> Path:
    raw = args.output or cfg["output_dir"]
    out = Path(raw).expanduser() if raw else Path.cwd() / "output" / (project.name or "project")
    out = out.resolve()
    root = project.resolve()
    inside = out == root or root in out.parents
    if inside and not args.allow_output_in_project:
        raise ValueError(f"Direktori output ({out}) berada di dalam project target. Tool ini read-only terhadap project; "
                         f"pilih --output di luar project atau tambahkan --allow-output-in-project.")
    return out


def _print_summary(result: dict, opts: Options) -> int:
    an, delta = result["analysis"], result["delta"]
    store = Store(opts.out_dir)
    with store.reader() as sess:
        tasks = [t for t in sess.all_tasks() if t.parent_id is None]
    active = [t for t in tasks if t.status in ACTIVE_STATUSES]
    print(f"\n{result['run_id']} ({result['status']}) — status build: {an.build['status']} ({an.build['certainty']})")
    print(f"Log dibaca: {sum(1 for l in an.logs_info if l['status'] == 'parsed')}  Diagnostic: {an.aggregator.total}  "
          f"Task aktif: {len(active)} dari {len(tasks)}")
    print("Delta: " + ", ".join(f"{k}={len(v)}" for k, v in delta.items() if k != "broken_edges" and v))
    for w in an.warnings[:5]:
        print(f"! {w}")
    if result["status"] != "complete":
        print("! Scan tidak lengkap: task lama tidak diubah menjadi selesai/obsolete pada run ini.")
    print(f"Output: {opts.out_dir}")
    return sum(1 for t in active if t.priority in ("CRITICAL", "HIGH"))


def main(argv: Optional[list] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    _setup_logging(args.verbose, args.quiet)
    if args.verbose and args.quiet:
        parser.error("--verbose dan --quiet tidak bisa dipakai bersamaan")
    if args.only_errors and args.only_warnings:
        parser.error("--only-errors dan --only-warnings tidak bisa dipakai bersamaan")
    if args.history is not None and args.history and not ID_RE.match(args.history) and args.project is None:
        args.project, args.history = args.history, ""  # `--history /path` -> path project
    if not args.project:
        parser.error("path project wajib diisi")
    project = Path(args.project).expanduser()
    if not project.is_dir():
        print(f"Error: path project bukan direktori: {project}", file=sys.stderr)
        return EXIT_USAGE
    if args.history and not ID_RE.match(args.history):
        parser.error(f"ID task tidak valid untuk --history: {args.history}")
    for flag, val in (("--status", args.status[0] if args.status else None), ("--add-subtask", args.add_subtask), ("--show", args.show)):
        if val and not ID_RE.match(val):
            parser.error(f"ID task tidak valid untuk {flag}: {val}")
    try:
        cfg = load_config(args.config)
        if args.exclude_dir:
            cfg.data["excluded_dirs"] = list(cfg["excluded_dirs"]) + args.exclude_dir
        if args.include_dir:
            cfg.data["included_dirs"] = list(cfg["included_dirs"]) + args.include_dir
        if args.max_depth is not None:
            if args.max_depth < 0:
                parser.error("--max-depth harus >= 0")
            cfg.data["max_depth"] = args.max_depth
        if args.max_file_size is not None:
            if args.max_file_size <= 0:
                parser.error("--max-file-size harus > 0 (MB)")
            cfg.data["max_file_size_mb"] = args.max_file_size
        formats = _parse_formats(args.format)
        if args.export_ai:
            formats.add("ai")
        out_dir = _resolve_output(args, cfg, project)
        extra = [Path(p).expanduser() for p in args.log_file]
    except (ConfigError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    opts = Options(project=project, cfg=cfg, out_dir=out_dir, formats=formats, deep=args.deep, only_errors=args.only_errors,
                   only_warnings=args.only_warnings, build_exit_code=args.build_exit_code, redact=not args.no_redact,
                   use_cache=not args.no_cache, sub_runbooks=args.sub_runbooks, extra_logs=extra, actor=args.actor,
                   rebind=args.rebind_project)
    store = Store(out_dir, int(cfg["history"]["max_backups"]))
    try:
        for w in cfg.warnings:
            log.warning("Peringatan konfigurasi: %s", w)
        manage = any(x is not None and x is not False for x in (args.status, args.add_subtask, args.show, args.history, args.compare,
                                                                args.checkpoint, args.restore_backup)) or args.reconcile
        if manage:
            return _manage(args, opts, store)
        res = run_full(opts, log.info)
        high = _print_summary(res, opts) if not args.quiet else sum(
            1 for t in _active(store) if t.priority in ("CRITICAL", "HIGH"))
        return EXIT_OK if (args.exit_zero or high == 0) else EXIT_FINDINGS
    except ProjectMismatch as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_INTEGRITY
    except IntegrityError as exc:
        print(f"Error integritas: {exc}", file=sys.stderr)
        return EXIT_INTEGRITY
    except (LookupError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except OSError as exc:
        print(f"Error I/O: {exc}", file=sys.stderr)
        return EXIT_ERROR
    except KeyboardInterrupt:
        print("Dibatalkan. Run ini dicatat sebagai tidak lengkap bila scan sudah dimulai.", file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001
        log.debug("trace", exc_info=True)
        print(f"Error internal: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_ERROR


def _active(store: Store) -> list:
    with store.reader() as sess:
        return [t for t in (sess.all_tasks() if sess else []) if t.parent_id is None and t.status in ACTIVE_STATUSES]


def _manage(args, opts: Options, store: Store) -> int:
    if args.restore_backup:
        src = store.restore(args.restore_backup)
        print(f"Database dipulihkan dari {src}")
        write_reports(opts, None, {})
        return EXIT_OK
    if not store.exists():
        raise LookupError("Belum ada database runbook untuk project ini. Jalankan analisis dulu tanpa opsi manajemen.")
    if args.status:
        with store.session() as sess:
            t = set_status(sess, args.status[0], args.status[1], args.reason, args.actor)
        write_reports(opts, None, {})
        print(f"{t.id}: status sekarang {t.status}")
        return EXIT_OK
    if args.add_subtask:
        with store.session() as sess:
            c = add_subtask(sess, args.add_subtask, args.title or "", args.description, not args.optional, args.actor)
        write_reports(opts, None, {})
        print(f"Subtask dibuat: {c.id}")
        return EXIT_OK
    with store.reader() as sess:
        if args.show:
            t = sess.get_task(args.show)
            if t is None:
                raise LookupError(f"Task tidak ditemukan: {args.show}")
            rep = build_report(opts, sess)
            print(task_block(t, rep))
            for e in sess.events(t.id):
                print(f"{e['ts']}  {e['change_type']:<18} {e['prev_status'] or '-'} -> {e['new_status'] or '-'}  {e['reason']}  ({e['actor']})")
            return EXIT_OK
        if args.history is not None:
            if args.history:
                if sess.get_task(args.history) is None:
                    raise LookupError(f"Task tidak ditemukan: {args.history}")
                for e in sess.events(args.history):
                    print(f"{e['ts']}  {e['change_type']:<18} {e['prev_status'] or '-'} -> {e['new_status'] or '-'}  {e['reason']}  [{e['run_id'] or '-'}, {e['actor']}]")
            else:
                for r in sess.runs():
                    d = r["data"]
                    print(f"{r['id']}  {r['finished_at']}  {r['status']:<10} build={r['build_status']:<28} diag={d.get('diagnostic_count', '-')} "
                          f"baru={len(d.get('new', []))} ada={len(d.get('existing', []))}")
            return EXIT_OK
        if args.compare:
            print(json.dumps(compare_runs(sess, args.compare), indent=2, ensure_ascii=False))
            return EXIT_OK
        if args.checkpoint:
            runs = sess.runs()
            if not runs:
                raise LookupError("Belum ada checkpoint")
            r = runs[-1]
            print(json.dumps({"run": r["id"], "status": r["status"], "finished_at": r["finished_at"], **{k: v for k, v in r["data"].items() if k != "seen"}},
                             indent=2, ensure_ascii=False))
            return EXIT_OK
    if args.reconcile:
        with store.session() as sess:  # validasi dijalankan otomatis saat sesi ditutup
            problems = sess.validate()
        write_reports(opts, None, {})
        print("Database valid; laporan diregenerasi dari database." if not problems else "Masalah: " + "; ".join(problems))
        return EXIT_OK if not problems else EXIT_INTEGRITY
    return EXIT_OK
