# Contributing

Thanks for helping! Indonesian and English issues/PRs are both welcome.

1. Fork and branch from `main`.
2. Run the tests: `python3 -m unittest discover -s tests` (standard library only). Lint: `pip install pyflakes ruff`,
   then `python3 -m pyflakes runbookgen tests runbook.py`.
3. Behavior changes need tests. New parsers need a fixture; **say whether it is real tool output (preferred, put it in
   `tests/fixtures/real/` with the command that produced it) or hand-written**.
4. Keep module responsibilities separate: the scanner does not analyze, parsers do not write reports, renderers do not
   parse, analyzers do not modify files, the CLI only orchestrates.
5. Do not claim full language support when the implementation is only generic pattern matching; update the support table
   in both READMEs.
6. Open a PR with the problem, the approach, and how you tested it.

Parser work is the most valuable contribution: send a minimal log excerpt (secrets removed) via the "Log not parsed" template.
See "Writing a new adapter" in the README.
