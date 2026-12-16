# Universal Runbook Generator

> 🇬🇧 English version: [README.md](README.md). Status: **alpha (0.1.0)**.

Tool Python 3 (hanya standard library) yang menemukan dan membaca log build/compile/lint/test, lalu mengubahnya menjadi
**runbook persisten**: daftar tugas perbaikan terstruktur yang bisa langsung dipakai developer atau AI coding agent
(OpenCode, Codex, Claude Code, Gemini, dll.). Berjalan lokal, tanpa AI atau API eksternal, dan **read-only** terhadap project
yang dianalisis.

```
python3 runbook.py /path/ke/project
```

## Fitur

- **Deteksi project** dari manifest + ekstensi (46 bahasa/ekosistem dikenali, lihat tabel dukungan) dan ±45 build system.
- **Log discovery** rekursif: file dikenali dari isi (bukan hanya nama), dedupe hash, batas ukuran & kedalaman, streaming,
  deteksi encoding, symlink tidak diikuti, direktori laporan build (`build/`, `target/`, `reports/`, …) tetap dipindai.
- **Parser modular** per keluarga tool + format terstruktur (SARIF, JUnit XML, Checkstyle, ESLint JSON, JSONL, HTML).
- **Klasifikasi** 22 kategori masalah (+ `COMPILER_WARNING`, `CODE_QUALITY`) dan registri untuk kategori baru.
- **Dedupe berbasis fingerprint** (kategori, kode, pesan ternormalisasi, path relatif, fungsi, tool). Nomor baris tidak
  dipakai sebagai identitas. Masalah yang sama dari beberapa log menjadi satu task dengan semua buktinya.
- **Root cause analysis** dengan relasi `CAUSED_BY / POSSIBLY_CAUSED_BY / DEPENDS_ON / RELATED_TO / INDEPENDENT` dan
  confidence `HIGH/MEDIUM/LOW`. Ringkasan kegagalan tool (mis. `Execution failed for task ':app:compileKotlin'`) dilipat ke
  penyebab spesifiknya, bukan dijadikan task terpisah.
- **Prioritas berbasis dampak** (CRITICAL/HIGH/MEDIUM/LOW), **dependency graph** dengan deteksi/pemutusan siklus.
- **Status build** (`BUILD_SUCCESS`, `…_WITH_WARNINGS`, `BUILD_FAILED`, `TEST_FAILED`, `PARTIAL_SUCCESS`, `UNKNOWN`) dengan
  tingkat kepastian `confirmed/inferred/uncertain`. Tanpa exit code, "sukses" tidak pernah dianggap pasti.
- **Incremental Runbook Management** (bagian 26): ID permanen `RB-000001`, rekonsiliasi antar-scan
  (NEW/EXISTING/RESOLVED_CANDIDATE/REOPENED/MOVED/CHANGED/UNVERIFIED/OBSOLETE), lifecycle status, subtask bertingkat,
  event log append-only (dipaksa trigger SQLite), checkpoint `RUN-000001`, update atomik + backup, pemulihan.
- **Output**: `RUNBOOK.md`, `SUMMARY.md`, `ai-task.md`, `diagnostics.json`, `dependency-graph.json`, `scan-manifest.json`,
  `history.json`, `reports/report.html`, sub-runbook `runbooks/*.md`.
- **Redaksi** token/password/API key/JWT/private key di semua output (aktif secara default).

## Instalasi

Tidak ada dependensi eksternal.

```
python3 runbook.py --help          # langsung dari checkout
pip install .                      # opsional: memasang perintah `runbook`
```

Test lulus di Python 3.9, 3.10, 3.11, dan 3.12 pada Linux. CI GitHub Actions (Linux/Windows/macOS) disiapkan di `.github/workflows/ci.yml`; Windows dan macOS belum pernah dijalankan oleh penulis.

## Penggunaan

```
python3 runbook.py /path/project                    # analisis penuh, output ke ./output/<nama-project>
python3 runbook.py /path/project --output /tmp/rb   # tentukan direktori output
python3 runbook.py /path/project --build-exit-code 1  # exit code proses build -> status build "confirmed"
python3 runbook.py /path/project --deep --max-depth 20 --max-file-size 300
python3 runbook.py /path/project --format markdown,json      # all | markdown | json | html | ai
python3 runbook.py /path/project --only-errors               # filter tampilan laporan
python3 runbook.py /path/project --export-ai --verbose
python3 runbook.py /path/project --log-file /tmp/ci-export.log   # log di luar project (hanya dibaca)

# manajemen task (tanpa scan)
python3 runbook.py /path/project --show RB-000001
python3 runbook.py /path/project --status RB-000001 in_progress --reason "mulai dikerjakan"
python3 runbook.py /path/project --status RB-000001 completed
python3 runbook.py /path/project --add-subtask RB-000001 --title "Periksa kontrak API"
python3 runbook.py /path/project --history                # riwayat run
python3 runbook.py /path/project --history RB-000001      # riwayat perubahan satu task
python3 runbook.py /path/project --compare previous       # bandingkan run terbaru dengan sebelumnya
python3 runbook.py /path/project --checkpoint             # checkpoint terakhir
python3 runbook.py /path/project --reconcile              # validasi database + regenerasi laporan dari database
python3 runbook.py /path/project --restore-backup         # pulihkan database dari backup terbaru
```

Alur kerja yang disarankan untuk agent: jalankan build → simpan log (dan exit code) → `runbook` → berikan `ai-task.md`
ke agent → agent memperbaiki → build ulang → `runbook` lagi. Task yang tidak muncul lagi pada **scan lengkap** berpindah ke
`PENDING_VERIFICATION`, dan menjadi `COMPLETED` setelah dua scan lengkap berturut-turut bersih.

### Exit code

| Kode | Arti |
|---|---|
| 0 | Analisis selesai, tidak ada task aktif CRITICAL/HIGH (atau `--exit-zero`) |
| 1 | Analisis selesai, masih ada task aktif CRITICAL/HIGH |
| 2 | Kesalahan penggunaan/validasi parameter/konfigurasi |
| 3 | Kesalahan I/O atau internal |
| 4 | Masalah integritas database / project tidak cocok |

## Contoh output

Potongan `RUNBOOK.md`:

```
### RB-000001 — Type mismatch: inferred type is String but Boolean was expected
- Priority: HIGH   Severity: ERROR   Category: TYPE_MISMATCH
- Status: OPEN   Confidence: HIGH   Tool: kotlinc
- Location: app/src/main/kotlin/Main.kt:45:12 (fungsi a)
- Evidence: build/build.log:2, [ringkasan tool] build/build.log:9 Execution failed for task ':app:compileDebugKotlin' …
- Possible Cause: Hipotesis: Tipe nilai tidak cocok dengan tipe yang diharapkan …
- Required Action: 1. Periksa deklarasi tipe … 4. Perbaiki tipe pada sumber yang benar; hindari cast paksa tanpa validasi.
- Verification: 1. Jalankan compile/build … `./gradlew build` ; `./gradlew test`
- Dependencies: tidak ada
```

Setiap task juga memuat penanda mesin `<!--rb:{…}-->` sehingga task dapat diimpor kembali bila database hilang dan tidak ada backup.

## Struktur output

```
output/<project>/
├── RUNBOOK.md  SUMMARY.md  ai-task.md
├── diagnostics.json  dependency-graph.json  scan-manifest.json  history.json
├── reports/report.html
├── runbooks/            # hanya bila sub-runbook aktif: dependencies, compilation, testing, security, code-quality, environment
├── checkpoints/RUN-000001.json …
├── backups/             # salinan database & RUNBOOK.md sebelum diubah
└── runbook.db           # satu-satunya sumber kebenaran status task (SQLite)
```

`RUNBOOK.md` dan semua sub-runbook **diregenerasi dari `runbook.db`**; jangan diedit manual.

## Bahasa yang didukung (jujur tentang tingkat dukungannya)

Log **asli** (dihasilkan dengan menjalankan tool-nya) dipakai untuk: gcc 13, g++, make/ld, Python 3.12 (traceback, SyntaxError, unittest), pytest 9,
tsc 5, dan node (`tests/fixtures/real/`). Semua parser lain (Gradle, Maven, rustc/cargo, Go, .NET, Dart, sbt, dll.) baru diuji dengan fixture
**sintetis buatan tangan**, sehingga format versi tool tertentu bisa berbeda. Laporkan log yang tidak terparse lewat issue.

| Tingkat | Bahasa / tool |
|---|---|
| **Parser khusus** | Kotlin (kotlinc, via Gradle), Java (javac, Maven, stack trace JVM), Gradle (task gagal, dependency), C/C++/Objective-C/Objective-C++ (format GCC/Clang + linker ld), C#/F#/VB.NET (format MSBuild/Roslyn), TypeScript (tsc), Python (traceback, SyntaxError, pytest, unittest), Rust (rustc/cargo), Go (build, test, panic), Dart/Flutter (analyzer), Scala (sbt) |
| **Format terstruktur** | SARIF (termasuk temuan keamanan), JUnit XML, Checkstyle XML, ESLint JSON, JSONL, HTML (ekstraksi teks lalu parser teks) |
| **Mungkin cocok secara kebetulan** | Swift, Haskell (GHC), Zig, dan tool lain yang memakai format `file:baris:kolom: error: pesan` ditangkap parser GCC-style, tetapi **tanpa pengujian khusus** |
| **Deteksi project + parser generik saja** | PHP, Ruby, Lua, Perl, R, Julia, Elixir, Erlang, Clojure/ClojureScript, OCaml, Forth, Fortran, COBOL, Pascal, Ada, Nim, Crystal, V, Odin, Assembly, Shell/Bash, PowerShell, SQL migration, HTML/CSS. Diagnostic hanya tertangkap bila berbentuk baris `ERROR:`/`WARNING:`/`error:` dan sejenisnya, dengan lokasi kode tidak diketahui. |

Parser generik memberi `confidence: MEDIUM` dan tool `Generic log pattern` agar jelas bahwa itu tebakan berbasis pola.

## Build system yang dikenali

Gradle, Maven, Ant, CMake, Make, Ninja, Bazel, Meson, Cargo, Go toolchain, MSBuild/.NET CLI, Xcode, Swift Package Manager,
Flutter, Dart CLI, npm, pnpm, Yarn, Bun, Vite, Webpack, Rollup, esbuild (indikasi dari dependensi), Composer, Rake, Bundler, Mix,
Rebar3, Cabal, Stack, Dune, Poetry, PDM, Hatch, uv, setuptools, tox, Nox, sbt, Leiningen, Zig, dan lainnya
(`runbookgen/languages.py`). Pengenalan hanya berbasis manifest; tool ini **tidak menjalankan** build system apa pun. Perintah
verifikasi pada task berasal dari tabel ini dan merupakan tebakan umum, bukan hasil membaca konfigurasi script project.

## Keterbatasan

- Pengenalan lokasi fungsi/kelas bersifat heuristik (indentasi untuk Python, penghitungan kurung kurawal untuk bahasa lain);
  bisa meleset pada kode dengan string/komentar berisi kurung kurawal. Bila tidak yakin, nilainya dikosongkan.
- Fingerprint memakai nama fungsi terdekat; memindahkan kode keluar-masuk fungsi mengubah fingerprint. Pencocokan longgar
  (MOVED/CHANGED) menutup sebagian kasus, hanya bila kecocokan unik.
- Statistik jumlah test diambil dari ringkasan pytest/Maven/Jest/JUnit XML secara best-effort; bila beberapa log memuat
  statistik, yang total-nya terbesar dipakai.
- Gejala yang dilipat ke penyebab spesifik memakai aturan kategori; hubungan sebab-akibat lain bersifat dugaan dengan
  confidence dan tidak boleh dianggap fakta.
- Log HTML hanya diekstrak teksnya; struktur laporan HTML tool tertentu tidak dipahami.
- Windows, macOS, dan project > 100k file belum diuji. Multiprocessing sengaja tidak dipakai (I/O dan regex
  sudah cepat; 30 ribu file + 300 log terpindai < 1 detik di mesin uji).
- Penyaringan `--only-errors/--only-warnings` dan `severity_filter` hanya memengaruhi tampilan laporan. Rekonsiliasi selalu
  memakai semua temuan; kalau tidak, warning yang disembunyikan akan tampak "hilang".

## Aturan perubahan otomatis vs manual

- Scan otomatis **tidak pernah menghapus task**. Task yang tidak ditemukan: `UNVERIFIED` bila log buktinya tidak ikut dibaca
  atau scan tidak lengkap (tidak ada perubahan status), `RESOLVED_CANDIDATE → PENDING_VERIFICATION` bila scan lengkap,
  `COMPLETED` setelah dua scan lengkap bersih, `OBSOLETE` bila file sumbernya sudah tidak ada.
- Status `BLOCKED` dan `DEFERRED` yang diatur manual tidak diubah scan. `IN_PROGRESS` hanya bisa menjadi
  `PENDING_VERIFICATION` (kandidat selesai). Task `COMPLETED/OBSOLETE/PENDING_VERIFICATION` yang muncul lagi menjadi `REOPENED`.
- Task induk tidak bisa `COMPLETED` selama subtask wajib belum selesai; menambah subtask wajib ke induk yang sudah selesai
  membuka induk kembali.
- Setiap perubahan dicatat di event log: waktu, task, status lama/baru, alasan, run, bukti, pelaku.

## Keputusan desain (bentrok spesifikasi)

| Bentrok | Keputusan |
|---|---|
| Format ID `RB-0001` (bagian 11) vs `RB-000001` (bagian 26) | `RB-000001`; subtask `RB-000001.1` |
| Status `NEEDS_REVIEW` (11) vs `PENDING_VERIFICATION/REOPENED/OBSOLETE` (26) | Bagian 26 menang; `NEEDS_REVIEW` tidak ada |
| `--history` sebagai riwayat scan (16) vs `--history RB-…` (26) | `--history [ID]`: tanpa ID = riwayat run, dengan ID = riwayat task. Letakkan path project sebelum opsi ini (atau `--history /path`, yang juga dikenali) |
| `history.json` (15) vs event log append-only + task database (26) | SQLite `runbook.db` adalah satu-satunya sumber kebenaran; `history.json` hanya ekspor baca-saja |
| Struktur output tidak memuat database/checkpoint/runbooks | Ditambahkan `runbook.db`, `checkpoints/`, `backups/`, `runbooks/` |
| `--reconcile` tidak didefinisikan rinci | Validasi integritas + regenerasi laporan dari database, tanpa scan |
| `--checkpoint` tidak didefinisikan rinci | Menampilkan checkpoint run terakhir |

## Konfigurasi

`config.json` dicari berurutan: `--config`, `$RUNBOOK_CONFIG`, `config.json` di samping `runbook.py`, lalu default bawaan.
Kunci yang tidak dikenal menghasilkan peringatan; tipe yang salah menghasilkan error (exit 2). Lihat `config.json` untuk semua
kunci: direktori yang dikecualikan/di-override, ekstensi, batas ukuran/kedalaman, parser yang dimatikan, direktori output,
filter severity, pengaturan duplikat dan riwayat, jumlah baris konteks, pengaturan laporan HTML, redaksi, dan sub-runbook.

## Membuat adapter baru

1. Tambahkan kelas turunan `TextParser` di `runbookgen/parsers/text.py` (atau modul baru) dengan atribut `name` dan metode
   `feed(no, line) -> (daftar Diagnostic, dikonsumsi?)`. Kembalikan `([], True)` bila baris dipakai tanpa hasil, `([], False)`
   bila bukan urusan parser ini. Parser berstatus (multi-baris) menyimpan state di instance dan melepasnya di `finish()`.
2. Daftarkan kelas di `TEXT_PARSERS` **sebelum** `GenericParser`, setelah parser berstatus yang lebih spesifik.
3. Bangun diagnostic dengan `make(tool, severity, message, no, file=…, line=…, kind=…)`. Biarkan `category` kosong agar
   `categories.classify()` memilihnya, atau isi bila parser yakin. Tandai ringkasan kegagalan tool dengan `symptom=True`.
4. Format terstruktur: tambahkan fungsi `parse_x(path, encoding) -> (diagnostics, stats)` ke `structured.PARSERS` dan tambahkan
   pengenalannya di `logid.sniff()`.
5. Kategori baru: `categories.register_category(CategoryMeta(...), patterns=(...))`.
6. Build system baru: tambahkan baris di `languages.MANIFEST_NAMES`.
7. Tambahkan fixture di `tests/fixtures/` dan test di `tests/`.

Core tidak mengimpor adapter tertentu; adapter hanya bergantung pada `models` dan `parsers.base`.

## Arsitektur

```
scanner.py   menemukan log + fakta struktur (tidak menganalisis)
parsers/     isi log -> Diagnostic mentah (tidak menulis laporan)
normalize.py redaksi, klasifikasi, lokasi sumber, fingerprint, agregasi
rootcause.py relasi sebab-akibat, prioritas (tidak mengubah file)
taskgen.py   Finding -> draft Task
reconcile.py draft + database -> task persisten, manajemen status/subtask
planner.py   graf dependency, siklus, urutan kerja
store.py     SQLite, event log append-only, backup, atomic replace
render/      RUNBOOK.md, ai-task.md, HTML (hanya membaca database)
pipeline.py  orkestrasi; cli.py hanya mengatur alur
```

## Pengujian

```
python3 -m unittest discover -s tests
```

Mencakup deteksi project/build system, discovery rekursif, encoding, streaming log besar, JSON/XML, parser per keluarga,
false positive pada dokumentasi, klasifikasi, fingerprint, dedupe, root cause, resolusi lokasi, prioritas, status build,
pembuatan task, dependency graph (termasuk siklus), perbandingan historis, rekonsiliasi inkremental, subtask, event log
append-only, update atomik/backup/pemulihan, redaksi, Markdown/JSON/HTML/AI export, argumen CLI, file rusak, dan izin baca.
Satu test izin direktori otomatis dilewati bila dijalankan sebagai root (digantikan test simulasi `PermissionError`).

## Berkontribusi

Lihat [CONTRIBUTING.md](CONTRIBUTING.md). Lisensi MIT.
