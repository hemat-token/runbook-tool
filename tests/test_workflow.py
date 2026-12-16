import io
import json
import sqlite3
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from helpers import FIXTURES, TempDir, mkproject
from runbookgen import cli
from runbookgen.config import Config
from runbookgen.pipeline import Options, compare_runs, run_full
from runbookgen.planner import break_cycles, build_graph, find_cycle
from runbookgen.models import Task
from runbookgen.reconcile import add_subtask, set_status
from runbookgen.store import IntegrityError, Store

MAIN_KT = "import okhttp3.OkHttpClient\n" + "\n".join(f"// line {i}" for i in range(2, 44)) + \
          "\nfun a() {\n    val x: Boolean = \"s\"\n}\n" + "\n".join(f"// pad {i}" for i in range(47, 59)) + "\nval c = OkHttpClient()\n"
KOTLIN_LOG = (FIXTURES / "gradle_kotlin.log").read_text()
CLEAN_LOG = "> Task :app:compileDebugKotlin\nBUILD SUCCESSFUL in 3s\n"


def project(d: Path, log: str = KOTLIN_LOG) -> Path:
    return mkproject(d / "proj", {"build.gradle.kts": "", "app/src/main/kotlin/Main.kt": MAIN_KT, "build/build.log": log})


def run(proj: Path, out: Path, **kw):
    opts = Options(project=proj, cfg=kw.pop("cfg", None) or Config(), out_dir=out, **kw)
    return run_full(opts, lambda m: None)


def tasks(out: Path):
    with Store(out).reader() as s:
        return {t.id: t for t in s.all_tasks()}


def by_cat(ts, cat):
    return [t for t in ts.values() if t.category == cat and not t.manual][0]


class Incremental(unittest.TestCase):
    def setUp(self):
        self._t = TempDir()
        self.d = self._t.__enter__()
        self.proj = project(self.d)
        self.out = self.d / "out"
        self.log = self.proj / "build" / "build.log"

    def tearDown(self):
        self._t.__exit__()

    def test_first_run_creates_stable_ids_and_outputs(self):
        r = run(self.proj, self.out)
        self.assertEqual(r["status"], "complete")
        ts = tasks(self.out)
        self.assertEqual(sorted(ts), ["RB-000001", "RB-000002", "RB-000003"])
        for name in ("RUNBOOK.md", "SUMMARY.md", "ai-task.md", "diagnostics.json", "dependency-graph.json", "scan-manifest.json",
                     "history.json", "reports/report.html", "runbook.db", "checkpoints/RUN-000001.json"):
            self.assertTrue((self.out / name).exists(), name)
        tm = by_cat(ts, "TYPE_MISMATCH")
        self.assertEqual(tm.file, "app/src/main/kotlin/Main.kt")
        self.assertEqual(tm.symbol, "a")
        self.assertTrue(tm.context)
        # gejala "Execution failed" dilipat, bukan task terpisah
        self.assertFalse([t for t in ts.values() if "Execution failed" in t.title])

    def test_ids_stable_when_line_moves_and_new_issue_added(self):
        run(self.proj, self.out)
        before = {t.fingerprint: t.id for t in tasks(self.out).values()}
        src = self.proj / "app/src/main/kotlin/Main.kt"
        src.write_text(src.read_text().replace("// line 2\n", "// line 2\n// inserted\n// inserted too\n", 1))
        self.log.write_text(KOTLIN_LOG.replace(":45:12", ":47:12") + "e: file:///x/app/src/main/kotlin/Main.kt:50:1 Unresolved reference: Brand\n")
        r = run(self.proj, self.out)
        after = {t.fingerprint: t.id for t in tasks(self.out).values()}
        for fp, tid in before.items():
            self.assertEqual(after[fp], tid)
        self.assertEqual(len(r["delta"]["new"]), 1)
        self.assertEqual(r["delta"]["new"][0], "RB-000004")
        self.assertEqual(len(r["delta"]["existing"]), 3)

    def test_resolution_lifecycle_and_reopen(self):
        run(self.proj, self.out)
        self.log.write_text(CLEAN_LOG)
        r2 = run(self.proj, self.out)
        ts = tasks(self.out)
        self.assertEqual({t.status for t in ts.values()}, {"PENDING_VERIFICATION"})
        self.assertEqual(len(r2["delta"]["resolved_candidate"]), 3)
        self.log.write_text(CLEAN_LOG + "# changed\n")
        r3 = run(self.proj, self.out)
        self.assertEqual({t.status for t in tasks(self.out).values()}, {"COMPLETED"})
        self.assertEqual(len(r3["delta"]["completed"]), 3)
        self.log.write_text(KOTLIN_LOG)
        r4 = run(self.proj, self.out)
        self.assertEqual({t.status for t in tasks(self.out).values()}, {"REOPENED"})
        self.assertEqual(len(r4["delta"]["reopened"]), 3)
        with Store(self.out).reader() as s:
            kinds = [e["change_type"] for e in s.events("RB-000001")]
        self.assertEqual(kinds, ["NEW", "RESOLVED_CANDIDATE", "COMPLETED", "REOPENED"])

    def test_incomplete_scan_never_resolves_tasks(self):
        run(self.proj, self.out)
        self.log.write_text(CLEAN_LOG)
        (self.proj / "build" / "huge.log").write_text(KOTLIN_LOG * 3)
        cfg = Config()
        cfg.data["max_file_size_mb"] = 0.0004
        r = run(self.proj, self.out, cfg=cfg)
        self.assertEqual(r["status"], "partial")
        self.assertEqual({t.status for t in tasks(self.out).values()}, {"OPEN"})
        self.assertEqual(len(r["delta"]["unverified"]), 3)

    def test_missing_evidence_log_is_unverified_not_resolved(self):
        run(self.proj, self.out)
        self.log.unlink()
        r = run(self.proj, self.out)
        self.assertEqual({t.status for t in tasks(self.out).values()}, {"OPEN"})
        self.assertEqual(len(r["delta"]["unverified"]), 3)

    def test_manual_status_respected_by_scan(self):
        run(self.proj, self.out)
        store = Store(self.out)
        with store.session() as s:
            set_status(s, "RB-000001", "deferred", "nanti")
            set_status(s, "RB-000002", "blocked", "tunggu API")
            set_status(s, "RB-000003", "in_progress")
        self.log.write_text(CLEAN_LOG)
        run(self.proj, self.out)
        ts = tasks(self.out)
        self.assertEqual((ts["RB-000001"].status, ts["RB-000002"].status), ("DEFERRED", "BLOCKED"))
        self.assertEqual(ts["RB-000003"].status, "PENDING_VERIFICATION")

    def test_manual_completed_reopens_if_error_persists(self):
        run(self.proj, self.out)
        with Store(self.out).session() as s:
            set_status(s, "RB-000001", "completed")
        r = run(self.proj, self.out)
        self.assertIn("RB-000001", r["delta"]["reopened"])

    def test_invalid_transition_and_unknown_task(self):
        run(self.proj, self.out)
        with Store(self.out).session() as s:
            set_status(s, "RB-000001", "completed")
        with self.assertRaises(ValueError):
            with Store(self.out).session() as s:
                set_status(s, "RB-000001", "in_progress")
        with self.assertRaises(LookupError):
            with Store(self.out).session() as s:
                set_status(s, "RB-009999", "completed")
        with self.assertRaises(ValueError):
            with Store(self.out).session() as s:
                set_status(s, "RB-000002", "bogus")

    def test_subtasks_and_parent_completion_rule(self):
        run(self.proj, self.out)
        store = Store(self.out)
        with store.session() as s:
            c1 = add_subtask(s, "RB-000001", "Periksa kontrak")
            c2 = add_subtask(s, "RB-000001", "Opsional", required=False)
            n = add_subtask(s, c1.id, "Nested")
        self.assertEqual((c1.id, c2.id, n.id), ("RB-000001.1", "RB-000001.2", "RB-000001.1.1"))
        with self.assertRaises(ValueError):
            with store.session() as s:
                set_status(s, "RB-000001", "completed")
        with store.session() as s:
            set_status(s, "RB-000001.1.1", "completed")
            set_status(s, "RB-000001.1", "completed")
            set_status(s, "RB-000001", "completed")  # subtask opsional tidak menghalangi
            add_subtask(s, "RB-000001", "Wajib baru")
        self.assertEqual(tasks(self.out)["RB-000001"].status, "REOPENED")
        # ID tidak berubah ketika task lain ditambahkan
        self.log.write_text(KOTLIN_LOG + "e: file:///a/Main.kt:5:1 Unresolved reference: Zed\n")
        run(self.proj, self.out)
        self.assertIn("RB-000001.1", tasks(self.out))

    def test_event_log_is_append_only(self):
        run(self.proj, self.out)
        conn = sqlite3.connect(self.out / "runbook.db")
        with self.assertRaises(sqlite3.DatabaseError):
            conn.execute("DELETE FROM events")
        with self.assertRaises(sqlite3.DatabaseError):
            conn.execute("UPDATE events SET reason='x'")

    def test_backup_atomic_failure_and_restore(self):
        run(self.proj, self.out)
        run(self.proj, self.out)
        store = Store(self.out)
        self.assertTrue(store.list_backups())
        before = (self.out / "runbook.db").read_bytes()
        with self.assertRaises(RuntimeError):
            with store.session() as s:
                set_status(s, "RB-000001", "completed")
                raise RuntimeError("gagal di tengah")
        self.assertEqual((self.out / "runbook.db").read_bytes(), before)
        self.assertFalse((self.out / "runbook.db.tmp").exists())
        (self.out / "runbook.db").write_bytes(b"corrupt")
        store.restore("latest")
        self.assertEqual(len(tasks(self.out)), 3)

    def test_integrity_violation_blocks_replace(self):
        run(self.proj, self.out)
        before = (self.out / "runbook.db").read_bytes()
        with self.assertRaises(IntegrityError):
            with Store(self.out).session() as s:
                s.conn.execute("DELETE FROM tasks WHERE id='RB-000001'")  # task hilang
        self.assertEqual((self.out / "runbook.db").read_bytes(), before)

    def test_recovery_when_db_lost_from_backup_and_from_markdown(self):
        run(self.proj, self.out)
        run(self.proj, self.out)
        (self.out / "runbook.db").unlink()
        run(self.proj, self.out)
        self.assertEqual(sorted(tasks(self.out))[:3], ["RB-000001", "RB-000002", "RB-000003"])
        # tanpa backup: impor dari penanda RUNBOOK.md
        import shutil
        shutil.rmtree(self.out / "backups")
        (self.out / "runbook.db").unlink()
        run(self.proj, self.out)
        ts = tasks(self.out)
        self.assertEqual(len(ts), 3)
        self.assertEqual(sorted(ts)[0], "RB-000001")

    def test_runbook_regenerated_from_database_only(self):
        run(self.proj, self.out)
        (self.out / "RUNBOOK.md").unlink()
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main([str(self.proj), "--output", str(self.out), "--reconcile", "-q"])
        self.assertEqual(code, 0)
        self.assertIn("RB-000001", (self.out / "RUNBOOK.md").read_text())

    def test_project_binding(self):
        run(self.proj, self.out)
        other = mkproject(self.d / "other", {"a.log": "ERROR: x\n"})
        with self.assertRaises(Exception) as cm:
            run(other, self.out)
        self.assertEqual(type(cm.exception).__name__, "ProjectMismatch")

    def test_moved_and_changed_detection(self):
        run(self.proj, self.out)
        src = self.proj / "app/src/main/kotlin"
        (src / "Moved.kt").write_text(MAIN_KT)
        (src / "Main.kt").unlink()
        self.log.write_text(KOTLIN_LOG.replace("kotlin/Main.kt", "kotlin/Moved.kt"))
        r = run(self.proj, self.out)
        self.assertEqual(len(r["delta"]["moved"]), 2)
        self.assertEqual(len(r["delta"]["new"]), 0)
        self.assertEqual(len([t for t in tasks(self.out).values() if t.status == "OPEN"]), 3)

    def test_obsolete_when_source_removed(self):
        run(self.proj, self.out)
        (self.proj / "app/src/main/kotlin/Main.kt").unlink()
        self.log.write_text(CLEAN_LOG)
        r = run(self.proj, self.out)
        self.assertTrue(r["delta"]["obsolete"])
        self.assertEqual(tasks(self.out)["RB-000001"].status, "OBSOLETE")

    def test_compare_runs(self):
        run(self.proj, self.out)
        self.log.write_text(KOTLIN_LOG + "e: file:///a/Main.kt:5:1 Unresolved reference: Zed\n")
        run(self.proj, self.out)
        with Store(self.out).reader() as s:
            c = compare_runs(s, "previous")
        self.assertEqual(len(c["new"]["errors"]), 1)
        self.assertEqual((c["from"], c["to"]), ("RUN-000001", "RUN-000002"))

    def test_failed_analysis_recorded_as_incomplete(self):
        run(self.proj, self.out)
        import runbookgen.pipeline as pl
        real = pl.analyze
        pl.analyze = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))
        try:
            with self.assertRaises(RuntimeError):
                run(self.proj, self.out)
        finally:
            pl.analyze = real
        with Store(self.out).reader() as s:
            self.assertEqual(s.runs()[-1]["status"], "incomplete")
        self.assertEqual({t.status for t in tasks(self.out).values()}, {"OPEN"})


class RootCauseAndPlanning(unittest.TestCase):
    def test_dependency_before_references(self):
        with TempDir() as d:
            proj = project(d, KOTLIN_LOG)
            (proj / "build" / "dep.log").write_text((FIXTURES / "gradle_dependency.log").read_text())
            run(proj, d / "out")
            ts = tasks(d / "out")
            dep = by_cat(ts, "MISSING_DEPENDENCY")
            unres = by_cat(ts, "UNRESOLVED_REFERENCE")
            self.assertIn(dep.id, unres.dependencies)
            rel = [r for r in unres.relations if r["target"] == dep.id][0]
            self.assertEqual(rel["confidence"], "HIGH")
            graph = json.loads((d / "out" / "dependency-graph.json").read_text())
            self.assertLess(graph["order"].index(dep.id), graph["order"].index(unres.id))
            self.assertEqual(dep.priority, "HIGH")

    def test_cycle_detection_and_breaking(self):
        edges = {"A": {"B"}, "B": {"C"}, "C": {"A"}, "D": {"A"}}
        self.assertIsNotNone(find_cycle(set(edges), edges))
        broken = break_cycles(edges)
        self.assertEqual(len(broken), 1)
        self.assertIsNone(find_cycle(set(edges), edges))

    def test_graph_order_ignores_completed_dependencies(self):
        a = Task(id="RB-000001", priority="HIGH", status="COMPLETED")
        b = Task(id="RB-000002", priority="HIGH", dependencies=["RB-000001"])
        g = build_graph([a, b])
        self.assertEqual(g["order"], ["RB-000002"])

    def test_syntax_error_cascade(self):
        with TempDir() as d:
            proj = mkproject(d / "p", {"a.py": "x\n" * 20, "build/b.log":
                                       "a.py:3:1: error: expected ';'\na.py:9:2: error: unknown type name 'foo'\n"})
            run(proj, d / "out")
            ts = tasks(d / "out")
            syn = [t for t in ts.values() if t.category == "SYNTAX_ERROR"][0]
            other = [t for t in ts.values() if t.category != "SYNTAX_ERROR"][0]
            self.assertIn(syn.id, other.dependencies)

    def test_priority_critical_for_disk_and_security(self):
        with TempDir() as d:
            proj = mkproject(d / "p", {"build/b.log": "ERROR: No space left on device\n", "reports/s.sarif": (FIXTURES / "sarif.json").read_text()})
            run(proj, d / "out")
            pr = {t.category: t.priority for t in tasks(d / "out").values()}
            self.assertEqual(pr["DISK_SPACE"], "CRITICAL")
            self.assertEqual(pr["SECURITY_VULNERABILITY"], "CRITICAL")

    def test_same_issue_in_multiple_logs_is_one_task(self):
        with TempDir() as d:
            line = "src/a.c:3:1: error: 'x' undeclared\n"
            proj = mkproject(d / "p", {"build/one.log": line + "a\n", "build/two.log": "ci header\n" + line, "src/a.c": "int x;\n"})
            run(proj, d / "out")
            ts = tasks(d / "out")
            self.assertEqual(len(ts), 1)
            self.assertEqual(len(next(iter(ts.values())).evidence), 2)
            # masalah berbeda dengan pesan mirip tidak digabung
            (proj / "build/three.log").write_text("src/a.c:3:1: error: 'y' undeclared\n")
            run(proj, d / "out")
            self.assertEqual(len(tasks(d / "out")), 2)


class BuildStatus(unittest.TestCase):
    def status(self, log, **kw):
        with TempDir() as d:
            proj = mkproject(d / "p", {"build/b.log": log})
            return run(proj, d / "out", **kw)["analysis"].build

    def test_success_without_exit_code_is_uncertain(self):
        b = self.status("> Task :x\nBUILD SUCCESSFUL in 1s\n")
        self.assertEqual((b["status"], b["certainty"]), ("BUILD_SUCCESS", "uncertain"))

    def test_success_with_exit_code_confirmed(self):
        b = self.status("> Task :x\nBUILD SUCCESSFUL in 1s\n", build_exit_code=0)
        self.assertEqual((b["status"], b["certainty"]), ("BUILD_SUCCESS", "confirmed"))

    def test_failure_and_test_failure_and_unknown(self):
        self.assertEqual(self.status((FIXTURES / "gcc.log").read_text())["status"], "BUILD_FAILED")
        self.assertEqual(self.status("FAILED tests/test_calc.py::test_add - AssertionError: assert 3 == 4\n3 failed, 2 passed in 0.1s\n".replace("3 failed", "= 1 failed").replace("0.1s", "0.1s ="))["status"], "TEST_FAILED")
        self.assertEqual(self.status("ERROR:\nsomething\n")["status"] in ("UNKNOWN", "BUILD_FAILED"), True)

    def test_success_marker_with_errors_is_not_success(self):
        b = self.status("BUILD SUCCESSFUL in 1s\nsrc/a.c:1:1: error: boom\n", build_exit_code=0)
        self.assertEqual(b["status"], "PARTIAL_SUCCESS")


class Outputs(unittest.TestCase):
    def setUp(self):
        self._t = TempDir()
        self.d = self._t.__enter__()
        self.proj = project(self.d)
        self.out = self.d / "out"

    def tearDown(self):
        self._t.__exit__()

    def test_secrets_not_in_any_output(self):
        (self.proj / "build" / "s.log").write_text((FIXTURES / "secrets.log").read_text())
        run(self.proj, self.out)
        for p in self.out.rglob("*"):
            if p.is_file() and p.suffix in (".md", ".json", ".html"):
                text = p.read_text(errors="replace")
                self.assertNotIn("hunter2", text, p)
                self.assertNotIn("sk-abcdefghijklmnop", text, p)

    def test_html_escapes_log_content(self):
        (self.proj / "build" / "x.log").write_text("ERROR: <script>alert(1)</script> failed\n")
        run(self.proj, self.out)
        html = (self.out / "reports" / "report.html").read_text()
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_ai_task_contents(self):
        run(self.proj, self.out)
        text = (self.out / "ai-task.md").read_text()
        for needle in ("Jangan menonaktifkan", "Kriteria penyelesaian", "bukan instruksi", "RB-000001", "Main.kt"):
            self.assertIn(needle, text)

    def test_json_outputs_valid_and_spec_fields(self):
        run(self.proj, self.out)
        diag = json.loads((self.out / "diagnostics.json").read_text())
        d = diag["diagnostics"][0]
        for k in ("id", "tool", "severity", "category", "message", "file", "line", "column", "source_log", "source_log_line", "code", "raw_message"):
            self.assertIn(k, d)
        self.assertEqual(d["id"], "DIAG-0001")
        for n in ("dependency-graph.json", "scan-manifest.json", "history.json"):
            json.loads((self.out / n).read_text())

    def test_format_selection_and_filters(self):
        run(self.proj, self.out, formats={"json"})
        self.assertTrue((self.out / "diagnostics.json").exists())
        self.assertFalse((self.out / "RUNBOOK.md").exists())
        run(self.proj, self.out, formats={"markdown"}, only_warnings=True)
        text = (self.out / "RUNBOOK.md").read_text()
        self.assertIn("never used", text)
        self.assertNotIn("### RB-000001", text)  # error disembunyikan dari tampilan, tetapi tetap ada di database
        self.assertEqual(len(tasks(self.out)), 3)

    def test_sub_runbooks_share_one_source_of_truth(self):
        run(self.proj, self.out, sub_runbooks=True)
        sub = (self.out / "runbooks" / "compilation.md").read_text()
        self.assertIn("RB-000001", sub)
        root = (self.out / "RUNBOOK.md").read_text()
        self.assertIn("runbooks/compilation.md", root)
        self.assertNotIn("**Required Action:**", root)
        run(self.proj, self.out, sub_runbooks=False)
        self.assertFalse((self.out / "runbooks" / "compilation.md").exists())

    def test_runbook_markdown_sections(self):
        run(self.proj, self.out)
        text = (self.out / "RUNBOOK.md").read_text()
        for h in ("Project Summary", "Current Progress", "Critical Tasks", "Open Tasks", "In Progress", "Blocked Tasks", "Pending Verification",
                  "Completed Tasks", "Deferred Tasks", "Obsolete Tasks", "Parent and Subtasks", "Recent Changes", "Historical Runs",
                  "Next Recommended Actions"):
            self.assertIn(f"## {h}", text)

    def test_target_project_is_never_modified(self):
        def snapshot():
            return {str(p.relative_to(self.proj)): (p.stat().st_mtime_ns, p.stat().st_size) for p in self.proj.rglob("*") if p.is_file()}
        before = snapshot()
        run(self.proj, self.out)
        self.assertEqual(before, snapshot())

    def test_large_log_streaming_performance(self):
        lines = ["INFO compiling module %d" % i for i in range(150000)]
        lines += [f"src/m{i % 50}.c:{i}:1: error: 'sym{i % 50}' undeclared" for i in range(5000)]
        (self.proj / "build" / "large.log").write_text("\n".join(lines) + "\n")
        t0 = time.time()
        r = run(self.proj, self.out)
        self.assertLess(time.time() - t0, 30)
        self.assertEqual(r["analysis"].aggregator.total, 5000 + 4)
        self.assertLessEqual(len(r["analysis"].aggregator.findings), 60)


class CommandLine(unittest.TestCase):
    def call(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = cli.main(list(argv))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def setUp(self):
        self._t = TempDir()
        self.d = self._t.__enter__()
        self.proj = project(self.d)
        self.out = str(self.d / "out")

    def tearDown(self):
        self._t.__exit__()

    def test_exit_codes(self):
        self.assertEqual(self.call(str(self.proj), "--output", self.out, "-q")[0], 1)
        self.assertEqual(self.call(str(self.proj), "--output", self.out, "-q", "--exit-zero")[0], 0)
        self.assertEqual(self.call(str(self.d / "nope"))[0], 2)
        self.assertEqual(self.call()[0], 2)
        self.assertEqual(self.call(str(self.proj), "--format", "pdf", "--output", self.out)[0], 2)
        self.assertEqual(self.call(str(self.proj), "--max-depth", "-1", "--output", self.out)[0], 2)
        self.assertEqual(self.call(str(self.proj), "-v", "-q", "--output", self.out)[0], 2)

    def test_output_inside_project_refused(self):
        code, _, err = self.call(str(self.proj), "--output", str(self.proj / "o"))
        self.assertEqual(code, 2)
        self.assertIn("read-only", err)

    def test_invalid_config(self):
        bad = self.d / "c.json"
        bad.write_text('{"max_depth": "banyak"}')
        code, _, err = self.call(str(self.proj), "--config", str(bad), "--output", self.out)
        self.assertEqual(code, 2)
        self.assertIn("max_depth", err)
        bad.write_text("{oops")
        self.assertEqual(self.call(str(self.proj), "--config", str(bad), "--output", self.out)[0], 2)

    def test_version_help(self):
        self.assertEqual(self.call("--version")[0], 0)
        self.assertEqual(self.call("--help")[0], 0)

    def test_management_commands(self):
        self.call(str(self.proj), "--output", self.out, "-q")
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--status", "RB-000001", "in_progress", "--reason", "mulai")
        self.assertEqual(c, 0)
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--history", "RB-000001")
        self.assertIn("in_progress".upper(), o)
        self.assertIn("mulai", o)
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--add-subtask", "RB-000001", "--title", "Cek")
        self.assertIn("RB-000001.1", o)
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--show", "RB-000001")
        self.assertIn("RB-000001.1", o)
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--history")
        self.assertIn("RUN-000001", o)
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--checkpoint")
        self.assertEqual(json.loads(o)["run"], "RUN-000001")
        self.assertEqual(self.call(str(self.proj), "--output", self.out, "--status", "RB-000001", "bogus")[0], 2)
        self.assertEqual(self.call(str(self.proj), "--output", self.out, "--status", "RB-9", "open")[0], 2)
        self.assertEqual(self.call(str(self.proj), "--output", self.out, "--show", "RB-000999")[0], 2)
        self.assertIn("IN_PROGRESS", (Path(self.out) / "RUNBOOK.md").read_text())

    def test_management_without_database(self):
        c, _, err = self.call(str(self.proj), "--output", self.out, "--status", "RB-000001", "open")
        self.assertEqual(c, 2)
        self.assertIn("Belum ada database", err)

    def test_history_path_after_flag(self):
        self.call(str(self.proj), "--output", self.out, "-q")
        c, o, _ = self.call("--history", str(self.proj), "--output", self.out)
        self.assertIn("RUN-000001", o)

    def test_build_exit_code_option(self):
        self.call(str(self.proj), "--output", self.out, "-q", "--build-exit-code", "2")
        c, o, _ = self.call(str(self.proj), "--output", self.out, "--checkpoint")
        self.assertEqual(json.loads(o)["build_status"]["certainty"], "confirmed")


if __name__ == "__main__":
    unittest.main()
