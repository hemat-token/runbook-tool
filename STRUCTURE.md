# runbook-tool — Struktur File & Penjelasan Logika

> Dihasilkan otomatis oleh `projdoc.py` v1.2 pada 2026-12-16 10:34. Jangan edit manual: isi deskripsi lewat `STRUCTURE.notes.json` lalu generate ulang.

---

## 1. Ringkasan

- **Total:** 62 file (1 aset/biner)
- **Bahasa/jenis:** Python 41 file/5552 baris, Markdown 9 file/493 baris, JSON 3 file/103 baris, XML 3 file/19 baris, YAML 1 file/35 baris, TOML 1 file/26 baris, Teks 1 file/6 baris
- **Entry point:** `runbook.py` → __main__ (L10), `runbookgen/__main__.py` → __main__ (L5), `tests/test_extra.py` → __main__ (L97), `tests/test_gate.py` → __main__ (L44), `tests/test_parsers.py` → __main__ (L214), `tests/test_real_logs.py` → __main__ (L79), `tests/test_scanner.py` → __main__ (L172), `tests/test_workflow.py` → __main__ (L536)
- **Deskripsi:** 0 manual (notes) + 34 dari komentar kode, dari 41 file kode

### Pohon direktori

```
runbook-tool/  (12 file di root)
├── .github/  (4 file)
│   ├── ISSUE_TEMPLATE/  (2 file)
│   └── workflows/  (1 file)
├── runbookgen/  (32 file)
│   ├── parsers/  (5 file)
│   └── render/  (4 file)
└── tests/  (14 file)
    └── fixtures/  (6 file)
```

## 2. Build & dependensi

_Tidak ditemukan file build/dependensi yang dikenal._

## 3. Route

### 3.1 Route navigasi internal (aplikasi)

_Tidak ada route navigasi terdeteksi._

### 3.2 Route server / HTTP (yang didefinisikan project ini)

_Tidak ada route server terdeteksi._

## 4. API & endpoint yang dipakai

_Tidak ada panggilan API/URL terdeteksi._

## 5. Struktur file & deklarasi

Format deklarasi mencakup class, interface, object, enum, data model, typealias, function/method, property/field, dan konstanta. `·` = anggota container di atasnya; nilai yang terindikasi rahasia disensor sebagai `***`.

### 5.1 `.github`

#### `./`

| File | Fungsi / deklarasi |
|---|---|
| `pull_request_template.md`<br><sub>7 baris</sub> | — |

#### `ISSUE_TEMPLATE/`

| File | Fungsi / deklarasi |
|---|---|
| `bug_report.md`<br><sub>14 baris</sub> | — |
| `parser_miss.md`<br><sub>21 baris</sub> | — |

#### `workflows/`

| File | Fungsi / deklarasi |
|---|---|
| `ci.yml`<br><sub>35 baris</sub> | — |

### 5.2 `runbookgen`

#### `./`

| File | Fungsi / deklarasi |
|---|---|
| `__init__.py`<br><sub>6 baris</sub> | Universal Runbook Generator: analyzer log build menjadi runbook tugas perbaikan.<br>`PARSER_VERSION = '1'` |
| `__main__.py`<br><sub>7 baris</sub> | — |
| `buildstatus.py`<br><sub>49 baris</sub> | Penentuan status build dari exit code, penanda, dan diagnostic.<br>`STATUSES = ['BUILD_SUCCESS', 'BUILD_SUCCESS_WITH_WARNINGS', 'BUILD_FAILED', 'TES…`<br>`def determine_status(findings: dict[str, Finding], markers_by_log: dict[str, list], cli_exit: Optional[int]) -> dict` |
| `cache.py`<br><sub>41 baris</sub> | Cache hasil parse per hash isi log (menghindari parsing ulang).<br>`class LogCache`<br>· `def __init__(path: Path)`<br>· `def get(key: str) -> Optional[dict]`<br>· `def put(key: str, data: dict) -> None`<br>· `def close() -> None` |
| `categories.py`<br><sub>284 baris</sub> | Klasifikasi kategori masalah.<br>`STOP = 'Jangan menghapus fungsi, menonaktifkan test, atau memakai suppressio…`<br>`@dataclass(frozen=True) class CategoryMeta {name: str, tier: int, group: str, cause: str, actions: tuple, verify: tuple}`<br>· `name: str`<br>· `tier: int`<br>· `group: str`<br>· `cause: str`<br>· `actions: tuple`<br>· `verify: tuple`<br>`def register_category(meta: CategoryMeta, patterns: tuple = (), kinds: Optional[set] = None, first: bool = False) -> None` — Daftarkan kategori baru (dan pola pesannya) tanpa mengubah core.<br>`def meta_for(category: str) -> CategoryMeta`<br>`def classify(kind: str, severity: str, message: str, code: Optional[str] = None) -> str`<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `cli.py`<br><sub>265 baris</sub> | CLI: hanya mengatur alur kerja.<br>CLI: --version, --deep, --max-depth, --max-file-size, --exclude-dir, --include-dir, --log-file, --build-exit-code, --config, --no-cache, --no-redact, --output, --allow-output-in-project, --format, --only-errors, --only-warnings, --export-ai, --sub-runbooks, --no-sub-runbooks, --exit-zero, --verbose, -v, --quiet, -q, --status, --add-subtask, --title, --description, --optional, --show, --history, -…<br>`EPILOG = 'Exit code: 0 selesai tanpa task aktif CRITICAL/HIGH; 1 selesai tetap…`<br>`def build_parser() -> argparse.ArgumentParser`<br>`def main(argv: Optional[list] = None) -> int`<br><sub>+6 private/preview/lokal disembunyikan</sub> |
| `config.py`<br><sub>122 baris</sub> | Konfigurasi (config.json) dengan default aman dan validasi tipe.<br>`class ConfigError(ValueError)`<br>`@dataclass class Config {data: dict[str, Any], warnings: list[str], source: str}`<br>· `data: dict[str, Any] = field(default_factory=lambda: copy.deepcopy(…`<br>· `warnings: list[str] = field(default_factory=list)`<br>· `source: str = 'default'`<br>· `def __getitem__(key: str) -> Any`<br>· `def get(key: str, default: Any = None) -> Any`<br>`def default_config_path() -> Path`<br>`def load_config(explicit: str \| None = None) -> Config` — Urutan: --config, $RUNBOOK_CONFIG, config.json di samping runbook.py, default bawaan.<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `detect.py`<br><sub>132 baris</sub> | Deteksi project: bahasa, build system, ekosistem.<br>`@dataclass class BuildSystem {name: str, manifest: str, build_cmd: str, test_cmd: str}`<br>· `name: str`<br>· `manifest: str`<br>· `build_cmd: str`<br>· `test_cmd: str`<br>`@dataclass class ProjectInfo {name: str, root: str, languages: list, build_systems: list, notes: list}`<br>· `name: str`<br>· `root: str`<br>· `languages: list = field(default_factory=list)`<br>· `build_systems: list = field(default_factory=list)`<br>· `notes: list = field(default_factory=list)`<br>· `def to_dict() -> dict`<br>· `def primary_commands() -> tuple[str, str]`<br>`def detect_project(root: Path, scan: ScanResult) -> ProjectInfo`<br><sub>+2 private/preview/lokal disembunyikan</sub> |
| `languages.py`<br><sub>100 baris</sub> | Tabel bahasa dan build system.<br>`def manifest_for(name: str)` |
| `logid.py`<br><sub>75 baris</sub> | Identifikasi apakah sebuah file adalah log/laporan yang bisa diparse, berdasar isi (bukan hanya nama).<br>`def text_signature_score(text: str) -> int`<br>`def has_name_hint(name: str, hints: list[str]) -> bool`<br>`def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]` — Kembalikan format ('text','sarif','junit','checkstyle','eslint','jsonl','html') atau None.<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `models.py`<br><sub>133 baris</sub> | Struktur data inti. Tidak ada logika bisnis di sini.<br>`SEVERITY_ORDER = ['FATAL', 'ERROR', 'WARNING', 'DEPRECATED', 'INFO', 'NOTE', 'HINT', '…`<br>`PRIORITIES = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']`<br>`TASK_STATUSES = ['OPEN', 'IN_PROGRESS', 'BLOCKED', 'PENDING_VERIFICATION', 'COMPLETED…`<br>`RELATIONS = ['CAUSED_BY', 'POSSIBLY_CAUSED_BY', 'DEPENDS_ON', 'RELATED_TO', 'INDE…`<br>`CONFIDENCE_RANK = {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}`<br>`@dataclass class Diagnostic {tool: str, severity: str, message: str, category: str, kind: str, file: Optional[str], line: Optional[int], column: Opt…}`<br>· `tool: str`<br>· `severity: str`<br>· `message: str`<br>· `category: str = ''`<br>· `kind: str = 'compiler'`<br>· `file: Optional[str] = None`<br>· `line: Optional[int] = None`<br>· `column: Optional[int] = None`<br>· `code: Optional[str] = None`<br>· `source_log: str = ''`<br>· `source_log_line: Optional[int] = None`<br>· `raw_message: str = ''`<br>· `id: str = ''`<br>· `fingerprint: str = ''`<br>· `symbol: Optional[str] = None`<br>· `class_name: Optional[str] = None`<br>· `file_resolved: Optional[bool] = None`<br>· `context: list = field(default_factory=list)`<br>· `extra: dict = field(default_factory=dict)`<br>· `def to_dict() -> dict[str, Any]`<br>· `@classmethod def from_dict(data: dict[str, Any]) -> 'Diagnostic'`<br>`@dataclass class Task {id: str, parent_id: Optional[str], fingerprint: str, norm_message: str, title: str, description: str, priority: str, se…}`<br>· `id: str = ''`<br>· `parent_id: Optional[str] = None`<br>· `fingerprint: str = ''`<br>· `norm_message: str = ''`<br>· `title: str = ''`<br>· `description: str = ''`<br>· `priority: str = 'MEDIUM'`<br>· `severity: str = 'ERROR'`<br>· `category: str = 'UNKNOWN_ERROR'`<br>· `status: str = 'OPEN'`<br>· `confidence: str = 'HIGH'`<br>· `tool: str = ''`<br>… +40 deklarasi lain<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `normalize.py`<br><sub>103 baris</sub> | Normalisasi diagnostic: redaksi, klasifikasi, resolusi lokasi, fingerprint, dan agregasi per fingerprint.<br>`def make_fingerprint(d: Diagnostic) -> str`<br>`class Normalizer`<br>· `def __init__(resolver: Optional[SourceResolver], redactor: Redactor)`<br>· `def process(d: Diagnostic) -> Diagnostic`<br>`@dataclass class Finding {fingerprint: str, primary: Diagnostic, count: int, evidence: list, locations: list, logs: set, folded: list, folded_int…}`<br>· `fingerprint: str`<br>· `primary: Diagnostic`<br>· `count: int = 1`<br>· `evidence: list = field(default_factory=list)`<br>· `locations: list = field(default_factory=list)`<br>· `logs: set = field(default_factory=set)`<br>· `folded: list = field(default_factory=list)`<br>· `folded_into: list = field(default_factory=list)`<br>· `def symptom() -> bool`<br>`class Aggregator` — Streaming: menjaga memori terbatas walau diagnostic berjumlah besar.<br>· `def __init__(max_occurrences: int, max_diagnostics: int)`<br>· `def add(d: Diagnostic) -> None` |
| `pipeline.py`<br><sub>339 baris</sub> | Orkestrasi alur kerja: scan -> parse -> normalisasi -> analisis -> rekonsiliasi -> laporan.<br>`class ProjectMismatch(RuntimeError)`<br>`@dataclass class Options {project: Path, cfg: Config, out_dir: Path, formats: set, deep: bool, only_errors: bool, only_warnings: bool, build_exit…}`<br>· `project: Path`<br>· `cfg: Config`<br>· `out_dir: Path`<br>· `formats: set = field(default_factory=lambda: set(ALL_FORMAT…`<br>· `deep: bool = False`<br>· `only_errors: bool = False`<br>· `only_warnings: bool = False`<br>· `build_exit_code: Optional[int] = None`<br>· `redact: bool = True`<br>· `use_cache: bool = True`<br>· `sub_runbooks: Optional[bool] = None`<br>· `extra_logs: list = field(default_factory=list)`<br>· `actor: str = 'scan'`<br>· `rebind: bool = False`<br>`@dataclass class Analysis {project: ProjectInfo, scan: object, aggregator: Aggregator, relations: list, drafts: list, build: dict, markers: dict,…}`<br>· `project: ProjectInfo`<br>· `scan: object`<br>· `aggregator: Aggregator`<br>· `relations: list`<br>· `drafts: list`<br>· `build: dict`<br>· `markers: dict`<br>· `logs_info: list`<br>· `test_stats: Optional[dict]`<br>· `complete: bool`<br>· `warnings: list`<br>· `redactions: int = 0`<br>`def make_visible(opts_only_errors: bool, opts_only_warnings: bool, cfg: Config) -> Callable[[Task], bool]`<br>`def analyze(opts: Options, log: Callable[[str], None]) -> Analysis`<br>`def discover(store: Store, out_dir: Path) -> dict`<br>`def recover_if_needed(store: Store, out_dir: Path, log: Callable[[str], None]) -> Optional[str]` — DB hilang tetapi ada backup/RUNBOOK.md: pulihkan, bukan memulai dari nol.<br>`def run_full(opts: Options, log: Callable[[str], None]) -> dict`<br>`def build_report(opts: Options, sess: Session) -> Report`<br>`def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report`<br>`def compare_runs(sess: Session, target: str) -> dict`<br><sub>+2 private/preview/lokal disembunyikan</sub> |
| `planner.py`<br><sub>86 baris</sub> | Perencana urutan kerja: graf dependency, deteksi dan pemutusan siklus, urutan topologis.<br>`def find_cycle(nodes: Iterable[str], edges: dict[str, set[str]])` — Kembalikan satu siklus (daftar node) atau None.<br>`def break_cycles(edges: dict[str, set[str]]) -> list[dict]` — Putuskan siklus dengan membuang satu sisi per siklus.<br>`def build_graph(tasks: list[Task]) -> dict` — Graf dari task yang masih perlu dikerjakan. |
| `reader.py`<br><sub>55 baris</sub> | Pembacaan file log: deteksi encoding dan streaming baris dengan batas panjang baris.<br>`MAX_LINE = 4000`<br>`_CHUNK = 8192`<br>`def detect_encoding(head: bytes) -> str`<br>`def read_head_tail(path: Path, size: int, head_bytes: int = 65536, tail_bytes: int = 32768) -> Tuple[bytes, bytes]`<br>`def iter_lines(path: Path, encoding: str) -> Iterator[Tuple[int, str]]` — Streaming (nomor_baris, teks). |
| `reconcile.py`<br><sub>239 baris</sub> | Rekonsiliasi scan baru dengan task tersimpan + manajemen manual (status, subtask).<br>`def parse_status(text: str) -> str`<br>`def blocking_children(sess: Session, task_id: str) -> list[Task]`<br>`def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`<br>`def add_subtask(sess: Session, parent_id: str, title: str, description: str = '', required: bool = True, actor: str = 'user') -> Task`<br>`def reconcile(sess: Session, run_id: str, drafts: list[Task], complete: bool, logs_scanned: set[str], root: Optional[Path]) -> dict`<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `redact.py`<br><sub>41 baris</sub> | Redaksi token/password/credential sebelum masuk ke laporan atau database.<br>`PLACEHOLDER = '[REDACTED]'`<br>`_BUILTIN = [(re.compile('-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]…`<br>`class Redactor`<br>· `def __init__(enabled: bool = True, extra_patterns: Iterable[str] = ())`<br>· `def __call__(text: str) -> str` |
| `rootcause.py`<br><sub>177 baris</sub> | Analisis akar masalah dan prioritas.<br>`MAX_RELATIONS = 5000`<br>`_FAMILY = {'C': 'c', 'C++': 'c', 'Objective-C': 'c', 'Objective-C++': 'c', 'Jav…`<br>`def analyze(findings: dict[str, Finding]) -> list[Relation]`<br>`def dependents_count(rels: list[Relation]) -> dict[str, int]`<br>`def compute_priority(f: Finding, dependents: int) -> str` — Prioritas berdasarkan dampak (kategori, jumlah masalah yang bergantung padanya), bukan ha…<br><sub>+3 private/preview/lokal disembunyikan</sub> |
| `scanner.py`<br><sub>203 baris</sub> | Scanner: hanya menemukan file log dan mengumpulkan fakta struktur project.<br>`MAX_INDEX = 300000`<br>`@dataclass class LogFile {path: Path, rel: str, size: int, mtime: float, fmt: str, encoding: str, sha256: str}`<br>· `path: Path`<br>· `rel: str`<br>· `size: int`<br>· `mtime: float`<br>· `fmt: str`<br>· `encoding: str`<br>· `sha256: str = ''`<br>`@dataclass class ScanResult {logs: list[LogFile], manifest: list[dict], ext_counts: Counter, manifests: list[tuple[str, str…, source_index: dict[str…}`<br>· `logs: list[LogFile] = field(default_factory=list)`<br>· `manifest: list[dict] = field(default_factory=list)`<br>· `ext_counts: Counter = field(default_factory=Counter)`<br>· `manifests: list[tuple[str, str]] = field(default_factory=list)`<br>· `source_index: dict[str, list[str]] = field(default_factory=dict)`<br>· `files_seen: int = 0`<br>· `complete: bool = True`<br>· `warnings: list[str] = field(default_factory=list)`<br>`class Scanner`<br>· `def __init__(root: Path, cfg: Config, output_dir: Optional[Path] = None, extra_paths: Optional[list[Path]] = None, deep: bool = False, progress: Optional[Callable[[str], None]] = None)`<br>· `def scan() -> ScanResult`<br><sub>+4 private/preview/lokal disembunyikan</sub> |
| `source.py`<br><sub>210 baris</sub> | Source location resolver: memetakan path di diagnostic ke file project dan membaca konteks terbatas.<br>`_FUNC_RES = [re.compile('\\bfun\\s+(?:<[^>]*>\\s*)?(?:[\\w.<>?]+\\.)?(\\w+)\\s*\\…`<br>`_CLASS_RES = [re.compile('\\b(?:class\|interface\|object\|struct\|enum\|trait\|impl)\\s+…`<br>`class SourceResolver`<br>· `def __init__(root: Path, index: dict[str, list[str]], context_lines: int = 3, max_kb: int = 2048)`<br>· `def resolve(raw: str) -> Optional[tuple[str, str]]` — Kembalikan (path relatif project, jenis kecocokan) atau None bila bukan file project.<br>· `def imports(rel: str) -> list[str]`<br>· `def locate(rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], lis…` — Kembalikan (fungsi, kelas, konteks).<br><sub>+7 private/preview/lokal disembunyikan</sub> |
| `store.py`<br><sub>222 baris</sub> | Penyimpanan persisten (SQLite): task, event log append-only, run/checkpoint.<br>`SCHEMA = "\nCREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)…`<br>`class IntegrityError(RuntimeError)`<br>`class Session`<br>· `def __init__(conn: sqlite3.Connection)`<br>· `def get_meta(key: str, default=None)`<br>· `def set_meta(key: str, value) -> None`<br>· `def get_task(task_id: str) -> Optional[Task]`<br>· `def all_tasks() -> list[Task]`<br>· `def children(parent_id: str) -> list[Task]`<br>· `def save_task(t: Task) -> None`<br>· `def fp_map() -> dict[str, str]`<br>· `def add_fp(fp: str, task_id: str) -> None`<br>· `def next_task_id() -> str`<br>· `def next_run_id() -> tuple[str, int]`<br>· `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`<br>· `def events(task_id: Optional[str] = None, limit: Optional[int] = None) -> list[dict]`<br>· `def save_run(run_id: str, seq: int, started: str, finished: str, status: str, build_status: str, data: dict) -> None`<br>· `def runs() -> list[dict]`<br>· `def validate() -> list[str]` — Kembalikan daftar masalah integritas (kosong bila sehat).<br>`class Store`<br>· `def __init__(out_dir: Path, max_backups: int = 10)`<br>· `def exists() -> bool`<br>· `@contextmanager def session() -> Iterator[Session]` — Terapkan perubahan pada salinan sementara, validasi, backup, lalu ganti atomik.<br>· `def read() -> Optional[sqlite3.Connection]`<br>· `@contextmanager def reader() -> Iterator[Optional[Session]]`<br>· `def list_backups() -> list[Path]`<br>· `def restore(which: str = 'latest') -> Path`<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `taskgen.py`<br><sub>55 baris</sub> | Pembuat draft task dari finding.<br>`def build_drafts(findings: dict[str, Finding], relations: list[Relation], build_cmd: str, test_cmd: str, run_id: str, now: str) -> list[Task]`<br><sub>+1 private/preview/lokal disembunyikan</sub> |
| `util.py`<br><sub>99 baris</sub> | Fungsi pembantu kecil tanpa state.<br>`def strip_ansi(text: str) -> str`<br>`def now_iso() -> str`<br>`def stamp() -> str`<br>`def sha256_file(path: Path, chunk: int = 1 << 20) -> str`<br>`def sha1_text(text: str) -> str`<br>`def atomic_write_text(path: Path, text: str) -> None` — Tulis lewat file sementara lalu os.replace agar tidak pernah setengah jadi.<br>`def clean_path(raw: str) -> str` — Bersihkan path dari diagnostic: file://, kutip, backslash.<br>`def normalize_message(msg: str) -> str` — Normalisasi pesan agar stabil lintas mesin/baris untuk fingerprint.<br>`def md_inline(text: str, limit: int = 300) -> str`<br>`def md_fence(text: str, lang: str = '') -> str` |

#### `parsers/`

| File | Fungsi / deklarasi |
|---|---|
| `__init__.py`<br><sub>90 baris</sub> | Driver parsing: memilih parser sesuai format log dan menjalankannya secara streaming.<br>`@dataclass class ParsedLog {diags: list, markers: list, test_stats: Optional[dict], error: Optional[str]}`<br>· `diags: list = field(default_factory=list)`<br>· `markers: list = field(default_factory=list)`<br>· `test_stats: Optional[dict] = None`<br>· `error: Optional[str] = None`<br>`def available_parsers() -> list[str]`<br>`def parse_log(lf: LogFile, cfg: Config) -> ParsedLog` — Parse satu log. Kegagalan satu log tidak boleh menghentikan analisis: dikembalikan sebaga…<br><sub>+2 private/preview/lokal disembunyikan</sub> |
| `base.py`<br><sub>54 baris</sub> | Kontrak parser teks. Setiap parser memahami satu keluarga format diagnostic.<br>`class TextParser`<br>· `def feed(no: int, line: str) -> tuple` — Kembalikan (daftar Diagnostic, apakah baris ini dikonsumsi).<br>· `def finish() -> list`<br>`def to_int(v: Optional[str]) -> Optional[int]`<br>`def norm_sev(s: str) -> str`<br>`def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, sym…` |
| `markers.py`<br><sub>70 baris</sub> | Penanda status build dan statistik test dari baris log (dipisah dari pembentukan diagnostic).<br>1 test: `test_stats` |
| `structured.py`<br><sub>136 baris</sub> | Parser format terstruktur: SARIF, JUnit XML, Checkstyle XML, ESLint JSON, JSONL.<br>`def parse_sarif(path: Path, encoding: str) -> tuple[list, dict]`<br>`def parse_junit(path: Path, encoding: str) -> tuple[list, dict]`<br>`def parse_checkstyle(path: Path, encoding: str) -> tuple[list, dict]`<br>`def parse_eslint(path: Path, encoding: str) -> tuple[list, dict]`<br>`def parse_jsonl(path: Path, encoding: str) -> tuple[list, dict]`<br>`PARSERS = {'sarif': parse_sarif, 'junit': parse_junit, 'checkstyle': parse_chec…`<br><sub>+2 private/preview/lokal disembunyikan</sub> |
| `text.py`<br><sub>564 baris</sub> | Parser teks per keluarga tool.<br>`class RustParser(TextParser)`<br>· `def __init__()`<br>· `def busy()`<br>· `def feed(no, line)`<br>· `def finish()`<br>`class PythonParser(TextParser)`<br>· `def __init__()`<br>· `def busy()`<br>· `def feed(no, line)`<br>`class GradleParser(TextParser)`<br>· `def __init__()`<br>· `def busy()`<br>· `def feed(no, line)`<br>· `def finish()`<br>`class MavenParser(TextParser)`<br>· `def __init__()`<br>· `def busy()`<br>· `def feed(no, line)`<br>`class JavacParser(TextParser)`<br>· `def __init__()`<br>· `def busy()`<br>· `def feed(no, line)`<br>· `def finish()`<br>`class KotlinParser(TextParser)`<br>· `def feed(no, line)`<br>`_TOOLS = [('TS', 'TypeScript (tsc)'), ('CS', 'C# (Roslyn)'), ('FS', 'F# compil…`<br>`class MsbuildParser(TextParser)`<br>· `def feed(no, line)`<br>`class GccParser(TextParser)`<br>· `def feed(no, line)`<br>`class GoParser(TextParser)`<br>· `def __init__()`<br>· `def busy()`<br>· `def feed(no, line)`<br>· `def finish()`<br>`class DartParser(TextParser)`<br>· `def feed(no, line)`<br>`class SbtParser(TextParser)`<br>· `def feed(no, line)`<br>`_TS = '(?:\\d{4}-\\d{2}-\\d{2}[T ]\\d{2}:\\d{2}:\\d{2}(?:[.,]\\d+)?(?:Z\|[+-…`<br>… +5 deklarasi lain<br><sub>+6 private/preview/lokal disembunyikan</sub> |

#### `render/`

| File | Fungsi / deklarasi |
|---|---|
| `__init__.py`<br><sub>62 baris</sub> | Konteks laporan yang dibaca semua renderer.<br>`GROUP_FILES = {'dependencies': 'dependencies.md', 'compilation': 'compilation.md',…`<br>`GROUP_TITLES = {'dependencies': 'Dependencies', 'compilation': 'Compilation', 'testi…`<br>`GENERATED = '<!-- generated by runbookgen: jangan diedit manual; ubah status lewa…`<br>`@dataclass class Report {tasks: list[Task], runs: list[dict], events: list[dict], project: dict, build: dict, graph: dict, cfg: object, generate…}`<br>· `tasks: list[Task]`<br>· `runs: list[dict]`<br>· `events: list[dict]`<br>· `project: dict`<br>· `build: dict`<br>· `graph: dict`<br>· `cfg: object`<br>· `generated_at: str`<br>· `run_id: str = ''`<br>· `visible: Callable[[Task], bool] = lambda t: True`<br>· `sub_mode: bool = False`<br>· `order: dict = field(default_factory=dict)`<br>· `def __post_init__()`<br>· `def sort_key(t: Task)`<br>· `def top_level() -> list[Task]`<br>· `def children_of(tid: str) -> list[Task]`<br>· `def counts_by_status() -> dict`<br>`def should_use_sub_runbooks(cfg, active_count: int, override: Optional[bool]) -> bool` |
| `ai.py`<br><sub>72 baris</sub> | ai-task.md: instruksi kerja untuk AI coding agent.<br>`RULES = ['Jangan memperbaiki masalah yang belum kamu pahami; baca kode dan bu…`<br>`def render_ai_task(rep: Report) -> str` |
| `html.py`<br><sub>47 baris</sub> | Laporan HTML mandiri (tanpa sumber eksternal).<br>`CSS = 'body{font-family:system-ui,sans-serif;margin:1.5rem;color:#1b1f23}ta…`<br>`JS = "document.getElementById('q').addEventListener('input',function(e){va…`<br>`def render_html(rep: Report) -> str` |
| `markdown.py`<br><sub>199 baris</sub> | RUNBOOK.md, sub-runbook, dan SUMMARY.md: semuanya diregenerasi dari database task.<br>`def task_line(t: Task, rep: Report, link: str = '') -> str`<br>`def task_block(t: Task, rep: Report) -> str`<br>`def render_runbook(rep: Report) -> str`<br>`def render_subrunbooks(rep: Report) -> dict`<br>`def render_summary(rep: Report, delta: dict) -> str`<br><sub>+3 private/preview/lokal disembunyikan</sub> |

### 5.3 `tests`

#### `./`

| File | Fungsi / deklarasi |
|---|---|
| `__init__.py`<br><sub>1 baris</sub> | — |
| `helpers.py`<br><sub>48 baris</sub> | `fixture_log`<br>`parse_fixture`<br>`TempDir`<br>`__enter__`<br>`__exit__` |
| `test_extra.py`<br><sub>99 baris</sub> | 9 test: `test_deep_reads_extensionless_and_unusual_extensions`, `test_log_file_outside_project_and_missing_path`, `test_html_log_is_parsed`, `test_cache_hit_gives_same_result_and_no_cache_flag`, `test_cache_never_stores_secrets` … |
| `test_gate.py`<br><sub>46 baris</sub> | Gerbang cepat baris log adalah optimasi murni: hasil parse harus identik dengan dan tanpa gerbang.<br>3 test: `test_every_text_fixture_gives_identical_results`, `test_all_fixtures_concatenated_with_noise_between_lines`, `test_gate_words` |
| `test_parsers.py`<br><sub>216 baris</sub> | 26 test: `test_kotlin_gradle`, `test_gradle_dependency`, `test_gcc_and_linker`, `test_python_traceback_and_syntax`, `test_pytest` … |
| `test_real_logs.py`<br><sub>81 baris</sub> | Log nyata: keluaran asli gcc 13, g++, make, python 3.12, unittest, pytest 9, tsc 5 dan node 18+.<br>11 test: `test_c_errors_and_warnings`, `test_missing_header_is_dependency`, `test_linker_errors`, `test_gpp`, `test_syntax_error` … |
| `test_scanner.py`<br><sub>174 baris</sub> | 18 test: `test_recursive_and_exclusions`, `test_include_override_of_excluded_dir`, `test_duplicates_by_hash`, `test_depth_limit`, `test_symlink_loop_and_symlinked_file_not_followed` … |
| `test_workflow.py`<br><sub>538 baris</sub> | 46 test: `test_first_run_creates_stable_ids_and_outputs`, `test_ids_stable_when_line_moves_and_new_issue_added`, `test_resolution_lifecycle_and_reopen`, `test_incomplete_scan_never_resolves_tasks`, `test_missing_evidence_log_is_unverified_not_resolved` … |

#### `fixtures/`

| File | Fungsi / deklarasi |
|---|---|
| `checkstyle.xml`<br><sub>8 baris</sub> | XML <checkstyle> |
| `docs_noise.txt`<br><sub>6 baris</sub> | — |
| `eslint.json`<br><sub>2 baris</sub> | — |
| `junit.xml`<br><sub>7 baris</sub> | XML <testsuite> |
| `sarif.json`<br><sub>4 baris</sub> | — |
| `xxe.xml`<br><sub>4 baris</sub> | XML <testsuite> |

### 5.4 `(root)`

#### `./`

| File | Fungsi / deklarasi |
|---|---|
| `.gitignore`<br><sub>9 baris</sub> | — |
| `CHANGELOG.md`<br><sub>19 baris</sub> | Changelog |
| `CODE_OF_CONDUCT.md`<br><sub>11 baris</sub> | Code of Conduct |
| `CONTRIBUTING.md`<br><sub>18 baris</sub> | Contributing |
| `LICENSE`<br><sub>22 baris</sub> | — |
| `README.id.md`<br><sub>234 baris</sub> | Universal Runbook Generator |
| `README.md`<br><sub>150 baris</sub> | Universal Runbook Generator |
| `SECURITY.md`<br><sub>19 baris</sub> | Security Policy |
| `config.json`<br><sub>97 baris</sub> | JSON object: excluded_dirs, included_dirs, excluded_globs, included_extensions, log_name_hints, max_file_size_mb, structured_max_file_size_mb, max_depth, disabled_parsers, output_dir, severity_filter, duplicate_detection… |
| `pyproject.toml`<br><sub>26 baris</sub> | — |
| `runbook.py`<br><sub>12 baris</sub> | Launcher: python3 runbook.py /path/project |

Aset: 1×.whl — `pyflakes-4.1.0-py2.py3-none-any.whl`

---

## 7. Peta Pemanggilan Fungsi

Dokumen ini menunjukkan **di mana fungsi dipanggil** dan **di mana fungsi tujuan dideklarasikan**.

## Ringkasan

- Jumlah deklarasi fungsi: **321**
- Jumlah lokasi pemanggilan terdeteksi: **894**
- File yang memiliki pemanggilan: **37**

## Daftar pemanggilan per file

### `runbook.py`

**1. `resolve()`**

- Dipanggil pada: `runbook.py:6`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbook.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**2. `main()`**

- Dipanggil pada: `runbook.py:11`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbook.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/__main__.py`

**3. `main()`**

- Dipanggil pada: `runbookgen/__main__.py:6`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/__main__.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/cache.py`

**4. `close()`**

- Dipanggil pada: `runbookgen/cache.py:40`
- Pemanggil terdekat: `close()` (perkiraan: `runbookgen/cache.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:38` — `def close() -> None`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/categories.py`

**5. `get()`**

- Dipanggil pada: `runbookgen/categories.py:36`
- Pemanggil terdekat: `meta_for()` (perkiraan: `runbookgen/categories.py:35`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**6. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:43`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**7. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:50`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**8. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:57`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**9. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:64`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**10. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:70`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**11. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:77`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**12. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:83`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**13. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:89`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**14. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:94`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**15. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:100`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**16. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:106`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**17. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:112`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**18. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:118`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**19. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:124`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**20. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:130`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**21. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:136`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**22. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:142`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**23. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:148`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**24. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:154`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**25. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:159`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**26. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:164`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**27. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:169`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**28. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:174`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

**29. `_m()`**

- Dipanggil pada: `runbookgen/categories.py:179`
- Pemanggil terdekat: `<module>()` (perkiraan: `runbookgen/categories.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:39` — `def _m(name, tier, group, cause, actions, verify)`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/cli.py`

**30. `resolve()`**

- Dipanggil pada: `runbookgen/cli.py:93`
- Pemanggil terdekat: `_resolve_output()` (perkiraan: `runbookgen/cli.py:90`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**31. `resolve()`**

- Dipanggil pada: `runbookgen/cli.py:94`
- Pemanggil terdekat: `_resolve_output()` (perkiraan: `runbookgen/cli.py:90`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**32. `reader()`**

- Dipanggil pada: `runbookgen/cli.py:105`
- Pemanggil terdekat: `_print_summary()` (perkiraan: `runbookgen/cli.py:102`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**33. `all_tasks()`**

- Dipanggil pada: `runbookgen/cli.py:106`
- Pemanggil terdekat: `_print_summary()` (perkiraan: `runbookgen/cli.py:102`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**34. `build_parser()`**

- Dipanggil pada: `runbookgen/cli.py:121`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:27` — `def build_parser() -> argparse.ArgumentParser`
- Tingkat kecocokan: `same-file`

**35. `_setup_logging()`**

- Dipanggil pada: `runbookgen/cli.py:123`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:74` — `def _setup_logging(verbose: bool, quiet: bool) -> None`
- Tingkat kecocokan: `same-file`

**36. `load_config()`**

- Dipanggil pada: `runbookgen/cli.py:142`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:95` — `def load_config(explicit: str | None = None) -> Config`
- Tingkat kecocokan: `name-match`

**37. `_parse_formats()`**

- Dipanggil pada: `runbookgen/cli.py:155`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:79` — `def _parse_formats(text: str) -> set`
- Tingkat kecocokan: `same-file`

**38. `add()`**

- Dipanggil pada: `runbookgen/cli.py:157`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**39. `_resolve_output()`**

- Dipanggil pada: `runbookgen/cli.py:158`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:90` — `def _resolve_output(args, cfg: Config, project: Path) -> Path`
- Tingkat kecocokan: `same-file`

**40. `_manage()`**

- Dipanggil pada: `runbookgen/cli.py:174`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:205` — `def _manage(args, opts: Options, store: Store) -> int`
- Tingkat kecocokan: `same-file`

**41. `run_full()`**

- Dipanggil pada: `runbookgen/cli.py:175`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:203` — `def run_full(opts: Options, log: Callable[[str], None]) -> dict`
- Tingkat kecocokan: `name-match`

**42. `_print_summary()`**

- Dipanggil pada: `runbookgen/cli.py:176`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:102` — `def _print_summary(result: dict, opts: Options) -> int`
- Tingkat kecocokan: `same-file`

**43. `_active()`**

- Dipanggil pada: `runbookgen/cli.py:177`
- Pemanggil terdekat: `main()` (perkiraan: `runbookgen/cli.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:200` — `def _active(store: Store) -> list`
- Tingkat kecocokan: `same-file`

**44. `reader()`**

- Dipanggil pada: `runbookgen/cli.py:201`
- Pemanggil terdekat: `_active()` (perkiraan: `runbookgen/cli.py:200`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**45. `all_tasks()`**

- Dipanggil pada: `runbookgen/cli.py:202`
- Pemanggil terdekat: `_active()` (perkiraan: `runbookgen/cli.py:200`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**46. `restore()`**

- Dipanggil pada: `runbookgen/cli.py:207`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:202` — `def restore(which: str = 'latest') -> Path`
- Tingkat kecocokan: `name-match`

**47. `write_reports()`**

- Dipanggil pada: `runbookgen/cli.py:209`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:272` — `def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report`
- Tingkat kecocokan: `name-match`

**48. `exists()`**

- Dipanggil pada: `runbookgen/cli.py:211`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**49. `session()`**

- Dipanggil pada: `runbookgen/cli.py:214`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**50. `set_status()`**

- Dipanggil pada: `runbookgen/cli.py:215`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**51. `write_reports()`**

- Dipanggil pada: `runbookgen/cli.py:216`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:272` — `def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report`
- Tingkat kecocokan: `name-match`

**52. `session()`**

- Dipanggil pada: `runbookgen/cli.py:220`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**53. `add_subtask()`**

- Dipanggil pada: `runbookgen/cli.py:221`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:63` — `def add_subtask(sess: Session, parent_id: str, title: str, description: str = '', required: bool = True, actor: str = 'user') -> Task`
- Tingkat kecocokan: `name-match`

**54. `write_reports()`**

- Dipanggil pada: `runbookgen/cli.py:222`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:272` — `def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report`
- Tingkat kecocokan: `name-match`

**55. `reader()`**

- Dipanggil pada: `runbookgen/cli.py:225`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**56. `get_task()`**

- Dipanggil pada: `runbookgen/cli.py:227`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:44` — `def get_task(task_id: str) -> Optional[Task]`
- Tingkat kecocokan: `name-match`

**57. `build_report()`**

- Dipanggil pada: `runbookgen/cli.py:230`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:249` — `def build_report(opts: Options, sess: Session) -> Report`
- Tingkat kecocokan: `name-match`

**58. `task_block()`**

- Dipanggil pada: `runbookgen/cli.py:231`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:28` — `def task_block(t: Task, rep: Report) -> str`
- Tingkat kecocokan: `name-match`

**59. `events()`**

- Dipanggil pada: `runbookgen/cli.py:232`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:82` — `def events(task_id: Optional[str] = None, limit: Optional[int] = None) -> list[dict]`
- Tingkat kecocokan: `name-match`

**60. `get_task()`**

- Dipanggil pada: `runbookgen/cli.py:237`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:44` — `def get_task(task_id: str) -> Optional[Task]`
- Tingkat kecocokan: `name-match`

**61. `events()`**

- Dipanggil pada: `runbookgen/cli.py:239`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:82` — `def events(task_id: Optional[str] = None, limit: Optional[int] = None) -> list[dict]`
- Tingkat kecocokan: `name-match`

**62. `runs()`**

- Dipanggil pada: `runbookgen/cli.py:242`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:98` — `def runs() -> list[dict]`
- Tingkat kecocokan: `name-match`

**63. `get()`**

- Dipanggil pada: `runbookgen/cli.py:244`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**64. `get()`**

- Dipanggil pada: `runbookgen/cli.py:245`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**65. `compare_runs()`**

- Dipanggil pada: `runbookgen/cli.py:248`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:316` — `def compare_runs(sess: Session, target: str) -> dict`
- Tingkat kecocokan: `name-match`

**66. `runs()`**

- Dipanggil pada: `runbookgen/cli.py:251`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:98` — `def runs() -> list[dict]`
- Tingkat kecocokan: `name-match`

**67. `session()`**

- Dipanggil pada: `runbookgen/cli.py:259`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**68. `validate()`**

- Dipanggil pada: `runbookgen/cli.py:260`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:106` — `def validate() -> list[str]`
- Tingkat kecocokan: `name-match`

**69. `write_reports()`**

- Dipanggil pada: `runbookgen/cli.py:261`
- Pemanggil terdekat: `_manage()` (perkiraan: `runbookgen/cli.py:205`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:272` — `def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/config.py`

**70. `get()`**

- Dipanggil pada: `runbookgen/config.py:58`
- Pemanggil terdekat: `get()` (perkiraan: `runbookgen/config.py:57`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `same-file`

**71. `_merge()`**

- Dipanggil pada: `runbookgen/config.py:71`
- Pemanggil terdekat: `_merge()` (perkiraan: `runbookgen/config.py:61`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:61` — `def _merge(base: dict[str, Any], override: dict[str, Any], path: str, warnings: list[str]) -> None`
- Tingkat kecocokan: `same-file`

**72. `resolve()`**

- Dipanggil pada: `runbookgen/config.py:92`
- Pemanggil terdekat: `default_config_path()` (perkiraan: `runbookgen/config.py:91`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**73. `get()`**

- Dipanggil pada: `runbookgen/config.py:102`
- Pemanggil terdekat: `load_config()` (perkiraan: `runbookgen/config.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `same-file`

**74. `default_config_path()`**

- Dipanggil pada: `runbookgen/config.py:106`
- Pemanggil terdekat: `load_config()` (perkiraan: `runbookgen/config.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:91` — `def default_config_path() -> Path`
- Tingkat kecocokan: `same-file`

**75. `default_config_path()`**

- Dipanggil pada: `runbookgen/config.py:107`
- Pemanggil terdekat: `load_config()` (perkiraan: `runbookgen/config.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:91` — `def default_config_path() -> Path`
- Tingkat kecocokan: `same-file`

**76. `_merge()`**

- Dipanggil pada: `runbookgen/config.py:117`
- Pemanggil terdekat: `load_config()` (perkiraan: `runbookgen/config.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:61` — `def _merge(base: dict[str, Any], override: dict[str, Any], path: str, warnings: list[str]) -> None`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/detect.py`

**77. `read()`**

- Dipanggil pada: `runbookgen/detect.py:41`
- Pemanggil terdekat: `_read_small()` (perkiraan: `runbookgen/detect.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:174` — `def read() -> Optional[sqlite3.Connection]`
- Tingkat kecocokan: `name-match`

**78. `_read_small()`**

- Dipanggil pada: `runbookgen/detect.py:49`
- Pemanggil terdekat: `_refine()` (perkiraan: `runbookgen/detect.py:46`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:38` — `def _read_small(path: Path, limit: int = 65536) -> str`
- Tingkat kecocokan: `same-file`

**79. `get()`**

- Dipanggil pada: `runbookgen/detect.py:75`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**80. `get()`**

- Dipanggil pada: `runbookgen/detect.py:77`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**81. `_read_small()`**

- Dipanggil pada: `runbookgen/detect.py:83`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:38` — `def _read_small(path: Path, limit: int = 65536) -> str`
- Tingkat kecocokan: `same-file`

**82. `get()`**

- Dipanggil pada: `runbookgen/detect.py:86`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**83. `_read_small()`**

- Dipanggil pada: `runbookgen/detect.py:94`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:38` — `def _read_small(path: Path, limit: int = 65536) -> str`
- Tingkat kecocokan: `same-file`

**84. `get()`**

- Dipanggil pada: `runbookgen/detect.py:95`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**85. `get()`**

- Dipanggil pada: `runbookgen/detect.py:97`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**86. `manifest_for()`**

- Dipanggil pada: `runbookgen/detect.py:105`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/languages.py:91` — `def manifest_for(name: str)`
- Tingkat kecocokan: `name-match`

**87. `_refine()`**

- Dipanggil pada: `runbookgen/detect.py:108`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:46` — `def _refine(name: str, rel: str, root: Path, build_cmd: str, test_cmd: str, notes: list) -> tuple[str, str, str]`
- Tingkat kecocokan: `same-file`

**88. `add()`**

- Dipanggil pada: `runbookgen/detect.py:112`
- Pemanggil terdekat: `detect_project()` (perkiraan: `runbookgen/detect.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/languages.py`

**89. `get()`**

- Dipanggil pada: `runbookgen/languages.py:93`
- Pemanggil terdekat: `manifest_for()` (perkiraan: `runbookgen/languages.py:91`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/logid.py`

**90. `_strip_tags()`**

- Dipanggil pada: `runbookgen/logid.py:67`
- Pemanggil terdekat: `sniff()` (perkiraan: `runbookgen/logid.py:43`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:34` — `def _strip_tags(text: str) -> str`
- Tingkat kecocokan: `same-file`

**91. `text_signature_score()`**

- Dipanggil pada: `runbookgen/logid.py:68`
- Pemanggil terdekat: `sniff()` (perkiraan: `runbookgen/logid.py:43`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:30` — `def text_signature_score(text: str) -> int`
- Tingkat kecocokan: `same-file`

**92. `text_signature_score()`**

- Dipanggil pada: `runbookgen/logid.py:72`
- Pemanggil terdekat: `sniff()` (perkiraan: `runbookgen/logid.py:43`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:30` — `def text_signature_score(text: str) -> int`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/models.py`

**93. `_from_dict()`**

- Dipanggil pada: `runbookgen/models.py:55`
- Pemanggil terdekat: `from_dict()` (perkiraan: `runbookgen/models.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:23` — `def _from_dict(cls, data: dict[str, Any])`
- Tingkat kecocokan: `same-file`

**94. `_from_dict()`**

- Dipanggil pada: `runbookgen/models.py:108`
- Pemanggil terdekat: `from_dict()` (perkiraan: `runbookgen/models.py:107`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:23` — `def _from_dict(cls, data: dict[str, Any])`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/normalize.py`

**95. `normalize_message()`**

- Dipanggil pada: `runbookgen/normalize.py:18`
- Pemanggil terdekat: `make_fingerprint()` (perkiraan: `runbookgen/normalize.py:14`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:73` — `def normalize_message(msg: str) -> str`
- Tingkat kecocokan: `name-match`

**96. `sha1_text()`**

- Dipanggil pada: `runbookgen/normalize.py:19`
- Pemanggil terdekat: `make_fingerprint()` (perkiraan: `runbookgen/normalize.py:14`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:42` — `def sha1_text(text: str) -> str`
- Tingkat kecocokan: `name-match`

**97. `strip_ansi()`**

- Dipanggil pada: `runbookgen/normalize.py:28`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:19` — `def strip_ansi(text: str) -> str`
- Tingkat kecocokan: `name-match`

**98. `strip_ansi()`**

- Dipanggil pada: `runbookgen/normalize.py:29`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:19` — `def strip_ansi(text: str) -> str`
- Tingkat kecocokan: `name-match`

**99. `classify()`**

- Dipanggil pada: `runbookgen/normalize.py:32`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:264` — `def classify(kind: str, severity: str, message: str, code: Optional[str] = None) -> str`
- Tingkat kecocokan: `name-match`

**100. `resolve()`**

- Dipanggil pada: `runbookgen/normalize.py:34`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**101. `locate()`**

- Dipanggil pada: `runbookgen/normalize.py:39`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:122` — `def locate(rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], lis…`
- Tingkat kecocokan: `name-match`

**102. `imports()`**

- Dipanggil pada: `runbookgen/normalize.py:44`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:116` — `def imports(rel: str) -> list[str]`
- Tingkat kecocokan: `name-match`

**103. `make_fingerprint()`**

- Dipanggil pada: `runbookgen/normalize.py:47`
- Pemanggil terdekat: `process()` (perkiraan: `runbookgen/normalize.py:27`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:14` — `def make_fingerprint(d: Diagnostic) -> str`
- Tingkat kecocokan: `same-file`

**104. `get()`**

- Dipanggil pada: `runbookgen/normalize.py:64`
- Pemanggil terdekat: `symptom()` (perkiraan: `runbookgen/normalize.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**105. `get()`**

- Dipanggil pada: `runbookgen/normalize.py:82`
- Pemanggil terdekat: `add()` (perkiraan: `runbookgen/normalize.py:79`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**106. `get()`**

- Dipanggil pada: `runbookgen/normalize.py:86`
- Pemanggil terdekat: `add()` (perkiraan: `runbookgen/normalize.py:79`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**107. `add()`**

- Dipanggil pada: `runbookgen/normalize.py:98`
- Pemanggil terdekat: `add()` (perkiraan: `runbookgen/normalize.py:79`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/parsers/__init__.py`

**108. `strip_ansi()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:48`
- Pemanggil terdekat: `_parse_text()` (perkiraan: `runbookgen/parsers/__init__.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:19` — `def strip_ansi(text: str) -> str`
- Tingkat kecocokan: `name-match`

**109. `feed()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:49`
- Pemanggil terdekat: `_parse_text()` (perkiraan: `runbookgen/parsers/__init__.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:16` — `def feed(no: int, line: str) -> tuple`
  - `runbookgen/parsers/markers.py:31` — `def feed(no: int, line: str) -> None`
  - `runbookgen/parsers/text.py:38` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:88` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:179` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:226` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:283` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:331` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:361` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:389` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:436` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:487` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:502` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:524` — `def feed(no, line)`
- Tingkat kecocokan: `name-match`

**110. `feed()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:53`
- Pemanggil terdekat: `_parse_text()` (perkiraan: `runbookgen/parsers/__init__.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:16` — `def feed(no: int, line: str) -> tuple`
  - `runbookgen/parsers/markers.py:31` — `def feed(no: int, line: str) -> None`
  - `runbookgen/parsers/text.py:38` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:88` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:179` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:226` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:283` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:331` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:361` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:389` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:436` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:487` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:502` — `def feed(no, line)`
  - `runbookgen/parsers/text.py:524` — `def feed(no, line)`
- Tingkat kecocokan: `name-match`

**111. `finish()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:64`
- Pemanggil terdekat: `_parse_text()` (perkiraan: `runbookgen/parsers/__init__.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:20` — `def finish() -> list`
  - `runbookgen/parsers/text.py:59` — `def finish()`
  - `runbookgen/parsers/text.py:201` — `def finish()`
  - `runbookgen/parsers/text.py:318` — `def finish()`
  - `runbookgen/parsers/text.py:476` — `def finish()`
- Tingkat kecocokan: `name-match`

**112. `test_stats()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:66`
- Pemanggil terdekat: `_parse_text()` (perkiraan: `runbookgen/parsers/__init__.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/markers.py:68` — `def test_stats()`
- Tingkat kecocokan: `name-match`

**113. `_html_lines()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:82`
- Pemanggil terdekat: `parse_log()` (perkiraan: `runbookgen/parsers/__init__.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:30` — `def _html_lines(path, encoding: str) -> Iterator[tuple[int, str]]`
- Tingkat kecocokan: `same-file`

**114. `_parse_text()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:82`
- Pemanggil terdekat: `parse_log()` (perkiraan: `runbookgen/parsers/__init__.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:39` — `def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog`
- Tingkat kecocokan: `same-file`

**115. `_parse_text()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:84`
- Pemanggil terdekat: `parse_log()` (perkiraan: `runbookgen/parsers/__init__.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:39` — `def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog`
- Tingkat kecocokan: `same-file`

**116. `iter_lines()`**

- Dipanggil pada: `runbookgen/parsers/__init__.py:84`
- Pemanggil terdekat: `parse_log()` (perkiraan: `runbookgen/parsers/__init__.py:70`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:38` — `def iter_lines(path: Path, encoding: str) -> Iterator[Tuple[int, str]]`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/parsers/base.py`

**117. `clean_path()`**

- Dipanggil pada: `runbookgen/parsers/base.py:50`
- Pemanggil terdekat: `make()` (perkiraan: `runbookgen/parsers/base.py:45`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:62` — `def clean_path(raw: str) -> str`
- Tingkat kecocokan: `name-match`

**118. `to_int()`**

- Dipanggil pada: `runbookgen/parsers/base.py:50`
- Pemanggil terdekat: `make()` (perkiraan: `runbookgen/parsers/base.py:45`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:24` — `def to_int(v: Optional[str]) -> Optional[int]`
- Tingkat kecocokan: `same-file`

**119. `to_int()`**

- Dipanggil pada: `runbookgen/parsers/base.py:51`
- Pemanggil terdekat: `make()` (perkiraan: `runbookgen/parsers/base.py:45`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:24` — `def to_int(v: Optional[str]) -> Optional[int]`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/parsers/markers.py`

**120. `get()`**

- Dipanggil pada: `runbookgen/parsers/markers.py:61`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/markers.py:31`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**121. `get()`**

- Dipanggil pada: `runbookgen/parsers/markers.py:62`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/markers.py:31`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**122. `get()`**

- Dipanggil pada: `runbookgen/parsers/markers.py:63`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/markers.py:31`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**123. `get()`**

- Dipanggil pada: `runbookgen/parsers/markers.py:64`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/markers.py:31`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/parsers/structured.py`

**124. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:19`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**125. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:20`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**126. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:21`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**127. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:23`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**128. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:24`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**129. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:26`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**130. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:27`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**131. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:28`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**132. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:29`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**133. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:30`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**134. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:31`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**135. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:32`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**136. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:35`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**137. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:36`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**138. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:37`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**139. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:38`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**140. `_uri()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:39`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/structured.py:12` — `def _uri(u: str) -> str`
- Tingkat kecocokan: `same-file`

**141. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:39`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**142. `make()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:39`
- Pemanggil terdekat: `parse_sarif()` (perkiraan: `runbookgen/parsers/structured.py:16`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**143. `read()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:49`
- Pemanggil terdekat: `_refuse_dtd()` (perkiraan: `runbookgen/parsers/structured.py:47`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:174` — `def read() -> Optional[sqlite3.Connection]`
- Tingkat kecocokan: `name-match`

**144. `_refuse_dtd()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:55`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/structured.py:47` — `def _refuse_dtd(path: Path) -> None`
- Tingkat kecocokan: `same-file`

**145. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:62`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**146. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:63`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**147. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:64`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**148. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:74`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**149. `make()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:77`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**150. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:79`
- Pemanggil terdekat: `parse_junit()` (perkiraan: `runbookgen/parsers/structured.py:54`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**151. `_refuse_dtd()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:86`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/structured.py:47` — `def _refuse_dtd(path: Path) -> None`
- Tingkat kecocokan: `same-file`

**152. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:91`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**153. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:93`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**154. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:93`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**155. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:94`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**156. `make()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:94`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**157. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:95`
- Pemanggil terdekat: `parse_checkstyle()` (perkiraan: `runbookgen/parsers/structured.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**158. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:104`
- Pemanggil terdekat: `parse_eslint()` (perkiraan: `runbookgen/parsers/structured.py:100`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**159. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:105`
- Pemanggil terdekat: `parse_eslint()` (perkiraan: `runbookgen/parsers/structured.py:100`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**160. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:106`
- Pemanggil terdekat: `parse_eslint()` (perkiraan: `runbookgen/parsers/structured.py:100`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**161. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:107`
- Pemanggil terdekat: `parse_eslint()` (perkiraan: `runbookgen/parsers/structured.py:100`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**162. `make()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:107`
- Pemanggil terdekat: `parse_eslint()` (perkiraan: `runbookgen/parsers/structured.py:100`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**163. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:108`
- Pemanggil terdekat: `parse_eslint()` (perkiraan: `runbookgen/parsers/structured.py:100`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**164. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:123`
- Pemanggil terdekat: `parse_jsonl()` (perkiraan: `runbookgen/parsers/structured.py:112`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**165. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:126`
- Pemanggil terdekat: `parse_jsonl()` (perkiraan: `runbookgen/parsers/structured.py:112`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**166. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:129`
- Pemanggil terdekat: `parse_jsonl()` (perkiraan: `runbookgen/parsers/structured.py:112`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**167. `make()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:129`
- Pemanggil terdekat: `parse_jsonl()` (perkiraan: `runbookgen/parsers/structured.py:112`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**168. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:129`
- Pemanggil terdekat: `parse_jsonl()` (perkiraan: `runbookgen/parsers/structured.py:112`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**169. `get()`**

- Dipanggil pada: `runbookgen/parsers/structured.py:130`
- Pemanggil terdekat: `parse_jsonl()` (perkiraan: `runbookgen/parsers/structured.py:112`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/parsers/text.py`

**170. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:49`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**171. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:54`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**172. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:54`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**173. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:60`
- Pemanggil terdekat: `finish()` (perkiraan: `runbookgen/parsers/text.py:59`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**174. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:116`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:88`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**175. `_reset()`**

- Dipanggil pada: `runbookgen/parsers/text.py:121`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:88`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:85` — `def _reset()`
- Tingkat kecocokan: `same-file`

**176. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:128`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:88`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**177. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:136`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:88`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**178. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:144`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:88`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**179. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:173`
- Pemanggil terdekat: `_flush()` (perkiraan: `runbookgen/parsers/text.py:166`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**180. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:185`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:179`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**181. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:187`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:179`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**182. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:196`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:179`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**183. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:198`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:179`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**184. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:202`
- Pemanggil terdekat: `finish()` (perkiraan: `runbookgen/parsers/text.py:201`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**185. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:235`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:226`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**186. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:235`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:226`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**187. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:244`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:226`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**188. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:251`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:226`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**189. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:256`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:226`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**190. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:293`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:283`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**191. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:297`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:283`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**192. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:297`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:283`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**193. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:314`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:283`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**194. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:319`
- Pemanggil terdekat: `finish()` (perkiraan: `runbookgen/parsers/text.py:318`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**195. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:334`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:331`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**196. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:334`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:331`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**197. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:337`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:331`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**198. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:337`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:331`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**199. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:364`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**200. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:364`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**201. `_ms_tool()`**

- Dipanggil pada: `runbookgen/parsers/text.py:367`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:350` — `def _ms_tool(code: str) -> str`
- Tingkat kecocokan: `same-file`

**202. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:367`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**203. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:367`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**204. `_ms_tool()`**

- Dipanggil pada: `runbookgen/parsers/text.py:372`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:350` — `def _ms_tool(code: str) -> str`
- Tingkat kecocokan: `same-file`

**205. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:372`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**206. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:372`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:361`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**207. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:392`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**208. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:392`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**209. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:397`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**210. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:399`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**211. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:402`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**212. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:402`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**213. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:408`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:389`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**214. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:446`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:436`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**215. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:457`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:436`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**216. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:461`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:436`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**217. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:465`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:436`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**218. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:469`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:436`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**219. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:473`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:436`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**220. `_flush()`**

- Dipanggil pada: `runbookgen/parsers/text.py:477`
- Pemanggil terdekat: `finish()` (perkiraan: `runbookgen/parsers/text.py:476`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:26` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:166` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:279` — `def _flush() -> list`
  - `runbookgen/parsers/text.py:431` — `def _flush() -> list`
- Tingkat kecocokan: `same-file`

**221. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:490`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:487`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**222. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:491`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:487`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**223. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:505`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:502`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**224. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:505`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:502`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**225. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:529`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:524`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**226. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:536`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:524`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**227. `norm_sev()`**

- Dipanggil pada: `runbookgen/parsers/text.py:536`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:524`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:28` — `def norm_sev(s: str) -> str`
- Tingkat kecocokan: `name-match`

**228. `make()`**

- Dipanggil pada: `runbookgen/parsers/text.py:539`
- Pemanggil terdekat: `feed()` (perkiraan: `runbookgen/parsers/text.py:524`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/base.py:45` — `def make(tool: str, severity: str, message: str, no: int, *, file: Optional[str] = None, line = None, column = None, code: Optional[str] = None, kind: str = 'compiler', category: str = '', raw: Optional[str] = None, symbol: Optional[str] = None, class_name: Optional[str] = None, **extra) -> Diagnostic`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/pipeline.py`

**229. `resolve()`**

- Dipanggil pada: `runbookgen/pipeline.py:87`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**230. `scan()`**

- Dipanggil pada: `runbookgen/pipeline.py:89`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:81` — `def scan() -> ScanResult`
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `name-match`

**231. `detect_project()`**

- Dipanggil pada: `runbookgen/pipeline.py:90`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:70` — `def detect_project(root: Path, scan: ScanResult) -> ProjectInfo`
- Tingkat kecocokan: `name-match`

**232. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:107`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**233. `from_dict()`**

- Dipanggil pada: `runbookgen/pipeline.py:109`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:54` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Diagnostic'`
  - `runbookgen/models.py:107` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Task'`
- Tingkat kecocokan: `name-match`

**234. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:112`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**235. `parse_log()`**

- Dipanggil pada: `runbookgen/pipeline.py:114`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:70` — `def parse_log(lf: LogFile, cfg: Config) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**236. `put()`**

- Dipanggil pada: `runbookgen/pipeline.py:120`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:29` — `def put(key: str, data: dict) -> None`
- Tingkat kecocokan: `name-match`

**237. `to_dict()`**

- Dipanggil pada: `runbookgen/pipeline.py:120`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**238. `add()`**

- Dipanggil pada: `runbookgen/pipeline.py:127`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**239. `process()`**

- Dipanggil pada: `runbookgen/pipeline.py:127`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:27` — `def process(d: Diagnostic) -> Diagnostic`
- Tingkat kecocokan: `name-match`

**240. `close()`**

- Dipanggil pada: `runbookgen/pipeline.py:133`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:38` — `def close() -> None`
- Tingkat kecocokan: `name-match`

**241. `determine_status()`**

- Dipanggil pada: `runbookgen/pipeline.py:138`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/buildstatus.py:12` — `def determine_status(findings: dict[str, Finding], markers_by_log: dict[str, list], cli_exit: Optional[int]) -> dict`
- Tingkat kecocokan: `name-match`

**242. `primary_commands()`**

- Dipanggil pada: `runbookgen/pipeline.py:139`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:31` — `def primary_commands() -> tuple[str, str]`
- Tingkat kecocokan: `name-match`

**243. `build_drafts()`**

- Dipanggil pada: `runbookgen/pipeline.py:140`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/taskgen.py:20` — `def build_drafts(findings: dict[str, Finding], relations: list[Relation], build_cmd: str, test_cmd: str, run_id: str, now: str) -> list[Task]`
- Tingkat kecocokan: `name-match`

**244. `now_iso()`**

- Dipanggil pada: `runbookgen/pipeline.py:140`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/pipeline.py:85`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**245. `exists()`**

- Dipanggil pada: `runbookgen/pipeline.py:152`
- Pemanggil terdekat: `discover()` (perkiraan: `runbookgen/pipeline.py:149`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**246. `list_backups()`**

- Dipanggil pada: `runbookgen/pipeline.py:153`
- Pemanggil terdekat: `discover()` (perkiraan: `runbookgen/pipeline.py:149`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:199` — `def list_backups() -> list[Path]`
- Tingkat kecocokan: `name-match`

**247. `exists()`**

- Dipanggil pada: `runbookgen/pipeline.py:159`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**248. `list_backups()`**

- Dipanggil pada: `runbookgen/pipeline.py:161`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:199` — `def list_backups() -> list[Path]`
- Tingkat kecocokan: `name-match`

**249. `restore()`**

- Dipanggil pada: `runbookgen/pipeline.py:162`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:202` — `def restore(which: str = 'latest') -> Path`
- Tingkat kecocokan: `name-match`

**250. `stamp()`**

- Dipanggil pada: `runbookgen/pipeline.py:174`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:27` — `def stamp() -> str`
- Tingkat kecocokan: `name-match`

**251. `session()`**

- Dipanggil pada: `runbookgen/pipeline.py:175`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**252. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:178`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**253. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:182`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**254. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:183`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**255. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:184`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**256. `now_iso()`**

- Dipanggil pada: `runbookgen/pipeline.py:184`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**257. `save_task()`**

- Dipanggil pada: `runbookgen/pipeline.py:185`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:56` — `def save_task(t: Task) -> None`
- Tingkat kecocokan: `name-match`

**258. `add_fp()`**

- Dipanggil pada: `runbookgen/pipeline.py:187`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:63` — `def add_fp(fp: str, task_id: str) -> None`
- Tingkat kecocokan: `name-match`

**259. `add_event()`**

- Dipanggil pada: `runbookgen/pipeline.py:188`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**260. `set_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:189`
- Pemanggil terdekat: `recover_if_needed()` (perkiraan: `runbookgen/pipeline.py:157`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `name-match`

**261. `get_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:197`
- Pemanggil terdekat: `_bound_check()` (perkiraan: `runbookgen/pipeline.py:196`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `name-match`

**262. `set_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:200`
- Pemanggil terdekat: `_bound_check()` (perkiraan: `runbookgen/pipeline.py:196`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `name-match`

**263. `resolve()`**

- Dipanggil pada: `runbookgen/pipeline.py:205`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**264. `discover()`**

- Dipanggil pada: `runbookgen/pipeline.py:206`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:149` — `def discover(store: Store, out_dir: Path) -> dict`
- Tingkat kecocokan: `same-file`

**265. `recover_if_needed()`**

- Dipanggil pada: `runbookgen/pipeline.py:207`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:157` — `def recover_if_needed(store: Store, out_dir: Path, log: Callable[[str], None]) -> Optional[str]`
- Tingkat kecocokan: `same-file`

**266. `now_iso()`**

- Dipanggil pada: `runbookgen/pipeline.py:208`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**267. `analyze()`**

- Dipanggil pada: `runbookgen/pipeline.py:210`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:85` — `def analyze(opts: Options, log: Callable[[str], None]) -> Analysis`
- Tingkat kecocokan: `same-file`

**268. `session()`**

- Dipanggil pada: `runbookgen/pipeline.py:212`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**269. `_bound_check()`**

- Dipanggil pada: `runbookgen/pipeline.py:213`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:196` — `def _bound_check(sess: Session, root: Path, rebind: bool) -> None`
- Tingkat kecocokan: `same-file`

**270. `next_run_id()`**

- Dipanggil pada: `runbookgen/pipeline.py:214`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:71` — `def next_run_id() -> tuple[str, int]`
- Tingkat kecocokan: `name-match`

**271. `now_iso()`**

- Dipanggil pada: `runbookgen/pipeline.py:215`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**272. `save_run()`**

- Dipanggil pada: `runbookgen/pipeline.py:215`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:94` — `def save_run(run_id: str, seq: int, started: str, finished: str, status: str, build_status: str, data: dict) -> None`
- Tingkat kecocokan: `name-match`

**273. `session()`**

- Dipanggil pada: `runbookgen/pipeline.py:218`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**274. `_bound_check()`**

- Dipanggil pada: `runbookgen/pipeline.py:219`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:196` — `def _bound_check(sess: Session, root: Path, rebind: bool) -> None`
- Tingkat kecocokan: `same-file`

**275. `next_run_id()`**

- Dipanggil pada: `runbookgen/pipeline.py:220`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:71` — `def next_run_id() -> tuple[str, int]`
- Tingkat kecocokan: `name-match`

**276. `reconcile()`**

- Dipanggil pada: `runbookgen/pipeline.py:224`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:98` — `def reconcile(sess: Session, run_id: str, drafts: list[Task], complete: bool, logs_scanned: set[str], root: Optional[Path]) -> dict`
- Tingkat kecocokan: `name-match`

**277. `all_tasks()`**

- Dipanggil pada: `runbookgen/pipeline.py:226`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**278. `build_graph()`**

- Dipanggil pada: `runbookgen/pipeline.py:227`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:52` — `def build_graph(tasks: list[Task]) -> dict`
- Tingkat kecocokan: `name-match`

**279. `now_iso()`**

- Dipanggil pada: `runbookgen/pipeline.py:234`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**280. `save_run()`**

- Dipanggil pada: `runbookgen/pipeline.py:234`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:94` — `def save_run(run_id: str, seq: int, started: str, finished: str, status: str, build_status: str, data: dict) -> None`
- Tingkat kecocokan: `name-match`

**281. `set_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:235`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `name-match`

**282. `to_dict()`**

- Dipanggil pada: `runbookgen/pipeline.py:235`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**283. `set_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:236`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `name-match`

**284. `set_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:237`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `name-match`

**285. `set_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:238`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `name-match`

**286. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:240`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**287. `write_reports()`**

- Dipanggil pada: `runbookgen/pipeline.py:244`
- Pemanggil terdekat: `run_full()` (perkiraan: `runbookgen/pipeline.py:203`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:272` — `def write_reports(opts: Options, an: Optional[Analysis], delta: dict) -> Report`
- Tingkat kecocokan: `same-file`

**288. `all_tasks()`**

- Dipanggil pada: `runbookgen/pipeline.py:250`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**289. `build_graph()`**

- Dipanggil pada: `runbookgen/pipeline.py:251`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:52` — `def build_graph(tasks: list[Task]) -> dict`
- Tingkat kecocokan: `name-match`

**290. `events()`**

- Dipanggil pada: `runbookgen/pipeline.py:253`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:82` — `def events(task_id: Optional[str] = None, limit: Optional[int] = None) -> list[dict]`
- Tingkat kecocokan: `name-match`

**291. `get_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:253`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `name-match`

**292. `runs()`**

- Dipanggil pada: `runbookgen/pipeline.py:253`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:98` — `def runs() -> list[dict]`
- Tingkat kecocokan: `name-match`

**293. `get_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:254`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `name-match`

**294. `get_meta()`**

- Dipanggil pada: `runbookgen/pipeline.py:255`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `name-match`

**295. `now_iso()`**

- Dipanggil pada: `runbookgen/pipeline.py:255`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**296. `make_visible()`**

- Dipanggil pada: `runbookgen/pipeline.py:256`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:74` — `def make_visible(opts_only_errors: bool, opts_only_warnings: bool, cfg: Config) -> Callable[[Task], bool]`
- Tingkat kecocokan: `same-file`

**297. `should_use_sub_runbooks()`**

- Dipanggil pada: `runbookgen/pipeline.py:257`
- Pemanggil terdekat: `build_report()` (perkiraan: `runbookgen/pipeline.py:249`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:55` — `def should_use_sub_runbooks(cfg, active_count: int, override: Optional[bool]) -> bool`
- Tingkat kecocokan: `name-match`

**298. `stamp()`**

- Dipanggil pada: `runbookgen/pipeline.py:266`
- Pemanggil terdekat: `_rotate_markdown()` (perkiraan: `runbookgen/pipeline.py:260`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:27` — `def stamp() -> str`
- Tingkat kecocokan: `name-match`

**299. `reader()`**

- Dipanggil pada: `runbookgen/pipeline.py:275`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**300. `build_report()`**

- Dipanggil pada: `runbookgen/pipeline.py:278`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:249` — `def build_report(opts: Options, sess: Session) -> Report`
- Tingkat kecocokan: `same-file`

**301. `_rotate_markdown()`**

- Dipanggil pada: `runbookgen/pipeline.py:281`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:260` — `def _rotate_markdown(out: Path, keep: int) -> None`
- Tingkat kecocokan: `same-file`

**302. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:282`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**303. `render_runbook()`**

- Dipanggil pada: `runbookgen/pipeline.py:282`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:86` — `def render_runbook(rep: Report) -> str`
- Tingkat kecocokan: `name-match`

**304. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:283`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**305. `render_summary()`**

- Dipanggil pada: `runbookgen/pipeline.py:283`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:175` — `def render_summary(rep: Report, delta: dict) -> str`
- Tingkat kecocokan: `name-match`

**306. `render_subrunbooks()`**

- Dipanggil pada: `runbookgen/pipeline.py:286`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:159` — `def render_subrunbooks(rep: Report) -> dict`
- Tingkat kecocokan: `name-match`

**307. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:287`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**308. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:293`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**309. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:294`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**310. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:297`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**311. `to_dict()`**

- Dipanggil pada: `runbookgen/pipeline.py:298`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**312. `to_dict()`**

- Dipanggil pada: `runbookgen/pipeline.py:300`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**313. `to_dict()`**

- Dipanggil pada: `runbookgen/pipeline.py:303`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**314. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:305`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**315. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:309`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**316. `render_html()`**

- Dipanggil pada: `runbookgen/pipeline.py:309`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/html.py:18` — `def render_html(rep: Report) -> str`
- Tingkat kecocokan: `name-match`

**317. `atomic_write_text()`**

- Dipanggil pada: `runbookgen/pipeline.py:311`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:46` — `def atomic_write_text(path: Path, text: str) -> None`
- Tingkat kecocokan: `name-match`

**318. `render_ai_task()`**

- Dipanggil pada: `runbookgen/pipeline.py:311`
- Pemanggil terdekat: `write_reports()` (perkiraan: `runbookgen/pipeline.py:272`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/ai.py:22` — `def render_ai_task(rep: Report) -> str`
- Tingkat kecocokan: `name-match`

**319. `runs()`**

- Dipanggil pada: `runbookgen/pipeline.py:317`
- Pemanggil terdekat: `compare_runs()` (perkiraan: `runbookgen/pipeline.py:316`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:98` — `def runs() -> list[dict]`
- Tingkat kecocokan: `name-match`

**320. `all_tasks()`**

- Dipanggil pada: `runbookgen/pipeline.py:328`
- Pemanggil terdekat: `compare_runs()` (perkiraan: `runbookgen/pipeline.py:316`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**321. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:329`
- Pemanggil terdekat: `compare_runs()` (perkiraan: `runbookgen/pipeline.py:316`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**322. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:335`
- Pemanggil terdekat: `compare_runs()` (perkiraan: `runbookgen/pipeline.py:316`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**323. `get()`**

- Dipanggil pada: `runbookgen/pipeline.py:337`
- Pemanggil terdekat: `compare_runs()` (perkiraan: `runbookgen/pipeline.py:316`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/planner.py`

**324. `get()`**

- Dipanggil pada: `runbookgen/planner.py:17`
- Pemanggil terdekat: `find_cycle()` (perkiraan: `runbookgen/planner.py:10`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**325. `get()`**

- Dipanggil pada: `runbookgen/planner.py:35`
- Pemanggil terdekat: `find_cycle()` (perkiraan: `runbookgen/planner.py:10`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**326. `find_cycle()`**

- Dipanggil pada: `runbookgen/planner.py:44`
- Pemanggil terdekat: `break_cycles()` (perkiraan: `runbookgen/planner.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:10` — `def find_cycle(nodes: Iterable[str], edges: dict[str, set[str]])`
- Tingkat kecocokan: `same-file`

**327. `break_cycles()`**

- Dipanggil pada: `runbookgen/planner.py:57`
- Pemanggil terdekat: `build_graph()` (perkiraan: `runbookgen/planner.py:52`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:39` — `def break_cycles(edges: dict[str, set[str]]) -> list[dict]`
- Tingkat kecocokan: `same-file`

**328. `get()`**

- Dipanggil pada: `runbookgen/planner.py:66`
- Pemanggil terdekat: `key()` (perkiraan: `runbookgen/planner.py:64`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/reader.py`

**329. `read()`**

- Dipanggil pada: `runbookgen/reader.py:30`
- Pemanggil terdekat: `read_head_tail()` (perkiraan: `runbookgen/reader.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:174` — `def read() -> Optional[sqlite3.Connection]`
- Tingkat kecocokan: `name-match`

**330. `read()`**

- Dipanggil pada: `runbookgen/reader.py:34`
- Pemanggil terdekat: `read_head_tail()` (perkiraan: `runbookgen/reader.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:174` — `def read() -> Optional[sqlite3.Connection]`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/reconcile.py`

**331. `children()`**

- Dipanggil pada: `runbookgen/reconcile.py:35`
- Pemanggil terdekat: `blocking_children()` (perkiraan: `runbookgen/reconcile.py:34`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:52` — `def children(parent_id: str) -> list[Task]`
- Tingkat kecocokan: `name-match`

**332. `get_task()`**

- Dipanggil pada: `runbookgen/reconcile.py:41`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:44` — `def get_task(task_id: str) -> Optional[Task]`
- Tingkat kecocokan: `name-match`

**333. `parse_status()`**

- Dipanggil pada: `runbookgen/reconcile.py:44`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:27` — `def parse_status(text: str) -> str`
- Tingkat kecocokan: `same-file`

**334. `get()`**

- Dipanggil pada: `runbookgen/reconcile.py:47`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**335. `get()`**

- Dipanggil pada: `runbookgen/reconcile.py:48`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**336. `blocking_children()`**

- Dipanggil pada: `runbookgen/reconcile.py:51`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:34` — `def blocking_children(sess: Session, task_id: str) -> list[Task]`
- Tingkat kecocokan: `same-file`

**337. `now_iso()`**

- Dipanggil pada: `runbookgen/reconcile.py:55`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**338. `save_task()`**

- Dipanggil pada: `runbookgen/reconcile.py:58`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:56` — `def save_task(t: Task) -> None`
- Tingkat kecocokan: `name-match`

**339. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:59`
- Pemanggil terdekat: `set_status()` (perkiraan: `runbookgen/reconcile.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**340. `get_task()`**

- Dipanggil pada: `runbookgen/reconcile.py:64`
- Pemanggil terdekat: `add_subtask()` (perkiraan: `runbookgen/reconcile.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:44` — `def get_task(task_id: str) -> Optional[Task]`
- Tingkat kecocokan: `name-match`

**341. `now_iso()`**

- Dipanggil pada: `runbookgen/reconcile.py:72`
- Pemanggil terdekat: `add_subtask()` (perkiraan: `runbookgen/reconcile.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**342. `save_task()`**

- Dipanggil pada: `runbookgen/reconcile.py:77`
- Pemanggil terdekat: `add_subtask()` (perkiraan: `runbookgen/reconcile.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:56` — `def save_task(t: Task) -> None`
- Tingkat kecocokan: `name-match`

**343. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:78`
- Pemanggil terdekat: `add_subtask()` (perkiraan: `runbookgen/reconcile.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**344. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:82`
- Pemanggil terdekat: `add_subtask()` (perkiraan: `runbookgen/reconcile.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**345. `save_task()`**

- Dipanggil pada: `runbookgen/reconcile.py:84`
- Pemanggil terdekat: `add_subtask()` (perkiraan: `runbookgen/reconcile.py:63`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:56` — `def save_task(t: Task) -> None`
- Tingkat kecocokan: `name-match`

**346. `now_iso()`**

- Dipanggil pada: `runbookgen/reconcile.py:99`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**347. `fp_map()`**

- Dipanggil pada: `runbookgen/reconcile.py:101`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:60` — `def fp_map() -> dict[str, str]`
- Tingkat kecocokan: `name-match`

**348. `all_tasks()`**

- Dipanggil pada: `runbookgen/reconcile.py:102`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**349. `_refresh()`**

- Dipanggil pada: `runbookgen/reconcile.py:109`
- Pemanggil terdekat: `on_seen()` (perkiraan: `runbookgen/reconcile.py:107`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:88` — `def _refresh(t: Task, d: Task, run_id: str, now: str) -> None`
- Tingkat kecocokan: `same-file`

**350. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:111`
- Pemanggil terdekat: `on_seen()` (perkiraan: `runbookgen/reconcile.py:107`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**351. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:114`
- Pemanggil terdekat: `on_seen()` (perkiraan: `runbookgen/reconcile.py:107`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**352. `add()`**

- Dipanggil pada: `runbookgen/reconcile.py:119`
- Pemanggil terdekat: `on_seen()` (perkiraan: `runbookgen/reconcile.py:107`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**353. `get()`**

- Dipanggil pada: `runbookgen/reconcile.py:122`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**354. `get()`**

- Dipanggil pada: `runbookgen/reconcile.py:123`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**355. `get()`**

- Dipanggil pada: `runbookgen/reconcile.py:145`
- Pemanggil terdekat: `loose()` (perkiraan: `runbookgen/reconcile.py:131`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**356. `add_fp()`**

- Dipanggil pada: `runbookgen/reconcile.py:160`
- Pemanggil terdekat: `loose()` (perkiraan: `runbookgen/reconcile.py:131`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:63` — `def add_fp(fp: str, task_id: str) -> None`
- Tingkat kecocokan: `name-match`

**357. `from_dict()`**

- Dipanggil pada: `runbookgen/reconcile.py:169`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:54` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Diagnostic'`
  - `runbookgen/models.py:107` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Task'`
- Tingkat kecocokan: `name-match`

**358. `to_dict()`**

- Dipanggil pada: `runbookgen/reconcile.py:169`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**359. `next_task_id()`**

- Dipanggil pada: `runbookgen/reconcile.py:170`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:66` — `def next_task_id() -> str`
- Tingkat kecocokan: `name-match`

**360. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:172`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**361. `add_fp()`**

- Dipanggil pada: `runbookgen/reconcile.py:174`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:63` — `def add_fp(fp: str, task_id: str) -> None`
- Tingkat kecocokan: `name-match`

**362. `add()`**

- Dipanggil pada: `runbookgen/reconcile.py:177`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**363. `add_fp()`**

- Dipanggil pada: `runbookgen/reconcile.py:180`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:63` — `def add_fp(fp: str, task_id: str) -> None`
- Tingkat kecocokan: `name-match`

**364. `exists()`**

- Dipanggil pada: `runbookgen/reconcile.py:191`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**365. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:195`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**366. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:202`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**367. `blocking_children()`**

- Dipanggil pada: `runbookgen/reconcile.py:206`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:34` — `def blocking_children(sess: Session, task_id: str) -> list[Task]`
- Tingkat kecocokan: `same-file`

**368. `add_event()`**

- Dipanggil pada: `runbookgen/reconcile.py:210`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:77` — `def add_event(task_id: str, change_type: str, *, run_id: str = '', prev: str = '', new: str = '', reason: str = '', evidence: str = '', actor: str = 'scan') -> None`
- Tingkat kecocokan: `name-match`

**369. `fp_map()`**

- Dipanggil pada: `runbookgen/reconcile.py:219`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:60` — `def fp_map() -> dict[str, str]`
- Tingkat kecocokan: `name-match`

**370. `get()`**

- Dipanggil pada: `runbookgen/reconcile.py:225`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**371. `all_tasks()`**

- Dipanggil pada: `runbookgen/reconcile.py:226`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**372. `break_cycles()`**

- Dipanggil pada: `runbookgen/reconcile.py:229`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:39` — `def break_cycles(edges: dict[str, set[str]]) -> list[dict]`
- Tingkat kecocokan: `name-match`

**373. `save_task()`**

- Dipanggil pada: `runbookgen/reconcile.py:236`
- Pemanggil terdekat: `reconcile()` (perkiraan: `runbookgen/reconcile.py:98`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:56` — `def save_task(t: Task) -> None`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/render/__init__.py`

**374. `get()`**

- Dipanggil pada: `runbookgen/render/__init__.py:36`
- Pemanggil terdekat: `__post_init__()` (perkiraan: `runbookgen/render/__init__.py:35`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**375. `get()`**

- Dipanggil pada: `runbookgen/render/__init__.py:40`
- Pemanggil terdekat: `sort_key()` (perkiraan: `runbookgen/render/__init__.py:39`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**376. `top_level()`**

- Dipanggil pada: `runbookgen/render/__init__.py:50`
- Pemanggil terdekat: `counts_by_status()` (perkiraan: `runbookgen/render/__init__.py:48`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `same-file`

**377. `get()`**

- Dipanggil pada: `runbookgen/render/__init__.py:51`
- Pemanggil terdekat: `counts_by_status()` (perkiraan: `runbookgen/render/__init__.py:48`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/render/ai.py`

**378. `top_level()`**

- Dipanggil pada: `runbookgen/render/ai.py:24`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

**379. `get()`**

- Dipanggil pada: `runbookgen/render/ai.py:32`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**380. `get()`**

- Dipanggil pada: `runbookgen/render/ai.py:33`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**381. `get()`**

- Dipanggil pada: `runbookgen/render/ai.py:34`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**382. `get()`**

- Dipanggil pada: `runbookgen/render/ai.py:36`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**383. `md_inline()`**

- Dipanggil pada: `runbookgen/render/ai.py:42`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**384. `md_inline()`**

- Dipanggil pada: `runbookgen/render/ai.py:47`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**385. `md_inline()`**

- Dipanggil pada: `runbookgen/render/ai.py:49`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**386. `md_inline()`**

- Dipanggil pada: `runbookgen/render/ai.py:50`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**387. `md_fence()`**

- Dipanggil pada: `runbookgen/render/ai.py:57`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:91` — `def md_fence(text: str, lang: str = '') -> str`
- Tingkat kecocokan: `name-match`

**388. `md_inline()`**

- Dipanggil pada: `runbookgen/render/ai.py:62`
- Pemanggil terdekat: `render_ai_task()` (perkiraan: `runbookgen/render/ai.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/render/html.py`

**389. `top_level()`**

- Dipanggil pada: `runbookgen/render/html.py:20`
- Pemanggil terdekat: `render_html()` (perkiraan: `runbookgen/render/html.py:18`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

**390. `top_level()`**

- Dipanggil pada: `runbookgen/render/html.py:21`
- Pemanggil terdekat: `render_html()` (perkiraan: `runbookgen/render/html.py:18`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

**391. `get()`**

- Dipanggil pada: `runbookgen/render/html.py:39`
- Pemanggil terdekat: `render_html()` (perkiraan: `runbookgen/render/html.py:18`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**392. `get()`**

- Dipanggil pada: `runbookgen/render/html.py:40`
- Pemanggil terdekat: `render_html()` (perkiraan: `runbookgen/render/html.py:18`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**393. `top_level()`**

- Dipanggil pada: `runbookgen/render/html.py:41`
- Pemanggil terdekat: `render_html()` (perkiraan: `runbookgen/render/html.py:18`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/render/markdown.py`

**394. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:23`
- Pemanggil terdekat: `task_line()` (perkiraan: `runbookgen/render/markdown.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**395. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:25`
- Pemanggil terdekat: `task_line()` (perkiraan: `runbookgen/render/markdown.py:22`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**396. `_cell()`**

- Dipanggil pada: `runbookgen/render/markdown.py:30`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:12` — `def _cell(s) -> str`
- Tingkat kecocokan: `same-file`

**397. `_marker()`**

- Dipanggil pada: `runbookgen/render/markdown.py:30`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:16` — `def _marker(t: Task) -> str`
- Tingkat kecocokan: `same-file`

**398. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:39`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**399. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:40`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**400. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:44`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**401. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:47`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**402. `children_of()`**

- Dipanggil pada: `runbookgen/render/markdown.py:61`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:45` — `def children_of(tid: str) -> list[Task]`
- Tingkat kecocokan: `name-match`

**403. `md_fence()`**

- Dipanggil pada: `runbookgen/render/markdown.py:67`
- Pemanggil terdekat: `task_block()` (perkiraan: `runbookgen/render/markdown.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:91` — `def md_fence(text: str, lang: str = '') -> str`
- Tingkat kecocokan: `name-match`

**404. `task_block()`**

- Dipanggil pada: `runbookgen/render/markdown.py:77`
- Pemanggil terdekat: `_section()` (perkiraan: `runbookgen/render/markdown.py:71`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:28` — `def task_block(t: Task, rep: Report) -> str`
- Tingkat kecocokan: `same-file`

**405. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:80`
- Pemanggil terdekat: `_section()` (perkiraan: `runbookgen/render/markdown.py:71`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**406. `task_line()`**

- Dipanggil pada: `runbookgen/render/markdown.py:81`
- Pemanggil terdekat: `_section()` (perkiraan: `runbookgen/render/markdown.py:71`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:22` — `def task_line(t: Task, rep: Report, link: str = '') -> str`
- Tingkat kecocokan: `same-file`

**407. `top_level()`**

- Dipanggil pada: `runbookgen/render/markdown.py:87`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

**408. `counts_by_status()`**

- Dipanggil pada: `runbookgen/render/markdown.py:89`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:48` — `def counts_by_status() -> dict`
- Tingkat kecocokan: `name-match`

**409. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:91`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**410. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:97`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**411. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:98`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**412. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:99`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**413. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:100`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**414. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:108`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**415. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:109`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**416. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:110`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**417. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:111`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**418. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:112`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**419. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:113`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**420. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:114`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**421. `_section()`**

- Dipanggil pada: `runbookgen/render/markdown.py:115`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:71` — `def _section(title: str, tasks: list[Task], rep: Report, detailed: bool, group_links: bool, cap: list) -> str`
- Tingkat kecocokan: `same-file`

**422. `children_of()`**

- Dipanggil pada: `runbookgen/render/markdown.py:117`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:45` — `def children_of(tid: str) -> list[Task]`
- Tingkat kecocokan: `name-match`

**423. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:121`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**424. `children_of()`**

- Dipanggil pada: `runbookgen/render/markdown.py:122`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:45` — `def children_of(tid: str) -> list[Task]`
- Tingkat kecocokan: `name-match`

**425. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:125`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**426. `children_of()`**

- Dipanggil pada: `runbookgen/render/markdown.py:126`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:45` — `def children_of(tid: str) -> list[Task]`
- Tingkat kecocokan: `name-match`

**427. `_cell()`**

- Dipanggil pada: `runbookgen/render/markdown.py:132`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:12` — `def _cell(s) -> str`
- Tingkat kecocokan: `same-file`

**428. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:140`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**429. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:144`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**430. `md_inline()`**

- Dipanggil pada: `runbookgen/render/markdown.py:148`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:84` — `def md_inline(text: str, limit: int = 300) -> str`
- Tingkat kecocokan: `name-match`

**431. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:151`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**432. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:154`
- Pemanggil terdekat: `render_runbook()` (perkiraan: `runbookgen/render/markdown.py:86`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**433. `top_level()`**

- Dipanggil pada: `runbookgen/render/markdown.py:161`
- Pemanggil terdekat: `render_subrunbooks()` (perkiraan: `runbookgen/render/markdown.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

**434. `task_block()`**

- Dipanggil pada: `runbookgen/render/markdown.py:169`
- Pemanggil terdekat: `render_subrunbooks()` (perkiraan: `runbookgen/render/markdown.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:28` — `def task_block(t: Task, rep: Report) -> str`
- Tingkat kecocokan: `same-file`

**435. `task_line()`**

- Dipanggil pada: `runbookgen/render/markdown.py:169`
- Pemanggil terdekat: `render_subrunbooks()` (perkiraan: `runbookgen/render/markdown.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:22` — `def task_line(t: Task, rep: Report, link: str = '') -> str`
- Tingkat kecocokan: `same-file`

**436. `top_level()`**

- Dipanggil pada: `runbookgen/render/markdown.py:176`
- Pemanggil terdekat: `render_summary()` (perkiraan: `runbookgen/render/markdown.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/__init__.py:42` — `def top_level() -> list[Task]`
- Tingkat kecocokan: `name-match`

**437. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:179`
- Pemanggil terdekat: `render_summary()` (perkiraan: `runbookgen/render/markdown.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**438. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:181`
- Pemanggil terdekat: `render_summary()` (perkiraan: `runbookgen/render/markdown.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**439. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:184`
- Pemanggil terdekat: `render_summary()` (perkiraan: `runbookgen/render/markdown.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**440. `get()`**

- Dipanggil pada: `runbookgen/render/markdown.py:194`
- Pemanggil terdekat: `render_summary()` (perkiraan: `runbookgen/render/markdown.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**441. `task_line()`**

- Dipanggil pada: `runbookgen/render/markdown.py:197`
- Pemanggil terdekat: `render_summary()` (perkiraan: `runbookgen/render/markdown.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/render/markdown.py:22` — `def task_line(t: Task, rep: Report, link: str = '') -> str`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/rootcause.py`

**442. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:32`
- Pemanggil terdekat: `_family()` (perkiraan: `runbookgen/rootcause.py:30`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**443. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:33`
- Pemanggil terdekat: `_family()` (perkiraan: `runbookgen/rootcause.py:30`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**444. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:47`
- Pemanggil terdekat: `add()` (perkiraan: `runbookgen/rootcause.py:44`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**445. `_is_error()`**

- Dipanggil pada: `runbookgen/rootcause.py:60`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:36` — `def _is_error(f: Finding) -> bool`
- Tingkat kecocokan: `same-file`

**446. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:65`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**447. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:74`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**448. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:78`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**449. `_tokens()`**

- Dipanggil pada: `runbookgen/rootcause.py:80`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:22` — `def _tokens(msg: str) -> set[str]`
- Tingkat kecocokan: `same-file`

**450. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:80`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**451. `_tokens()`**

- Dipanggil pada: `runbookgen/rootcause.py:85`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:22` — `def _tokens(msg: str) -> set[str]`
- Tingkat kecocokan: `same-file`

**452. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:86`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**453. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:92`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**454. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:94`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**455. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:96`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**456. `_is_error()`**

- Dipanggil pada: `runbookgen/rootcause.py:99`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:36` — `def _is_error(f: Finding) -> bool`
- Tingkat kecocokan: `same-file`

**457. `_is_error()`**

- Dipanggil pada: `runbookgen/rootcause.py:102`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:36` — `def _is_error(f: Finding) -> bool`
- Tingkat kecocokan: `same-file`

**458. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:105`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**459. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:111`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**460. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:115`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**461. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:120`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**462. `_is_error()`**

- Dipanggil pada: `runbookgen/rootcause.py:126`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:36` — `def _is_error(f: Finding) -> bool`
- Tingkat kecocokan: `same-file`

**463. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:130`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**464. `_is_error()`**

- Dipanggil pada: `runbookgen/rootcause.py:134`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:36` — `def _is_error(f: Finding) -> bool`
- Tingkat kecocokan: `same-file`

**465. `get()`**

- Dipanggil pada: `runbookgen/rootcause.py:136`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**466. `_family()`**

- Dipanggil pada: `runbookgen/rootcause.py:137`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:30` — `def _family(path) -> str`
- Tingkat kecocokan: `same-file`

**467. `_family()`**

- Dipanggil pada: `runbookgen/rootcause.py:139`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:30` — `def _family(path) -> str`
- Tingkat kecocokan: `same-file`

**468. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:141`
- Pemanggil terdekat: `analyze()` (perkiraan: `runbookgen/rootcause.py:40`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

**469. `add()`**

- Dipanggil pada: `runbookgen/rootcause.py:150`
- Pemanggil terdekat: `dependents_count()` (perkiraan: `runbookgen/rootcause.py:145`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:79` — `def add(d: Diagnostic) -> None`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/scanner.py`

**470. `resolve()`**

- Dipanggil pada: `runbookgen/scanner.py:51`
- Pemanggil terdekat: `__init__()` (perkiraan: `runbookgen/scanner.py:47`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**471. `_walk()`**

- Dipanggil pada: `runbookgen/scanner.py:82`
- Pemanggil terdekat: `scan()` (perkiraan: `runbookgen/scanner.py:81`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:95` — `def _walk(base: Path, prefix: str, explicit: bool) -> None`
- Tingkat kecocokan: `same-file`

**472. `_consider_path()`**

- Dipanggil pada: `runbookgen/scanner.py:86`
- Pemanggil terdekat: `scan()` (perkiraan: `runbookgen/scanner.py:81`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:134` — `def _consider_path(path: Path, rel: str, name: str, explicit: bool) -> None`
- Tingkat kecocokan: `same-file`

**473. `_walk()`**

- Dipanggil pada: `runbookgen/scanner.py:88`
- Pemanggil terdekat: `scan()` (perkiraan: `runbookgen/scanner.py:81`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:95` — `def _walk(base: Path, prefix: str, explicit: bool) -> None`
- Tingkat kecocokan: `same-file`

**474. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:103`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**475. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:111`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**476. `manifest_for()`**

- Dipanggil pada: `runbookgen/scanner.py:115`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/languages.py:91` — `def manifest_for(name: str)`
- Tingkat kecocokan: `name-match`

**477. `_dir_excluded()`**

- Dipanggil pada: `runbookgen/scanner.py:118`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:73` — `def _dir_excluded(name: str, rel: str, real: Path) -> bool`
- Tingkat kecocokan: `same-file`

**478. `resolve()`**

- Dipanggil pada: `runbookgen/scanner.py:118`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**479. `_consider_path()`**

- Dipanggil pada: `runbookgen/scanner.py:127`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:134` — `def _consider_path(path: Path, rel: str, name: str, explicit: bool) -> None`
- Tingkat kecocokan: `same-file`

**480. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:129`
- Pemanggil terdekat: `_walk()` (perkiraan: `runbookgen/scanner.py:95`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**481. `manifest_for()`**

- Dipanggil pada: `runbookgen/scanner.py:144`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/languages.py:91` — `def manifest_for(name: str)`
- Tingkat kecocokan: `name-match`

**482. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:151`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**483. `has_name_hint()`**

- Dipanggil pada: `runbookgen/scanner.py:157`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:38` — `def has_name_hint(name: str, hints: list[str]) -> bool`
- Tingkat kecocokan: `name-match`

**484. `read_head_tail()`**

- Dipanggil pada: `runbookgen/scanner.py:159`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:28` — `def read_head_tail(path: Path, size: int, head_bytes: int = 65536, tail_bytes: int = 32768) -> Tuple[bytes, bytes]`
- Tingkat kecocokan: `name-match`

**485. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:161`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**486. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:165`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**487. `detect_encoding()`**

- Dipanggil pada: `runbookgen/scanner.py:170`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:11` — `def detect_encoding(head: bytes) -> str`
- Tingkat kecocokan: `name-match`

**488. `sniff()`**

- Dipanggil pada: `runbookgen/scanner.py:177`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**489. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:182`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**490. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:188`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**491. `sha256_file()`**

- Dipanggil pada: `runbookgen/scanner.py:192`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:31` — `def sha256_file(path: Path, chunk: int = 1 << 20) -> str`
- Tingkat kecocokan: `name-match`

**492. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:194`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**493. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:198`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

**494. `_note()`**

- Dipanggil pada: `runbookgen/scanner.py:202`
- Pemanggil terdekat: `_consider_path()` (perkiraan: `runbookgen/scanner.py:134`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/scanner.py:69` — `def _note(rel: str, status: str, reason: str = '', **extra) -> None`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/source.py`

**495. `resolve()`**

- Dipanggil pada: `runbookgen/source.py:32`
- Pemanggil terdekat: `__init__()` (perkiraan: `runbookgen/source.py:31`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `same-file`

**496. `_resolve()`**

- Dipanggil pada: `runbookgen/source.py:46`
- Pemanggil terdekat: `resolve()` (perkiraan: `runbookgen/source.py:42`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:62` — `def _resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `same-file`

**497. `resolve()`**

- Dipanggil pada: `runbookgen/source.py:53`
- Pemanggil terdekat: `_under_root()` (perkiraan: `runbookgen/source.py:51`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `same-file`

**498. `clean_path()`**

- Dipanggil pada: `runbookgen/source.py:63`
- Pemanggil terdekat: `_resolve()` (perkiraan: `runbookgen/source.py:62`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:62` — `def clean_path(raw: str) -> str`
- Tingkat kecocokan: `name-match`

**499. `_under_root()`**

- Dipanggil pada: `runbookgen/source.py:71`
- Pemanggil terdekat: `_resolve()` (perkiraan: `runbookgen/source.py:62`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:51` — `def _under_root(p: Path) -> Optional[str]`
- Tingkat kecocokan: `same-file`

**500. `_is_file()`**

- Dipanggil pada: `runbookgen/source.py:72`
- Pemanggil terdekat: `_resolve()` (perkiraan: `runbookgen/source.py:62`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:57` — `def _is_file(rel: str) -> bool`
- Tingkat kecocokan: `same-file`

**501. `_is_file()`**

- Dipanggil pada: `runbookgen/source.py:77`
- Pemanggil terdekat: `_resolve()` (perkiraan: `runbookgen/source.py:62`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:57` — `def _is_file(rel: str) -> bool`
- Tingkat kecocokan: `same-file`

**502. `get()`**

- Dipanggil pada: `runbookgen/source.py:82`
- Pemanggil terdekat: `_resolve()` (perkiraan: `runbookgen/source.py:62`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**503. `_lines()`**

- Dipanggil pada: `runbookgen/source.py:117`
- Pemanggil terdekat: `imports()` (perkiraan: `runbookgen/source.py:116`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:100` — `def _lines(rel: str) -> Optional[list[str]]`
- Tingkat kecocokan: `same-file`

**504. `get()`**

- Dipanggil pada: `runbookgen/source.py:125`
- Pemanggil terdekat: `locate()` (perkiraan: `runbookgen/source.py:122`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**505. `_locate()`**

- Dipanggil pada: `runbookgen/source.py:128`
- Pemanggil terdekat: `locate()` (perkiraan: `runbookgen/source.py:122`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:133` — `def _locate(rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], lis…`
- Tingkat kecocokan: `same-file`

**506. `_lines()`**

- Dipanggil pada: `runbookgen/source.py:134`
- Pemanggil terdekat: `_locate()` (perkiraan: `runbookgen/source.py:133`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:100` — `def _lines(rel: str) -> Optional[list[str]]`
- Tingkat kecocokan: `same-file`

**507. `_python_scope()`**

- Dipanggil pada: `runbookgen/source.py:143`
- Pemanggil terdekat: `_locate()` (perkiraan: `runbookgen/source.py:133`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:149` — `@staticmethod def _python_scope(lines: list[str], line: int) -> tuple[Optional[str], Optional[str]]`
- Tingkat kecocokan: `same-file`

**508. `_brace_scope()`**

- Dipanggil pada: `runbookgen/source.py:145`
- Pemanggil terdekat: `_locate()` (perkiraan: `runbookgen/source.py:133`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:180` — `@staticmethod def _brace_scope(lines: list[str], line: int) -> tuple[Optional[str], Optional[str]]`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/store.py`

**509. `from_dict()`**

- Dipanggil pada: `runbookgen/store.py:46`
- Pemanggil terdekat: `get_task()` (perkiraan: `runbookgen/store.py:44`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:54` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Diagnostic'`
  - `runbookgen/models.py:107` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Task'`
- Tingkat kecocokan: `name-match`

**510. `from_dict()`**

- Dipanggil pada: `runbookgen/store.py:50`
- Pemanggil terdekat: `all_tasks()` (perkiraan: `runbookgen/store.py:48`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:54` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Diagnostic'`
  - `runbookgen/models.py:107` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Task'`
- Tingkat kecocokan: `name-match`

**511. `from_dict()`**

- Dipanggil pada: `runbookgen/store.py:54`
- Pemanggil terdekat: `children()` (perkiraan: `runbookgen/store.py:52`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/models.py:54` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Diagnostic'`
  - `runbookgen/models.py:107` — `@classmethod def from_dict(data: dict[str, Any]) -> 'Task'`
- Tingkat kecocokan: `name-match`

**512. `to_dict()`**

- Dipanggil pada: `runbookgen/store.py:58`
- Pemanggil terdekat: `save_task()` (perkiraan: `runbookgen/store.py:56`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**513. `get_meta()`**

- Dipanggil pada: `runbookgen/store.py:67`
- Pemanggil terdekat: `next_task_id()` (perkiraan: `runbookgen/store.py:66`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `same-file`

**514. `set_meta()`**

- Dipanggil pada: `runbookgen/store.py:68`
- Pemanggil terdekat: `next_task_id()` (perkiraan: `runbookgen/store.py:66`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `same-file`

**515. `get_meta()`**

- Dipanggil pada: `runbookgen/store.py:72`
- Pemanggil terdekat: `next_run_id()` (perkiraan: `runbookgen/store.py:71`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `same-file`

**516. `set_meta()`**

- Dipanggil pada: `runbookgen/store.py:73`
- Pemanggil terdekat: `next_run_id()` (perkiraan: `runbookgen/store.py:71`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `same-file`

**517. `now_iso()`**

- Dipanggil pada: `runbookgen/store.py:80`
- Pemanggil terdekat: `add_event()` (perkiraan: `runbookgen/store.py:77`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:23` — `def now_iso() -> str`
- Tingkat kecocokan: `name-match`

**518. `get_meta()`**

- Dipanggil pada: `runbookgen/store.py:123`
- Pemanggil terdekat: `validate()` (perkiraan: `runbookgen/store.py:106`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:36` — `def get_meta(key: str, default=None)`
- Tingkat kecocokan: `same-file`

**519. `set_meta()`**

- Dipanggil pada: `runbookgen/store.py:127`
- Pemanggil terdekat: `validate()` (perkiraan: `runbookgen/store.py:106`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:40` — `def set_meta(key: str, value) -> None`
- Tingkat kecocokan: `same-file`

**520. `all_tasks()`**

- Dipanggil pada: `runbookgen/store.py:128`
- Pemanggil terdekat: `validate()` (perkiraan: `runbookgen/store.py:106`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `same-file`

**521. `find_cycle()`**

- Dipanggil pada: `runbookgen/store.py:130`
- Pemanggil terdekat: `validate()` (perkiraan: `runbookgen/store.py:106`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:10` — `def find_cycle(nodes: Iterable[str], edges: dict[str, set[str]])`
- Tingkat kecocokan: `name-match`

**522. `exists()`**

- Dipanggil pada: `runbookgen/store.py:150`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `same-file`

**523. `exists()`**

- Dipanggil pada: `runbookgen/store.py:152`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `same-file`

**524. `validate()`**

- Dipanggil pada: `runbookgen/store.py:161`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:106` — `def validate() -> list[str]`
- Tingkat kecocokan: `same-file`

**525. `close()`**

- Dipanggil pada: `runbookgen/store.py:166`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:38` — `def close() -> None`
- Tingkat kecocokan: `name-match`

**526. `close()`**

- Dipanggil pada: `runbookgen/store.py:169`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:38` — `def close() -> None`
- Tingkat kecocokan: `name-match`

**527. `exists()`**

- Dipanggil pada: `runbookgen/store.py:170`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `same-file`

**528. `_backup()`**

- Dipanggil pada: `runbookgen/store.py:171`
- Pemanggil terdekat: `session()` (perkiraan: `runbookgen/store.py:146`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:190` — `def _backup() -> Path`
- Tingkat kecocokan: `same-file`

**529. `exists()`**

- Dipanggil pada: `runbookgen/store.py:175`
- Pemanggil terdekat: `read()` (perkiraan: `runbookgen/store.py:174`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `same-file`

**530. `read()`**

- Dipanggil pada: `runbookgen/store.py:183`
- Pemanggil terdekat: `reader()` (perkiraan: `runbookgen/store.py:182`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:174` — `def read() -> Optional[sqlite3.Connection]`
- Tingkat kecocokan: `same-file`

**531. `close()`**

- Dipanggil pada: `runbookgen/store.py:188`
- Pemanggil terdekat: `reader()` (perkiraan: `runbookgen/store.py:182`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:38` — `def close() -> None`
- Tingkat kecocokan: `name-match`

**532. `stamp()`**

- Dipanggil pada: `runbookgen/store.py:192`
- Pemanggil terdekat: `_backup()` (perkiraan: `runbookgen/store.py:190`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:27` — `def stamp() -> str`
- Tingkat kecocokan: `name-match`

**533. `list_backups()`**

- Dipanggil pada: `runbookgen/store.py:203`
- Pemanggil terdekat: `restore()` (perkiraan: `runbookgen/store.py:202`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:199` — `def list_backups() -> list[Path]`
- Tingkat kecocokan: `same-file`

**534. `close()`**

- Dipanggil pada: `runbookgen/store.py:213`
- Pemanggil terdekat: `restore()` (perkiraan: `runbookgen/store.py:202`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:38` — `def close() -> None`
- Tingkat kecocokan: `name-match`

**535. `exists()`**

- Dipanggil pada: `runbookgen/store.py:216`
- Pemanggil terdekat: `restore()` (perkiraan: `runbookgen/store.py:202`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `same-file`

**536. `_backup()`**

- Dipanggil pada: `runbookgen/store.py:217`
- Pemanggil terdekat: `restore()` (perkiraan: `runbookgen/store.py:202`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:190` — `def _backup() -> Path`
- Tingkat kecocokan: `same-file`

---

### `runbookgen/taskgen.py`

**537. `dependents_count()`**

- Dipanggil pada: `runbookgen/taskgen.py:21`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:145` — `def dependents_count(rels: list[Relation]) -> dict[str, int]`
- Tingkat kecocokan: `name-match`

**538. `meta_for()`**

- Dipanggil pada: `runbookgen/taskgen.py:31`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:35` — `def meta_for(category: str) -> CategoryMeta`
- Tingkat kecocokan: `name-match`

**539. `compute_priority()`**

- Dipanggil pada: `runbookgen/taskgen.py:41`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/rootcause.py:159` — `def compute_priority(f: Finding, dependents: int) -> str`
- Tingkat kecocokan: `name-match`

**540. `get()`**

- Dipanggil pada: `runbookgen/taskgen.py:41`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**541. `normalize_message()`**

- Dipanggil pada: `runbookgen/taskgen.py:41`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:73` — `def normalize_message(msg: str) -> str`
- Tingkat kecocokan: `name-match`

**542. `_confidence()`**

- Dipanggil pada: `runbookgen/taskgen.py:42`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/taskgen.py:11` — `def _confidence(f: Finding) -> str`
- Tingkat kecocokan: `same-file`

**543. `get()`**

- Dipanggil pada: `runbookgen/taskgen.py:48`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**544. `get()`**

- Dipanggil pada: `runbookgen/taskgen.py:49`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**545. `to_dict()`**

- Dipanggil pada: `runbookgen/taskgen.py:49`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:27` — `def to_dict() -> dict`
  - `runbookgen/models.py:50` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:103` — `def to_dict() -> dict[str, Any]`
  - `runbookgen/models.py:131` — `def to_dict() -> dict[str, Any]`
- Tingkat kecocokan: `name-match`

**546. `get()`**

- Dipanggil pada: `runbookgen/taskgen.py:50`
- Pemanggil terdekat: `build_drafts()` (perkiraan: `runbookgen/taskgen.py:20`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

---

### `runbookgen/util.py`

**547. `read()`**

- Dipanggil pada: `runbookgen/util.py:35`
- Pemanggil terdekat: `sha256_file()` (perkiraan: `runbookgen/util.py:31`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:174` — `def read() -> Optional[sqlite3.Connection]`
- Tingkat kecocokan: `name-match`

**548. `strip_ansi()`**

- Dipanggil pada: `runbookgen/util.py:75`
- Pemanggil terdekat: `normalize_message()` (perkiraan: `runbookgen/util.py:73`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/util.py:19` — `def strip_ansi(text: str) -> str`
- Tingkat kecocokan: `same-file`

---

### `tests/helpers.py`

**549. `resolve()`**

- Dipanggil pada: `tests/helpers.py:8`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/helpers.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**550. `resolve()`**

- Dipanggil pada: `tests/helpers.py:10`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/helpers.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**551. `sniff()`**

- Dipanggil pada: `tests/helpers.py:21`
- Pemanggil terdekat: `fixture_log()` (perkiraan: `tests/helpers.py:18`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**552. `fixture_log()`**

- Dipanggil pada: `tests/helpers.py:26`
- Pemanggil terdekat: `parse_fixture()` (perkiraan: `tests/helpers.py:25`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:18` — `def fixture_log(name: str, fmt: str | None = None) -> LogFile`
- Tingkat kecocokan: `same-file`

**553. `parse_log()`**

- Dipanggil pada: `tests/helpers.py:26`
- Pemanggil terdekat: `parse_fixture()` (perkiraan: `tests/helpers.py:25`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:70` — `def parse_log(lf: LogFile, cfg: Config) -> ParsedLog`
- Tingkat kecocokan: `name-match`

---

### `tests/test_extra.py`

**554. `run_full()`**

- Dipanggil pada: `tests/test_extra.py:15`
- Pemanggil terdekat: `run()` (perkiraan: `tests/test_extra.py:14`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:203` — `def run_full(opts: Options, log: Callable[[str], None]) -> dict`
- Tingkat kecocokan: `name-match`

**555. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:21`
- Pemanggil terdekat: `test_deep_reads_extensionless_and_unusual_extensions()` (perkiraan: `tests/test_extra.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**556. `run()`**

- Dipanggil pada: `tests/test_extra.py:22`
- Pemanggil terdekat: `test_deep_reads_extensionless_and_unusual_extensions()` (perkiraan: `tests/test_extra.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**557. `run()`**

- Dipanggil pada: `tests/test_extra.py:23`
- Pemanggil terdekat: `test_deep_reads_extensionless_and_unusual_extensions()` (perkiraan: `tests/test_extra.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**558. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:29`
- Pemanggil terdekat: `test_log_file_outside_project_and_missing_path()` (perkiraan: `tests/test_extra.py:27`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**559. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:30`
- Pemanggil terdekat: `test_log_file_outside_project_and_missing_path()` (perkiraan: `tests/test_extra.py:27`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**560. `run()`**

- Dipanggil pada: `tests/test_extra.py:31`
- Pemanggil terdekat: `test_log_file_outside_project_and_missing_path()` (perkiraan: `tests/test_extra.py:27`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**561. `run()`**

- Dipanggil pada: `tests/test_extra.py:33`
- Pemanggil terdekat: `test_log_file_outside_project_and_missing_path()` (perkiraan: `tests/test_extra.py:27`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**562. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:38`
- Pemanggil terdekat: `test_html_log_is_parsed()` (perkiraan: `tests/test_extra.py:35`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**563. `run()`**

- Dipanggil pada: `tests/test_extra.py:39`
- Pemanggil terdekat: `test_html_log_is_parsed()` (perkiraan: `tests/test_extra.py:35`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**564. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:44`
- Pemanggil terdekat: `test_cache_hit_gives_same_result_and_no_cache_flag()` (perkiraan: `tests/test_extra.py:42`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**565. `run()`**

- Dipanggil pada: `tests/test_extra.py:45`
- Pemanggil terdekat: `test_cache_hit_gives_same_result_and_no_cache_flag()` (perkiraan: `tests/test_extra.py:42`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**566. `exists()`**

- Dipanggil pada: `tests/test_extra.py:46`
- Pemanggil terdekat: `test_cache_hit_gives_same_result_and_no_cache_flag()` (perkiraan: `tests/test_extra.py:42`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**567. `run()`**

- Dipanggil pada: `tests/test_extra.py:47`
- Pemanggil terdekat: `test_cache_hit_gives_same_result_and_no_cache_flag()` (perkiraan: `tests/test_extra.py:42`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**568. `run()`**

- Dipanggil pada: `tests/test_extra.py:49`
- Pemanggil terdekat: `test_cache_hit_gives_same_result_and_no_cache_flag()` (perkiraan: `tests/test_extra.py:42`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**569. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:54`
- Pemanggil terdekat: `test_cache_never_stores_secrets()` (perkiraan: `tests/test_extra.py:52`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**570. `run()`**

- Dipanggil pada: `tests/test_extra.py:55`
- Pemanggil terdekat: `test_cache_never_stores_secrets()` (perkiraan: `tests/test_extra.py:52`)
- Lokasi deklarasi yang cocok:
  - `tests/test_extra.py:14` — `def run(proj, out, **kw)`
- Tingkat kecocokan: `same-file`

**571. `get()`**

- Dipanggil pada: `tests/test_extra.py:64`
- Pemanggil terdekat: `test_corrupt_cache_is_ignored()` (perkiraan: `tests/test_extra.py:59`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**572. `put()`**

- Dipanggil pada: `tests/test_extra.py:65`
- Pemanggil terdekat: `test_corrupt_cache_is_ignored()` (perkiraan: `tests/test_extra.py:59`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:29` — `def put(key: str, data: dict) -> None`
- Tingkat kecocokan: `name-match`

**573. `load_config()`**

- Dipanggil pada: `tests/test_extra.py:73`
- Pemanggil terdekat: `test_unknown_key_warns_and_bad_type_errors()` (perkiraan: `tests/test_extra.py:69`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:95` — `def load_config(explicit: str | None = None) -> Config`
- Tingkat kecocokan: `name-match`

**574. `load_config()`**

- Dipanggil pada: `tests/test_extra.py:79`
- Pemanggil terdekat: `test_unknown_key_warns_and_bad_type_errors()` (perkiraan: `tests/test_extra.py:69`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/config.py:95` — `def load_config(explicit: str | None = None) -> Config`
- Tingkat kecocokan: `name-match`

**575. `mkproject()`**

- Dipanggil pada: `tests/test_extra.py:83`
- Pemanggil terdekat: `test_cli_include_exclude_dir()` (perkiraan: `tests/test_extra.py:81`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**576. `main()`**

- Dipanggil pada: `tests/test_extra.py:85`
- Pemanggil terdekat: `test_cli_include_exclude_dir()` (perkiraan: `tests/test_extra.py:81`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

**577. `reader()`**

- Dipanggil pada: `tests/test_extra.py:86`
- Pemanggil terdekat: `test_cli_include_exclude_dir()` (perkiraan: `tests/test_extra.py:81`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**578. `runs()`**

- Dipanggil pada: `tests/test_extra.py:87`
- Pemanggil terdekat: `test_cli_include_exclude_dir()` (perkiraan: `tests/test_extra.py:81`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:98` — `def runs() -> list[dict]`
- Tingkat kecocokan: `name-match`

**579. `sniff()`**

- Dipanggil pada: `tests/test_extra.py:91`
- Pemanggil terdekat: `test_sniff_basics()` (perkiraan: `tests/test_extra.py:90`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**580. `sniff()`**

- Dipanggil pada: `tests/test_extra.py:92`
- Pemanggil terdekat: `test_sniff_basics()` (perkiraan: `tests/test_extra.py:90`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**581. `sniff()`**

- Dipanggil pada: `tests/test_extra.py:93`
- Pemanggil terdekat: `test_sniff_basics()` (perkiraan: `tests/test_extra.py:90`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**582. `sniff()`**

- Dipanggil pada: `tests/test_extra.py:94`
- Pemanggil terdekat: `test_sniff_basics()` (perkiraan: `tests/test_extra.py:90`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**583. `main()`**

- Dipanggil pada: `tests/test_extra.py:98`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/test_extra.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `tests/test_gate.py`

**584. `_parse_text()`**

- Dipanggil pada: `tests/test_gate.py:22`
- Pemanggil terdekat: `test_every_text_fixture_gives_identical_results()` (perkiraan: `tests/test_gate.py:17`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:39` — `def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**585. `iter_lines()`**

- Dipanggil pada: `tests/test_gate.py:22`
- Pemanggil terdekat: `test_every_text_fixture_gives_identical_results()` (perkiraan: `tests/test_gate.py:17`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:38` — `def iter_lines(path: Path, encoding: str) -> Iterator[Tuple[int, str]]`
- Tingkat kecocokan: `name-match`

**586. `_parse_text()`**

- Dipanggil pada: `tests/test_gate.py:23`
- Pemanggil terdekat: `test_every_text_fixture_gives_identical_results()` (perkiraan: `tests/test_gate.py:17`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:39` — `def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**587. `iter_lines()`**

- Dipanggil pada: `tests/test_gate.py:23`
- Pemanggil terdekat: `test_every_text_fixture_gives_identical_results()` (perkiraan: `tests/test_gate.py:17`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:38` — `def iter_lines(path: Path, encoding: str) -> Iterator[Tuple[int, str]]`
- Tingkat kecocokan: `name-match`

**588. `signature()`**

- Dipanggil pada: `tests/test_gate.py:24`
- Pemanggil terdekat: `test_every_text_fixture_gives_identical_results()` (perkiraan: `tests/test_gate.py:17`)
- Lokasi deklarasi yang cocok:
  - `tests/test_gate.py:11` — `def signature(res)`
- Tingkat kecocokan: `same-file`

**589. `_parse_text()`**

- Dipanggil pada: `tests/test_gate.py:34`
- Pemanggil terdekat: `test_all_fixtures_concatenated_with_noise_between_lines()` (perkiraan: `tests/test_gate.py:26`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:39` — `def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**590. `_parse_text()`**

- Dipanggil pada: `tests/test_gate.py:35`
- Pemanggil terdekat: `test_all_fixtures_concatenated_with_noise_between_lines()` (perkiraan: `tests/test_gate.py:26`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:39` — `def _parse_text(lines, cfg: Config, use_gate: bool = True) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**591. `signature()`**

- Dipanggil pada: `tests/test_gate.py:36`
- Pemanggil terdekat: `test_all_fixtures_concatenated_with_noise_between_lines()` (perkiraan: `tests/test_gate.py:26`)
- Lokasi deklarasi yang cocok:
  - `tests/test_gate.py:11` — `def signature(res)`
- Tingkat kecocokan: `same-file`

**592. `line_may_match()`**

- Dipanggil pada: `tests/test_gate.py:39`
- Pemanggil terdekat: `test_gate_words()` (perkiraan: `tests/test_gate.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:551` — `def line_may_match(line: str) -> bool`
- Tingkat kecocokan: `name-match`

**593. `line_may_match()`**

- Dipanggil pada: `tests/test_gate.py:40`
- Pemanggil terdekat: `test_gate_words()` (perkiraan: `tests/test_gate.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:551` — `def line_may_match(line: str) -> bool`
- Tingkat kecocokan: `name-match`

**594. `line_may_match()`**

- Dipanggil pada: `tests/test_gate.py:41`
- Pemanggil terdekat: `test_gate_words()` (perkiraan: `tests/test_gate.py:38`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/text.py:551` — `def line_may_match(line: str) -> bool`
- Tingkat kecocokan: `name-match`

**595. `main()`**

- Dipanggil pada: `tests/test_gate.py:45`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/test_gate.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `tests/test_parsers.py`

**596. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:20`
- Pemanggil terdekat: `test_kotlin_gradle()` (perkiraan: `tests/test_parsers.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**597. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:21`
- Pemanggil terdekat: `test_kotlin_gradle()` (perkiraan: `tests/test_parsers.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**598. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:24`
- Pemanggil terdekat: `test_kotlin_gradle()` (perkiraan: `tests/test_parsers.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**599. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:25`
- Pemanggil terdekat: `test_kotlin_gradle()` (perkiraan: `tests/test_parsers.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**600. `get()`**

- Dipanggil pada: `tests/test_parsers.py:26`
- Pemanggil terdekat: `test_kotlin_gradle()` (perkiraan: `tests/test_parsers.py:19`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**601. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:30`
- Pemanggil terdekat: `test_gradle_dependency()` (perkiraan: `tests/test_parsers.py:29`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**602. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:31`
- Pemanggil terdekat: `test_gradle_dependency()` (perkiraan: `tests/test_parsers.py:29`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**603. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:35`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**604. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:36`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**605. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:38`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**606. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:40`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**607. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:41`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**608. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:42`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**609. `get()`**

- Dipanggil pada: `tests/test_parsers.py:42`
- Pemanggil terdekat: `test_gcc_and_linker()` (perkiraan: `tests/test_parsers.py:34`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**610. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:45`
- Pemanggil terdekat: `test_python_traceback_and_syntax()` (perkiraan: `tests/test_parsers.py:44`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**611. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:46`
- Pemanggil terdekat: `test_python_traceback_and_syntax()` (perkiraan: `tests/test_parsers.py:44`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**612. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:48`
- Pemanggil terdekat: `test_python_traceback_and_syntax()` (perkiraan: `tests/test_parsers.py:44`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**613. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:52`
- Pemanggil terdekat: `test_pytest()` (perkiraan: `tests/test_parsers.py:51`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**614. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:54`
- Pemanggil terdekat: `test_pytest()` (perkiraan: `tests/test_parsers.py:51`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**615. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:59`
- Pemanggil terdekat: `test_typescript_and_msbuild()` (perkiraan: `tests/test_parsers.py:58`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**616. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:61`
- Pemanggil terdekat: `test_typescript_and_msbuild()` (perkiraan: `tests/test_parsers.py:58`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**617. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:62`
- Pemanggil terdekat: `test_typescript_and_msbuild()` (perkiraan: `tests/test_parsers.py:58`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**618. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:63`
- Pemanggil terdekat: `test_typescript_and_msbuild()` (perkiraan: `tests/test_parsers.py:58`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**619. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:68`
- Pemanggil terdekat: `test_rust()` (perkiraan: `tests/test_parsers.py:67`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**620. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:69`
- Pemanggil terdekat: `test_rust()` (perkiraan: `tests/test_parsers.py:67`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**621. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:71`
- Pemanggil terdekat: `test_rust()` (perkiraan: `tests/test_parsers.py:67`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**622. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:72`
- Pemanggil terdekat: `test_rust()` (perkiraan: `tests/test_parsers.py:67`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**623. `get()`**

- Dipanggil pada: `tests/test_parsers.py:72`
- Pemanggil terdekat: `test_rust()` (perkiraan: `tests/test_parsers.py:67`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**624. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:75`
- Pemanggil terdekat: `test_go()` (perkiraan: `tests/test_parsers.py:74`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**625. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:76`
- Pemanggil terdekat: `test_go()` (perkiraan: `tests/test_parsers.py:74`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**626. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:77`
- Pemanggil terdekat: `test_go()` (perkiraan: `tests/test_parsers.py:74`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**627. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:81`
- Pemanggil terdekat: `test_maven_javac()` (perkiraan: `tests/test_parsers.py:80`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**628. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:82`
- Pemanggil terdekat: `test_maven_javac()` (perkiraan: `tests/test_parsers.py:80`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**629. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:85`
- Pemanggil terdekat: `test_maven_javac()` (perkiraan: `tests/test_parsers.py:80`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**630. `get()`**

- Dipanggil pada: `tests/test_parsers.py:85`
- Pemanggil terdekat: `test_maven_javac()` (perkiraan: `tests/test_parsers.py:80`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cache.py:20` — `def get(key: str) -> Optional[dict]`
  - `runbookgen/config.py:57` — `def get(key: str, default: Any = None) -> Any`
- Tingkat kecocokan: `name-match`

**631. `by_msg()`**

- Dipanggil pada: `tests/test_parsers.py:86`
- Pemanggil terdekat: `test_maven_javac()` (perkiraan: `tests/test_parsers.py:80`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:14` — `def by_msg(diags, text)`
- Tingkat kecocokan: `same-file`

**632. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:89`
- Pemanggil terdekat: `test_dart()` (perkiraan: `tests/test_parsers.py:88`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**633. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:95`
- Pemanggil terdekat: `test_junit()` (perkiraan: `tests/test_parsers.py:94`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**634. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:101`
- Pemanggil terdekat: `test_checkstyle()` (perkiraan: `tests/test_parsers.py:100`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**635. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:106`
- Pemanggil terdekat: `test_sarif_security()` (perkiraan: `tests/test_parsers.py:105`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**636. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:111`
- Pemanggil terdekat: `test_eslint()` (perkiraan: `tests/test_parsers.py:110`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**637. `sniff()`**

- Dipanggil pada: `tests/test_parsers.py:116`
- Pemanggil terdekat: `test_xml_entity_rejected()` (perkiraan: `tests/test_parsers.py:114`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/logid.py:43` — `def sniff(head: str, tail: str, ext: str, name_hint: bool) -> Optional[str]`
- Tingkat kecocokan: `name-match`

**638. `fixture_log()`**

- Dipanggil pada: `tests/test_parsers.py:117`
- Pemanggil terdekat: `test_xml_entity_rejected()` (perkiraan: `tests/test_parsers.py:114`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:18` — `def fixture_log(name: str, fmt: str | None = None) -> LogFile`
- Tingkat kecocokan: `name-match`

**639. `parse_log()`**

- Dipanggil pada: `tests/test_parsers.py:117`
- Pemanggil terdekat: `test_xml_entity_rejected()` (perkiraan: `tests/test_parsers.py:114`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:70` — `def parse_log(lf: LogFile, cfg: Config) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**640. `parse_log()`**

- Dipanggil pada: `tests/test_parsers.py:125`
- Pemanggil terdekat: `test_invalid_json_is_error_not_crash()` (perkiraan: `tests/test_parsers.py:120`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/parsers/__init__.py:70` — `def parse_log(lf: LogFile, cfg: Config) -> ParsedLog`
- Tingkat kecocokan: `name-match`

**641. `parse_fixture()`**

- Dipanggil pada: `tests/test_parsers.py:131`
- Pemanggil terdekat: `test_docs_and_zero_counts_are_not_errors()` (perkiraan: `tests/test_parsers.py:130`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**642. `classify()`**

- Dipanggil pada: `tests/test_parsers.py:157`
- Pemanggil terdekat: `test_cases()` (perkiraan: `tests/test_parsers.py:154`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:264` — `def classify(kind: str, severity: str, message: str, code: Optional[str] = None) -> str`
- Tingkat kecocokan: `name-match`

**643. `register_category()`**

- Dipanggil pada: `tests/test_parsers.py:161`
- Pemanggil terdekat: `test_register_custom_category()` (perkiraan: `tests/test_parsers.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:25` — `def register_category(meta: CategoryMeta, patterns: tuple = (), kinds: Optional[set] = None, first: bool = False) -> None`
- Tingkat kecocokan: `name-match`

**644. `classify()`**

- Dipanggil pada: `tests/test_parsers.py:162`
- Pemanggil terdekat: `test_register_custom_category()` (perkiraan: `tests/test_parsers.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:264` — `def classify(kind: str, severity: str, message: str, code: Optional[str] = None) -> str`
- Tingkat kecocokan: `name-match`

**645. `meta_for()`**

- Dipanggil pada: `tests/test_parsers.py:163`
- Pemanggil terdekat: `test_register_custom_category()` (perkiraan: `tests/test_parsers.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:35` — `def meta_for(category: str) -> CategoryMeta`
- Tingkat kecocokan: `name-match`

**646. `_d()`**

- Dipanggil pada: `tests/test_parsers.py:173`
- Pemanggil terdekat: `test_line_change_keeps_identity()` (perkiraan: `tests/test_parsers.py:172`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:167` — `def _d(**kw)`
- Tingkat kecocokan: `same-file`

**647. `make_fingerprint()`**

- Dipanggil pada: `tests/test_parsers.py:173`
- Pemanggil terdekat: `test_line_change_keeps_identity()` (perkiraan: `tests/test_parsers.py:172`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:14` — `def make_fingerprint(d: Diagnostic) -> str`
- Tingkat kecocokan: `name-match`

**648. `_d()`**

- Dipanggil pada: `tests/test_parsers.py:176`
- Pemanggil terdekat: `test_different_file_or_message_differs()` (perkiraan: `tests/test_parsers.py:175`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:167` — `def _d(**kw)`
- Tingkat kecocokan: `same-file`

**649. `make_fingerprint()`**

- Dipanggil pada: `tests/test_parsers.py:176`
- Pemanggil terdekat: `test_different_file_or_message_differs()` (perkiraan: `tests/test_parsers.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:14` — `def make_fingerprint(d: Diagnostic) -> str`
- Tingkat kecocokan: `name-match`

**650. `_d()`**

- Dipanggil pada: `tests/test_parsers.py:177`
- Pemanggil terdekat: `test_different_file_or_message_differs()` (perkiraan: `tests/test_parsers.py:175`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:167` — `def _d(**kw)`
- Tingkat kecocokan: `same-file`

**651. `make_fingerprint()`**

- Dipanggil pada: `tests/test_parsers.py:177`
- Pemanggil terdekat: `test_different_file_or_message_differs()` (perkiraan: `tests/test_parsers.py:175`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:14` — `def make_fingerprint(d: Diagnostic) -> str`
- Tingkat kecocokan: `name-match`

**652. `_d()`**

- Dipanggil pada: `tests/test_parsers.py:180`
- Pemanggil terdekat: `test_absolute_paths_in_message_are_normalized()` (perkiraan: `tests/test_parsers.py:179`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:167` — `def _d(**kw)`
- Tingkat kecocokan: `same-file`

**653. `_d()`**

- Dipanggil pada: `tests/test_parsers.py:181`
- Pemanggil terdekat: `test_absolute_paths_in_message_are_normalized()` (perkiraan: `tests/test_parsers.py:179`)
- Lokasi deklarasi yang cocok:
  - `tests/test_parsers.py:167` — `def _d(**kw)`
- Tingkat kecocokan: `same-file`

**654. `make_fingerprint()`**

- Dipanggil pada: `tests/test_parsers.py:182`
- Pemanggil terdekat: `test_absolute_paths_in_message_are_normalized()` (perkiraan: `tests/test_parsers.py:179`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/normalize.py:14` — `def make_fingerprint(d: Diagnostic) -> str`
- Tingkat kecocokan: `name-match`

**655. `detect_encoding()`**

- Dipanggil pada: `tests/test_parsers.py:200`
- Pemanggil terdekat: `test_encodings()` (perkiraan: `tests/test_parsers.py:199`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:11` — `def detect_encoding(head: bytes) -> str`
- Tingkat kecocokan: `name-match`

**656. `detect_encoding()`**

- Dipanggil pada: `tests/test_parsers.py:201`
- Pemanggil terdekat: `test_encodings()` (perkiraan: `tests/test_parsers.py:199`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:11` — `def detect_encoding(head: bytes) -> str`
- Tingkat kecocokan: `name-match`

**657. `detect_encoding()`**

- Dipanggil pada: `tests/test_parsers.py:202`
- Pemanggil terdekat: `test_encodings()` (perkiraan: `tests/test_parsers.py:199`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:11` — `def detect_encoding(head: bytes) -> str`
- Tingkat kecocokan: `name-match`

**658. `iter_lines()`**

- Dipanggil pada: `tests/test_parsers.py:208`
- Pemanggil terdekat: `test_long_line_is_bounded_and_streaming()` (perkiraan: `tests/test_parsers.py:204`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reader.py:38` — `def iter_lines(path: Path, encoding: str) -> Iterator[Tuple[int, str]]`
- Tingkat kecocokan: `name-match`

**659. `main()`**

- Dipanggil pada: `tests/test_parsers.py:215`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/test_parsers.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `tests/test_real_logs.py`

**660. `parse_fixture()`**

- Dipanggil pada: `tests/test_real_logs.py:14`
- Pemanggil terdekat: `cats()` (perkiraan: `tests/test_real_logs.py:13`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:25` — `def parse_fixture(name: str, fmt: str | None = None)`
- Tingkat kecocokan: `name-match`

**661. `classify()`**

- Dipanggil pada: `tests/test_real_logs.py:15`
- Pemanggil terdekat: `cats()` (perkiraan: `tests/test_real_logs.py:13`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/categories.py:264` — `def classify(kind: str, severity: str, message: str, code: Optional[str] = None) -> str`
- Tingkat kecocokan: `name-match`

**662. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:20`
- Pemanggil terdekat: `test_c_errors_and_warnings()` (perkiraan: `tests/test_real_logs.py:19`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**663. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:27`
- Pemanggil terdekat: `test_missing_header_is_dependency()` (perkiraan: `tests/test_real_logs.py:26`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**664. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:31`
- Pemanggil terdekat: `test_linker_errors()` (perkiraan: `tests/test_real_logs.py:30`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**665. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:36`
- Pemanggil terdekat: `test_gpp()` (perkiraan: `tests/test_real_logs.py:35`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**666. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:42`
- Pemanggil terdekat: `test_syntax_error()` (perkiraan: `tests/test_real_logs.py:41`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**667. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:46`
- Pemanggil terdekat: `test_traceback_picks_project_frame()` (perkiraan: `tests/test_real_logs.py:45`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**668. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:51`
- Pemanggil terdekat: `test_unittest_traceback_merged_into_one_diagnostic_per_test()` (perkiraan: `tests/test_real_logs.py:50`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**669. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:58`
- Pemanggil terdekat: `test_pytest_summary_and_stats()` (perkiraan: `tests/test_real_logs.py:57`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**670. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:66`
- Pemanggil terdekat: `test_tsc_plain_and_pretty()` (perkiraan: `tests/test_real_logs.py:64`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**671. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:70`
- Pemanggil terdekat: `test_tsc_types()` (perkiraan: `tests/test_real_logs.py:69`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**672. `cats()`**

- Dipanggil pada: `tests/test_real_logs.py:74`
- Pemanggil terdekat: `test_node_missing_module()` (perkiraan: `tests/test_real_logs.py:73`)
- Lokasi deklarasi yang cocok:
  - `tests/test_real_logs.py:13` — `def cats(name)`
- Tingkat kecocokan: `same-file`

**673. `main()`**

- Dipanggil pada: `tests/test_real_logs.py:80`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/test_real_logs.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `tests/test_scanner.py`

**674. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:14`
- Pemanggil terdekat: `scan()` (perkiraan: `tests/test_scanner.py:13`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**675. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:20`
- Pemanggil terdekat: `test_recursive_and_exclusions()` (perkiraan: `tests/test_scanner.py:18`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**676. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:22`
- Pemanggil terdekat: `test_recursive_and_exclusions()` (perkiraan: `tests/test_scanner.py:18`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**677. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:27`
- Pemanggil terdekat: `test_include_override_of_excluded_dir()` (perkiraan: `tests/test_scanner.py:25`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**678. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:30`
- Pemanggil terdekat: `test_include_override_of_excluded_dir()` (perkiraan: `tests/test_scanner.py:25`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**679. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:34`
- Pemanggil terdekat: `test_duplicates_by_hash()` (perkiraan: `tests/test_scanner.py:32`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**680. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:35`
- Pemanggil terdekat: `test_duplicates_by_hash()` (perkiraan: `tests/test_scanner.py:32`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**681. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:41`
- Pemanggil terdekat: `test_depth_limit()` (perkiraan: `tests/test_scanner.py:39`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**682. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:44`
- Pemanggil terdekat: `test_depth_limit()` (perkiraan: `tests/test_scanner.py:39`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**683. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:51`
- Pemanggil terdekat: `test_symlink_loop_and_symlinked_file_not_followed()` (perkiraan: `tests/test_scanner.py:49`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**684. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:54`
- Pemanggil terdekat: `test_symlink_loop_and_symlinked_file_not_followed()` (perkiraan: `tests/test_scanner.py:49`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**685. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:60`
- Pemanggil terdekat: `test_too_large_marks_incomplete()` (perkiraan: `tests/test_scanner.py:58`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**686. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:63`
- Pemanggil terdekat: `test_too_large_marks_incomplete()` (perkiraan: `tests/test_scanner.py:58`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**687. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:70`
- Pemanggil terdekat: `test_permission_denied()` (perkiraan: `tests/test_scanner.py:68`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**688. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:73`
- Pemanggil terdekat: `test_permission_denied()` (perkiraan: `tests/test_scanner.py:68`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**689. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:81`
- Pemanggil terdekat: `test_unreadable_file_permission_error_recorded()` (perkiraan: `tests/test_scanner.py:79`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**690. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:93`
- Pemanggil terdekat: `test_unreadable_file_permission_error_recorded()` (perkiraan: `tests/test_scanner.py:79`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**691. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:101`
- Pemanggil terdekat: `test_output_dir_excluded()` (perkiraan: `tests/test_scanner.py:99`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**692. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:102`
- Pemanggil terdekat: `test_output_dir_excluded()` (perkiraan: `tests/test_scanner.py:99`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**693. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:107`
- Pemanggil terdekat: `test_structured_signature_required()` (perkiraan: `tests/test_scanner.py:105`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**694. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:108`
- Pemanggil terdekat: `test_structured_signature_required()` (perkiraan: `tests/test_scanner.py:105`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**695. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:112`
- Pemanggil terdekat: `test_explicit_extra_log_outside_project()` (perkiraan: `tests/test_scanner.py:110`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**696. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:113`
- Pemanggil terdekat: `test_explicit_extra_log_outside_project()` (perkiraan: `tests/test_scanner.py:110`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**697. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:120`
- Pemanggil terdekat: `test_multi_language_and_build_systems()` (perkiraan: `tests/test_scanner.py:118`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**698. `detect_project()`**

- Dipanggil pada: `tests/test_scanner.py:124`
- Pemanggil terdekat: `test_multi_language_and_build_systems()` (perkiraan: `tests/test_scanner.py:118`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:70` — `def detect_project(root: Path, scan: ScanResult) -> ProjectInfo`
- Tingkat kecocokan: `name-match`

**699. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:124`
- Pemanggil terdekat: `test_multi_language_and_build_systems()` (perkiraan: `tests/test_scanner.py:118`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**700. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:133`
- Pemanggil terdekat: `test_no_manifest_gives_honest_note()` (perkiraan: `tests/test_scanner.py:131`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**701. `detect_project()`**

- Dipanggil pada: `tests/test_scanner.py:134`
- Pemanggil terdekat: `test_no_manifest_gives_honest_note()` (perkiraan: `tests/test_scanner.py:131`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/detect.py:70` — `def detect_project(root: Path, scan: ScanResult) -> ProjectInfo`
- Tingkat kecocokan: `name-match`

**702. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:134`
- Pemanggil terdekat: `test_no_manifest_gives_honest_note()` (perkiraan: `tests/test_scanner.py:131`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**703. `__enter__()`**

- Dipanggil pada: `tests/test_scanner.py:142`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_scanner.py:140`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:34` — `def __enter__() -> Path`
- Tingkat kecocokan: `name-match`

**704. `mkproject()`**

- Dipanggil pada: `tests/test_scanner.py:143`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_scanner.py:140`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**705. `scan()`**

- Dipanggil pada: `tests/test_scanner.py:147`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_scanner.py:140`)
- Lokasi deklarasi yang cocok:
  - `tests/test_scanner.py:13` — `def scan(root, cfg=None, **kw)`
- Tingkat kecocokan: `same-file`

**706. `__exit__()`**

- Dipanggil pada: `tests/test_scanner.py:150`
- Pemanggil terdekat: `tearDown()` (perkiraan: `tests/test_scanner.py:149`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:38` — `def __exit__(*exc)`
- Tingkat kecocokan: `name-match`

**707. `resolve()`**

- Dipanggil pada: `tests/test_scanner.py:153`
- Pemanggil terdekat: `test_ci_absolute_path_resolves_by_suffix()` (perkiraan: `tests/test_scanner.py:152`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**708. `resolve()`**

- Dipanggil pada: `tests/test_scanner.py:154`
- Pemanggil terdekat: `test_ci_absolute_path_resolves_by_suffix()` (perkiraan: `tests/test_scanner.py:152`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**709. `resolve()`**

- Dipanggil pada: `tests/test_scanner.py:157`
- Pemanggil terdekat: `test_ambiguous_returns_none()` (perkiraan: `tests/test_scanner.py:156`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**710. `resolve()`**

- Dipanggil pada: `tests/test_scanner.py:160`
- Pemanggil terdekat: `test_outside_project_not_resolved()` (perkiraan: `tests/test_scanner.py:159`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:42` — `def resolve(raw: str) -> Optional[tuple[str, str]]`
- Tingkat kecocokan: `name-match`

**711. `locate()`**

- Dipanggil pada: `tests/test_scanner.py:163`
- Pemanggil terdekat: `test_function_class_and_context()` (perkiraan: `tests/test_scanner.py:162`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:122` — `def locate(rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], lis…`
- Tingkat kecocokan: `name-match`

**712. `locate()`**

- Dipanggil pada: `tests/test_scanner.py:166`
- Pemanggil terdekat: `test_function_class_and_context()` (perkiraan: `tests/test_scanner.py:162`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:122` — `def locate(rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], lis…`
- Tingkat kecocokan: `name-match`

**713. `locate()`**

- Dipanggil pada: `tests/test_scanner.py:169`
- Pemanggil terdekat: `test_unknown_when_not_enough_info()` (perkiraan: `tests/test_scanner.py:168`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/source.py:122` — `def locate(rel: str, line: Optional[int]) -> tuple[Optional[str], Optional[str], lis…`
- Tingkat kecocokan: `name-match`

**714. `main()`**

- Dipanggil pada: `tests/test_scanner.py:173`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/test_scanner.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

### `tests/test_workflow.py`

**715. `mkproject()`**

- Dipanggil pada: `tests/test_workflow.py:25`
- Pemanggil terdekat: `project()` (perkiraan: `tests/test_workflow.py:24`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**716. `run_full()`**

- Dipanggil pada: `tests/test_workflow.py:30`
- Pemanggil terdekat: `run()` (perkiraan: `tests/test_workflow.py:28`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:203` — `def run_full(opts: Options, log: Callable[[str], None]) -> dict`
- Tingkat kecocokan: `name-match`

**717. `reader()`**

- Dipanggil pada: `tests/test_workflow.py:34`
- Pemanggil terdekat: `tasks()` (perkiraan: `tests/test_workflow.py:33`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**718. `all_tasks()`**

- Dipanggil pada: `tests/test_workflow.py:35`
- Pemanggil terdekat: `tasks()` (perkiraan: `tests/test_workflow.py:33`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:48` — `def all_tasks() -> list[Task]`
- Tingkat kecocokan: `name-match`

**719. `__enter__()`**

- Dipanggil pada: `tests/test_workflow.py:45`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_workflow.py:43`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:34` — `def __enter__() -> Path`
- Tingkat kecocokan: `name-match`

**720. `project()`**

- Dipanggil pada: `tests/test_workflow.py:46`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_workflow.py:43`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:24` — `def project(d: Path, log: str = KOTLIN_LOG) -> Path`
- Tingkat kecocokan: `same-file`

**721. `__exit__()`**

- Dipanggil pada: `tests/test_workflow.py:51`
- Pemanggil terdekat: `tearDown()` (perkiraan: `tests/test_workflow.py:50`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:38` — `def __exit__(*exc)`
- Tingkat kecocokan: `name-match`

**722. `run()`**

- Dipanggil pada: `tests/test_workflow.py:54`
- Pemanggil terdekat: `test_first_run_creates_stable_ids_and_outputs()` (perkiraan: `tests/test_workflow.py:53`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**723. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:56`
- Pemanggil terdekat: `test_first_run_creates_stable_ids_and_outputs()` (perkiraan: `tests/test_workflow.py:53`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**724. `exists()`**

- Dipanggil pada: `tests/test_workflow.py:60`
- Pemanggil terdekat: `test_first_run_creates_stable_ids_and_outputs()` (perkiraan: `tests/test_workflow.py:53`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**725. `by_cat()`**

- Dipanggil pada: `tests/test_workflow.py:61`
- Pemanggil terdekat: `test_first_run_creates_stable_ids_and_outputs()` (perkiraan: `tests/test_workflow.py:53`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:38` — `def by_cat(ts, cat)`
- Tingkat kecocokan: `same-file`

**726. `run()`**

- Dipanggil pada: `tests/test_workflow.py:69`
- Pemanggil terdekat: `test_ids_stable_when_line_moves_and_new_issue_added()` (perkiraan: `tests/test_workflow.py:68`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**727. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:70`
- Pemanggil terdekat: `test_ids_stable_when_line_moves_and_new_issue_added()` (perkiraan: `tests/test_workflow.py:68`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**728. `run()`**

- Dipanggil pada: `tests/test_workflow.py:74`
- Pemanggil terdekat: `test_ids_stable_when_line_moves_and_new_issue_added()` (perkiraan: `tests/test_workflow.py:68`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**729. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:75`
- Pemanggil terdekat: `test_ids_stable_when_line_moves_and_new_issue_added()` (perkiraan: `tests/test_workflow.py:68`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**730. `run()`**

- Dipanggil pada: `tests/test_workflow.py:83`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**731. `run()`**

- Dipanggil pada: `tests/test_workflow.py:85`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**732. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:86`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**733. `run()`**

- Dipanggil pada: `tests/test_workflow.py:90`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**734. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:91`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**735. `run()`**

- Dipanggil pada: `tests/test_workflow.py:94`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**736. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:95`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**737. `reader()`**

- Dipanggil pada: `tests/test_workflow.py:97`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**738. `events()`**

- Dipanggil pada: `tests/test_workflow.py:98`
- Pemanggil terdekat: `test_resolution_lifecycle_and_reopen()` (perkiraan: `tests/test_workflow.py:82`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:82` — `def events(task_id: Optional[str] = None, limit: Optional[int] = None) -> list[dict]`
- Tingkat kecocokan: `name-match`

**739. `run()`**

- Dipanggil pada: `tests/test_workflow.py:102`
- Pemanggil terdekat: `test_incomplete_scan_never_resolves_tasks()` (perkiraan: `tests/test_workflow.py:101`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**740. `run()`**

- Dipanggil pada: `tests/test_workflow.py:107`
- Pemanggil terdekat: `test_incomplete_scan_never_resolves_tasks()` (perkiraan: `tests/test_workflow.py:101`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**741. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:109`
- Pemanggil terdekat: `test_incomplete_scan_never_resolves_tasks()` (perkiraan: `tests/test_workflow.py:101`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**742. `run()`**

- Dipanggil pada: `tests/test_workflow.py:113`
- Pemanggil terdekat: `test_missing_evidence_log_is_unverified_not_resolved()` (perkiraan: `tests/test_workflow.py:112`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**743. `run()`**

- Dipanggil pada: `tests/test_workflow.py:115`
- Pemanggil terdekat: `test_missing_evidence_log_is_unverified_not_resolved()` (perkiraan: `tests/test_workflow.py:112`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**744. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:116`
- Pemanggil terdekat: `test_missing_evidence_log_is_unverified_not_resolved()` (perkiraan: `tests/test_workflow.py:112`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**745. `run()`**

- Dipanggil pada: `tests/test_workflow.py:120`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**746. `session()`**

- Dipanggil pada: `tests/test_workflow.py:122`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**747. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:123`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**748. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:124`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**749. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:125`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**750. `run()`**

- Dipanggil pada: `tests/test_workflow.py:127`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**751. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:128`
- Pemanggil terdekat: `test_manual_status_respected_by_scan()` (perkiraan: `tests/test_workflow.py:119`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**752. `run()`**

- Dipanggil pada: `tests/test_workflow.py:133`
- Pemanggil terdekat: `test_manual_completed_reopens_if_error_persists()` (perkiraan: `tests/test_workflow.py:132`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**753. `session()`**

- Dipanggil pada: `tests/test_workflow.py:134`
- Pemanggil terdekat: `test_manual_completed_reopens_if_error_persists()` (perkiraan: `tests/test_workflow.py:132`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**754. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:135`
- Pemanggil terdekat: `test_manual_completed_reopens_if_error_persists()` (perkiraan: `tests/test_workflow.py:132`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**755. `run()`**

- Dipanggil pada: `tests/test_workflow.py:136`
- Pemanggil terdekat: `test_manual_completed_reopens_if_error_persists()` (perkiraan: `tests/test_workflow.py:132`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**756. `run()`**

- Dipanggil pada: `tests/test_workflow.py:140`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**757. `session()`**

- Dipanggil pada: `tests/test_workflow.py:141`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**758. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:142`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**759. `session()`**

- Dipanggil pada: `tests/test_workflow.py:144`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**760. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:145`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**761. `session()`**

- Dipanggil pada: `tests/test_workflow.py:147`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**762. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:148`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**763. `session()`**

- Dipanggil pada: `tests/test_workflow.py:150`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**764. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:151`
- Pemanggil terdekat: `test_invalid_transition_and_unknown_task()` (perkiraan: `tests/test_workflow.py:139`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**765. `run()`**

- Dipanggil pada: `tests/test_workflow.py:154`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**766. `session()`**

- Dipanggil pada: `tests/test_workflow.py:156`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**767. `add_subtask()`**

- Dipanggil pada: `tests/test_workflow.py:157`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:63` — `def add_subtask(sess: Session, parent_id: str, title: str, description: str = '', required: bool = True, actor: str = 'user') -> Task`
- Tingkat kecocokan: `name-match`

**768. `add_subtask()`**

- Dipanggil pada: `tests/test_workflow.py:158`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:63` — `def add_subtask(sess: Session, parent_id: str, title: str, description: str = '', required: bool = True, actor: str = 'user') -> Task`
- Tingkat kecocokan: `name-match`

**769. `add_subtask()`**

- Dipanggil pada: `tests/test_workflow.py:159`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:63` — `def add_subtask(sess: Session, parent_id: str, title: str, description: str = '', required: bool = True, actor: str = 'user') -> Task`
- Tingkat kecocokan: `name-match`

**770. `session()`**

- Dipanggil pada: `tests/test_workflow.py:162`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**771. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:163`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**772. `session()`**

- Dipanggil pada: `tests/test_workflow.py:164`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**773. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:165`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**774. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:166`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**775. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:167`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**776. `add_subtask()`**

- Dipanggil pada: `tests/test_workflow.py:168`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:63` — `def add_subtask(sess: Session, parent_id: str, title: str, description: str = '', required: bool = True, actor: str = 'user') -> Task`
- Tingkat kecocokan: `name-match`

**777. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:169`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**778. `run()`**

- Dipanggil pada: `tests/test_workflow.py:172`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**779. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:173`
- Pemanggil terdekat: `test_subtasks_and_parent_completion_rule()` (perkiraan: `tests/test_workflow.py:153`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**780. `run()`**

- Dipanggil pada: `tests/test_workflow.py:176`
- Pemanggil terdekat: `test_event_log_is_append_only()` (perkiraan: `tests/test_workflow.py:175`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**781. `run()`**

- Dipanggil pada: `tests/test_workflow.py:184`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**782. `run()`**

- Dipanggil pada: `tests/test_workflow.py:185`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**783. `list_backups()`**

- Dipanggil pada: `tests/test_workflow.py:187`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:199` — `def list_backups() -> list[Path]`
- Tingkat kecocokan: `name-match`

**784. `session()`**

- Dipanggil pada: `tests/test_workflow.py:190`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**785. `set_status()`**

- Dipanggil pada: `tests/test_workflow.py:191`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/reconcile.py:38` — `def set_status(sess: Session, task_id: str, new: str, reason: str = '', actor: str = 'user', run_id: str = '') -> Task`
- Tingkat kecocokan: `name-match`

**786. `exists()`**

- Dipanggil pada: `tests/test_workflow.py:194`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**787. `restore()`**

- Dipanggil pada: `tests/test_workflow.py:196`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:202` — `def restore(which: str = 'latest') -> Path`
- Tingkat kecocokan: `name-match`

**788. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:197`
- Pemanggil terdekat: `test_backup_atomic_failure_and_restore()` (perkiraan: `tests/test_workflow.py:183`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**789. `run()`**

- Dipanggil pada: `tests/test_workflow.py:200`
- Pemanggil terdekat: `test_integrity_violation_blocks_replace()` (perkiraan: `tests/test_workflow.py:199`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**790. `session()`**

- Dipanggil pada: `tests/test_workflow.py:203`
- Pemanggil terdekat: `test_integrity_violation_blocks_replace()` (perkiraan: `tests/test_workflow.py:199`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:146` — `@contextmanager def session() -> Iterator[Session]`
- Tingkat kecocokan: `name-match`

**791. `run()`**

- Dipanggil pada: `tests/test_workflow.py:208`
- Pemanggil terdekat: `test_recovery_when_db_lost_from_backup_and_from_markdown()` (perkiraan: `tests/test_workflow.py:207`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**792. `run()`**

- Dipanggil pada: `tests/test_workflow.py:209`
- Pemanggil terdekat: `test_recovery_when_db_lost_from_backup_and_from_markdown()` (perkiraan: `tests/test_workflow.py:207`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**793. `run()`**

- Dipanggil pada: `tests/test_workflow.py:211`
- Pemanggil terdekat: `test_recovery_when_db_lost_from_backup_and_from_markdown()` (perkiraan: `tests/test_workflow.py:207`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**794. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:212`
- Pemanggil terdekat: `test_recovery_when_db_lost_from_backup_and_from_markdown()` (perkiraan: `tests/test_workflow.py:207`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**795. `run()`**

- Dipanggil pada: `tests/test_workflow.py:217`
- Pemanggil terdekat: `test_recovery_when_db_lost_from_backup_and_from_markdown()` (perkiraan: `tests/test_workflow.py:207`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**796. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:218`
- Pemanggil terdekat: `test_recovery_when_db_lost_from_backup_and_from_markdown()` (perkiraan: `tests/test_workflow.py:207`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**797. `run()`**

- Dipanggil pada: `tests/test_workflow.py:223`
- Pemanggil terdekat: `test_runbook_regenerated_from_database_only()` (perkiraan: `tests/test_workflow.py:222`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**798. `main()`**

- Dipanggil pada: `tests/test_workflow.py:227`
- Pemanggil terdekat: `test_runbook_regenerated_from_database_only()` (perkiraan: `tests/test_workflow.py:222`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

**799. `run()`**

- Dipanggil pada: `tests/test_workflow.py:232`
- Pemanggil terdekat: `test_project_binding()` (perkiraan: `tests/test_workflow.py:231`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**800. `mkproject()`**

- Dipanggil pada: `tests/test_workflow.py:233`
- Pemanggil terdekat: `test_project_binding()` (perkiraan: `tests/test_workflow.py:231`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**801. `run()`**

- Dipanggil pada: `tests/test_workflow.py:235`
- Pemanggil terdekat: `test_project_binding()` (perkiraan: `tests/test_workflow.py:231`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**802. `run()`**

- Dipanggil pada: `tests/test_workflow.py:239`
- Pemanggil terdekat: `test_moved_and_changed_detection()` (perkiraan: `tests/test_workflow.py:238`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**803. `run()`**

- Dipanggil pada: `tests/test_workflow.py:244`
- Pemanggil terdekat: `test_moved_and_changed_detection()` (perkiraan: `tests/test_workflow.py:238`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**804. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:247`
- Pemanggil terdekat: `test_moved_and_changed_detection()` (perkiraan: `tests/test_workflow.py:238`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**805. `run()`**

- Dipanggil pada: `tests/test_workflow.py:250`
- Pemanggil terdekat: `test_obsolete_when_source_removed()` (perkiraan: `tests/test_workflow.py:249`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**806. `run()`**

- Dipanggil pada: `tests/test_workflow.py:253`
- Pemanggil terdekat: `test_obsolete_when_source_removed()` (perkiraan: `tests/test_workflow.py:249`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**807. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:255`
- Pemanggil terdekat: `test_obsolete_when_source_removed()` (perkiraan: `tests/test_workflow.py:249`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**808. `run()`**

- Dipanggil pada: `tests/test_workflow.py:258`
- Pemanggil terdekat: `test_compare_runs()` (perkiraan: `tests/test_workflow.py:257`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**809. `run()`**

- Dipanggil pada: `tests/test_workflow.py:260`
- Pemanggil terdekat: `test_compare_runs()` (perkiraan: `tests/test_workflow.py:257`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**810. `reader()`**

- Dipanggil pada: `tests/test_workflow.py:261`
- Pemanggil terdekat: `test_compare_runs()` (perkiraan: `tests/test_workflow.py:257`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**811. `compare_runs()`**

- Dipanggil pada: `tests/test_workflow.py:262`
- Pemanggil terdekat: `test_compare_runs()` (perkiraan: `tests/test_workflow.py:257`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/pipeline.py:316` — `def compare_runs(sess: Session, target: str) -> dict`
- Tingkat kecocokan: `name-match`

**812. `run()`**

- Dipanggil pada: `tests/test_workflow.py:267`
- Pemanggil terdekat: `test_failed_analysis_recorded_as_incomplete()` (perkiraan: `tests/test_workflow.py:266`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**813. `run()`**

- Dipanggil pada: `tests/test_workflow.py:273`
- Pemanggil terdekat: `test_failed_analysis_recorded_as_incomplete()` (perkiraan: `tests/test_workflow.py:266`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**814. `reader()`**

- Dipanggil pada: `tests/test_workflow.py:276`
- Pemanggil terdekat: `test_failed_analysis_recorded_as_incomplete()` (perkiraan: `tests/test_workflow.py:266`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:182` — `@contextmanager def reader() -> Iterator[Optional[Session]]`
- Tingkat kecocokan: `name-match`

**815. `runs()`**

- Dipanggil pada: `tests/test_workflow.py:277`
- Pemanggil terdekat: `test_failed_analysis_recorded_as_incomplete()` (perkiraan: `tests/test_workflow.py:266`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:98` — `def runs() -> list[dict]`
- Tingkat kecocokan: `name-match`

**816. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:278`
- Pemanggil terdekat: `test_failed_analysis_recorded_as_incomplete()` (perkiraan: `tests/test_workflow.py:266`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**817. `project()`**

- Dipanggil pada: `tests/test_workflow.py:284`
- Pemanggil terdekat: `test_dependency_before_references()` (perkiraan: `tests/test_workflow.py:282`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:24` — `def project(d: Path, log: str = KOTLIN_LOG) -> Path`
- Tingkat kecocokan: `same-file`

**818. `run()`**

- Dipanggil pada: `tests/test_workflow.py:286`
- Pemanggil terdekat: `test_dependency_before_references()` (perkiraan: `tests/test_workflow.py:282`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**819. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:287`
- Pemanggil terdekat: `test_dependency_before_references()` (perkiraan: `tests/test_workflow.py:282`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**820. `by_cat()`**

- Dipanggil pada: `tests/test_workflow.py:288`
- Pemanggil terdekat: `test_dependency_before_references()` (perkiraan: `tests/test_workflow.py:282`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:38` — `def by_cat(ts, cat)`
- Tingkat kecocokan: `same-file`

**821. `by_cat()`**

- Dipanggil pada: `tests/test_workflow.py:289`
- Pemanggil terdekat: `test_dependency_before_references()` (perkiraan: `tests/test_workflow.py:282`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:38` — `def by_cat(ts, cat)`
- Tingkat kecocokan: `same-file`

**822. `find_cycle()`**

- Dipanggil pada: `tests/test_workflow.py:299`
- Pemanggil terdekat: `test_cycle_detection_and_breaking()` (perkiraan: `tests/test_workflow.py:297`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:10` — `def find_cycle(nodes: Iterable[str], edges: dict[str, set[str]])`
- Tingkat kecocokan: `name-match`

**823. `break_cycles()`**

- Dipanggil pada: `tests/test_workflow.py:300`
- Pemanggil terdekat: `test_cycle_detection_and_breaking()` (perkiraan: `tests/test_workflow.py:297`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:39` — `def break_cycles(edges: dict[str, set[str]]) -> list[dict]`
- Tingkat kecocokan: `name-match`

**824. `find_cycle()`**

- Dipanggil pada: `tests/test_workflow.py:302`
- Pemanggil terdekat: `test_cycle_detection_and_breaking()` (perkiraan: `tests/test_workflow.py:297`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:10` — `def find_cycle(nodes: Iterable[str], edges: dict[str, set[str]])`
- Tingkat kecocokan: `name-match`

**825. `build_graph()`**

- Dipanggil pada: `tests/test_workflow.py:307`
- Pemanggil terdekat: `test_graph_order_ignores_completed_dependencies()` (perkiraan: `tests/test_workflow.py:304`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/planner.py:52` — `def build_graph(tasks: list[Task]) -> dict`
- Tingkat kecocokan: `name-match`

**826. `mkproject()`**

- Dipanggil pada: `tests/test_workflow.py:312`
- Pemanggil terdekat: `test_syntax_error_cascade()` (perkiraan: `tests/test_workflow.py:310`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**827. `run()`**

- Dipanggil pada: `tests/test_workflow.py:314`
- Pemanggil terdekat: `test_syntax_error_cascade()` (perkiraan: `tests/test_workflow.py:310`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**828. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:315`
- Pemanggil terdekat: `test_syntax_error_cascade()` (perkiraan: `tests/test_workflow.py:310`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**829. `mkproject()`**

- Dipanggil pada: `tests/test_workflow.py:322`
- Pemanggil terdekat: `test_priority_critical_for_disk_and_security()` (perkiraan: `tests/test_workflow.py:320`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**830. `run()`**

- Dipanggil pada: `tests/test_workflow.py:323`
- Pemanggil terdekat: `test_priority_critical_for_disk_and_security()` (perkiraan: `tests/test_workflow.py:320`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**831. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:324`
- Pemanggil terdekat: `test_priority_critical_for_disk_and_security()` (perkiraan: `tests/test_workflow.py:320`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**832. `mkproject()`**

- Dipanggil pada: `tests/test_workflow.py:331`
- Pemanggil terdekat: `test_same_issue_in_multiple_logs_is_one_task()` (perkiraan: `tests/test_workflow.py:328`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**833. `run()`**

- Dipanggil pada: `tests/test_workflow.py:332`
- Pemanggil terdekat: `test_same_issue_in_multiple_logs_is_one_task()` (perkiraan: `tests/test_workflow.py:328`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**834. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:333`
- Pemanggil terdekat: `test_same_issue_in_multiple_logs_is_one_task()` (perkiraan: `tests/test_workflow.py:328`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**835. `run()`**

- Dipanggil pada: `tests/test_workflow.py:338`
- Pemanggil terdekat: `test_same_issue_in_multiple_logs_is_one_task()` (perkiraan: `tests/test_workflow.py:328`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**836. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:339`
- Pemanggil terdekat: `test_same_issue_in_multiple_logs_is_one_task()` (perkiraan: `tests/test_workflow.py:328`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**837. `mkproject()`**

- Dipanggil pada: `tests/test_workflow.py:345`
- Pemanggil terdekat: `status()` (perkiraan: `tests/test_workflow.py:343`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:42` — `def mkproject(base: Path, files: dict[str, str]) -> Path`
- Tingkat kecocokan: `name-match`

**838. `run()`**

- Dipanggil pada: `tests/test_workflow.py:346`
- Pemanggil terdekat: `status()` (perkiraan: `tests/test_workflow.py:343`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**839. `status()`**

- Dipanggil pada: `tests/test_workflow.py:349`
- Pemanggil terdekat: `test_success_without_exit_code_is_uncertain()` (perkiraan: `tests/test_workflow.py:348`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:343` — `def status(log, **kw)`
- Tingkat kecocokan: `same-file`

**840. `status()`**

- Dipanggil pada: `tests/test_workflow.py:353`
- Pemanggil terdekat: `test_success_with_exit_code_confirmed()` (perkiraan: `tests/test_workflow.py:352`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:343` — `def status(log, **kw)`
- Tingkat kecocokan: `same-file`

**841. `status()`**

- Dipanggil pada: `tests/test_workflow.py:357`
- Pemanggil terdekat: `test_failure_and_test_failure_and_unknown()` (perkiraan: `tests/test_workflow.py:356`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:343` — `def status(log, **kw)`
- Tingkat kecocokan: `same-file`

**842. `status()`**

- Dipanggil pada: `tests/test_workflow.py:358`
- Pemanggil terdekat: `test_failure_and_test_failure_and_unknown()` (perkiraan: `tests/test_workflow.py:356`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:343` — `def status(log, **kw)`
- Tingkat kecocokan: `same-file`

**843. `status()`**

- Dipanggil pada: `tests/test_workflow.py:359`
- Pemanggil terdekat: `test_failure_and_test_failure_and_unknown()` (perkiraan: `tests/test_workflow.py:356`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:343` — `def status(log, **kw)`
- Tingkat kecocokan: `same-file`

**844. `status()`**

- Dipanggil pada: `tests/test_workflow.py:362`
- Pemanggil terdekat: `test_success_marker_with_errors_is_not_success()` (perkiraan: `tests/test_workflow.py:361`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:343` — `def status(log, **kw)`
- Tingkat kecocokan: `same-file`

**845. `__enter__()`**

- Dipanggil pada: `tests/test_workflow.py:369`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_workflow.py:367`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:34` — `def __enter__() -> Path`
- Tingkat kecocokan: `name-match`

**846. `project()`**

- Dipanggil pada: `tests/test_workflow.py:370`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_workflow.py:367`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:24` — `def project(d: Path, log: str = KOTLIN_LOG) -> Path`
- Tingkat kecocokan: `same-file`

**847. `__exit__()`**

- Dipanggil pada: `tests/test_workflow.py:374`
- Pemanggil terdekat: `tearDown()` (perkiraan: `tests/test_workflow.py:373`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:38` — `def __exit__(*exc)`
- Tingkat kecocokan: `name-match`

**848. `run()`**

- Dipanggil pada: `tests/test_workflow.py:378`
- Pemanggil terdekat: `test_secrets_not_in_any_output()` (perkiraan: `tests/test_workflow.py:376`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**849. `run()`**

- Dipanggil pada: `tests/test_workflow.py:387`
- Pemanggil terdekat: `test_html_escapes_log_content()` (perkiraan: `tests/test_workflow.py:385`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**850. `run()`**

- Dipanggil pada: `tests/test_workflow.py:393`
- Pemanggil terdekat: `test_ai_task_contents()` (perkiraan: `tests/test_workflow.py:392`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**851. `run()`**

- Dipanggil pada: `tests/test_workflow.py:399`
- Pemanggil terdekat: `test_json_outputs_valid_and_spec_fields()` (perkiraan: `tests/test_workflow.py:398`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**852. `run()`**

- Dipanggil pada: `tests/test_workflow.py:409`
- Pemanggil terdekat: `test_format_selection_and_filters()` (perkiraan: `tests/test_workflow.py:408`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**853. `exists()`**

- Dipanggil pada: `tests/test_workflow.py:410`
- Pemanggil terdekat: `test_format_selection_and_filters()` (perkiraan: `tests/test_workflow.py:408`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**854. `exists()`**

- Dipanggil pada: `tests/test_workflow.py:411`
- Pemanggil terdekat: `test_format_selection_and_filters()` (perkiraan: `tests/test_workflow.py:408`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**855. `run()`**

- Dipanggil pada: `tests/test_workflow.py:412`
- Pemanggil terdekat: `test_format_selection_and_filters()` (perkiraan: `tests/test_workflow.py:408`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**856. `tasks()`**

- Dipanggil pada: `tests/test_workflow.py:416`
- Pemanggil terdekat: `test_format_selection_and_filters()` (perkiraan: `tests/test_workflow.py:408`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:33` — `def tasks(out: Path)`
- Tingkat kecocokan: `same-file`

**857. `run()`**

- Dipanggil pada: `tests/test_workflow.py:419`
- Pemanggil terdekat: `test_sub_runbooks_share_one_source_of_truth()` (perkiraan: `tests/test_workflow.py:418`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**858. `run()`**

- Dipanggil pada: `tests/test_workflow.py:425`
- Pemanggil terdekat: `test_sub_runbooks_share_one_source_of_truth()` (perkiraan: `tests/test_workflow.py:418`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**859. `exists()`**

- Dipanggil pada: `tests/test_workflow.py:426`
- Pemanggil terdekat: `test_sub_runbooks_share_one_source_of_truth()` (perkiraan: `tests/test_workflow.py:418`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/store.py:142` — `def exists() -> bool`
- Tingkat kecocokan: `name-match`

**860. `run()`**

- Dipanggil pada: `tests/test_workflow.py:429`
- Pemanggil terdekat: `test_runbook_markdown_sections()` (perkiraan: `tests/test_workflow.py:428`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**861. `run()`**

- Dipanggil pada: `tests/test_workflow.py:440`
- Pemanggil terdekat: `test_target_project_is_never_modified()` (perkiraan: `tests/test_workflow.py:436`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**862. `run()`**

- Dipanggil pada: `tests/test_workflow.py:448`
- Pemanggil terdekat: `test_large_log_streaming_performance()` (perkiraan: `tests/test_workflow.py:443`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:28` — `def run(proj: Path, out: Path, **kw)`
- Tingkat kecocokan: `same-file`

**863. `main()`**

- Dipanggil pada: `tests/test_workflow.py:459`
- Pemanggil terdekat: `call()` (perkiraan: `tests/test_workflow.py:455`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

**864. `__enter__()`**

- Dipanggil pada: `tests/test_workflow.py:466`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_workflow.py:464`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:34` — `def __enter__() -> Path`
- Tingkat kecocokan: `name-match`

**865. `project()`**

- Dipanggil pada: `tests/test_workflow.py:467`
- Pemanggil terdekat: `setUp()` (perkiraan: `tests/test_workflow.py:464`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:24` — `def project(d: Path, log: str = KOTLIN_LOG) -> Path`
- Tingkat kecocokan: `same-file`

**866. `__exit__()`**

- Dipanggil pada: `tests/test_workflow.py:471`
- Pemanggil terdekat: `tearDown()` (perkiraan: `tests/test_workflow.py:470`)
- Lokasi deklarasi yang cocok:
  - `tests/helpers.py:38` — `def __exit__(*exc)`
- Tingkat kecocokan: `name-match`

**867. `call()`**

- Dipanggil pada: `tests/test_workflow.py:474`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**868. `call()`**

- Dipanggil pada: `tests/test_workflow.py:475`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**869. `call()`**

- Dipanggil pada: `tests/test_workflow.py:476`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**870. `call()`**

- Dipanggil pada: `tests/test_workflow.py:477`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**871. `call()`**

- Dipanggil pada: `tests/test_workflow.py:478`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**872. `call()`**

- Dipanggil pada: `tests/test_workflow.py:479`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**873. `call()`**

- Dipanggil pada: `tests/test_workflow.py:480`
- Pemanggil terdekat: `test_exit_codes()` (perkiraan: `tests/test_workflow.py:473`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**874. `call()`**

- Dipanggil pada: `tests/test_workflow.py:483`
- Pemanggil terdekat: `test_output_inside_project_refused()` (perkiraan: `tests/test_workflow.py:482`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**875. `call()`**

- Dipanggil pada: `tests/test_workflow.py:490`
- Pemanggil terdekat: `test_invalid_config()` (perkiraan: `tests/test_workflow.py:487`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**876. `call()`**

- Dipanggil pada: `tests/test_workflow.py:494`
- Pemanggil terdekat: `test_invalid_config()` (perkiraan: `tests/test_workflow.py:487`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**877. `call()`**

- Dipanggil pada: `tests/test_workflow.py:497`
- Pemanggil terdekat: `test_version_help()` (perkiraan: `tests/test_workflow.py:496`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**878. `call()`**

- Dipanggil pada: `tests/test_workflow.py:498`
- Pemanggil terdekat: `test_version_help()` (perkiraan: `tests/test_workflow.py:496`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**879. `call()`**

- Dipanggil pada: `tests/test_workflow.py:501`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**880. `call()`**

- Dipanggil pada: `tests/test_workflow.py:502`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**881. `call()`**

- Dipanggil pada: `tests/test_workflow.py:504`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**882. `call()`**

- Dipanggil pada: `tests/test_workflow.py:507`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**883. `call()`**

- Dipanggil pada: `tests/test_workflow.py:509`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**884. `call()`**

- Dipanggil pada: `tests/test_workflow.py:511`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**885. `call()`**

- Dipanggil pada: `tests/test_workflow.py:513`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**886. `call()`**

- Dipanggil pada: `tests/test_workflow.py:515`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**887. `call()`**

- Dipanggil pada: `tests/test_workflow.py:516`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**888. `call()`**

- Dipanggil pada: `tests/test_workflow.py:517`
- Pemanggil terdekat: `test_management_commands()` (perkiraan: `tests/test_workflow.py:500`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**889. `call()`**

- Dipanggil pada: `tests/test_workflow.py:521`
- Pemanggil terdekat: `test_management_without_database()` (perkiraan: `tests/test_workflow.py:520`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**890. `call()`**

- Dipanggil pada: `tests/test_workflow.py:526`
- Pemanggil terdekat: `test_history_path_after_flag()` (perkiraan: `tests/test_workflow.py:525`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**891. `call()`**

- Dipanggil pada: `tests/test_workflow.py:527`
- Pemanggil terdekat: `test_history_path_after_flag()` (perkiraan: `tests/test_workflow.py:525`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**892. `call()`**

- Dipanggil pada: `tests/test_workflow.py:531`
- Pemanggil terdekat: `test_build_exit_code_option()` (perkiraan: `tests/test_workflow.py:530`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**893. `call()`**

- Dipanggil pada: `tests/test_workflow.py:532`
- Pemanggil terdekat: `test_build_exit_code_option()` (perkiraan: `tests/test_workflow.py:530`)
- Lokasi deklarasi yang cocok:
  - `tests/test_workflow.py:455` — `def call(*argv)`
- Tingkat kecocokan: `same-file`

**894. `main()`**

- Dipanggil pada: `tests/test_workflow.py:537`
- Pemanggil terdekat: `<module>()` (perkiraan: `tests/test_workflow.py:1`)
- Lokasi deklarasi yang cocok:
  - `runbookgen/cli.py:120` — `def main(argv: Optional[list] = None) -> int`
- Tingkat kecocokan: `name-match`

---

## Cara membaca hasil

1. **Dipanggil pada** adalah lokasi baris pemanggilan fungsi.
2. **Lokasi deklarasi** adalah lokasi fungsi didefinisikan.
3. Jika ada lebih dari satu kandidat deklarasi, nama fungsi tersebut ditemukan di beberapa lokasi; belum tentu semuanya target yang benar.
4. **Pemanggil terdekat** pada Kotlin/Java/JS/PHP/C hanya perkiraan berdasarkan urutan deklarasi, bukan bukti scope pemanggil.

## Batasan analisis

- Pemanggilan Kotlin/Java/JS/PHP/C adalah kandidat berdasarkan nama, bukan resolusi compiler.
- Overload atau nama fungsi yang sama dapat menghasilkan beberapa target.
- Pemanggilan melalui reflection, dependency injection, function reference, callback, atau dispatch dinamis mungkin tidak terdeteksi.
- Caller pada bahasa non-Python diperkirakan dari deklarasi fungsi terdekat sebelumnya.
- Pemanggilan fungsi yang ditulis melalui reference seperti `::namaFungsi`, reflection, callback, atau dependency injection bisa tidak terdeteksi.
- Untuk kepastian target Kotlin, hasil perlu ditingkatkan dengan analisis simbol dari Kotlin compiler/IDE.
