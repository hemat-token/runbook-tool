import unittest

from helpers import FIXTURES, parse_fixture, TempDir, fixture_log
from runbookgen.categories import classify
from runbookgen.config import Config
from runbookgen.logid import sniff
from runbookgen.normalize import make_fingerprint
from runbookgen.models import Diagnostic
from runbookgen.parsers import parse_log
from runbookgen.reader import detect_encoding, iter_lines
from runbookgen.redact import Redactor


def by_msg(diags, text):
    return [d for d in diags if text in d.message]


class CompilerParsers(unittest.TestCase):
    def test_kotlin_gradle(self):
        r = parse_fixture("gradle_kotlin.log")
        tm = by_msg(r.diags, "Type mismatch")[0]
        self.assertEqual((tm.severity, tm.line, tm.column, tm.tool), ("ERROR", 45, 12, "kotlinc"))
        self.assertTrue(tm.file.endswith("Main.kt"))
        self.assertEqual(by_msg(r.diags, "never used")[0].severity, "WARNING")
        sym = by_msg(r.diags, "Execution failed")[0]
        self.assertTrue(sym.extra.get("symptom"))
        self.assertEqual({m["kind"] for m in r.markers}, {"failure"})

    def test_gradle_dependency(self):
        r = parse_fixture("gradle_dependency.log")
        dep = by_msg(r.diags, "okhttp")
        self.assertTrue(dep and dep[0].extra["dep"].startswith("com.squareup.okhttp3:okhttp"))

    def test_gcc_and_linker(self):
        r = parse_fixture("gcc.log")
        e = by_msg(r.diags, "undeclared")[0]
        self.assertEqual((e.file, e.line, e.column, e.severity), ("src/main.c", 12, 5, "ERROR"))
        w = by_msg(r.diags, "unused variable")[0]
        self.assertEqual((w.severity, w.code), ("WARNING", "-Wunused-variable"))
        self.assertEqual(by_msg(r.diags, "missing.h")[0].severity, "FATAL")
        self.assertTrue(by_msg(r.diags, "undefined reference"))
        self.assertTrue(by_msg(r.diags, "ld returned")[0].extra.get("symptom"))

    def test_python_traceback_and_syntax(self):
        r = parse_fixture("python_traceback.log")
        mod = by_msg(r.diags, "ModuleNotFoundError")[0]
        self.assertEqual((mod.file, mod.line, mod.symbol), ("app/service.py", 22, "run"))
        syn = by_msg(r.diags, "SyntaxError")[0]
        self.assertEqual((syn.file, syn.line, syn.kind), ("app/broken.py", 3, "compiler"))

    def test_pytest(self):
        r = parse_fixture("pytest.log")
        self.assertEqual(len(r.diags), 2)
        f = by_msg(r.diags, "test_add")[0]
        self.assertEqual((f.kind, f.file, f.symbol), ("test", "tests/test_calc.py", "test_add"))
        self.assertEqual(r.test_stats, {"total": 7, "failed": 2, "skipped": 0})

    def test_typescript_and_msbuild(self):
        r = parse_fixture("tsc.log")
        self.assertEqual(len(r.diags), 3)
        self.assertEqual(by_msg(r.diags, "not assignable")[0].code, "TS2322")
        self.assertEqual(by_msg(r.diags, "expected")[0].column, 3)
        d = parse_fixture("dotnet.log").diags
        self.assertEqual(d[0].tool, "C# (Roslyn)")
        self.assertEqual(d[1].code, "NU1101")

    def test_rust(self):
        r = parse_fixture("cargo.log")
        e = by_msg(r.diags, "cannot find value")[0]
        self.assertEqual((e.file, e.line, e.column, e.code), ("src/main.rs", 4, 20, "E0425"))
        self.assertEqual(by_msg(r.diags, "unused variable")[0].severity, "WARNING")
        self.assertTrue(by_msg(r.diags, "could not compile")[0].extra.get("symptom"))

    def test_go(self):
        r = parse_fixture("go.log")
        self.assertEqual(by_msg(r.diags, "undefined: foo")[0].line, 5)
        t = by_msg(r.diags, "TestSum")[0]
        self.assertEqual((t.kind, t.file, t.line), ("test", "sum_test.go", 12))

    def test_maven_javac(self):
        r = parse_fixture("maven.log")
        e = by_msg(r.diags, "cannot find symbol")[0]
        self.assertEqual((e.line, e.column), (12, 5))
        self.assertIn("class Foo", e.message)
        self.assertTrue(by_msg(r.diags, "Failed to execute goal")[0].extra.get("symptom"))
        self.assertFalse(by_msg(r.diags, "Help 1"))

    def test_dart(self):
        r = parse_fixture("dart.log")
        self.assertEqual((r.diags[0].code, r.diags[0].line), ("undefined_identifier", 3))


class StructuredParsers(unittest.TestCase):
    def test_junit(self):
        r = parse_fixture("junit.xml")
        self.assertEqual(len(r.diags), 1)
        self.assertEqual((r.diags[0].symbol, r.diags[0].class_name), ("testAdd", "com.acme.CalcTest"))
        self.assertEqual(r.test_stats, {"total": 3, "failed": 1, "skipped": 1})

    def test_checkstyle(self):
        r = parse_fixture("checkstyle.xml")
        self.assertEqual([d.severity for d in r.diags], ["WARNING", "ERROR"])
        self.assertEqual(r.diags[0].column, 1)

    def test_sarif_security(self):
        r = parse_fixture("sarif.json")
        d = r.diags[0]
        self.assertEqual((d.kind, d.file, d.line, d.code), ("security", "src/db.py", 7, "sql-inj"))

    def test_eslint(self):
        r = parse_fixture("eslint.json")
        self.assertEqual([d.severity for d in r.diags], ["ERROR", "WARNING"])

    def test_xml_entity_rejected(self):
        head = (FIXTURES / "xxe.xml").read_text()
        self.assertIsNone(sniff(head, "", ".xml", False))
        res = parse_log(fixture_log("xxe.xml", "junit"), Config())
        self.assertIsNotNone(res.error)  # parser menolak walau dipaksa

    def test_invalid_json_is_error_not_crash(self):
        with TempDir() as d:
            p = d / "bad.sarif"
            p.write_text("{not json")
            from runbookgen.scanner import LogFile
            res = parse_log(LogFile(p, "bad.sarif", 9, 0, "sarif", "utf-8"), Config())
            self.assertIn("JSONDecodeError", res.error)


class FalsePositives(unittest.TestCase):
    def test_docs_and_zero_counts_are_not_errors(self):
        r = parse_fixture("docs_noise.txt", "text")
        self.assertEqual(r.diags, [])


class Classification(unittest.TestCase):
    CASES = [
        ("compiler", "ERROR", "Unresolved reference: Foo", "UNRESOLVED_REFERENCE"),
        ("compiler", "ERROR", "Type mismatch: inferred type is String", "TYPE_MISMATCH"),
        ("compiler", "ERROR", "';' expected.", "SYNTAX_ERROR"),
        ("build", "ERROR", "Could not find com.x:y:1.0.", "MISSING_DEPENDENCY"),
        ("build", "ERROR", "No space left on device", "DISK_SPACE"),
        ("build", "ERROR", "java.lang.OutOfMemoryError: Java heap space", "MEMORY_ERROR"),
        ("build", "ERROR", "Permission denied: /var/x", "PERMISSION_ERROR"),
        ("compiler", "WARNING", "'foo' is deprecated", "DEPRECATED_API"),
        ("compiler", "WARNING", "unused variable 'x'", "UNUSED_CODE"),
        ("test", "ERROR", "Test gagal: a::b - AssertionError", "TEST_FAILURE"),
        ("test", "ERROR", "timed out after 30s", "TEST_TIMEOUT"),
        ("security", "ERROR", "anything", "SECURITY_VULNERABILITY"),
        ("compiler", "ERROR", "undefined reference to `bar'", "LINKER_ERROR"),
        ("build", "ERROR", "Connection refused", "NETWORK_ERROR"),
        ("build", "ERROR", "totally unexpected thing", "UNKNOWN_ERROR"),
    ]

    def test_cases(self):
        for kind, sev, msg, expected in self.CASES:
            with self.subTest(msg=msg):
                self.assertEqual(classify(kind, sev, msg), expected)

    def test_register_custom_category(self):
        from runbookgen.categories import CategoryMeta, register_category, meta_for
        register_category(CategoryMeta("LICENSE_ISSUE", 4, "security", "c", ("a",), ("v",)), (r"license (?:violation|incompatible)",))
        self.assertEqual(classify("lint", "WARNING", "License violation: GPL"), "LICENSE_ISSUE")
        self.assertEqual(meta_for("LICENSE_ISSUE").group, "security")


class Fingerprints(unittest.TestCase):
    def _d(self, **kw):
        base = dict(tool="kotlinc", severity="ERROR", message="Type mismatch", category="TYPE_MISMATCH", file="a/B.kt", line=10)
        base.update(kw)
        return Diagnostic(**base)

    def test_line_change_keeps_identity(self):
        self.assertEqual(make_fingerprint(self._d(line=10)), make_fingerprint(self._d(line=99)))

    def test_different_file_or_message_differs(self):
        self.assertNotEqual(make_fingerprint(self._d()), make_fingerprint(self._d(file="a/C.kt")))
        self.assertNotEqual(make_fingerprint(self._d()), make_fingerprint(self._d(message="Type mismatch 2")))

    def test_absolute_paths_in_message_are_normalized(self):
        a = self._d(message="cannot open /home/alice/p/x.h")
        b = self._d(message="cannot open /ci/work/p/x.h")
        self.assertEqual(make_fingerprint(a), make_fingerprint(b))


class Redaction(unittest.TestCase):
    def test_secrets_removed(self):
        r = Redactor(True)
        text = (FIXTURES / "secrets.log").read_text()
        out = r(text)
        for secret in ("sk-abcdefghijklmnopqrstuvwxyz123456", "hunter2", "abcdefghijklmnop1234567890"):
            self.assertNotIn(secret, out)
        self.assertIn("authentication failed", out)  # bukti diagnostik tetap ada

    def test_disabled(self):
        self.assertIn("hunter2", Redactor(False)("https://u:hunter2@x.com"))


class Reading(unittest.TestCase):
    def test_encodings(self):
        self.assertEqual(detect_encoding("é".encode("utf-8")), "utf-8")
        self.assertEqual(detect_encoding(b"\xff\xfeh\x00i\x00"), "utf-16")
        self.assertEqual(detect_encoding("caf\xe9 error".encode("latin-1")), "cp1252")

    def test_long_line_is_bounded_and_streaming(self):
        with TempDir() as d:
            p = d / "x.log"
            p.write_text("A" * 100000 + "\nERROR: boom\n")
            lines = list(iter_lines(p, "utf-8"))
            self.assertEqual(len(lines), 2)
            self.assertLess(len(lines[0][1]), 5000)
            self.assertEqual(lines[1], (2, "ERROR: boom"))


if __name__ == "__main__":
    unittest.main()
