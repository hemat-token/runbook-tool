"""Log nyata: keluaran asli gcc 13, g++, make, python 3.12, unittest, pytest 9, tsc 5 dan node 18+.

Fixture di tests/fixtures/real/ dihasilkan dengan menjalankan tool tersebut (path absolut /tmp/real/... asli dipertahankan).
Hanya log yang bisa dijalankan di lingkungan pengembangan yang tersedia; tool lain (Gradle, rustc, Go, .NET, dll.)
masih memakai fixture sintetis di tests/fixtures/.
"""
import unittest

from helpers import parse_fixture
from runbookgen.categories import classify


def cats(name):
    r = parse_fixture(f"real/{name}", "text")
    return r, [(d.severity, classify(d.kind, d.severity, d.message, d.code), d.file, d.line) for d in r.diags]


class RealGcc(unittest.TestCase):
    def test_c_errors_and_warnings(self):
        r, c = cats("gcc_errors.log")
        self.assertIn(("ERROR", "UNRESOLVED_REFERENCE", "warn.c", 5), c)
        self.assertIn(("WARNING", "UNUSED_CODE", "warn.c", 3), c)
        self.assertIn(("WARNING", "TYPE_MISMATCH", "warn.c", 4), c)
        self.assertEqual([d.severity for d in r.diags].count("NOTE"), 1)  # note tidak jadi task

    def test_missing_header_is_dependency(self):
        _, c = cats("gcc_make_bad.log")
        self.assertIn(("FATAL", "MISSING_DEPENDENCY", "main.c", 2), c)

    def test_linker_errors(self):
        r, c = cats("gcc_link.log")
        self.assertIn("LINKER_ERROR", [x[1] for x in c])
        self.assertTrue([d for d in r.diags if "make:" in d.message][0].extra["symptom"])

    def test_gpp(self):
        _, c = cats("gpp_errors.log")
        self.assertEqual(len(c), 4)


class RealPython(unittest.TestCase):
    def test_syntax_error(self):
        _, c = cats("py_syntax.log")
        self.assertEqual(c[0][:2], ("ERROR", "SYNTAX_ERROR"))

    def test_traceback_picks_project_frame(self):
        r, c = cats("py_trace.log")
        self.assertEqual((c[0][1], c[0][3]), ("MISSING_DEPENDENCY", 3))
        self.assertEqual(r.diags[0].symbol, "load")

    def test_unittest_traceback_merged_into_one_diagnostic_per_test(self):
        r, c = cats("py_unittest.log")
        self.assertEqual(len(r.diags), 2)
        self.assertTrue(all(x[1] == "TEST_FAILURE" for x in c))
        self.assertTrue(all("test_calc" in (d.file or "") for d in r.diags))
        self.assertIn("ValueError: boom", [d.message for d in r.diags if "boom" in d.message][0])

    def test_pytest_summary_and_stats(self):
        r, _ = cats("pytest_real.log")
        self.assertEqual(len(r.diags), 3)
        self.assertEqual(r.test_stats, {"total": 3, "failed": 3, "skipped": 0})


class RealTypeScriptNode(unittest.TestCase):
    def test_tsc_plain_and_pretty(self):
        for name in ("tsc_real.log", "tsc_pretty.log"):
            r, c = cats(name)
            self.assertEqual((c[0][1], c[0][2], c[0][3]), ("SYNTAX_ERROR", "a.ts", 4), name)

    def test_tsc_types(self):
        _, c = cats("tsc_types.log")
        self.assertEqual([x[1] for x in c], ["TYPE_MISMATCH", "TYPE_MISMATCH", "UNRESOLVED_REFERENCE"])

    def test_node_missing_module(self):
        r, c = cats("node_missing.log")
        self.assertEqual(c[0][1], "MISSING_DEPENDENCY")
        self.assertEqual(r.diags[0].tool, "Generic log pattern")  # tanpa lokasi: jujur ditandai generik


if __name__ == "__main__":
    unittest.main()
