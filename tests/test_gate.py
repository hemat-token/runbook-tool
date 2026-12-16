"""Gerbang cepat baris log adalah optimasi murni: hasil parse harus identik dengan dan tanpa gerbang."""
import unittest

from helpers import FIXTURES
from runbookgen.config import Config
from runbookgen.parsers import _parse_text
from runbookgen.parsers.text import line_may_match
from runbookgen.reader import iter_lines


def signature(res):
    return [(d.tool, d.severity, d.message, d.file, d.line, d.column, d.code, d.kind, d.symbol, d.source_log_line) for d in res.diags], \
        res.markers, res.test_stats


class GateEquivalence(unittest.TestCase):
    def test_every_text_fixture_gives_identical_results(self):
        files = [p for p in FIXTURES.rglob("*") if p.is_file() and p.suffix in (".log", ".txt")]
        self.assertGreater(len(files), 15)
        for p in files:
            with self.subTest(fixture=p.name):
                a = _parse_text(iter_lines(p, "utf-8"), Config(), use_gate=True)
                b = _parse_text(iter_lines(p, "utf-8"), Config(), use_gate=False)
                self.assertEqual(signature(a), signature(b))

    def test_all_fixtures_concatenated_with_noise_between_lines(self):
        """Blok multi-baris (traceback, rustc, gradle) harus tetap utuh walau ada baris 'bising' di antaranya."""
        lines = []
        for p in sorted(FIXTURES.rglob("*.log")):
            for ln in p.read_text(errors="replace").splitlines():
                lines.append(ln)
                lines.append("[INFO] harmless noise line")
        numbered = list(enumerate(lines, 1))
        a = _parse_text(iter(numbered), Config(), use_gate=True)
        b = _parse_text(iter(numbered), Config(), use_gate=False)
        self.assertEqual(signature(a), signature(b))

    def test_gate_words(self):
        self.assertTrue(line_may_match("e: file:///a.kt:1:1 x"))
        self.assertTrue(line_may_match("Something ERROR here"))
        self.assertFalse(line_may_match("[INFO] compiling unit 5 flags -O2 -Wall ok"))


if __name__ == "__main__":
    unittest.main()
