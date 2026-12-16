"""Cache hasil parse per hash isi log (menghindari parsing ulang). Opsional dan boleh rusak tanpa dampak."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional


class LogCache:
    def __init__(self, path: Path):
        self.conn: Optional[sqlite3.Connection] = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(str(path))
            self.conn.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, data TEXT)")
        except sqlite3.Error:
            self.conn = None

    def get(self, key: str) -> Optional[dict]:
        if not self.conn:
            return None
        try:
            row = self.conn.execute("SELECT data FROM cache WHERE key=?", (key,)).fetchone()
            return json.loads(row[0]) if row else None
        except (sqlite3.Error, ValueError):
            return None

    def put(self, key: str, data: dict) -> None:
        if not self.conn:
            return
        try:
            self.conn.execute("INSERT OR REPLACE INTO cache(key,data) VALUES(?,?)", (key, json.dumps(data, ensure_ascii=False)))
            self.conn.commit()
        except sqlite3.Error:
            pass

    def close(self) -> None:
        if self.conn:
            self.conn.close()
