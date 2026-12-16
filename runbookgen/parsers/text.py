"""Parser teks per keluarga tool. Urutan di TEXT_PARSERS penting: parser berstatus lebih dulu, generik terakhir."""
from __future__ import annotations

import re

from .base import NO, TextParser, make, norm_sev

# ---------------------------------------------------------------- Rust / Cargo
_RS_HDR = re.compile(r"^(?P<sev>error|warning)(?:\[(?P<code>[A-Z]\d{4})\])?: (?P<msg>.+)$")
_RS_ARROW = re.compile(r"^\s*--> (?P<file>.+?):(?P<line>\d+):(?P<col>\d+)\s*$")
_RS_SYMPTOM = re.compile(r"could not compile|aborting due to|failed to (?:select|parse|get|run|load)|no matching package", re.I)
_RS_SKIP = re.compile(r"^\d+ warnings? emitted|generated \d+ warnings?|^`.*` \(.*\) generated", re.I)


class RustParser(TextParser):
    name = "rust"

    def __init__(self):
        self.pending = None
        self.age = 0

    @property
    def busy(self):
        return self.pending is not None

    def _flush(self) -> list:
        d, self.pending = self.pending, None
        if d is None:
            return []
        if not (d.code or _RS_SYMPTOM.search(d.message)):
            d.tool = "Generic log pattern"
            d.kind = "build"
        elif _RS_SYMPTOM.search(d.message) and not d.code:
            d.kind = "build"
            d.extra["symptom"] = True
        return [d]

    def feed(self, no, line):
        out = []
        if self.pending is not None:
            m = _RS_ARROW.match(line)
            if m:
                d, self.pending = self.pending, None
                d.file, d.line, d.column = m["file"], int(m["line"]), int(m["col"])
                return [d], True
            if line.strip() and line.startswith((" ", "|", "=")) and self.age < 8:
                self.age += 1
                return [], True
            out = self._flush()
        m = _RS_HDR.match(line)
        if m:
            if _RS_SKIP.search(m["msg"]):
                return out, True
            self.pending = make("cargo/rustc", norm_sev(m["sev"]), m["msg"], no, code=m["code"], raw=line)
            self.age = 0
            return out, True
        return out, False

    def finish(self):
        return self._flush()


# ---------------------------------------------------------------- Python / pytest / unittest
_PY_TB = re.compile(r"^Traceback \(most recent call last\):")
_PY_FRAME = re.compile(r'^\s*File "(?P<file>[^"]+)", line (?P<line>\d+)(?:, in (?P<fn>.+))?\s*$')
_PY_EXC = re.compile(r"^(?P<exc>[A-Za-z_][\w.]*(?:Error|Exception|Exit|Interrupt|Warning)|KeyboardInterrupt|StopIteration)(?::\s?(?P<msg>.*))?$")
_PY_WARN = re.compile(r"^(?P<file>\S+\.py):(?P<line>\d+): (?P<exc>\w*Warning): (?P<msg>.*)$")
_PYTEST = re.compile(r"^(?P<st>FAILED|ERROR) (?P<node>\S+?\.py\S*?)(?: - (?P<msg>.*))?$")
_UNITTEST = re.compile(r"^(?P<st>FAIL|ERROR): (?P<name>\w+) \((?P<cls>[\w.]+)\)\s*$")
_LIB = re.compile(r"site-packages|dist-packages|/lib/python\d|<frozen|<string>|\\lib\\python")


class PythonParser(TextParser):
    name = "python"

    def __init__(self):
        self.frames: list = []
        self.active = False
        self.ut = None  # diagnostic unittest yang menunggu traceback-nya

    @property
    def busy(self):
        return self.active or self.ut is not None

    def _reset(self):
        self.frames, self.active = [], False

    def feed(self, no, line):
        if _PY_TB.match(line):
            self.frames, self.active = [], True
            return [], True
        m = _PY_FRAME.match(line)
        if m and (self.active or m["fn"] is None):
            if not self.active:
                self.frames, self.active = [], True
            self.frames.append((m["file"], int(m["line"]), m["fn"], no))
            return [], True
        if self.active:
            if not line.strip() or line.startswith((" ", "\t")):
                return [], True
            m = _PY_EXC.match(line)
            if m:
                frames, self.frames, self.active = self.frames, [], False
                pick = None
                for fr in reversed(frames):
                    if not _LIB.search(fr[0]):
                        pick = fr
                        break
                pick = pick or (frames[-1] if frames else None)
                msg = f"{m['exc']}: {m['msg']}" if m["msg"] else m["exc"]
                if self.ut is not None and pick:  # traceback milik test unittest: satu masalah, bukan dua
                    self.ut.message += f" - {msg}"
                    self.ut.file, self.ut.line = pick[0], pick[1]
                    self.ut = None
                    return [], True
                d = make("Python", "ERROR", msg, no, file=pick[0] if pick else None, line=pick[1] if pick else None,
                         kind="runtime", symbol=pick[2] if pick and pick[2] and not pick[2].startswith("<") else None, raw=line)
                if m["exc"] in ("SyntaxError", "IndentationError", "TabError"):
                    d.kind = "compiler"
                return [d], True
            self._reset()
            return NO
        m = _PYTEST.match(line)
        if m and "." in m["node"]:
            file, _, test = m["node"].partition("::")
            msg = f"Test {'gagal' if m['st'] == 'FAILED' else 'error'}: {m['node']}" + (f" - {m['msg']}" if m["msg"] else "")
            segs = test.split("::") if test else []
            d = make("pytest", "ERROR", msg, no, file=file, kind="test", symbol=segs[-1].split("[")[0] if segs else None,
                     class_name=".".join(segs[:-1]) or None, raw=line)
            if m["st"] == "ERROR":
                d.extra["collection_error"] = True
            return [d], True
        m = _UNITTEST.match(line)
        if m:
            cls = m["cls"][: -len(m["name"]) - 1] if m["cls"].endswith("." + m["name"]) else m["cls"]
            d = make("unittest", "ERROR", f"Test {'gagal' if m['st'] == 'FAIL' else 'error'}: {cls}.{m['name']}", no,
                     kind="test", symbol=m["name"], class_name=cls, raw=line)
            self.ut = d
            return [d], True
        if self.ut is not None and re.match(r"^(?:={20,}|Ran \d+ tests?)", line):
            self.ut = None
        m = _PY_WARN.match(line)
        if m:
            return [make("Python", "WARNING", f"{m['exc']}: {m['msg']}", no, file=m["file"], line=m["line"], kind="compiler", raw=line)], True
        return NO


# ---------------------------------------------------------------- Gradle
_GR_DEP = re.compile(r"^\s*>?\s*Could not (?:find|resolve) (?P<dep>[\w.\-]+:[\w.\-]+(?::[\w.\-+]+)?)\.?\s*$")
_GR_DEPR = re.compile(r"^Deprecated Gradle features were used")
_GR_TASK = re.compile(r"Execution failed for task '([^']+)'")


class GradleParser(TextParser):
    name = "gradle"

    def __init__(self):
        self.wwr = False
        self.buf: list = []
        self.buf_no = 0

    @property
    def busy(self):
        return self.wwr

    def _flush(self) -> list:
        buf, self.buf, self.wwr = self.buf, [], False
        if not buf:
            return []
        first = buf[0].strip()
        detail = " ".join(b.strip().lstrip("> ").strip() for b in buf[1:3] if b.strip())
        msg = first + (f" — {detail}" if detail else "")
        d = make("Gradle", "ERROR", msg, self.buf_no, kind="build", raw=" | ".join(b.strip() for b in buf[:4]), symptom=True)
        t = _GR_TASK.search(first)
        if t:
            d.extra["task"] = t[1]
        return [d]

    def feed(self, no, line):
        s = line.rstrip()
        if self.wwr:
            out = []
            md = _GR_DEP.match(s)
            if md:
                out.append(make("Gradle", "ERROR", re.sub(r"^\s*>?\s*", "", s).strip(), no, kind="build", raw=s, dep=md["dep"]))
            if s.startswith(("* Try", "* Get more help", "BUILD FAILED")) or (not s.strip() and self.buf):
                return out + self._flush(), s.startswith("*") or not s.strip()
            if s.strip() and len(self.buf) < 6:
                self.buf.append(s)
            return out, True
        if s.startswith("* What went wrong:"):
            self.wwr, self.buf, self.buf_no = True, [], no + 1
            return [], True
        md = _GR_DEP.match(s)
        if md:
            return [make("Gradle", "ERROR", re.sub(r"^\s*>?\s*", "", s).strip(), no, kind="build", raw=s, dep=md["dep"])], True
        if _GR_DEPR.match(s):
            return [make("Gradle", "WARNING", s, no, kind="build", raw=s, category="DEPRECATED_API")], True
        return NO

    def finish(self):
        return self._flush()


# ---------------------------------------------------------------- Maven
_MVN_LOC = re.compile(r"^\[(?P<sev>ERROR|WARNING)\]\s+(?P<file>.+?\.(?:java|kt|scala|groovy|kts)):\[(?P<line>\d+)(?:,(?P<col>\d+))?\]\s*(?P<msg>.*)$")
_MVN_LINE = re.compile(r"^\[(?P<sev>ERROR|WARNING)\]\s?(?P<msg>.*)$")
_MVN_TEST = re.compile(r"^\[ERROR\]\s{2,}(?P<cls>[A-Za-z_][\w.$]*)\.(?P<meth>\w+):(?P<line>\d+)\s+(?P<msg>.*)$")
_MVN_NOISE = re.compile(r"^(?:->\s*\[Help \d+\]|To see the full stack trace|Re-run Maven|For more information about the errors|"
                        r"After correcting the problems|\[Help \d+\]|COMPILATION ERROR\s*:?|BUILD FAILURE|Failures:|Errors:|"
                        r"Tests in error:|Failed tests:|Please refer to|Run with|Tests run:|Time elapsed|Results:|\s*$|"
                        r"Compilation failure(?:s)?\s*:?\s*$)", re.I)
_MVN_INTEREST = re.compile(r"deprecat|unchecked|vulnerab|conflict|duplicate|overrid|missing|unused|failed|cannot|could not", re.I)


class MavenParser(TextParser):
    name = "maven"

    def __init__(self):
        self.last = None

    @property
    def busy(self):
        return self.last is not None

    def feed(self, no, line):
        if not line.startswith(("[ERROR]", "[WARNING]")):
            if self.last is not None and re.match(r"^\s+(?:symbol|location|required|found|reason):", line):
                self.last.message += " | " + line.strip()
                return [], True
            self.last = None
            return NO
        m = _MVN_LOC.match(line)
        if m:
            d = make("javac", norm_sev(m["sev"]), m["msg"] or "(tanpa pesan)", no, file=m["file"], line=m["line"], column=m["col"], raw=line)
            self.last = d
            return [d], True
        if self.last is not None and re.match(r"^\[(?:ERROR|WARNING)\]\s+(?:symbol|location|required|found|reason):", line):
            self.last.message += " | " + re.sub(r"^\[\w+\]\s+", "", line).strip()
            return [], True
        self.last = None
        m = _MVN_TEST.match(line)
        if m:
            return [make("Maven Surefire", "ERROR", f"Test gagal: {m['cls']}.{m['meth']} - {m['msg']}", no, line=m["line"], kind="test",
                         symbol=m["meth"], class_name=m["cls"], raw=line)], True
        m = _MVN_LINE.match(line)
        body = m["msg"].strip()
        if _MVN_NOISE.match(body):
            return [], True
        if m["sev"] == "ERROR":
            d = make("Maven", "ERROR", body, no, kind="build", raw=line)
            if body.startswith("Failed to execute goal"):
                d.extra["symptom"] = True
            return [d], True
        sev = "WARNING" if _MVN_INTEREST.search(body) else "NOTICE"
        return [make("Maven", sev, body, no, kind="build", raw=line)], True


# ---------------------------------------------------------------- javac + JVM exceptions
_JAVAC = re.compile(r"^(?P<file>.+?\.java):(?P<line>\d+): (?P<sev>error|warning): (?P<msg>.*)$")
_JAVAC_FOLLOW = re.compile(r"^\s+(?:symbol|location|required|found|reason):\s+")
_JEXC = re.compile(r'^(?:Exception in thread "[^"]*" )?(?P<exc>(?:[a-z_]\w*\.)+[A-Z]\w*(?:Exception|Error|Throwable))(?::\s*(?P<msg>.*))?$')
_JAT = re.compile(r"^\s+at (?P<where>[\w.$<>]+)\((?P<file>[\w$]+\.(?:java|kt|scala|groovy)):(?P<line>\d+)\)")
_JDK = re.compile(r"^(?:java|javax|jdk|sun|kotlin|org\.junit|org\.gradle|org\.apache\.maven)\.")


class JavacParser(TextParser):
    name = "javac"

    def __init__(self):
        self.last = None
        self.src_line = ""
        self.pending = None

    @property
    def busy(self):
        return self.pending is not None or self.last is not None

    def _flush(self) -> list:
        d, self.pending = self.pending, None
        return [d] if d is not None else []

    def feed(self, no, line):
        if self.pending is not None:
            m = _JAT.match(line)
            if m:
                if self.pending.file is None and not _JDK.match(m["where"]):
                    self.pending.file, self.pending.line = m["file"], int(m["line"])
                    self.pending.symbol = m["where"].rsplit(".", 1)[-1]
                return [], True
            if line.startswith(("\t", "Caused by:", "    ...")) or re.match(r"^\s+\.\.\. \d+ more", line):
                return [], True
            out = self._flush()
            return out, False
        m = _JAVAC.match(line)
        if m:
            d = make("javac", norm_sev(m["sev"]), m["msg"], no, file=m["file"], line=m["line"], raw=line)
            self.last = d
            self.src_line = ""
            return [d], True
        if self.last is not None:
            if _JAVAC_FOLLOW.match(line):
                self.last.message += " | " + line.strip()
                return [], True
            if re.match(r"^\s*\^\s*$", line) and self.src_line:
                self.last.column = line.index("^") + 1
                return [], True
            if line.startswith("    ") and not self.src_line:
                self.src_line = line
                return [], True
            self.last, self.src_line = None, ""
        m = _JEXC.match(line)
        if m:
            self.pending = make("JVM", "ERROR", f"{m['exc']}: {m['msg']}" if m["msg"] else m["exc"], no, kind="runtime", raw=line)
            return [], True
        return NO

    def finish(self):
        return self._flush()


# ---------------------------------------------------------------- Kotlin
_KT_NEW = re.compile(r"^(?P<sev>[ew]): (?:file://)?(?P<file>.+?\.kts?):(?P<line>\d+):(?P<col>\d+) (?P<msg>.*)$")
_KT_OLD = re.compile(r"^(?P<sev>[ew]): (?:file://)?(?P<file>.+?\.kts?): \((?P<line>\d+), (?P<col>\d+)\): (?P<msg>.*)$")
_KT_NOLOC = re.compile(r"^(?P<sev>[ew]): (?P<msg>\S.*)$")


class KotlinParser(TextParser):
    name = "kotlin"

    def feed(self, no, line):
        m = _KT_NEW.match(line) or _KT_OLD.match(line)
        if m:
            return [make("kotlinc", norm_sev(m["sev"]), m["msg"], no, file=m["file"], line=m["line"], column=m["col"], raw=line)], True
        m = _KT_NOLOC.match(line)
        if m:
            return [make("kotlinc", norm_sev(m["sev"]), m["msg"], no, kind="build", raw=line)], True
        return NO


# ---------------------------------------------------------------- MSBuild / .NET / TypeScript / MSVC
_MS_A = re.compile(r"^(?:\s*\d+>)?(?P<file>[^()\n]+?)\((?P<line>\d+)(?:,(?P<col>\d+))?(?:,\d+,\d+)?\)\s*:\s*(?P<sev>error|warning)\s+(?P<code>[A-Za-z]+\d+)\s*:\s*(?P<msg>.*?)(?:\s+\[(?P<proj>[^\]]+)\])?\s*$")
_MS_B = re.compile(r"^(?:\s*\d+>)?(?P<file>[^\n]+?)\s*:\s*(?P<sev>error|warning)\s+(?P<code>[A-Za-z]+\d+)\s*:\s*(?P<msg>.*?)(?:\s+\[(?P<proj>[^\]]+)\])?\s*$")
_TS_PRETTY = re.compile(r"^(?P<file>\S+?):(?P<line>\d+):(?P<col>\d+) - (?P<sev>error|warning) (?P<code>TS\d+): (?P<msg>.*)$")
_TOOLS = [("TS", "TypeScript (tsc)"), ("CS", "C# (Roslyn)"), ("FS", "F# compiler"), ("VBC", "VB.NET compiler"),
          ("BC", "VB.NET compiler"), ("NU", "NuGet"), ("MSB", "MSBuild"), ("LNK", "MSVC linker"), ("CA", "Roslyn analyzers"),
          ("IDE", "Roslyn analyzers"), ("C", "MSVC"), ("D", "MSVC"), ("RC", "MSVC")]


def _ms_tool(code: str) -> str:
    up = code.upper()
    for prefix, tool in _TOOLS:
        if up.startswith(prefix) and up[len(prefix):].isdigit():
            return tool
    return "MSBuild/.NET"


class MsbuildParser(TextParser):
    name = "msbuild"

    def feed(self, no, line):
        m = _TS_PRETTY.match(line)
        if m:
            return [make("TypeScript (tsc)", norm_sev(m["sev"]), m["msg"], no, file=m["file"], line=m["line"], column=m["col"], code=m["code"], raw=line)], True
        m = _MS_A.match(line)
        if m:
            return [make(_ms_tool(m["code"]), norm_sev(m["sev"]), m["msg"], no, file=m["file"], line=m["line"], column=m["col"], code=m["code"], raw=line)], True
        m = _MS_B.match(line)
        if m and re.match(r"^[A-Z]{2,4}\d{3,5}$", m["code"], re.I):
            file = m["file"].strip()
            has_path = bool(re.search(r"[./\\]\w+\.\w+$", file))
            return [make(_ms_tool(m["code"]), norm_sev(m["sev"]), m["msg"], no, file=file if has_path else None, code=m["code"],
                         kind="build" if not has_path else "compiler", raw=line)], True
        return NO


# ---------------------------------------------------------------- GCC / Clang / ld (juga Swift, GHC, Zig yang meniru format ini)
_GCC = re.compile(r"^(?P<file>[^\s:()][^:()]*?):(?P<line>\d+):(?:(?P<col>\d+):)?\s+(?P<sev>fatal error|error|warning|note|remark):\s+(?P<msg>.*?)(?:\s+\[(?P<code>-W[\w+=-]+)\])?\s*$", re.I)
_GCC_TOOL = re.compile(r"^(?:clang|gcc|g\+\+|cc|c\+\+|collect2|ld|ar|as|ld\.lld|lld)[\w+.-]*: (?P<sev>fatal error|error|warning): (?P<msg>.*)$", re.I)
_LD_MSG = re.compile(r"(?P<msg>(?:undefined reference to|multiple definition of|cannot find -l)\s*.+)$")
_LD_LOC = re.compile(r"^(?P<file>[^\s:()]+\.\w+):(?:\([^)]*\)|(?P<line>\d+))")
_MAC_LD = re.compile(r"^(?:Undefined symbols for architecture \w+:?|ld: symbol\(s\) not found for architecture \w+)")
_MAKE = re.compile(r"^(?:make(?:\[\d+\])?|gmake): \*\*\* .*[Ee]rror \d+")


class GccParser(TextParser):
    name = "gcc"

    def feed(self, no, line):
        m = _GCC.match(line)
        if m:
            return [make("GCC/Clang-style compiler", norm_sev(m["sev"]), m["msg"], no, file=m["file"], line=m["line"], column=m["col"],
                         code=m["code"], raw=line)], True
        m = _LD_MSG.search(line)
        if m and ("undefined reference" in line or "multiple definition" in line or "cannot find -l" in line):
            loc = _LD_LOC.match(line.lstrip())
            return [make("ld", "ERROR", m["msg"], no, file=loc["file"] if loc else None, line=loc["line"] if loc else None, raw=line)], True
        if _MAC_LD.match(line):
            return [make("ld", "ERROR", line.strip(), no, raw=line, symptom=line.startswith("ld:"))], True
        m = _GCC_TOOL.match(line)
        if m:
            d = make("GCC/Clang-style compiler", norm_sev(m["sev"]), m["msg"], no, kind="build", raw=line)
            if re.search(r"ld returned|linker command failed", m["msg"], re.I):
                d.category = "LINKER_ERROR"
                d.extra["symptom"] = True
            return [d], True
        if _MAKE.match(line):
            return [make("make", "ERROR", line.strip(), no, kind="build", raw=line, symptom=True)], True
        return NO


# ---------------------------------------------------------------- Go
_GO_COMPILE = re.compile(r"^(?P<file>[\w./\\-]+\.go):(?P<line>\d+):(?P<col>\d+):\s+(?P<msg>.*)$")
_GO_FAIL = re.compile(r"^\s*--- FAIL: (?P<name>\S+)")
_GO_TESTLOC = re.compile(r"^\s+(?P<file>[\w./\\-]+\.go):(?P<line>\d+):\s*(?P<msg>.*)$")
_GO_PANIC = re.compile(r"^panic: (?P<msg>.*)$")
_GO_FRAME = re.compile(r"^\s+(?P<file>/?[\w./\\-]+\.go):(?P<line>\d+)")


class GoParser(TextParser):
    name = "go"

    def __init__(self):
        self.test = None
        self.panic = None

    @property
    def busy(self):
        return self.test is not None or self.panic is not None

    def _flush(self) -> list:
        out = [d for d in (self.test, self.panic) if d is not None]
        self.test = self.panic = None
        return out

    def feed(self, no, line):
        if self.panic is not None:
            m = _GO_FRAME.match(line)
            if m and self.panic.file is None:
                self.panic.file, self.panic.line = m["file"], int(m["line"])
                out = [self.panic]
                self.panic = None
                return out, True
            if line.startswith(("goroutine ", "\t", " ")) or not line.strip():
                return [], True
            out = self._flush()
            return out, False
        if self.test is not None:
            m = _GO_TESTLOC.match(line)
            if m:
                if self.test.file is None:
                    self.test.file, self.test.line = m["file"], int(m["line"])
                    self.test.message += f" - {m['msg']}"
                return [], True
            if line.startswith((" ", "\t")):
                return [], True
            out = self._flush()
            m2 = _GO_FAIL.match(line)
            if not m2:
                return out, False
            self.test = make("go test", "ERROR", f"Test gagal: {m2['name']}", no, kind="test", symbol=m2["name"], raw=line)
            return out, True
        m = _GO_FAIL.match(line)
        if m:
            self.test = make("go test", "ERROR", f"Test gagal: {m['name']}", no, kind="test", symbol=m["name"], raw=line)
            return [], True
        m = _GO_PANIC.match(line)
        if m:
            self.panic = make("Go runtime", "ERROR", f"panic: {m['msg']}", no, kind="runtime", raw=line)
            return [], True
        m = _GO_COMPILE.match(line)
        if m:
            return [make("Go compiler", "ERROR", m["msg"], no, file=m["file"], line=m["line"], column=m["col"], raw=line)], True
        return NO

    def finish(self):
        return self._flush()


# ---------------------------------------------------------------- Dart / Flutter
_DART = re.compile(r"^\s*(?P<sev>error|warning|info) • (?P<msg>.+?) • (?P<file>[^\s•]+?):(?P<line>\d+):(?P<col>\d+) • (?P<code>\w+)\s*$")


class DartParser(TextParser):
    name = "dart"

    def feed(self, no, line):
        m = _DART.match(line)
        if m:
            sev = norm_sev(m["sev"])
            return [make("Dart analyzer", sev, m["msg"], no, file=m["file"], line=m["line"], column=m["col"], code=m["code"], raw=line)], True
        return NO


# ---------------------------------------------------------------- sbt / Scala
_SBT = re.compile(r"^\[(?P<sev>error|warn)\]\s+(?P<file>\S+?\.(?:scala|java|sc)):(?P<line>\d+):(?:(?P<col>\d+):)?\s*(?P<msg>.*)$")


class SbtParser(TextParser):
    name = "sbt"

    def feed(self, no, line):
        m = _SBT.match(line)
        if m:
            return [make("sbt/scalac", norm_sev(m["sev"]), m["msg"], no, file=m["file"], line=m["line"], column=m["col"], raw=line)], True
        return NO


# ---------------------------------------------------------------- Generik (cadangan jujur, paling terakhir)
_TS = r"(?:\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?\s+)?"
_G_BRACKET = re.compile(rf"^{_TS}\[(?P<sev>ERROR|FATAL|CRITICAL|SEVERE|WARN|WARNING)\]\s*(?P<msg>\S.*)$", re.I)
_G_UPPER = re.compile(rf"^{_TS}(?P<sev>ERROR|FATAL(?: ERROR)?|CRITICAL|SEVERE|WARN(?:ING)?)(?::|\s-)?\s+(?P<msg>\S.*)$")
_G_LOWER = re.compile(r"^(?P<sev>error|fatal error|warning)(?:\[\w+\])?: (?P<msg>\S.*)$")
_G_MIXED = re.compile(r"^(?P<sev>Error|Warning|Fatal error): (?P<msg>\S.*)$")
_G_EXC = re.compile(r"^(?P<exc>[A-Z]\w*(?:Error|Exception)): (?P<msg>\S.*)$")
_G_NPM = re.compile(r"^npm (?:ERR!|error) code (?P<code>\S+)")
_G_NOISE = re.compile(r"^\s*(?:(?:0|no|zero)\s+(?:errors?|warnings?)\b|errors?\s*[:=]\s*0\b|(?:one|\d+) errors? found|total|count|summary|"
                      r"\d+ errors?$|use .* for more information|for more information|see .* for details)", re.I)


class GenericParser(TextParser):
    name = "generic"

    def feed(self, no, line):
        if not line or line[0] in "#/*>" or line[0].isspace():
            return NO
        m = _G_NPM.match(line)
        if m:
            return [make("npm", "ERROR", f"npm error code {m['code']}", no, kind="build", raw=line)], True
        for rx in (_G_BRACKET, _G_UPPER, _G_LOWER, _G_MIXED):
            m = rx.match(line)
            if m:
                msg = m["msg"].strip()
                if _G_NOISE.match(msg) or msg.endswith("?"):
                    return NO
                return [make("Generic log pattern", norm_sev(m["sev"]), msg, no, kind="build", raw=line)], True
        m = _G_EXC.match(line)
        if m:
            return [make("Generic log pattern", "ERROR", f"{m['exc']}: {m['msg']}", no, kind="runtime", raw=line)], True
        return NO


# Gerbang cepat: kata yang harus ada di sebuah baris agar parser mana pun *mungkin* cocok. Baris tanpa kata ini
# (mayoritas baris log) dilewati tanpa menjalankan puluhan regex. Tambahkan kata baru di sini bila parser baru dibuat.
# tests/test_gate.py memastikan hasil dengan dan tanpa gerbang identik.
GATE_WORDS = ("error", "warn", "fatal", "critical", "severe", "traceback", 'file "', "fail", "exception", "throwable", "could not",
              "went wrong", "deprecated", ".java:", "undefined", "multiple definition", "cannot find", "not found for arch", "make",
              "panic", "•", "symbol:", "location:", "required:", "found:", "reason:", "npm ", "note", "remark", "-->", ".go:")


def line_may_match(line: str) -> bool:
    """Murah: True bila baris memuat kata yang diperlukan oleh setidaknya satu parser (substring, bukan regex)."""
    if line[:3] in ("e: ", "w: "):
        return True
    low = line.lower()
    for w in GATE_WORDS:
        if w in low:
            return True
    return False


TEXT_PARSERS = [RustParser, PythonParser, GradleParser, MavenParser, JavacParser, KotlinParser, MsbuildParser,
                GccParser, GoParser, DartParser, SbtParser, GenericParser]
