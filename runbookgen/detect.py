"""Deteksi project: bahasa, build system, ekosistem. Memakai hasil scan, hanya membaca manifest kecil."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .languages import EXT_LANG, manifest_for
from .scanner import ScanResult


@dataclass
class BuildSystem:
    name: str
    manifest: str
    build_cmd: str
    test_cmd: str


@dataclass
class ProjectInfo:
    name: str
    root: str
    languages: list = field(default_factory=list)      # [{name, files, evidence}]
    build_systems: list = field(default_factory=list)  # [BuildSystem dict]
    notes: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"name": self.name, "root": self.root, "languages": self.languages,
                "build_systems": self.build_systems, "notes": self.notes}

    def primary_commands(self) -> tuple[str, str]:
        if self.build_systems:
            b = self.build_systems[0]
            return b["build_cmd"], b["test_cmd"]
        return "", ""


def _read_small(path: Path, limit: int = 65536) -> str:
    try:
        with open(path, "rb") as f:
            return f.read(limit).decode("utf-8", "replace")
    except OSError:
        return ""


def _refine(name: str, rel: str, root: Path, build_cmd: str, test_cmd: str, notes: list) -> tuple[str, str, str]:
    """Pertajam nama/perintah berdasar isi manifest (Flutter, Poetry, KMP, dsb.)."""
    low = Path(rel).name.lower()
    text = _read_small(root / rel) if low in {"pubspec.yaml", "pyproject.toml", "build.gradle.kts", "build.gradle", "package.json"} else ""
    if low == "pubspec.yaml" and "sdk: flutter" in text:
        return "Flutter", "flutter analyze", "flutter test"
    if low == "pyproject.toml":
        if "[tool.poetry]" in text:
            return "Poetry", "poetry build", "poetry run pytest"
        if "[tool.pdm]" in text:
            return "PDM", "pdm build", "pdm run pytest"
        if "[tool.hatch" in text:
            return "Hatch", "hatch build", "hatch run test"
        if "[tool.uv" in text:
            return "uv", "uv build", "uv run pytest"
        if "setuptools" in text:
            return "setuptools", "python -m build", "python -m pytest"
    if low in {"build.gradle.kts", "build.gradle"} and ("multiplatform" in text):
        notes.append(f"Kotlin Multiplatform terdeteksi dari {rel}")
    if low == "package.json" and "esbuild" in text:
        notes.append(f"esbuild terlihat di dependensi {rel}")
    return name, build_cmd, test_cmd


def detect_project(root: Path, scan: ScanResult) -> ProjectInfo:
    info = ProjectInfo(name=root.name or str(root), root=str(root))
    # bahasa dari ekstensi (dikelompokkan per bahasa)
    per_lang: dict[str, int] = {}
    for ext, n in scan.ext_counts.items():
        lang = EXT_LANG.get(ext)
        if lang:
            per_lang[lang] = per_lang.get(lang, 0) + n
    # penyesuaian yang membutuhkan manifest
    names = {Path(rel).name.lower() for rel, _ in scan.manifests}
    gradle_text = ""
    for rel, name in scan.manifests:
        if name.lower() in ("build.gradle", "build.gradle.kts"):
            gradle_text += _read_small(root / rel)
    if "Kotlin" in per_lang and "multiplatform" in gradle_text:
        per_lang["Kotlin Multiplatform"] = per_lang["Kotlin"]
    if ".h" in scan.ext_counts and "C++" in per_lang and "C" in per_lang and scan.ext_counts.get(".c", 0) == 0:
        per_lang["C"] -= scan.ext_counts[".h"]  # header saja = kemungkinan C++
        if per_lang["C"] <= 0:
            del per_lang["C"]
    if "v.mod" in names:
        per_lang.setdefault("V", 1)
    if "pubspec.yaml" in names:
        for rel, name in scan.manifests:
            if name.lower() == "pubspec.yaml" and "sdk: flutter" in _read_small(root / rel):
                per_lang["Flutter"] = per_lang.get("Dart", 1)
                break
    if per_lang.get("SQL") and any(n in names for n in ("flyway.conf", "liquibase.properties")):
        per_lang["SQL migration projects"] = per_lang["SQL"]
    for lang, n in sorted(per_lang.items(), key=lambda kv: -kv[1]):
        if n > 0:
            info.languages.append({"name": lang, "files": n, "evidence": "ekstensi file + manifest"})
    # build system dari manifest (urut: terdekat ke root dulu)
    seen: set[tuple[str, str]] = set()
    for rel, name in sorted(scan.manifests, key=lambda t: (t[0].count("/"), t[0])):
        hit = manifest_for(name)
        if not hit:
            continue
        bname, bcmd, tcmd = _refine(hit[0], rel, root, hit[1], hit[2], info.notes)
        key = (bname, str(Path(rel).parent))
        if key in seen:
            continue
        seen.add(key)
        info.build_systems.append({"name": bname, "manifest": rel, "build_cmd": bcmd, "test_cmd": tcmd})
    # npm manifest: jangan tampil ganda bila ada lockfile yang lebih spesifik di folder sama
    cleaned, best = [], {}
    for b in info.build_systems:
        folder = str(Path(b["manifest"]).parent)
        best.setdefault(folder, []).append(b)
    for items in best.values():
        specific = [b for b in items if b["name"] in ("pnpm", "Yarn", "Bun")]
        for b in items:
            if b["name"] == "npm" and specific:
                continue
            cleaned.append(b)
    cleaned.sort(key=lambda b: (b["manifest"].count("/"), b["manifest"]))
    info.build_systems = cleaned[:40]
    if len(info.languages) > 1:
        info.notes.append("Project multi-bahasa: " + ", ".join(l["name"] for l in info.languages[:6]))
    if not info.build_systems:
        info.notes.append("Build system tidak terdeteksi dari manifest; perintah verifikasi memakai teks generik.")
    return info
