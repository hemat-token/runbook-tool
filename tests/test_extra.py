import unittest

from helpers import FIXTURES, TempDir, mkproject
from runbookgen import cli
from runbookgen.cache import LogCache
from runbookgen.config import Config, ConfigError, load_config
from runbookgen.logid import sniff
from runbookgen.pipeline import Options, run_full
from runbookgen.store import Store

LOG = (FIXTURES / "gcc.log").read_text()


def run(proj, out, **kw):
    return run_full(Options(project=proj, cfg=kw.pop("cfg", None) or Config(), out_dir=out, **kw), lambda m: None)


class ExtraPaths(unittest.TestCase):
    def test_deep_reads_extensionless_and_unusual_extensions(self):
        with TempDir() as d:
            mkproject(d / "p", {"stderr": LOG, "build/out.dump": LOG + "1", "a/b/c/d/e/f/g/h/i/j/k/l/m/n/deep.log": LOG + "2"})
            normal = run(d / "p", d / "o1")["analysis"].scan.logs
            deep = run(d / "p", d / "o2", deep=True)["analysis"].scan.logs
            self.assertEqual(len(normal), 0 + 0)  # tidak ada yang lolos tanpa --deep (deep.log lewat batas kedalaman 12)
            self.assertEqual({lf.rel for lf in deep}, {"stderr", "build/out.dump", "a/b/c/d/e/f/g/h/i/j/k/l/m/n/deep.log"})

    def test_log_file_outside_project_and_missing_path(self):
        with TempDir() as d, TempDir() as ext:
            proj = mkproject(d / "p", {"a.c": "int x;\n"})
            mkproject(ext, {"ci/out.txt": "src/a.c:1:1: error: 'x' undeclared\n"})
            r = run(proj, d / "o", extra_logs=[ext / "ci"])
            self.assertEqual(len(r["analysis"].aggregator.findings), 1)
            self.assertEqual(run(proj, d / "o2", extra_logs=[ext / "tidak-ada"])["status"], "partial")

    def test_html_log_is_parsed(self):
        with TempDir() as d:
            html = "<html><body><pre>src/a.c:3:1: error: 'x' undeclared (first use in this function)</pre><p>BUILD FAILED</p></body></html>"
            proj = mkproject(d / "p", {"reports/build.html": html})
            r = run(proj, d / "o")
            self.assertEqual(len(r["analysis"].aggregator.findings), 1)

    def test_cache_hit_gives_same_result_and_no_cache_flag(self):
        with TempDir() as d:
            proj = mkproject(d / "p", {"build/b.log": LOG})
            a = run(proj, d / "o")["analysis"]
            self.assertTrue((d / "o" / ".cache" / "logcache.sqlite").exists())
            b = run(proj, d / "o")["analysis"]
            self.assertEqual(sorted(a.aggregator.findings), sorted(b.aggregator.findings))
            c = run(proj, d / "o", use_cache=False)["analysis"]
            self.assertEqual(sorted(a.aggregator.findings), sorted(c.aggregator.findings))

    def test_cache_never_stores_secrets(self):
        with TempDir() as d:
            proj = mkproject(d / "p", {"build/b.log": (FIXTURES / "secrets.log").read_text()})
            run(proj, d / "o")
            blob = (d / "o" / ".cache" / "logcache.sqlite").read_bytes()
            self.assertNotIn(b"hunter2", blob)

    def test_corrupt_cache_is_ignored(self):
        with TempDir() as d:
            (d / "c").mkdir()
            (d / "c" / "x.sqlite").write_bytes(b"not a database")
            cache = LogCache(d / "c" / "x.sqlite")
            self.assertIsNone(cache.get("k"))
            cache.put("k", {"a": 1})


class ConfigAndCli(unittest.TestCase):
    def test_unknown_key_warns_and_bad_type_errors(self):
        with TempDir() as d:
            p = d / "c.json"
            p.write_text('{"nope": 1, "history": {"max_backups": 3}}')
            cfg = load_config(str(p))
            self.assertTrue(cfg.warnings)
            self.assertEqual(cfg["history"]["max_backups"], 3)
            self.assertIn("max_checkpoint_files", cfg["history"])  # default tetap ada
            p.write_text('{"excluded_dirs": "node_modules"}')
            with self.assertRaises(ConfigError):
                load_config(str(p))

    def test_cli_include_exclude_dir(self):
        with TempDir() as d:
            proj = mkproject(d / "p", {"vendor/v.log": LOG, "keep/k.log": LOG + "1"})
            out = str(d / "o")
            cli.main([str(proj), "--output", out, "-q", "--exit-zero", "--include-dir", "vendor", "--exclude-dir", "keep"])
            with Store(d / "o").reader() as s:
                run_data = s.runs()[0]["data"]
            self.assertEqual([x["path"] for x in run_data["logs"]], ["vendor/v.log"])

    def test_sniff_basics(self):
        self.assertEqual(sniff("", "", ".log", False), "text")
        self.assertIsNone(sniff("hello", "", ".txt", False))
        self.assertEqual(sniff("BUILD FAILED\n", "", ".txt", False), "text")
        self.assertIsNone(sniff('{"a":1}', "", ".json", False))


if __name__ == "__main__":
    unittest.main()
