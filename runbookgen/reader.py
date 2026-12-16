"""Pembacaan file log: deteksi encoding dan streaming baris dengan batas panjang baris."""
from __future__ import annotations

from pathlib import Path
from typing import Iterator, Tuple

MAX_LINE = 4000
_CHUNK = 8192


def detect_encoding(head: bytes) -> str:
    if head.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    if head.startswith(b"\xff\xfe") or head.startswith(b"\xfe\xff"):
        return "utf-16"
    if head[:200].count(b"\x00") > 20:
        return "utf-16-le" if head[1:2] == b"\x00" else "utf-16-be"
    try:
        head.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError as exc:
        # potongan multibyte di ujung sampel bukan bukti bukan-UTF8
        if exc.start >= len(head) - 4:
            return "utf-8"
    return "cp1252"


def read_head_tail(path: Path, size: int, head_bytes: int = 65536, tail_bytes: int = 32768) -> Tuple[bytes, bytes]:
    with open(path, "rb") as f:
        head = f.read(head_bytes)
        tail = b""
        if size > head_bytes + tail_bytes:
            f.seek(-tail_bytes, 2)
            tail = f.read(tail_bytes)
    return head, tail


def iter_lines(path: Path, encoding: str) -> Iterator[Tuple[int, str]]:
    """Streaming (nomor_baris, teks). Baris panjang dipotong agar memori terbatas."""
    with open(path, "r", encoding=encoding, errors="replace", newline=None) as f:
        no = 0
        while True:
            chunk = f.readline(_CHUNK)
            if not chunk:
                break
            if not chunk.endswith("\n") and len(chunk) == _CHUNK:
                # baris sangat panjang: buang sisanya sampai newline
                while True:
                    rest = f.readline(_CHUNK)
                    if not rest or rest.endswith("\n"):
                        break
                chunk = chunk[:MAX_LINE] + " …[dipotong]"
            no += 1
            yield no, chunk.rstrip("\n")[:MAX_LINE + 20]
