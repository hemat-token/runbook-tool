# Universal Runbook Generator

> 🇮🇩 Dokumentasi bahasa Indonesia: [README.id.md](README.id.md). **Status: alpha (0.1.0).**

[![CI](https://github.com/hemat-token/runbook-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/hemat-token/runbook-tool/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/universal-runbook)](https://pypi.org/project/universal-runbook/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)

**Ecosystem:** [projdoc](https://github.com/hemat-token/projdoc) · [source-navigator](https://github.com/hemat-token/source-navigator) · [reposkel](https://github.com/hemat-token/reposkel) — *4 tools that dogfood each other in CI*

A pure-standard-library Python tool that finds and reads build / compile / lint / test logs and turns them into a
**persistent fix plan**: structured tasks that a developer or an AI coding agent (OpenCode, Codex, Claude Code, Gemini, …)
can work through. It runs locally, needs no AI or network, and is **read-only** with respect to the project it analyzes.

```
python3 runbook.py /path/to/project --output /tmp/runbook-out
```

## What it does

- **Project detection** from manifests and file extensions; ~45 build systems and 46 languages/ecosystems are recognized
  (see the support table for how deep each one goes).
- **Log discovery**: recursive, content-based identification (not just file names), hash de-duplication, size/depth limits,
  streaming reads, encoding detection, symlinks are never followed. Build report folders (`build/`, `target/`, `reports/`)
  are scanned; `node_modules`, `.git`, `venv`, … are excluded and overridable.
- **Modular parsers** for text logs plus SARIF, JUnit XML, Checkstyle, ESLint JSON, JSONL and HTML.
- **Classification** into 22 categories (+2 extra), extensible through `register_category()`.
- **Fingerprint de-duplication**: the same problem from several logs becomes one task with all evidence; similar-looking but
  different problems are not merged. Line numbers are never used as identity.
- **Root-cause analysis** with `CAUSED_BY / POSSIBLY_CAUSED_BY / DEPENDS_ON / RELATED_TO / INDEPENDENT` relations and
  `HIGH/MEDIUM/LOW` confidence. Tool summaries such as `Execution failed for task ':app:compileKotlin'` are folded into the
  specific diagnostic instead of becoming separate tasks.
- **Impact-based priority** and a **dependency graph** (cycle detection, topological work order).
- **Build status** with certainty (`confirmed` / `inferred` / `uncertain`); a "success" line in a log is never trusted on its own.
- **Incremental runbook management**: permanent IDs (`RB-000001`, subtasks `RB-000001.1`), reconciliation between scans
  (new / existing / resolved candidate / reopened / moved / changed / unverified / obsolete), a status lifecycle, an
  append-only event log, checkpoints (`RUN-000001`), atomic updates with backups, recovery.
- **Outputs**: `RUNBOOK.md`, `SUMMARY.md`, `ai-task.md`, JSON files, an HTML report, optional per-topic sub-runbooks.
- **Secret redaction** (tokens, passwords, API keys, JWTs, private keys, URL credentials) on by default.

## Install

No dependencies. Python 3.9+.

```
python3 runbook.py --help      # run from a checkout
pip install .                  # optional: installs the `runbook` command
```

Tests pass on Python 3.9, 3.10, 3.11 and 3.12 on Linux. A GitHub Actions matrix (Linux / Windows / macOS, 3.9–3.13) is
included in `.github/workflows/ci.yml`; the author has not yet seen it run on Windows or macOS.

## Usage

```
runbook PROJECT                                  # full analysis -> ./output/<project-name>
runbook PROJECT --output DIR                     # choose the output directory
runbook PROJECT --build-exit-code 1              # make the build status "confirmed"
runbook PROJECT --format markdown,json           # all | markdown | json | html | ai
runbook PROJECT --deep --max-depth 20 --max-file-size 300
runbook PROJECT --log-file /tmp/ci.log           # extra log outside the project (read only)
runbook PROJECT --only-errors                    # report view filter (reconciliation still sees everything)

runbook PROJECT --show RB-000001
runbook PROJECT --status RB-000001 in_progress --reason "started"
runbook PROJECT --add-subtask RB-000001 --title "Check the API contract"
runbook PROJECT --history [RB-000001]            # run history, or one task's event history
runbook PROJECT --compare previous               # diff the latest run against the previous one
runbook PROJECT --checkpoint | --reconcile | --restore-backup
```

Suggested agent loop: run the build and keep the log (and exit code) → `runbook` → hand `ai-task.md` to the agent → the agent
fixes → rebuild → `runbook` again. A task that no longer appears in a **complete** scan moves to `PENDING_VERIFICATION` and
becomes `COMPLETED` after two consecutive clean complete scans. Incomplete scans never close tasks.

Exit codes: `0` done, no active CRITICAL/HIGH task (or `--exit-zero`); `1` done, CRITICAL/HIGH tasks remain; `2` usage/config
error; `3` I/O or internal error; `4` database integrity problem or project mismatch.

## Support levels (please read)

Parsers were exercised against **real output** (generated by running the tools) for: gcc 13, g++, make/ld, Python 3.12
(tracebacks, SyntaxError, unittest), pytest 9, tsc 5, and node (`tests/fixtures/real/`). Everything else is covered only by
**hand-written synthetic fixtures**, so output of a specific tool version may differ. Please report misses using the
"Log not parsed" issue template.

| Level | Languages / tools |
|---|---|
| Dedicated parser, real logs tested | C/C++ (GCC-style + `ld`), Python (traceback, SyntaxError, pytest, unittest), TypeScript (tsc), Node (generic pattern) |
| Dedicated parser, synthetic fixtures only | Kotlin, Java/javac/Maven/Gradle, C#/F#/VB.NET (MSBuild format), Rust/cargo, Go, Dart/Flutter, Scala/sbt |
| Structured formats (synthetic fixtures) | SARIF, JUnit XML, Checkstyle, ESLint JSON, JSONL, HTML (text extraction) |
| May match by coincidence | Swift, Haskell, Zig and others that print `file:line:col: error: msg` are caught by the GCC-style parser, untested |
| Detection + generic parser only | PHP, Ruby, Lua, Perl, R, Julia, Elixir, Erlang, Clojure/ClojureScript, OCaml, Forth, Fortran, COBOL, Pascal, Ada, Nim, Crystal, V, Odin, Assembly, Shell, PowerShell, SQL, HTML/CSS: only `ERROR:`/`WARNING:`/`error:`-style lines are found, without code locations |

Generic matches carry `confidence: MEDIUM` and the tool name `Generic log pattern`. Build-system detection is manifest-based;
nothing is ever executed, and verification commands in tasks are generic guesses per build system.

## Limitations

- Function/class lookup is heuristic (indentation for Python, brace counting elsewhere); unknown stays empty.
- Fingerprints include the nearest function name; moving code across functions changes identity. Unique-match MOVED/CHANGED
  reconciliation covers part of that.
- Test counts come from pytest/Maven/Jest/JUnit summaries on a best-effort basis.
- Cause/effect relations other than tool-summary folding are hypotheses with confidence, not facts.
- Windows/macOS and projects above ~100k files are untested. No multiprocessing by design (a 30k-file project with 300 logs
  scans in under a second on the test machine).

## Safety model

Read-only toward the target project (output inside the project is refused unless `--allow-output-in-project`); no network;
symlinks not followed; XML with DTD/ENTITY rejected; secrets redacted before reaching the database or any report; `ai-task.md`
marks log/source content as data, not instructions. Redaction is pattern-based and cannot guarantee that every secret is
caught. See [SECURITY.md](SECURITY.md).

## Design decisions for conflicting requirements

Status names follow the incremental-management spec (`PENDING_VERIFICATION` instead of `NEEDS_REVIEW`); IDs are `RB-000001`;
`--history` takes an optional task ID; the SQLite database is the single source of truth and `RUNBOOK.md`, sub-runbooks and
`history.json` are regenerated views. Details in [README.id.md](README.id.md#keputusan-desain-bentrok-spesifikasi).

## Writing a new adapter

1. Subclass `TextParser` in `runbookgen/parsers/text.py` with a `name` and `feed(no, line) -> (diagnostics, consumed)`.
   Return `([], True)` if the line was used, `([], False)` if it is not yours. Multi-line parsers keep state and flush in `finish()`.
2. Register it in `TEXT_PARSERS` before `GenericParser`.
3. Build diagnostics with `make(tool, severity, message, no, file=…, line=…, kind=…)`; leave `category` empty to let
   `categories.classify()` decide. Mark a tool's own "build failed" summary with `symptom=True`.
4. Structured formats: add `parse_x(path, encoding)` to `structured.PARSERS` and recognition to `logid.sniff()`.
5. New categories: `categories.register_category(CategoryMeta(...), patterns=(...))`. New build systems: `languages.MANIFEST_NAMES`.
6. Add a fixture and a test, and say whether the fixture is real tool output.

## Architecture

```
scanner.py    finds logs + project facts            parsers/    log text -> raw Diagnostic
normalize.py  redaction, classification, locations, fingerprints, aggregation
rootcause.py  relations + priority                  taskgen.py  Finding -> draft Task
reconcile.py  drafts + database -> persistent tasks planner.py  dependency graph / cycles / order
store.py      SQLite, append-only events, backups   render/      Markdown / AI / HTML (read-only)
pipeline.py   orchestration                         cli.py      flow control only
```

## Tests

```
python3 -m unittest discover -s tests
```

110 tests: parsers (real and synthetic logs), scanner (recursion, exclusions, duplicates, depth, symlinks, size, permissions,
non-log files), detection, source resolution, classification, fingerprints, redaction, reconciliation lifecycle, subtasks,
atomic update/backup/recovery, append-only events, outputs, CLI exit codes. One directory-permission test is skipped
automatically when run as root or on Windows (a simulated `PermissionError` test covers the same path).

## Ecosystem Integrations (Dogfooding)
Project ini **dibangun saling pakai** dengan 3 tools saudara — lihat CI [`.github/workflows/ci.yml`](.github/workflows/ci.yml):

| Tool | Peran di CI runbook-tool |
|------|---------------------------|
| **[projdoc](https://github.com/hemat-token/projdoc)** | Generate `STRUCTURE.md` untuk project ini (lihat artifact `structure-md`) |
| **[source-navigator](https://github.com/hemat-token/source-navigator)** | (opsional) Navigasi Kotlin jika ada file `.kt` di project |
| **[reposkel](https://github.com/hemat-token/reposkel)** | Template CI ini di-generate via reposkel `--type python` |

> Artifact CI: `structure-md`, `runbook-self` (analisis log unittest sendiri), `reposkel-demo`.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md). MIT licensed.
