"""Penyimpanan persisten (SQLite): task, event log append-only, run/checkpoint. Semua tulis lewat salinan + os.replace."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

from .models import Task
from .util import now_iso, stamp

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, seq INTEGER, started_at TEXT, finished_at TEXT, status TEXT, build_status TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, parent_id TEXT, status TEXT, priority TEXT, category TEXT, last_run TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS task_fps (fp TEXT PRIMARY KEY, task_id TEXT);
CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, task_id TEXT, run_id TEXT, change_type TEXT,
  prev_status TEXT, new_status TEXT, reason TEXT, evidence TEXT, actor TEXT);
CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT, 'events bersifat append-only'); END;
CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT, 'events bersifat append-only'); END;
"""


class IntegrityError(RuntimeError):
    pass


class Session:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    # meta
    def get_meta(self, key: str, default=None):
        row = self.conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def set_meta(self, key: str, value) -> None:
        self.conn.execute("INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)", (key, json.dumps(value, ensure_ascii=False)))

    # tasks
    def get_task(self, task_id: str) -> Optional[Task]:
        row = self.conn.execute("SELECT data FROM tasks WHERE id=?", (task_id,)).fetchone()
        return Task.from_dict(json.loads(row[0])) if row else None

    def all_tasks(self) -> list[Task]:
        rows = self.conn.execute("SELECT data FROM tasks ORDER BY id").fetchall()
        return [Task.from_dict(json.loads(r[0])) for r in rows]

    def children(self, parent_id: str) -> list[Task]:
        rows = self.conn.execute("SELECT data FROM tasks WHERE parent_id=? ORDER BY id", (parent_id,)).fetchall()
        return [Task.from_dict(json.loads(r[0])) for r in rows]

    def save_task(self, t: Task) -> None:
        self.conn.execute("INSERT OR REPLACE INTO tasks(id,parent_id,status,priority,category,last_run,data) VALUES(?,?,?,?,?,?,?)",
                          (t.id, t.parent_id, t.status, t.priority, t.category, t.last_run, json.dumps(t.to_dict(), ensure_ascii=False)))

    def fp_map(self) -> dict[str, str]:
        return {r[0]: r[1] for r in self.conn.execute("SELECT fp, task_id FROM task_fps")}

    def add_fp(self, fp: str, task_id: str) -> None:
        self.conn.execute("INSERT OR REPLACE INTO task_fps(fp, task_id) VALUES(?,?)", (fp, task_id))

    def next_task_id(self) -> str:
        n = int(self.get_meta("next_task_seq", 1))
        self.set_meta("next_task_seq", n + 1)
        return f"RB-{n:06d}"

    def next_run_id(self) -> tuple[str, int]:
        n = int(self.get_meta("next_run_seq", 1))
        self.set_meta("next_run_seq", n + 1)
        return f"RUN-{n:06d}", n

    # events (append-only)
    def add_event(self, task_id: str, change_type: str, *, run_id: str = "", prev: str = "", new: str = "", reason: str = "",
                  evidence: str = "", actor: str = "scan") -> None:
        self.conn.execute("INSERT INTO events(ts,task_id,run_id,change_type,prev_status,new_status,reason,evidence,actor) VALUES(?,?,?,?,?,?,?,?,?)",
                          (now_iso(), task_id, run_id, change_type, prev, new, reason, evidence, actor))

    def events(self, task_id: Optional[str] = None, limit: Optional[int] = None) -> list[dict]:
        q, args = "SELECT * FROM events", []
        if task_id:
            q += " WHERE task_id=?"
            args.append(task_id)
        q += " ORDER BY seq" + (" DESC LIMIT ?" if limit else "")
        if limit:
            args.append(limit)
        rows = [dict(r) for r in self.conn.execute(q, args)]
        return list(reversed(rows)) if limit else rows

    # runs
    def save_run(self, run_id: str, seq: int, started: str, finished: str, status: str, build_status: str, data: dict) -> None:
        self.conn.execute("INSERT OR REPLACE INTO runs(id,seq,started_at,finished_at,status,build_status,data) VALUES(?,?,?,?,?,?,?)",
                          (run_id, seq, started, finished, status, build_status, json.dumps(data, ensure_ascii=False)))

    def runs(self) -> list[dict]:
        out = []
        for r in self.conn.execute("SELECT * FROM runs ORDER BY seq"):
            d = dict(r)
            d["data"] = json.loads(d["data"] or "{}")
            out.append(d)
        return out

    def validate(self) -> list[str]:
        """Kembalikan daftar masalah integritas (kosong bila sehat)."""
        problems: list[str] = []
        if self.conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            problems.append("PRAGMA integrity_check gagal")
        ids = {r[0] for r in self.conn.execute("SELECT id FROM tasks")}
        for tid, pid in self.conn.execute("SELECT id, parent_id FROM tasks WHERE parent_id IS NOT NULL"):
            if pid not in ids:
                problems.append(f"{tid}: parent {pid} tidak ada")
            elif not tid.startswith(pid + "."):
                problems.append(f"{tid}: ID tidak konsisten dengan parent {pid}")
        for (tid,) in self.conn.execute("SELECT DISTINCT task_id FROM events"):
            if tid not in ids:
                problems.append(f"event merujuk task yang hilang: {tid}")
        for fp, tid in self.conn.execute("SELECT fp, task_id FROM task_fps"):
            if tid not in ids:
                problems.append(f"fingerprint {fp} merujuk task yang hilang: {tid}")
        hwm = int(self.get_meta("task_high_water", 0))
        if len(ids) < hwm:
            problems.append(f"jumlah task ({len(ids)}) lebih kecil dari catatan sebelumnya ({hwm}): task hilang")
        else:
            self.set_meta("task_high_water", len(ids))
        edges = {t.id: set(t.dependencies) for t in self.all_tasks()}
        from .planner import find_cycle
        if find_cycle(set(edges), edges):
            problems.append("circular dependency terdeteksi pada task tersimpan")
        return problems


class Store:
    def __init__(self, out_dir: Path, max_backups: int = 10):
        self.out = out_dir
        self.path = out_dir / "runbook.db"
        self.backup_dir = out_dir / "backups"
        self.max_backups = max_backups

    def exists(self) -> bool:
        return self.path.is_file()

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Terapkan perubahan pada salinan sementara, validasi, backup, lalu ganti atomik."""
        self.out.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        if tmp.exists():
            tmp.unlink()
        if self.path.exists():
            shutil.copy2(self.path, tmp)
        conn = sqlite3.connect(str(tmp))
        conn.row_factory = sqlite3.Row
        conn.executescript(SCHEMA)
        sess = Session(conn)
        try:
            yield sess
            conn.commit()
            problems = sess.validate()
            if problems:
                raise IntegrityError("Validasi database gagal: " + "; ".join(problems[:5]))
            conn.commit()
        except BaseException:
            conn.close()
            tmp.unlink(missing_ok=True)
            raise
        conn.close()
        if self.path.exists():
            self._backup()
        os.replace(tmp, self.path)

    def read(self) -> Optional[sqlite3.Connection]:
        if not self.exists():
            return None
        conn = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def reader(self) -> Iterator[Optional[Session]]:
        conn = self.read()
        try:
            yield Session(conn) if conn else None
        finally:
            if conn:
                conn.close()

    def _backup(self) -> Path:
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        dst = self.backup_dir / f"runbook-{stamp()}.db"
        shutil.copy2(self.path, dst)
        backups = sorted(self.backup_dir.glob("runbook-*.db"))
        for old in backups[: max(0, len(backups) - self.max_backups)]:
            old.unlink(missing_ok=True)
        return dst

    def list_backups(self) -> list[Path]:
        return sorted(self.backup_dir.glob("runbook-*.db")) if self.backup_dir.is_dir() else []

    def restore(self, which: str = "latest") -> Path:
        backups = self.list_backups()
        if not backups:
            raise IntegrityError("Tidak ada backup yang tersedia")
        src = backups[-1] if which == "latest" else Path(which)
        if not src.is_file():
            raise IntegrityError(f"Backup tidak ditemukan: {src}")
        conn = sqlite3.connect(str(src))
        try:
            ok = conn.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            conn.close()
        if ok != "ok":
            raise IntegrityError(f"Backup rusak: {src}")
        if self.path.exists():
            self._backup()
        tmp = self.path.with_name(self.path.name + ".restore")
        shutil.copy2(src, tmp)
        os.replace(tmp, self.path)
        return src
