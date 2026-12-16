"""Perencana urutan kerja: graf dependency, deteksi dan pemutusan siklus, urutan topologis."""
from __future__ import annotations

import heapq
from typing import Iterable

from .models import PRIORITY_RANK, Task


def find_cycle(nodes: Iterable[str], edges: dict[str, set[str]]):
    """Kembalikan satu siklus (daftar node) atau None. Iteratif agar aman untuk graf besar."""
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in nodes}
    for start in list(color):
        if color[start] != WHITE:
            continue
        stack = [(start, iter(sorted(edges.get(start, ()))))]
        path = [start]
        color[start] = GREY
        while stack:
            node, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                color[node] = BLACK
                stack.pop()
                path.pop()
                continue
            if nxt not in color:
                continue
            if color[nxt] == GREY:
                return path[path.index(nxt):] + [nxt]
            if color[nxt] == WHITE:
                color[nxt] = GREY
                path.append(nxt)
                stack.append((nxt, iter(sorted(edges.get(nxt, ())))))
    return None


def break_cycles(edges: dict[str, set[str]]) -> list[dict]:
    """Putuskan siklus dengan membuang satu sisi per siklus. Mengubah `edges` di tempat; kembalikan catatan."""
    broken: list[dict] = []
    nodes = set(edges) | {d for ds in edges.values() for d in ds}
    while True:
        cyc = find_cycle(nodes, edges)
        if not cyc:
            return broken
        a, b = cyc[-2], cyc[-1]
        edges[a].discard(b)
        broken.append({"from": a, "to": b, "cycle": cyc, "reason": "Siklus dependency terdeteksi; sisi ini diputus"})


def build_graph(tasks: list[Task]) -> dict:
    """Graf dari task yang masih perlu dikerjakan. Dependency ke task selesai dianggap terpenuhi."""
    by_id = {t.id: t for t in tasks}
    pending = {t.id for t in tasks if t.status not in ("COMPLETED", "OBSOLETE")}
    edges = {tid: {d for d in by_id[tid].dependencies if d in pending and d != tid} for tid in pending}
    broken = break_cycles(edges)
    indeg = {n: len(ds) for n, ds in edges.items()}
    rev: dict[str, list[str]] = {n: [] for n in edges}
    for n, ds in edges.items():
        for d in ds:
            rev[d].append(n)

    def key(n: str):
        t = by_id[n]
        return (PRIORITY_RANK.get(t.priority, 9), t.tier, t.file or "", t.line or 0, n)

    heap = [(key(n), n) for n, d in indeg.items() if d == 0]
    heapq.heapify(heap)
    order: list[str] = []
    while heap:
        _, n = heapq.heappop(heap)
        order.append(n)
        for m in rev[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, (key(m), m))
    return {
        "nodes": [{"id": t.id, "priority": t.priority, "status": t.status, "category": t.category, "title": t.title[:120]} for t in tasks],
        "edges": [{"task": n, "depends_on": d} for n, ds in sorted(edges.items()) for d in sorted(ds)],
        "order": order,
        "ready": [n for n in order if not edges[n]],
        "broken_edges": broken,
        "has_cycles": bool(broken),
    }
