# Changelog

## 0.1.0 (alpha)

Rilis publik pertama. Label alpha: parser telah diuji dengan log asli dari gcc/g++/make, Python/pytest/unittest,
tsc dan node, tetapi parser lain (Gradle, Maven, rustc, Go, .NET, Dart, sbt) baru diuji dengan fixture sintetis.

- Scanner log rekursif: identifikasi berdasar isi, dedupe hash, batas ukuran/kedalaman, streaming, deteksi encoding, tanpa mengikuti symlink.
- Parser: Kotlin, Java/javac/Maven/Gradle, GCC/Clang-style, MSBuild/.NET/TypeScript, Python/pytest/unittest, Rust/Cargo, Go, Dart, sbt, generik; SARIF, JUnit XML, Checkstyle, ESLint JSON, JSONL, HTML (ekstraksi teks).
- Klasifikasi 22 kategori (+2 tambahan) dan registri kategori untuk adapter.
- Dedupe berbasis fingerprint, analisis akar masalah dengan confidence, prioritas berbasis dampak.
- Incremental Runbook Management: ID task permanen, rekonsiliasi, lifecycle status, subtask, event log append-only, checkpoint, update atomik + backup, pemulihan.
- Output: RUNBOOK.md, SUMMARY.md, ai-task.md, JSON, HTML, sub-runbook.
- Redaksi token/password secara default.

Keputusan penyelesaian bentrok spesifikasi (lihat README, bagian "Keputusan desain"):
status task mengikuti bagian 26 (`NEEDS_REVIEW` diganti `PENDING_VERIFICATION`), ID `RB-000001`, `--history [ID]`,
database SQLite sebagai satu-satunya sumber kebenaran.
