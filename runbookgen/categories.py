"""Klasifikasi kategori masalah. Adapter bisa mendaftarkan kategori baru lewat register_category()."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Pattern

STOP = "Jangan menghapus fungsi, menonaktifkan test, atau memakai suppression hanya agar masalah ini hilang."


@dataclass(frozen=True)
class CategoryMeta:
    name: str
    tier: int            # urutan kerja kasar: 0 lingkungan, 1 dependency, 2 kompilasi, 3 test/keamanan, 4 kualitas
    group: str           # nama sub-runbook
    cause: str
    actions: tuple
    verify: tuple


_REGISTRY: dict[str, CategoryMeta] = {}
_RULES: list[tuple[str, Pattern[str], Optional[frozenset]]] = []


def register_category(meta: CategoryMeta, patterns: tuple = (), kinds: Optional[set] = None, first: bool = False) -> None:
    """Daftarkan kategori baru (dan pola pesannya) tanpa mengubah core."""
    _REGISTRY[meta.name] = meta
    rules = [(meta.name, re.compile(p, re.I), frozenset(kinds) if kinds else None) for p in patterns]
    if first:
        _RULES[0:0] = rules
    else:
        _RULES.extend(rules)


def meta_for(category: str) -> CategoryMeta:
    return _REGISTRY.get(category) or _REGISTRY["UNKNOWN_ERROR"]


def _m(name, tier, group, cause, actions, verify):
    _REGISTRY[name] = CategoryMeta(name, tier, group, cause, tuple(actions), tuple(verify))


_m("SYNTAX_ERROR", 2, "compilation",
   "Sintaks pada lokasi tersebut tidak valid menurut parser bahasa (hipotesis dari pesan compiler).",
   ["Buka lokasi dan baca beberapa baris sebelum dan sesudahnya; kesalahan sering berada sedikit sebelum baris yang dilaporkan.",
    "Periksa tanda kurung, kurung kurawal, tanda kutip, titik koma, dan indentasi yang tidak seimbang.",
    "Perbaiki sintaks seminimal mungkin tanpa mengubah perilaku kode di sekitarnya.",
    "Jalankan ulang compile; error lain di file yang sama sering hanya efek berantai dari error sintaks ini."],
   ["Jalankan compile/build", "Pastikan diagnostic ini tidak muncul lagi"])
_m("TYPE_MISMATCH", 2, "compilation",
   "Tipe nilai tidak cocok dengan tipe yang diharapkan pada lokasi ini (hipotesis dari pesan compiler).",
   ["Periksa deklarasi tipe yang diharapkan (parameter, properti, atau tipe kembalian).",
    "Periksa tipe nilai yang diberikan oleh pemanggil.",
    "Periksa kontrak fungsi/API yang dipanggil.",
    "Perbaiki tipe pada sumber yang benar; hindari cast paksa tanpa validasi."],
   ["Jalankan compile/build", "Jalankan unit test terkait", "Pastikan error hilang"])
_m("UNRESOLVED_REFERENCE", 2, "compilation",
   "Nama (variabel, fungsi, kelas, modul) tidak ditemukan. Penyebab umum: typo, import hilang, atau dependency tidak tersedia.",
   ["Periksa ejaan nama dan import/using pada file tersebut.",
    "Pastikan simbol benar-benar dideklarasikan dan terlihat dari lokasi ini.",
    "Jika simbol berasal dari library, pastikan dependency ada dan versinya benar (cek juga task MISSING_DEPENDENCY).",
    "Jangan membuat stub kosong hanya untuk menghilangkan error."],
   ["Jalankan compile/build", "Pastikan referensi ter-resolve"])
_m("MISSING_SYMBOL", 2, "compilation",
   "Anggota, argumen, atau deklarasi yang dibutuhkan tidak ditemukan atau jumlahnya tidak sesuai.",
   ["Periksa tanda tangan fungsi/anggota yang dipanggil.",
    "Bandingkan argumen pemanggil dengan deklarasi sebenarnya.",
    "Implementasikan atau impor anggota yang hilang di tempat yang benar."],
   ["Jalankan compile/build", "Pastikan error hilang"])
_m("MISSING_DEPENDENCY", 1, "dependencies",
   "Dependency/paket/modul/header yang dibutuhkan tidak dapat ditemukan atau diunduh (hipotesis dari pesan).",
   ["Periksa nama, grup, dan versi dependency pada file manifest (mis. build.gradle, pom.xml, package.json, requirements).",
    "Periksa repository/registry yang dipakai dan apakah akses jaringan tersedia.",
    "Pastikan versi yang diminta memang ada; jangan menurunkan versi tanpa memeriksa kompatibilitas.",
    "Setelah dependency beres, jalankan ulang build: banyak error referensi/kompilasi sering hilang dengan sendirinya."],
   ["Jalankan perintah resolve/install dependency", "Jalankan build penuh"])
_m("DEPENDENCY_CONFLICT", 1, "dependencies",
   "Dua atau lebih dependency meminta versi yang saling bertentangan.",
   ["Lihat pohon dependency untuk menemukan siapa yang meminta versi berbeda.",
    "Samakan versi lewat constraint/resolution strategy yang eksplisit.",
    "Periksa catatan rilis untuk perubahan yang merusak kompatibilitas."],
   ["Jalankan resolve dependency", "Jalankan build dan test"])
_m("DEPRECATED_API", 4, "code-quality",
   "Kode memakai API yang sudah ditandai deprecated oleh library atau bahasa.",
   ["Baca dokumentasi API pengganti yang disarankan.",
    "Ganti pemakaian secara bertahap dan jaga perilaku tetap sama.",
    "Jangan menekan warning tanpa alasan tertulis."],
   ["Jalankan build", "Pastikan warning ini hilang dan test tetap lulus"])
_m("UNUSED_CODE", 4, "code-quality",
   "Ada variabel, import, atau kode yang tidak dipakai.",
   ["Pastikan benar-benar tidak dipakai (cek refleksi, serialisasi, dan pemakaian dinamis).",
    "Hapus hanya kode yang terbukti tidak dipakai di lokasi ini."],
   ["Jalankan build", "Jalankan test"])
_m("NULLABILITY", 2, "compilation",
   "Nilai yang mungkin null dipakai di tempat yang mengharapkan nilai non-null (atau sebaliknya).",
   ["Telusuri asal nilai: apakah null memang valid?",
    "Tangani kasus null secara eksplisit di sumber yang tepat.",
    "Hindari operator paksa (!!, !, force unwrap) tanpa jaminan."],
   ["Jalankan compile/build", "Jalankan test untuk jalur null"])
_m("MEMORY_ERROR", 0, "environment",
   "Proses kehabisan memori atau gagal mengalokasikan memori.",
   ["Periksa batas memori proses/JVM/container dan memori bebas mesin.",
    "Naikkan batas memori hanya bila jelas bahwa itu penyebabnya; periksa juga kebocoran atau input yang terlalu besar.",
    "Kurangi paralelisme build bila perlu."],
   ["Jalankan ulang perintah yang gagal"])
_m("DISK_SPACE", 0, "environment",
   "Ruang disk habis atau hampir habis. Error lain yang muncul sesudahnya bisa hanya efek samping.",
   ["Periksa ruang disk pada partisi build dan direktori temporary.",
    "Bersihkan artefak build/cache yang aman dihapus.",
    "Jalankan ulang build setelah ruang tersedia."],
   ["Periksa ruang bebas", "Jalankan ulang build"])
_m("PERMISSION_ERROR", 0, "environment",
   "Akses ke file, direktori, atau resource ditolak.",
   ["Periksa pemilik dan mode akses path yang disebut pada log.",
    "Pastikan build dijalankan oleh pengguna yang benar.",
    "Jangan memberi izin terlalu luas (mis. chmod 777) sebagai jalan pintas."],
   ["Jalankan ulang perintah yang gagal"])
_m("CONFIGURATION_ERROR", 0, "environment",
   "Konfigurasi build/tool tidak valid, tidak lengkap, atau tidak cocok dengan versi tool yang dipakai.",
   ["Periksa file konfigurasi yang disebut pada pesan (versi plugin, SDK, toolchain, opsi).",
    "Bandingkan versi tool terpasang dengan yang dibutuhkan project.",
    "Ubah konfigurasi seminimal mungkin dan catat alasannya."],
   ["Jalankan ulang tahap konfigurasi/build"])
_m("LINKER_ERROR", 2, "compilation",
   "Linker tidak menemukan simbol/library atau menemukan definisi ganda.",
   ["Pastikan fungsi/variabel yang dirujuk benar-benar didefinisikan (bukan hanya dideklarasikan).",
    "Periksa daftar source/library yang ditautkan dan urutan tautannya.",
    "Untuk definisi ganda, cari definisi di header atau file yang ikut terkompilasi dua kali."],
   ["Jalankan build penuh sampai tahap link"])
_m("COMPILATION_ERROR", 2, "compilation",
   "Kompilasi gagal; lihat pesan asli untuk detail. Bisa merupakan ringkasan dari error lain.",
   ["Baca pesan asli dan konteks kode pada lokasi.",
    "Cari diagnostic yang lebih spesifik pada log yang sama dan kerjakan itu lebih dulu.",
    "Perbaiki penyebab yang terbukti, bukan gejalanya."],
   ["Jalankan compile/build"])
_m("TEST_FAILURE", 3, "testing",
   "Test gagal: asersi tidak terpenuhi atau terjadi error saat test berjalan.",
   ["Jalankan hanya test yang gagal dan baca pesan serta stack trace lengkapnya.",
    "Tentukan apakah kode produksi atau ekspektasi test yang salah; jangan mengubah ekspektasi hanya agar lulus.",
    "Perbaiki di sumber yang benar dan jangan menonaktifkan test."],
   ["Jalankan test yang gagal", "Jalankan seluruh test suite"])
_m("TEST_TIMEOUT", 3, "testing",
   "Test melewati batas waktu (bisa deadlock, I/O lambat, atau batas waktu terlalu kecil).",
   ["Jalankan test sendirian beberapa kali untuk melihat apakah konsisten.",
    "Cari operasi yang menunggu (jaringan, lock, sleep) di dalam test.",
    "Naikkan timeout hanya setelah penyebabnya dipahami."],
   ["Jalankan test yang bersangkutan berulang kali"])
_m("SECURITY_VULNERABILITY", 3, "security",
   "Temuan keamanan dari tool analisis atau pemindai dependency.",
   ["Baca deskripsi temuan dan versi/lokasi yang terdampak.",
    "Terapkan perbaikan yang direkomendasikan (upgrade versi atau perbaikan kode) dan periksa kompatibilitas.",
    "Jangan menyembunyikan temuan tanpa justifikasi tertulis."],
   ["Jalankan ulang pemindai", "Jalankan build dan test"])
_m("RESOURCE_ERROR", 0, "environment",
   "File atau resource yang dibutuhkan tidak ada atau tidak bisa dibuka.",
   ["Periksa path pada pesan dan apakah file memang dihasilkan oleh langkah sebelumnya.",
    "Periksa urutan langkah build dan working directory."],
   ["Jalankan ulang langkah yang gagal"])
_m("NETWORK_ERROR", 0, "environment",
   "Koneksi jaringan gagal (timeout, DNS, TLS, atau server menolak).",
   ["Periksa konektivitas, proxy, DNS, dan sertifikat dari mesin yang menjalankan build.",
    "Coba ulang; bila konsisten gagal, periksa apakah host/registry yang dituju benar."],
   ["Jalankan ulang langkah yang butuh jaringan"])
_m("ENVIRONMENT_ERROR", 0, "environment",
   "Tool, runtime, atau variabel lingkungan yang dibutuhkan tidak tersedia atau tidak cocok.",
   ["Periksa apakah tool/runtime yang disebut terpasang dan ada di PATH.",
    "Bandingkan versi terpasang dengan yang dibutuhkan project."],
   ["Jalankan ulang perintah yang gagal"])
_m("COMPILER_WARNING", 4, "compilation",
   "Compiler memberi peringatan yang tidak dikategorikan lebih spesifik.",
   ["Baca pesan peringatan dan konteks kode.",
    "Perbaiki penyebabnya; jangan menekan peringatan tanpa alasan tertulis."],
   ["Jalankan build", "Pastikan peringatan hilang"])
_m("CODE_QUALITY", 4, "code-quality",
   "Temuan lint/kualitas kode.",
   ["Baca aturan (rule) yang dilanggar dan konteks kode.",
    "Perbaiki sesuai aturan tanpa mengubah perilaku."],
   ["Jalankan ulang linter", "Jalankan test"])
_m("UNKNOWN_ERROR", 2, "environment",
   "Penyebab belum dapat ditentukan dari log yang tersedia.",
   ["Baca pesan asli dan bukti pada log.",
    "Kumpulkan informasi tambahan (log lebih lengkap, versi tool) sebelum mengubah kode.",
    "Jangan menebak perbaikan untuk masalah yang belum dipahami."],
   ["Jalankan ulang perintah yang menghasilkan log ini"])

_TEST_ALLOWED = {"TEST_TIMEOUT", "MISSING_DEPENDENCY", "DISK_SPACE", "MEMORY_ERROR", "PERMISSION_ERROR"}

_RULE_SRC: list[tuple[str, str, Optional[set]]] = [
    ("DISK_SPACE", r"no space left on device|disk (?:is )?full|not enough (?:disk )?space|\benospc\b|insufficient disk", None),
    ("MEMORY_ERROR", r"out of memory|outofmemoryerror|cannot allocate memory|java heap space|std::bad_alloc|heap out of memory|"
                     r"memory allocation (?:failed|error)|gc overhead limit|oom[- ]kill|process killed|^killed\b", None),
    ("PERMISSION_ERROR", r"permission denied|access is denied|\beacces\b|operation not permitted|\beperm\b|read-only file system", None),
    ("NETWORK_ERROR", r"connection (?:refused|reset|timed out)|could not resolve host|unknown host|temporary failure in name resolution|"
                      r"network is unreachable|\betimedout\b|\beconnrefused\b|\benotfound\b|certificate verify failed|"
                      r"(?:read|connect) timed out|failed to connect to|unable to access '?https?://|ssl(?:handshake)?exception|"
                      r"unknownhostexception|sockettimeoutexception", None),
    ("SECURITY_VULNERABILITY", r"vulnerab|\bcve-\d{4}-\d+|security (?:issue|finding|hotspot)|hard-?coded (?:secret|password|credential|key)|"
                               r"\bcwe-\d+|sql injection|command injection|insecure", None),
    ("DEPENDENCY_CONFLICT", r"version conflict|conflicting (?:versions?|dependenc)|\beresolve\b|unable to resolve dependency tree|"
                            r"could not resolve dependency:|incompatible (?:version|dependenc)|duplicate class|"
                            r"dependency resolution failed due to|peer dep", None),
    ("MISSING_DEPENDENCY", r"could not (?:find|resolve) [\w.\-]+:[\w.\-]+|could not find artifact|could not resolve dependencies|"
                           r"could not resolve all (?:files|dependencies)|unresolved dependency|no matching distribution|"
                           r"could not find a version that satisfies|modulenotfounderror|no module named|cannot find module|"
                           r"module not found|package [\w.\-]+ does not exist|cannot find package|no required module provides|"
                           r"failed to select a version|no matching package named|unable to find package|\be404\b|\bnu110[12]\b|"
                           r"\bnu1301\b|library not found|could not find a package configuration file|failed to resolve: use of undeclared (?:crate|module)|"
                           r"can't locate [\w/.]+ in @inc|cannot load such file|could not find gem|"
                           r"(?:fatal error: )?[\w./+-]+\.h(?:pp|xx)?: no such file or directory|[\w./+-]+\.h(?:pp|xx)?['\"]? file not found|"
                           r"cannot find -l\w+|pkg-config .* not found", None),
    ("LINKER_ERROR", r"undefined reference to|undefined symbols? for architecture|\bld returned\b|linker command failed|"
                     r"unresolved external symbol|\blnk\d{4}\b|multiple definition of|error adding symbols|symbol\(s\) not found", None),
    ("TEST_TIMEOUT", r"timed? ?out|deadline exceeded|exceeded (?:the )?timeout", {"test"}),
    ("TEST_FAILURE", r"there (?:are|were) (?:test failures|failing tests)|execution failed for task '(?:[^']*:)?test\w*'|"
                     r"tests? failed|failed tests?|assertion ?(?:error|failed)|--- fail", {"build", "runtime", "compiler", "lint"}),
    ("NULLABILITY", r"nullpointerexception|null pointer|possible null|may be null|only safe \(\?\.\)|smart cast to .* is impossible|"
                    r"non-null type|cannot be null|object is possibly|\bts(?:2531|2532|18047|18048)\b|\bcs86(?:00|01|02|03|04|18)\b|"
                    r"nil:nilclass|force unwrap|unwrapping an optional|can't be assigned to a variable of type .*\?|dereference of null", None),
    ("TYPE_MISMATCH", r"type mismatch|incompatible types?|cannot convert|cannot be assigned|is not assignable|argument of type|"
                      r"mismatched types|cannot assign|incompatible (?:pointer|integer)|invalid conversion|no implicit conversion|"
                      r"\bts(?:2322|2345|2769)\b|\bcs(?:0029|1503)\b|\be0308\b|\btypeerror\b|inferred type is|bad operand types|"
                      r"unsupported operand|can't be assigned|isn't a subtype|expected .+ found |makes (?:integer|pointer) from|"
                      r"-wint-conversion|-wincompatible-pointer-types", None),
    ("UNRESOLVED_REFERENCE", r"unresolved reference|cannot find symbol|cannot find (?:name|value|function|type|trait|macro|struct)|"
                             r"undeclared (?:identifier|variable|function|name)|use of undeclared|undefined (?:variable|name|identifier|function|method)|"
                             r"is not defined|not found: (?:value|type|object)|does not exist in the current context|"
                             r"the name '.*' does not exist|no member named|has no (?:attribute|member)|property '.*' does not exist on type|"
                             r"\bnameerror\b|\battributeerror\b|\breferenceerror\b|\bts(?:2304|2339|2551)\b|\bcs(?:0103|0246|1061)\b|"
                             r"\be(?:0425|0433|0412|0432)\b|undefined_(?:identifier|getter|method|class)|uri_does_not_exist|undefined: \w|"
                             r"'[^']+' undeclared|(?:was|is) not declared in this scope", None),
    ("MISSING_SYMBOL", r"implicit declaration of function|no matching (?:function|member|constructor|method)|undefined method|"
                       r"is not a member of|does not implement|must implement|missing argument|too (?:few|many) arguments|"
                       r"unknown (?:type|field|name)|has not been declared|\be(?:0599|0061)\b|\bcs1501\b|\bts2554\b|"
                       r"missing (?:symbol|method|return|import|member|parameter)|abstract member", None),
    ("SYNTAX_ERROR", r"syntax ?error|parse error|unexpected (?:token|end|character|symbol|indent|eof|identifier)|"
                     r"expected [`'\"]?[;,)\]}({][`'\"]?|[`'\"][;,)\]}({][`'\"] expected|unterminated|unmatched|invalid syntax|indentationerror|taberror|unclosed|"
                     r"illegal start of|unbalanced|\bts(?:1005|1109|1128)\b|\bcs(?:1002|1513|1514|1519)\b|premature end of file|"
                     r"\bexpecting\b|expected (?:identifier|declaration|expression)", None),
    ("DEPRECATED_API", r"deprecat|obsolete|will be removed|no longer supported|is legacy|superseded", None),
    ("UNUSED_CODE", r"\bunused\b|never used|is never read|assigned but never used|defined but not used|declared but not used|"
                    r"unreachable code|dead code|is not used|\bts(?:6133|6196)\b|\bcs(?:0168|0219|8019)\b|\bf401\b|\bw061[12]\b|"
                    r"no-unused|dead_code|unused_imports|unused_variables|declared and not used|redundant", None),
    ("CONFIGURATION_ERROR", r"invalid (?:configuration|config|option|argument|flag|yaml|json|xml|toml)|configuration (?:error|problem|failed)|"
                            r"unknown (?:option|property|flag|argument)|misconfigur|no such (?:property|option|setting|profile|toolchain)|"
                            r"failed to (?:apply|evaluate) plugin|plugin .* not found|sdk location not found|"
                            r"unsupported (?:class file major version|java|jdk|gradle|engine|node)|cmake error|could not configure|"
                            r"a problem occurred (?:configuring|evaluating)|plugin with id|task .* not found in root project|"
                            r"\bjava_home\b|no matching toolchains|incompatible (?:java|jdk|gradle|node|python)", None),
    ("ENVIRONMENT_ERROR", r"command not found|not recognized as an internal or external command|executable .* not found|"
                          r"is not installed|exec format error|compiler not found|environment variable .* (?:not set|is not defined|missing)|"
                          r"unsupported platform|unable to locate (?:tool|adb|sdk)|spawn .* enoent|enoent: no such file or directory, (?:spawn|exec)", None),
    ("RESOURCE_ERROR", r"no such file or directory|file not found|cannot open (?:file|resource)|resource .* not found|"
                       r"too many open files|filenotfounderror|\benoent\b|resource linking failed|missing resource", None),
    ("COMPILATION_ERROR", r"compilation (?:error|failed|failure)|compile (?:error|failed)|could not compile|failed to compile|"
                          r"build failed with|execution failed for task .*compile|compiler (?:crash|error)|aborting due to|"
                          r"compilation terminated|\d+ errors? generated|make: \*\*\*.*error \d+|ninja: build stopped|returned exit code|"
                          r"daemon compilation failed", None),
]

for _cat, _pat, _kinds in _RULE_SRC:
    _RULES.append((_cat, re.compile(_pat, re.I), frozenset(_kinds) if _kinds else None))


def classify(kind: str, severity: str, message: str, code: Optional[str] = None) -> str:
    text = f"{code or ''} {message}".lower()
    for cat, rx, kinds in _RULES:
        if kinds is not None and kind not in kinds:
            continue
        if kind == "test" and cat not in _TEST_ALLOWED:
            continue
        if rx.search(text):
            return cat
    if kind == "test":
        return "TEST_FAILURE"
    if kind == "security":
        return "SECURITY_VULNERABILITY"
    if severity in ("ERROR", "FATAL"):
        return "COMPILATION_ERROR" if kind == "compiler" else "UNKNOWN_ERROR"
    if kind == "lint":
        return "CODE_QUALITY"
    if severity in ("WARNING", "DEPRECATED"):
        return "COMPILER_WARNING" if kind == "compiler" else "CODE_QUALITY"
    return "UNKNOWN_ERROR"
