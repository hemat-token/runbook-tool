"""Tabel bahasa dan build system. Deteksi berbasis manifest + ekstensi (bukan ekstensi saja)."""
from __future__ import annotations

EXT_LANG: dict[str, str] = {
    ".c": "C", ".h": "C", ".cpp": "C++", ".cc": "C++", ".cxx": "C++", ".hpp": "C++", ".hh": "C++", ".hxx": "C++",
    ".m": "Objective-C", ".mm": "Objective-C++", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".cs": "C#", ".fs": "F#", ".fsx": "F#", ".vb": "VB.NET", ".go": "Go", ".rs": "Rust", ".swift": "Swift",
    ".dart": "Dart", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".cts": "TypeScript", ".py": "Python",
    ".php": "PHP", ".rb": "Ruby", ".lua": "Lua", ".pl": "Perl", ".pm": "Perl", ".r": "R", ".jl": "Julia",
    ".scala": "Scala", ".sc": "Scala", ".hs": "Haskell", ".ex": "Elixir", ".exs": "Elixir", ".erl": "Erlang",
    ".hrl": "Erlang", ".clj": "Clojure", ".cljc": "Clojure", ".cljs": "ClojureScript", ".ml": "OCaml", ".mli": "OCaml",
    ".fth": "Forth", ".4th": "Forth", ".forth": "Forth", ".f90": "Fortran", ".f95": "Fortran", ".f03": "Fortran",
    ".f": "Fortran", ".for": "Fortran", ".cob": "COBOL", ".cbl": "COBOL", ".cobol": "COBOL", ".pas": "Pascal",
    ".pp": "Pascal", ".adb": "Ada", ".ads": "Ada", ".zig": "Zig", ".nim": "Nim", ".cr": "Crystal", ".odin": "Odin",
    ".s": "Assembly", ".asm": "Assembly", ".sh": "Shell/Bash", ".bash": "Shell/Bash", ".ps1": "PowerShell",
    ".psm1": "PowerShell", ".sql": "SQL", ".css": "HTML/CSS", ".scss": "HTML/CSS", ".html": "HTML/CSS",
}
# ".v" sengaja tidak ada: ambigu dengan Verilog; dipetakan ke V hanya bila ada v.mod.

# nama file manifest persis -> (build system, perintah build, perintah test)
MANIFEST_NAMES: dict[str, tuple[str, str, str]] = {
    "build.gradle": ("Gradle", "./gradlew build", "./gradlew test"),
    "build.gradle.kts": ("Gradle", "./gradlew build", "./gradlew test"),
    "settings.gradle": ("Gradle", "./gradlew build", "./gradlew test"),
    "settings.gradle.kts": ("Gradle", "./gradlew build", "./gradlew test"),
    "pom.xml": ("Maven", "mvn -B compile", "mvn -B test"),
    "build.xml": ("Ant", "ant", "ant test"),
    "cmakelists.txt": ("CMake", "cmake --build build", "ctest --test-dir build"),
    "makefile": ("Make", "make", "make test"),
    "gnumakefile": ("Make", "make", "make test"),
    "build.ninja": ("Ninja", "ninja", "ninja test"),
    "build.bazel": ("Bazel", "bazel build //...", "bazel test //..."),
    "workspace": ("Bazel", "bazel build //...", "bazel test //..."),
    "module.bazel": ("Bazel", "bazel build //...", "bazel test //..."),
    "meson.build": ("Meson", "meson compile -C build", "meson test -C build"),
    "cargo.toml": ("Cargo", "cargo build", "cargo test"),
    "go.mod": ("Go toolchain", "go build ./...", "go test ./..."),
    "package.swift": ("Swift Package Manager", "swift build", "swift test"),
    "pubspec.yaml": ("Dart CLI", "dart analyze", "dart test"),
    "package.json": ("npm", "npm run build", "npm test"),
    "composer.json": ("Composer", "composer install", "composer test"),
    "rakefile": ("Rake", "bundle exec rake", "bundle exec rake test"),
    "gemfile": ("Bundler", "bundle install", "bundle exec rake test"),
    "mix.exs": ("Mix", "mix compile", "mix test"),
    "rebar.config": ("Rebar3", "rebar3 compile", "rebar3 eunit"),
    "cabal.project": ("Cabal", "cabal build", "cabal test"),
    "stack.yaml": ("Stack", "stack build", "stack test"),
    "dune-project": ("Dune", "dune build", "dune test"),
    "dune": ("Dune", "dune build", "dune test"),
    "pyproject.toml": ("Python (pyproject)", "python -m build", "python -m pytest"),
    "setup.py": ("setuptools", "python -m build", "python -m pytest"),
    "setup.cfg": ("setuptools", "python -m build", "python -m pytest"),
    "tox.ini": ("tox", "tox", "tox"),
    "noxfile.py": ("Nox", "nox", "nox"),
    "poetry.lock": ("Poetry", "poetry build", "poetry run pytest"),
    "pdm.lock": ("PDM", "pdm build", "pdm run pytest"),
    "uv.lock": ("uv", "uv build", "uv run pytest"),
    "build.sbt": ("sbt", "sbt compile", "sbt test"),
    "project.clj": ("Leiningen", "lein compile", "lein test"),
    "deps.edn": ("Clojure CLI", "clojure -M -e nil", "clojure -X:test"),
    "shard.yml": ("Crystal shards", "shards build", "crystal spec"),
    "v.mod": ("V", "v .", "v test ."),
    "build.zig": ("Zig", "zig build", "zig build test"),
    "nim.cfg": ("Nim", "nimble build", "nimble test"),
    "vite.config.js": ("Vite", "npx vite build", "npm test"),
    "vite.config.ts": ("Vite", "npx vite build", "npm test"),
    "webpack.config.js": ("Webpack", "npx webpack", "npm test"),
    "rollup.config.js": ("Rollup", "npx rollup -c", "npm test"),
    "pnpm-lock.yaml": ("pnpm", "pnpm run build", "pnpm test"),
    "yarn.lock": ("Yarn", "yarn build", "yarn test"),
    "bun.lockb": ("Bun", "bun run build", "bun test"),
    "bun.lock": ("Bun", "bun run build", "bun test"),
    "package-lock.json": ("npm", "npm run build", "npm test"),
    "tsconfig.json": ("TypeScript (tsc)", "npx tsc --noEmit", "npm test"),
    "flyway.conf": ("SQL migrations (Flyway)", "flyway validate", "flyway info"),
    "liquibase.properties": ("SQL migrations (Liquibase)", "liquibase validate", "liquibase status"),
}
MANIFEST_SUFFIXES: dict[str, tuple[str, str, str]] = {
    ".sln": ("MSBuild/.NET CLI", "dotnet build", "dotnet test"),
    ".csproj": ("MSBuild/.NET CLI", "dotnet build", "dotnet test"),
    ".fsproj": ("MSBuild/.NET CLI", "dotnet build", "dotnet test"),
    ".vbproj": ("MSBuild/.NET CLI", "dotnet build", "dotnet test"),
    ".xcodeproj": ("Xcode", "xcodebuild build", "xcodebuild test"),
    ".xcworkspace": ("Xcode", "xcodebuild build", "xcodebuild test"),
    ".cabal": ("Cabal", "cabal build", "cabal test"),
    ".opam": ("Dune/opam", "dune build", "dune test"),
}


def manifest_for(name: str):
    low = name.lower()
    hit = MANIFEST_NAMES.get(low)
    if hit:
        return hit
    for suf, info in MANIFEST_SUFFIXES.items():
        if low.endswith(suf):
            return info
    return None
