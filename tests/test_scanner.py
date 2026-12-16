import os
import unittest

from helpers import FIXTURES, TempDir, mkproject
from runbookgen.config import Config
from runbookgen.detect import detect_project
from runbookgen.scanner import Scanner
from runbookgen.source import SourceResolver

LOG = (FIXTURES / "gcc.log").read_text()


def scan(root, cfg=None, **kw):
    return Scanner(root, cfg or Config(), **kw).scan()


class Discovery(unittest.TestCase):
    def test_recursive_and_exclusions(self):
        with TempDir() as d:
            mkproject(d, {"build/reports/b.log": LOG, "node_modules/x/err.log": LOG, "a/b/c/test.txt": "ERROR: boom\n",
                          "package.json": '{"name":"x"}', "tsconfig.json": "{}", "notes.txt": "hello"})
            r = scan(d)
            self.assertEqual([l.rel for l in r.logs], ["a/b/c/test.txt", "build/reports/b.log"])

    def test_include_override_of_excluded_dir(self):
        with TempDir() as d:
            mkproject(d, {"vendor/out.log": LOG})
            cfg = Config()
            cfg.data["included_dirs"] = ["vendor"]
            self.assertEqual([l.rel for l in scan(d, cfg).logs], ["vendor/out.log"])

    def test_duplicates_by_hash(self):
        with TempDir() as d:
            mkproject(d, {"a.log": LOG, "b.log": LOG})
            r = scan(d)
            self.assertEqual(len(r.logs), 1)
            self.assertTrue(any(m["status"] == "duplicate" for m in r.manifest))

    def test_depth_limit(self):
        with TempDir() as d:
            mkproject(d, {"a/b/c/d/deep.log": LOG, "top.log": LOG + "x"})
            cfg = Config()
            cfg.data["max_depth"] = 1
            r = scan(d, cfg)
            self.assertEqual([l.rel for l in r.logs], ["top.log"])
            self.assertTrue(r.warnings)

    @unittest.skipIf(os.name == "nt", "symlink butuh hak khusus di Windows")
    def test_symlink_loop_and_symlinked_file_not_followed(self):
        with TempDir() as d:
            mkproject(d, {"real/x.log": LOG})
            os.symlink(d, d / "real" / "loop")
            os.symlink(d / "real" / "x.log", d / "link.log")
            r = scan(d)
            self.assertEqual([l.rel for l in r.logs], ["real/x.log"])
            self.assertTrue(any(m["status"] == "skipped" for m in r.manifest))

    def test_too_large_marks_incomplete(self):
        with TempDir() as d:
            mkproject(d, {"big.log": LOG * 5})
            cfg = Config()
            cfg.data["max_file_size_mb"] = 0.0001
            r = scan(d, cfg)
            self.assertFalse(r.complete)
            self.assertEqual(r.logs, [])

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "root/Windows tidak menegakkan izin file seperti POSIX")
    def test_permission_denied(self):
        with TempDir() as d:
            mkproject(d, {"ok.log": LOG, "secret/x.log": LOG + "y"})
            os.chmod(d / "secret", 0)
            try:
                r = scan(d)
            finally:
                os.chmod(d / "secret", 0o755)
            self.assertFalse(r.complete)
            self.assertIn("ok.log", [l.rel for l in r.logs])

    def test_unreadable_file_permission_error_recorded(self):
        with TempDir() as d:
            mkproject(d, {"ok.log": LOG})
            p = d / "bad.log"
            p.write_text(LOG + "z")
            import runbookgen.scanner as sc
            real = sc.read_head_tail

            def boom(path, size, *a, **k):
                if path.name == "bad.log":
                    raise PermissionError("denied")
                return real(path, size, *a, **k)
            sc.read_head_tail = boom
            try:
                r = scan(d)
            finally:
                sc.read_head_tail = real
            self.assertFalse(r.complete)
            self.assertTrue(any(m["status"] == "unreadable" for m in r.manifest))

    def test_output_dir_excluded(self):
        with TempDir() as d:
            mkproject(d, {"out/x.log": LOG, "keep.log": LOG + "q"})
            r = scan(d, output_dir=d / "out")
            self.assertEqual([l.rel for l in r.logs], ["keep.log"])

    def test_structured_signature_required(self):
        with TempDir() as d:
            mkproject(d, {"data.json": '{"a": 1}', "pom.xml": "<project/>", "j.xml": (FIXTURES / "junit.xml").read_text()})
            self.assertEqual([l.rel for l in scan(d).logs], ["j.xml"])

    def test_explicit_extra_log_outside_project(self):
        with TempDir() as d, TempDir() as ext:
            mkproject(ext, {"ci.txt": "plain text without signature\n"})
            r = scan(d, extra_paths=[ext / "ci.txt"])
            self.assertEqual(len(r.logs), 1)


class Detection(unittest.TestCase):
    def test_multi_language_and_build_systems(self):
        with TempDir() as d:
            mkproject(d, {"build.gradle.kts": 'plugins { kotlin("multiplatform") }', "src/A.kt": "", "web/package.json": "{}",
                          "web/yarn.lock": "", "web/a.ts": "", "py/pyproject.toml": "[tool.poetry]\nname='x'", "py/m.py": "",
                          "app/pubspec.yaml": "dependencies:\n  flutter:\n    sdk: flutter\n", "app/lib/main.dart": "",
                          "Cargo.toml": "", "src/main.rs": "", "x.sql": "", "Makefile": ""})
            info = detect_project(d, scan(d))
            langs = {l["name"] for l in info.languages}
            self.assertTrue({"Kotlin", "Kotlin Multiplatform", "TypeScript", "Python", "Dart", "Flutter", "Rust", "SQL"} <= langs)
            names = {b["name"] for b in info.build_systems}
            self.assertTrue({"Gradle", "Yarn", "Poetry", "Flutter", "Cargo", "Make"} <= names)
            self.assertNotIn("npm", names)

    def test_no_manifest_gives_honest_note(self):
        with TempDir() as d:
            mkproject(d, {"a.py": ""})
            info = detect_project(d, scan(d))
            self.assertEqual(info.build_systems, [])
            self.assertTrue(any("tidak terdeteksi" in n for n in info.notes))


class SourceResolution(unittest.TestCase):
    def setUp(self):
        self._t = TempDir()
        self.d = self._t.__enter__()
        mkproject(self.d, {
            "app/src/Main.kt": "import okhttp3.OkHttpClient\n\nclass Main {\n    fun run(flag: Boolean) {\n        val a = 1\n        val b = foo()\n    }\n}\n",
            "py/mod.py": "class A:\n    def foo(self):\n        x = 1\n        return y\n",
            "dup/a/Same.kt": "x", "dup/b/Same.kt": "y"})
        self.r = SourceResolver(self.d, scan(self.d).source_index, 2)

    def tearDown(self):
        self._t.__exit__()

    def test_ci_absolute_path_resolves_by_suffix(self):
        self.assertEqual(self.r.resolve("/home/runner/work/p/app/src/Main.kt"), ("app/src/Main.kt", "suffix"))
        self.assertEqual(self.r.resolve("file:///x/y/app/src/Main.kt")[0], "app/src/Main.kt")

    def test_ambiguous_returns_none(self):
        self.assertIsNone(self.r.resolve("Same.kt"))

    def test_outside_project_not_resolved(self):
        self.assertIsNone(self.r.resolve("/usr/include/stdio.h"))

    def test_function_class_and_context(self):
        fn, cls, ctx = self.r.locate("app/src/Main.kt", 6)
        self.assertEqual((fn, cls), ("run", "Main"))
        self.assertEqual([n for n, _ in ctx], [4, 5, 6, 7, 8])
        self.assertEqual(self.r.locate("py/mod.py", 4)[:2], ("foo", "A"))

    def test_unknown_when_not_enough_info(self):
        self.assertEqual(self.r.locate("app/src/Main.kt", 999), (None, None, []))


if __name__ == "__main__":
    unittest.main()
