#!/usr/bin/env python3
"""Measurement harness v2 for the frozen KRK quarter-board selector.

The selector in krk_quarter.py is called as-is. This file does not choose
among its candidates and does not add a safety filter. Every returned white
move and every legal black reply is an edge.

Identity: harness v2. Hash this file before a measurement run and do not edit
it between that hash and the run it identifies.

v1 used the same selector search. Its repetition pass stored a Python dict on
every node and the operating system killed that process (exit 137) after the
graph had been built. v2 keeps the search and the chess-outcome pass, and it
checks a third visit by ancestor search among the copies of one placement.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
from collections import defaultdict, deque

import chess

from krk_quarter import (
    InstructionGap,
    Memory,
    exit_satisfied,
    phase_of_rule,
    resolve_memory,
    select_white,
    terminal_kind,
)

HARNESS_VERSION = "v2"

# Chess-outcome bits. Categories may overlap.
B_GAP = 1
B_STALE = 2
B_ROOK = 4
B_ILLEGAL = 8
B_MATECLAIM = 16
B_CYCLE = 32
B_FIFTY = 64
B_THREE = 128
B_OTHER = 256

FAIL_NAME = {
    B_GAP: "instruction-gap",
    B_STALE: "stalemate",
    B_ROOK: "loss of the rook",
    B_ILLEGAL: "illegal instructed move",
    B_MATECLAIM: "mate-claim failed",
    B_CYCLE: "non-terminating cycle",
    B_FIFTY: "fifty-move claim",
    B_THREE: "threefold-repetition claim",
    B_OTHER: "other terminal",
}

# Instruction flags. These do not by themselves erase a chess mate.
F_DEEP = 1
F_STAR = 2
F_EXIT = 4

# Child id < 0 is a terminal on a white edge.
T_MATE = -1
T_STALE = -2
T_ROOK = -3
T_ILLEGAL = -4
T_MATECLAIM = -5
T_OTHER = -6

STARRED_STEPS = {
    "3.1",
    "3.2/1",
    "3.2/2",
    "3.3",
    "4.R1",
    "4.R2",
    "4.R3",
    "4.R4",
    "4.F1",
    "4.F2",
    "4.F3",
    "4.F4",
    "5.R1",
    "5.R2/1",
    "5.R2/2",
    "5.F1",
    "5.F2/1",
    "5.F2/2",
    "A1",
    "A2",
    "A3",
    "A-immediate",
    "B1",
    "B2",
    "B3",
    "B-immediate",
}

TERM_BIT = {
    T_STALE: B_STALE,
    T_ROOK: B_ROOK,
    T_ILLEGAL: B_ILLEGAL,
    T_MATECLAIM: B_MATECLAIM,
    T_OTHER: B_OTHER,
}


def is_starred(rule: str) -> bool:
    if rule in STARRED_STEPS:
        return True
    if "/" in rule:
        return rule.split("/", 1)[1] in STARRED_STEPS
    return False


def log_factory(path: str):
    handle = open(path, "w", encoding="utf-8", buffering=1)

    def log(msg: str) -> None:
        line = datetime.datetime.now().isoformat(timespec="seconds") + " " + msg
        print(line, flush=True)
        handle.write(line + "\n")

    return log, handle


def geometric_legal(wk: int, wr: int, bk: int) -> bool:
    """White to move, kings not adjacent, black not in check from the rook."""
    if len({wk, wr, bk}) < 3:
        return False
    wf, wrk = wk & 7, wk >> 3
    bf, brk = bk & 7, bk >> 3
    if max(abs(wf - bf), abs(wrk - brk)) <= 1:
        return False
    rf, rr = wr & 7, wr >> 3
    kf, kr = wf, wrk
    if rf != bf and rr != brk:
        return True
    if rf == bf:
        step = 1 if brk > rr else -1
        r = rr + step
        while r != brk:
            if kf == rf and kr == r:
                return True
            r += step
        return False
    step = 1 if bf > rf else -1
    f = rf + step
    while f != bf:
        if kr == rr and kf == f:
            return True
        f += step
    return False


def count_starts() -> dict:
    """Two independent enumerations of legal KRK starts."""
    geo = 0
    chess_ok = 0
    geo_not_chess = 0
    chess_not_geo = 0
    starts: list[tuple[int, int, int]] = []
    board = chess.Board(None)
    wk_piece = chess.Piece(chess.KING, chess.WHITE)
    wr_piece = chess.Piece(chess.ROOK, chess.WHITE)
    bk_piece = chess.Piece(chess.KING, chess.BLACK)
    for wk in range(64):
        if wk % 8 == 0:
            print(f"counting starts, white king index {wk}", flush=True)
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                g = geometric_legal(wk, wr, bk)
                board.clear_board()
                board.set_piece_at(wk, wk_piece)
                board.set_piece_at(wr, wr_piece)
                board.set_piece_at(bk, bk_piece)
                board.turn = chess.WHITE
                board.castling_rights = 0
                board.ep_square = None
                board.halfmove_clock = 0
                board.fullmove_number = 1
                c = board.is_valid() and board.status() == chess.STATUS_VALID
                if g:
                    geo += 1
                if c:
                    chess_ok += 1
                if g and not c:
                    geo_not_chess += 1
                if c and not g:
                    chess_not_geo += 1
                if g and c:
                    starts.append((wk, wr, bk))
    return {
        "geometric": geo,
        "python_chess_valid": chess_ok,
        "geometric_not_valid": geo_not_chess,
        "valid_not_geometric": chess_not_geo,
        "examined": len(starts),
        "starts": starts,
    }


def fen_of(side: int, wk: int, wr: int, bk: int) -> str:
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    board.turn = chess.WHITE if side == 0 else chess.BLACK
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board.fen()


class Graph:
    """Alternating white/black nodes. A white node is a method decision."""

    def __init__(self) -> None:
        self.rep: list[tuple[int, int, int, int]] = []
        self.mem: list[str] = []
        self.is_white: list[bool] = []
        # edges[u][i] = (child, uci, rule, quote, deep, exit_msg)
        # child >= 0 is a node. child < 0 is a terminal code.
        self.edges: list[list[tuple]] = []
        self.gap: list[tuple | None] = []  # (rule, quote, message)
        self.star: list[tuple | None] = []  # (rule, quote, moves) several moves
        self.star0: list[tuple | None] = []  # starred rule supplied no move
        self.edge_gaps: dict[tuple[int, int], tuple] = {}
        self.starts: list[int] = []
        self.start_set: set[int] = set()
        self.parent: list[int] = []
        self.via: list[tuple | None] = []
        self.index: dict[tuple, int] = {}

    def add_node(self, side: int, wk: int, wr: int, bk: int, mem: str) -> int:
        key = (side, wk, wr, bk, mem)
        found = self.index.get(key)
        if found is not None:
            return found
        nid = len(self.rep)
        self.index[key] = nid
        self.rep.append((side, wk, wr, bk))
        self.mem.append(mem)
        self.is_white.append(side == 0)
        self.edges.append([])
        self.gap.append(None)
        self.star.append(None)
        self.star0.append(None)
        self.parent.append(-1)
        self.via.append(None)
        return nid

    def add_edge(self, src: int, edge: tuple) -> None:
        """edge is (child, uci, rule, quote, deep, exit_msg)."""
        self.edges[src].append(edge)
        child = edge[0]
        if child < 0 or child == src:
            return
        if self.parent[child] >= 0 or child in self.start_set:
            return
        self.parent[child] = src
        self.via[child] = (edge[1], edge[2], edge[3])


def threefold_on_dag(edges: list[list[tuple]], rep: list[tuple], mem: list[str], clean: bytearray, starts: list[int]) -> tuple[bytearray, dict | None]:
    """Starts that have one path visiting the same placement and side three times.

    A visit is a distinct node. The same node twice is a state-graph cycle and
    is excluded here. Copies with different method memories share a repetition
    key. A key with fewer than three copies cannot be a threefold. Three copies
    are a threefold only when one can reach the next and that one can reach the
    third, which is one path in this DAG. Reaching three copies on different
    branches is not.
    """
    n = len(rep)
    indeg = [0] * n
    succ: list[list[int]] = [[] for _ in range(n)]
    rev: list[list[int]] = [[] for _ in range(n)]
    for u in range(n):
        if not clean[u]:
            continue
        for edge in edges[u]:
            child = edge[0]
            if child >= 0 and clean[child]:
                succ[u].append(child)
                rev[child].append(u)
                indeg[child] += 1
    q = deque(i for i in range(n) if clean[i] and indeg[i] == 0)
    topo: list[int] = []
    while q:
        u = q.popleft()
        topo.append(u)
        for v in succ[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(topo) != sum(clean):
        raise RuntimeError("threefold DAG check failed; a cycle remained in the clean graph")
    rank = [0] * n
    for i, u in enumerate(topo):
        rank[u] = i

    groups: dict[tuple, list[int]] = defaultdict(list)
    for i, key in enumerate(rep):
        if clean[i]:
            groups[key].append(i)
    hot_groups = [(key, idxs) for key, idxs in groups.items() if len(idxs) >= 3]
    print(f"threefold hot keys {len(hot_groups)}", flush=True)
    del groups

    seen = [0] * n
    gen = 0
    start_set = set(starts)
    flagged = bytearray(n)
    witness = None

    def reverse_members(src: int, index_of: dict[int, int]) -> list[int]:
        nonlocal gen
        gen += 1
        found: list[int] = []
        dq = deque([src])
        seen[src] = gen
        while dq:
            u = dq.popleft()
            idx = index_of.get(u)
            if idx is not None:
                found.append(idx)
            for p in rev[u]:
                if seen[p] != gen:
                    seen[p] = gen
                    dq.append(p)
        return found

    def mark_start_ancestors(src: int) -> None:
        nonlocal gen
        gen += 1
        dq = deque([src])
        seen[src] = gen
        if src in start_set:
            flagged[src] = 1
        while dq:
            u = dq.popleft()
            for p in rev[u]:
                if seen[p] != gen:
                    seen[p] = gen
                    if p in start_set:
                        flagged[p] = 1
                    dq.append(p)

    def edge_between(u: int, v: int) -> tuple:
        for edge in edges[u]:
            if edge[0] == v:
                return edge
        raise RuntimeError("witness edge missing")

    def forward_path(src: int, dst: int) -> list[int] | None:
        prev = {src: -1}
        dq = deque([src])
        while dq:
            u = dq.popleft()
            if u == dst and u != src:
                break
            for v in succ[u]:
                if v in prev:
                    continue
                prev[v] = u
                if v == dst:
                    dq.clear()
                    break
                dq.append(v)
        if dst not in prev:
            return None
        path = []
        x = dst
        while x != -1:
            path.append(x)
            x = prev[x]
        path.reverse()
        return path

    def prefix_from_start(src: int) -> list[int] | None:
        if src in start_set:
            return [src]
        parent = {src: -1}
        dq = deque([src])
        origin = None
        while dq and origin is None:
            u = dq.popleft()
            for p in rev[u]:
                if p in parent:
                    continue
                parent[p] = u
                if p in start_set:
                    origin = p
                    break
                dq.append(p)
        if origin is None:
            return None
        path = []
        x = origin
        guard = 0
        while x != -1 and guard < n + 1:
            guard += 1
            path.append(x)
            if x == src:
                return path
            x = parent[x]
        return None

    for ki, (key, idxs) in enumerate(hot_groups):
        if ki % 2000 == 0:
            print(f"threefold keys {ki}/{len(hot_groups)}", flush=True)
        targets = sorted(idxs, key=lambda node: rank[node])
        index_of = {node: i for i, node in enumerate(targets)}
        m = len(targets)
        reaches = [[False] * m for _ in range(m)]
        for j, src in enumerate(targets):
            for i in reverse_members(src, index_of):
                if i != j:
                    reaches[i][j] = True
        chain = None
        for i in range(m):
            for j in range(m):
                if i == j or not reaches[i][j]:
                    continue
                for k in range(m):
                    if k == i or k == j or not reaches[j][k]:
                        continue
                    chain = (i, j, k)
                    break
                if chain is not None:
                    break
            if chain is not None:
                break
        if chain is None:
            continue
        i, j, k = chain
        mark_start_ancestors(targets[i])
        if witness is None:
            witness = _witness_chain(
                rep, mem, edges, key, targets[i], targets[j], targets[k],
                prefix_from_start, forward_path, edge_between,
            )
    print(f"threefold keys done {len(hot_groups)}", flush=True)
    return flagged, witness


def _witness_chain(rep, mem, edges, key, a: int, b: int, c: int, prefix_from_start, forward_path, edge_between) -> dict:
    prefix = prefix_from_start(a)
    leg1 = forward_path(a, b)
    leg2 = forward_path(b, c)
    if not prefix or not leg1 or not leg2:
        return {
            "visits": [list(rep[a]), list(rep[b]), list(rep[c])],
            "path": [],
            "complete": False,
            "error": "chain was marked but the witness path was not rebuilt",
        }
    nodes = prefix + leg1[1:] + leg2[1:]
    moves = []
    for u, v in zip(nodes, nodes[1:]):
        edge = edge_between(u, v)
        moves.append(
            {
                "fen": fen_of(*rep[u]),
                "memory": mem[u],
                "uci": edge[1],
                "rule": edge[2],
                "quote": edge[3],
                "rep": list(rep[u]),
            }
        )
    moves.append(
        {
            "fen": fen_of(*rep[c]),
            "memory": mem[c],
            "uci": None,
            "rule": None,
            "quote": None,
            "rep": list(rep[c]),
            "claim": "third visit of this placement and side",
        }
    )
    visits = [
        {"rep": list(rep[node]), "memory": mem[node], "fen": fen_of(*rep[node])}
        for node in (a, b, c)
    ]
    return {"visits": visits, "path": moves, "complete": True, "key": list(key)}


def analyze(g: Graph) -> dict:
    """Chess outcomes, draw claims, and instruction flags on every branch."""
    n = len(g.rep)
    color = bytearray(n)  # 0 unseen, 1 on stack, 2 done
    fail = [0] * n
    flags = [0] * n
    mx = [-1] * n  # longest mating line in white moves; valid only if fail==0
    arr = [0] * n  # max incoming clock-index of a white node on a suffix path
    best_i = [-1] * n
    arr_i = [-1] * n
    gap_mask = [0] * n
    star_mask = [0] * n
    star0_mask = [0] * n
    deep_mask = [0] * n
    rule_ids: dict[str, int] = {}
    finished = 0

    def rid(rule: str) -> int:
        i = rule_ids.get(rule)
        if i is None:
            i = len(rule_ids)
            rule_ids[rule] = i
        return i

    witnesses: dict[str, dict] = {}
    catalog: dict[str, list] = defaultdict(list)
    path: list[dict] = []

    def note(kind: str, detail: dict) -> None:
        rec = {
            "detail": detail,
            "path": [dict(step) for step in path],
        }
        if kind not in witnesses:
            witnesses[kind] = rec
        if kind.startswith(("deep:", "star:", "star0:", "gap:", "exit:")):
            catalog[kind].append(rec)

    def dfs(u: int) -> None:
        if color[u] == 1:
            fail[u] |= B_CYCLE | B_THREE | B_FIFTY
            note("cycle", {"node": u, "memory": g.mem[u], "fen": fen_of(*g.rep[u])})
            return
        if color[u] == 2:
            return
        color[u] = 1
        local_fail = 0
        local_flags = 0
        gmask = 0
        smask = 0
        zmask = 0
        dmask = 0
        if g.gap[u] is not None:
            rule, quote, message = g.gap[u]
            local_fail |= B_GAP
            bit = rid(rule)
            gmask |= 1 << bit
            if is_starred(rule):
                local_flags |= F_STAR
                zmask |= 1 << bit
                note(
                    "star0:" + rule,
                    {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": rule, "quote": quote, "message": message},
                )
                g.star0[u] = (rule, quote, message)
            note(
                "gap:" + rule,
                {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": rule, "quote": quote, "message": message},
            )
        if g.star[u] is not None:
            rule, quote, moves = g.star[u]
            local_flags |= F_STAR
            smask |= 1 << rid(rule)
            note(
                "star:" + rule,
                {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": rule, "quote": quote, "moves": moves},
            )

        best_len = -1
        best_arr = 0 if g.is_white[u] else 0
        saw = False
        for i, edge in enumerate(g.edges[u]):
            saw = True
            child, uci, rule, quote, deep, exit_msg = edge
            step = {
                "fen": fen_of(*g.rep[u]),
                "memory": g.mem[u],
                "rule": rule,
                "uci": uci,
                "quote": quote,
                "child": child,
            }
            path.append(step)
            if deep:
                local_flags |= F_DEEP
                if rule:
                    dmask |= 1 << rid(rule)
                note(
                    "deep:" + (rule or "?"),
                    {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": rule, "quote": quote, "uci": uci},
                )
            if exit_msg:
                local_flags |= F_EXIT
                note(
                    "exit:" + (rule or "?"),
                    {
                        "fen": fen_of(*g.rep[u]),
                        "memory": g.mem[u],
                        "rule": rule,
                        "quote": quote,
                        "uci": uci,
                        "exit": exit_msg,
                    },
                )
            extra_gap = g.edge_gaps.get((u, i))
            if extra_gap:
                gr, gq, gm = extra_gap
                local_fail |= B_GAP
                gbit = rid(gr)
                gmask |= 1 << gbit
                if is_starred(gr):
                    local_flags |= F_STAR
                    zmask |= 1 << gbit
                    note(
                        "star0:" + gr,
                        {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": gr, "quote": gq, "message": gm, "uci": uci},
                    )
                note(
                    "gap:" + gr,
                    {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": gr, "quote": gq, "message": gm, "uci": uci},
                )
            if child < 0:
                bit = TERM_BIT.get(child, 0)
                if child == T_MATE:
                    if 1 > best_len:
                        best_len = 1
                        best_i[u] = i
                elif bit:
                    local_fail |= bit
                    note(
                        "term:" + FAIL_NAME.get(bit, "terminal"),
                        {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": rule, "uci": uci, "quote": quote},
                    )
            else:
                dfs(child)
                local_fail |= fail[child]
                local_flags |= flags[child]
                gmask |= gap_mask[child]
                smask |= star_mask[child]
                zmask |= star0_mask[child]
                dmask |= deep_mask[child]
                if g.is_white[u]:
                    # Move to a black node, then that node's mate length.
                    if fail[child] == 0 and mx[child] >= 0:
                        length = 1 + mx[child]
                        if length > best_len:
                            best_len = length
                            best_i[u] = i
                    extra = 1 + arr[child]
                    if extra > best_arr:
                        best_arr = extra
                        arr_i[u] = i
                else:
                    if fail[child] == 0 and mx[child] > best_len:
                        best_len = mx[child]
                        best_i[u] = i
                    if arr[child] > best_arr:
                        best_arr = arr[child]
                        arr_i[u] = i
            path.pop()

        if g.is_white[u] and not saw and g.gap[u] is None and not g.edges[u]:
            local_fail |= B_OTHER
            note("empty", {"fen": fen_of(*g.rep[u]), "memory": g.mem[u]})

        # A back-edge during this call may already have set fail[u].
        local_fail |= fail[u]
        fail[u] = local_fail
        flags[u] = local_flags
        gap_mask[u] = gmask
        star_mask[u] = smask
        star0_mask[u] = zmask
        deep_mask[u] = dmask
        arr[u] = best_arr
        nonlocal finished
        finished += 1
        if finished % 50000 == 0:
            print(f"analyze finished {finished} nodes", flush=True)
        if local_fail == 0 and g.is_white[u] and best_len >= 0:
            mx[u] = best_len
        elif local_fail == 0 and not g.is_white[u] and best_len >= 0:
            mx[u] = best_len
        else:
            mx[u] = -1
        color[u] = 2

    for s in g.starts:
        dfs(s)

    clean = bytearray(1 if (fail[i] & B_CYCLE) == 0 else 0 for i in range(n))
    # Cycle nodes and their ancestors are excluded. A cycle already carries B_THREE.
    print(f"analyze dfs done, threefold on {sum(clean)} acyclic nodes", flush=True)
    flagged, three_witness = threefold_on_dag(g.edges, g.rep, g.mem, clean, g.starts)
    if three_witness:
        witnesses["threefold"] = three_witness

    id_rule = {i: r for r, i in rule_ids.items()}

    start_rows = []
    for s in g.starts:
        bits = fail[s]
        if flagged[s]:
            bits |= B_THREE
            fail[s] = bits
        if arr[s] >= 50:
            bits |= B_FIFTY
            fail[s] = bits
            if "fifty" not in witnesses:
                witnesses["fifty"] = {"path": _walk_arr(g, s, arr_i), "arrival": arr[s]}
        start_rows.append(
            {
                "node": s,
                "fen": fen_of(*g.rep[s]),
                "fail": bits,
                "flags": flags[s],
                "max_white": mx[s],
                "arrival": arr[s],
                "gap_rules": [id_rule[i] for i in range(len(id_rule)) if gap_mask[s] & (1 << i)],
                "star_rules": [id_rule[i] for i in range(len(id_rule)) if star_mask[s] & (1 << i)],
                "star0_rules": [id_rule[i] for i in range(len(id_rule)) if star0_mask[s] & (1 << i)],
                "deep_rules": [id_rule[i] for i in range(len(id_rule)) if deep_mask[s] & (1 << i)],
            }
        )

    return {
        "starts": start_rows,
        "witnesses": witnesses,
        "nodes": n,
        "rule_index": id_rule,
        "mx": mx,
        "best_i": best_i,
        "fail": fail,
        "graph": g,
        "catalog": catalog,
    }


def _walk_best(g: Graph, start: int, best_i: list[int]) -> list[dict]:
    """Replay the longest mating line stored by analyze. White nodes only in the output."""
    out = []
    u = start
    guard = 0
    while guard < 10000:
        guard += 1
        if not g.is_white[u]:
            break
        i = best_i[u]
        if i < 0:
            break
        child, uci, rule, quote, _deep, _exit = g.edges[u][i]
        step = {
            "fen": fen_of(*g.rep[u]),
            "memory": g.mem[u],
            "rule": rule,
            "white_uci": uci,
            "quote": quote,
        }
        if child < 0:
            step["black_uci"] = None
            out.append(step)
            break
        # child is black. Its best edge is the black reply.
        bi = best_i[child]
        if bi < 0:
            step["black_uci"] = None
            out.append(step)
            break
        nxt, buci, _r, _q, _d, _e = g.edges[child][bi]
        step["black_uci"] = buci
        out.append(step)
        if nxt < 0:
            break
        u = nxt
    return out


def _walk_arr(g: Graph, start: int, arr_i: list[int]) -> list[dict]:
    out = []
    u = start
    guard = 0
    while guard < 10000 and g.is_white[u]:
        guard += 1
        i = arr_i[u]
        if i < 0:
            out.append({"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": None, "white_uci": None})
            break
        child, uci, rule, quote, _d, _e = g.edges[u][i]
        step = {"fen": fen_of(*g.rep[u]), "memory": g.mem[u], "rule": rule, "white_uci": uci, "quote": quote}
        if child < 0:
            step["black_uci"] = None
            out.append(step)
            break
        bi = arr_i[child]
        if bi < 0:
            step["black_uci"] = None
            out.append(step)
            break
        nxt, buci, *_rest = g.edges[child][bi]
        step["black_uci"] = buci
        out.append(step)
        if nxt < 0:
            break
        u = nxt
    return out


def _threefold_witness(g: Graph, bad: list[int], clean: bytearray) -> dict:
    """A concrete path that arrives at the same placement three times."""
    # Rebuild successor lists for a short BFS. The bad node is the first of the three.
    n = len(g.rep)
    succ: list[list[int]] = [[] for _ in range(n)]
    lab: list[dict[int, tuple]] = [dict() for _ in range(n)]
    for u in range(n):
        if not clean[u]:
            continue
        for child, uci, rule, quote, _d, _e in g.edges[u]:
            if child >= 0 and clean[child]:
                succ[u].append(child)
                lab[u][child] = (uci, rule, quote)
    target_key_nodes: dict[tuple, list[int]] = defaultdict(list)
    for i, key in enumerate(g.rep):
        if clean[i]:
            target_key_nodes[key].append(i)

    def bfs_until(src: int, goal_set: set[int]) -> list[int] | None:
        if src in goal_set and src != src:
            return [src]
        prev = {src: -1}
        q = deque([src])
        hit = None
        while q:
            u = q.popleft()
            for v in succ[u]:
                if v in prev:
                    continue
                prev[v] = u
                if v in goal_set and v != src:
                    hit = v
                    q.clear()
                    break
                q.append(v)
        if hit is None:
            return None
        path = []
        x = hit
        while x != -1:
            path.append(x)
            x = prev[x]
        path.reverse()
        return path

    # Search a bad node that can see two further copies. Use the first that reconstructs.
    for u in bad:
        key = g.rep[u]
        group = set(target_key_nodes[key])
        # mids: other group nodes reachable from u that themselves reach another group node
        first_leg = bfs_until(u, group)
        if not first_leg or len(first_leg) < 2:
            continue
        m = first_leg[-1]
        second = bfs_until(m, group)
        if not second or len(second) < 2:
            continue
        t = second[-1]
        # Prefix from a start to u.
        rev_prev = {u: -1}
        q = deque([u])
        origin = u if u in g.starts else None
        starts = set(g.starts)
        while q and origin is None:
            x = q.popleft()
            for child, *_r in g.edges[x]:
                pass
            # walk predecessors: rebuild on the fly from succ is forward. Reverse scan.
            # Done below once.
            break
        # Reverse BFS.
        rev: list[list[int]] = [[] for _ in range(n)]
        for x in range(n):
            if clean[x]:
                for v in succ[x]:
                    rev[v].append(x)
        prev = {u: -1}
        q = deque([u])
        origin = u if u in starts else None
        while q and origin is None:
            x = q.popleft()
            for p in rev[x]:
                if p in prev:
                    continue
                prev[p] = x
                if p in starts:
                    origin = p
                    q.clear()
                    break
                q.append(p)
        if origin is None:
            continue
        prefix = []
        x = origin
        # prev points toward u
        seenp = set()
        while x != -1 and x not in seenp:
            seenp.add(x)
            prefix.append(x)
            if x == u:
                break
            x = prev[x]
        full = prefix + first_leg[1:] + second[1:]
        moves = []
        for a, b in zip(full, full[1:]):
            uci, rule, quote = lab[a][b]
            moves.append(
                {
                    "fen": fen_of(*g.rep[a]),
                    "memory": g.mem[a],
                    "uci": uci,
                    "rule": rule,
                    "quote": quote,
                    "rep": g.rep[a],
                }
            )
        moves.append(
            {
                "fen": fen_of(*g.rep[t]),
                "memory": g.mem[t],
                "uci": None,
                "rule": None,
                "quote": None,
                "rep": g.rep[t],
                "claim": "third visit of this placement and side",
            }
        )
        return {"visits": [list(g.rep[u]), list(g.rep[m]), list(g.rep[t])], "path": moves}
    return {"error": "bad nodes were marked but no witness path was rebuilt", "bad_count": len(bad)}


def summarize(result: dict) -> dict:
    rows = result["starts"]
    examined = len(rows)
    success = [r for r in rows if r["fail"] == 0]
    by_bit = {}
    for bit, name in FAIL_NAME.items():
        affected = [r for r in rows if r["fail"] & bit]
        rules = sorted({rule for r in affected for rule in r["gap_rules"]}) if bit == B_GAP else []
        by_bit[name] = {
            "starts": len(affected),
            "rules": rules if bit == B_GAP else sorted({rule for r in affected for rule in (
                r["star_rules"] if bit == B_THREE else r["gap_rules"]
            )}),
        }
    # Fix rule lists more carefully below.
    gap_rules = sorted({rule for r in rows if r["fail"] & B_GAP for rule in r["gap_rules"]})
    star_multi_rules = sorted({rule for r in rows if r["flags"] & F_STAR for rule in r["star_rules"]})
    star0_rules = sorted({rule for r in rows if r["flags"] & F_STAR for rule in r.get("star0_rules", [])})
    star_rules = sorted(set(star_multi_rules) | set(star0_rules))
    deep_rules = sorted({rule for r in rows if r["flags"] & F_DEEP for rule in r["deep_rules"]})
    deep_starts = sum(1 for r in rows if r["flags"] & F_DEEP)
    star_starts = sum(1 for r in rows if r["flags"] & F_STAR)
    exit_starts = sum(1 for r in rows if r["flags"] & F_EXIT)
    all_ok = len(success) == examined and examined > 0
    if all_ok:
        lengths = [r["max_white"] for r in success]
        max_l = max(lengths)
        sum_l = sum(lengths)
        mean_l = sum_l / examined
    else:
        max_l = None
        sum_l = None
        mean_l = None
    if success:
        c_lengths = [r["max_white"] for r in success]
        cohort = {
            "denominator": len(success),
            "universe": examined,
            "max_L": max(c_lengths),
            "sum_L": sum(c_lengths),
            "mean_L": sum(c_lengths) / len(success),
        }
    else:
        cohort = None
    fail_types = {}
    for bit, name in FAIL_NAME.items():
        affected = [r for r in rows if r["fail"] & bit]
        entry = {"starts": len(affected)}
        if bit == B_GAP:
            entry["rules"] = gap_rules
        if bit == B_THREE:
            entry["note"] = "Includes state-graph cycles, which repeat a placement, and cycle-free third visits."
        fail_types[name] = entry
    return {
        "examined": examined,
        "success_starts": len(success),
        "all_start_max_L": max_l,
        "all_start_sum_L": sum_l,
        "all_start_mean_L": mean_l,
        "all_start_defined": all_ok,
        "cohort": cohort,
        "failure_types": fail_types,
        "deep_red_starts": deep_starts,
        "deep_red_rules": deep_rules,
        "star_starts": star_starts,
        "star_rules": star_rules,
        "star_multi_rules": star_multi_rules,
        "star0_rules": star0_rules,
        "exit_starts": exit_starts,
        "gap_rules": gap_rules,
        "gap_starts_by_rule": _starts_by(rows, "gap_rules", B_GAP, "fail"),
        "star_starts_by_rule": _starts_by(rows, "star_rules", F_STAR, "flags"),
        "star0_starts_by_rule": _starts_by(rows, "star0_rules", F_STAR, "flags"),
        "deep_starts_by_rule": _starts_by(rows, "deep_rules", F_DEEP, "flags"),
        "nodes": result["nodes"],
    }


def _starts_by(rows: list[dict], field: str, bit: int, which: str) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for row in rows:
        if row[which] & bit:
            for rule in row.get(field, []):
                counts[rule] += 1
    return dict(sorted(counts.items()))


def pgn_of(start_fen: str, line: list[dict]) -> str:
    board = chess.Board(start_fen)
    san_parts = []
    move_no = 1
    for step in line:
        w = step.get("white_uci")
        if not w:
            break
        mv = chess.Move.from_uci(w)
        san = board.san(mv)
        rule = step.get("rule") or "?"
        board.push(mv)
        black = ""
        b = step.get("black_uci")
        if b:
            bm = chess.Move.from_uci(b)
            bsan = board.san(bm)
            board.push(bm)
            black = " " + bsan
        san_parts.append(f"{move_no}. {san} {{{rule}}}{black}")
        move_no += 1
    return " ".join(san_parts)


def build_controls() -> None:
    """Harness checks. These graphs are not method positions."""
    # Success: one mate. L=1.
    g = Graph()
    s = g.add_node(0, 0, 1, 2, "start")
    g.starts.append(s)
    g.edges[s].append((T_MATE, "a1a2", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    row = r["starts"][0]
    assert row["fail"] == 0, row
    assert row["max_white"] == 1
    assert row["flags"] == 0

    # Failing choice: mate and stalemate. Must fail the start.
    g = Graph()
    s = g.add_node(0, 0, 1, 3, "start")
    g.starts.append(s)
    g.edges[s].append((T_MATE, "a1a2", "mate-rule", "That is mate.", False, None))
    g.edges[s].append((T_STALE, "a1a3", "bad-rule", "Then after any Black move, continue.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] & B_STALE

    # Two starts: one success, one failing choice. Failure is not hidden.
    g = Graph()
    ok = g.add_node(0, 0, 1, 4, "ok")
    bad = g.add_node(0, 0, 1, 5, "bad")
    g.starts.extend([ok, bad])
    g.edges[ok].append((T_MATE, "a1a2", "mate-rule", "That is mate.", False, None))
    g.edges[bad].append((T_MATE, "a1a2", "mate-rule", "That is mate.", False, None))
    g.edges[bad].append((T_STALE, "a1a3", "bad-rule", "continue", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] == 0 and r["starts"][0]["max_white"] == 1
    assert r["starts"][1]["fail"] & B_STALE
    summary = summarize(r)
    assert summary["all_start_defined"] is False
    assert summary["cohort"]["denominator"] == 1
    assert summary["cohort"]["max_L"] == 1

    # Cycle of two distinct method states, same placement: non-termination.
    g = Graph()
    a = g.add_node(0, 1, 2, 3, "mem-A")
    b = g.add_node(0, 1, 2, 3, "mem-B")
    g.starts.append(a)
    g.edges[a].append((b, "a2a3", "loop", "continue", False, None))
    g.edges[b].append((a, "a3a2", "loop", "continue", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] & B_CYCLE
    assert r["starts"][0]["fail"] & B_THREE
    assert r["starts"][0]["fail"] & B_FIFTY

    # Second visit is not a draw. Two white nodes, same placement, different memory, then mate.
    g = Graph()
    w0 = g.add_node(0, 4, 5, 6, "m0")
    b0 = g.add_node(1, 4, 5, 7, "m0b")
    w1 = g.add_node(0, 4, 5, 6, "m1")
    g.starts.append(w0)
    g.edges[w0].append((b0, "h1h2", "R", "q", False, None))
    g.edges[b0].append((w1, "e8e7", None, None, False, None))
    g.edges[w1].append((T_MATE, "h2h8", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] == 0, r["starts"][0]
    assert r["starts"][0]["max_white"] == 2

    # Third white visit, distinct memories, no state cycle. Draw.
    g = Graph()
    nodes_w = []
    prev_b = None
    first = None
    for i in range(3):
        w = g.add_node(0, 8, 9, 10, f"mw{i}")
        nodes_w.append(w)
        if first is None:
            first = w
            g.starts.append(w)
        else:
            g.edges[prev_b].append((w, f"b{i}", None, None, False, None))
        if i < 2:
            b = g.add_node(1, 8, 9, 11, f"mb{i}")
            g.edges[w].append((b, f"w{i}", "R", "q", False, None))
            prev_b = b
        else:
            g.edges[w].append((T_MATE, "mate", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] & B_THREE, r["starts"][0]
    assert r["witnesses"]["threefold"]["complete"], r["witnesses"].get("threefold")

    # Three black-to-move visits, distinct pending memories. White placements differ.
    g = Graph()
    prev = None
    for i in range(3):
        w = g.add_node(0, 12 + i, 20, 30, f"fw{i}")
        b = g.add_node(1, 15, 16, 17, f"fb{i}")  # same black placement
        if prev is None:
            g.starts.append(w)
        else:
            g.edges[prev].append((w, f"kb{i}", None, None, False, None))
        g.edges[w].append((b, f"rw{i}", "R", "q", False, None))
        prev = b
    # After the third black node, a new white node and mate. Arriving at the third black node is the claim.
    wlast = g.add_node(0, 40, 41, 42, "fend")
    g.edges[prev].append((wlast, "kend", None, None, False, None))
    g.edges[wlast].append((T_MATE, "mend", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] & B_THREE, r["starts"][0]
    assert r["witnesses"]["threefold"]["complete"], r["witnesses"].get("threefold")

    # Three black nodes with one placement but not on one path: not a draw.
    g = Graph()
    root = g.add_node(0, 1, 2, 3, "root")
    g.starts.append(root)
    for i in range(3):
        b = g.add_node(1, 7, 8, 9, f"branch-b{i}")
        w = g.add_node(0, 21 + i, 30, 31, f"branch-w{i}")
        g.edges[root].append((b, f"to{i}", "R", "q", False, None))
        g.edges[b].append((w, f"bk{i}", None, None, False, None))
        g.edges[w].append((T_MATE, f"m{i}", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] == 0, r["starts"][0]
    assert r["starts"][0]["max_white"] == 2

    # Deep red: mate that still demands a black reply. Chess success, flag set.
    g = Graph()
    s = g.add_node(0, 2, 3, 4, "dr")
    g.starts.append(s)
    g.edges[s].append((T_MATE, "a1a8", "1.4", "Then after any Black move, continue with 1.1.", True, "exit no"))
    r = analyze(g)
    assert r["starts"][0]["fail"] == 0
    assert r["starts"][0]["flags"] & F_DEEP
    assert r["starts"][0]["flags"] & F_EXIT

    # Fifty-move index: 51 white nodes in a mate chain => arrival index 50.
    g = Graph()
    whites = []
    for i in range(51):
        wk = i % 60
        whites.append(g.add_node(0, wk, 62, 61, f"L{i}"))
    g.starts.append(whites[0])
    for i in range(50):
        b = g.add_node(1, 60, 59, i % 50, f"LB{i}")
        g.edges[whites[i]].append((b, f"W{i}", "R", "q", False, None))
        g.edges[b].append((whites[i + 1], f"B{i}", None, None, False, None))
    g.edges[whites[50]].append((T_MATE, "M", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] & B_FIFTY, r["starts"][0]
    assert r["starts"][0]["arrival"] >= 50

    # 50 white moves (indices 0..49) mate: clock before the mating move is 49*2 = 98. Not a claim.
    g = Graph()
    whites = []
    for i in range(50):
        whites.append(g.add_node(0, i % 60, 62, 61, f"S{i}"))
    g.starts.append(whites[0])
    for i in range(49):
        b = g.add_node(1, 60, 59, i % 48, f"SB{i}")
        g.edges[whites[i]].append((b, f"W{i}", "R", "q", False, None))
        g.edges[b].append((whites[i + 1], f"B{i}", None, None, False, None))
    g.edges[whites[49]].append((T_MATE, "M", "mate-rule", "That is mate.", False, None))
    r = analyze(g)
    assert r["starts"][0]["fail"] == 0, (r["starts"][0]["fail"], r["starts"][0]["arrival"])
    assert r["starts"][0]["max_white"] == 50
    assert r["starts"][0]["arrival"] == 49

    # Geometry samples against python-chess. Full enumeration is the measurement.
    samples = [
        (chess.A1, chess.A3, chess.A2),  # kings adjacent
        (chess.E1, chess.A8, chess.A1),  # black in check on the a-file
        (chess.A4, chess.A8, chess.A1),  # white king blocks the a-file
        (chess.E4, chess.A1, chess.H8),
    ]
    for wk, wr, bk in samples:
        board = chess.Board(None)
        board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
        board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
        board.turn = chess.WHITE
        board.castling_rights = 0
        board.ep_square = None
        board.halfmove_clock = 0
        board.fullmove_number = 1
        chess_ok = board.is_valid() and board.status() == chess.STATUS_VALID
        assert geometric_legal(wk, wr, bk) == chess_ok, (wk, wr, bk, chess_ok)


class Explorer:
    """Drive the frozen selector. One reused board."""

    def __init__(self, log) -> None:
        self.log = log
        self.g = Graph()
        self.board = chess.Board(None)
        self.wk_p = chess.Piece(chess.KING, chess.WHITE)
        self.wr_p = chess.Piece(chess.ROOK, chess.WHITE)
        self.bk_p = chess.Piece(chess.KING, chess.BLACK)
        self.mem_objs: list[Memory] = []
        self.mem_keys: dict[tuple, int] = {}
        self.mem_show: list[str] = []
        self.quotes: dict[str, str] = {}
        self.selector_calls = 0

    def q(self, text: str | None) -> str | None:
        if text is None:
            return None
        return self.quotes.setdefault(text, text)

    def intern(self, m: Memory) -> int:
        key = (
            m.mode,
            m.phase,
            m.rule,
            m.manoeuvre,
            m.step,
            m.track,
            bool(m.three_move),
            m.invoker,
            m.rook_lock,
            m.king_lock,
            bool(m.phase4),
        )
        found = self.mem_keys.get(key)
        if found is not None:
            return found
        i = len(self.mem_objs)
        self.mem_keys[key] = i
        copy = Memory(
            mode=m.mode,
            phase=m.phase,
            rule=m.rule,
            manoeuvre=m.manoeuvre,
            step=m.step,
            track=m.track,
            three_move=bool(m.three_move),
            invoker=m.invoker,
            rook_lock=m.rook_lock,
            king_lock=m.king_lock,
            phase4=bool(m.phase4),
        )
        self.mem_objs.append(copy)
        self.mem_show.append(copy.show())
        return i

    def place(self, wk: int, wr: int, bk: int, turn: bool) -> None:
        b = self.board
        b.clear_board()
        b.set_piece_at(wk, self.wk_p)
        b.set_piece_at(wr, self.wr_p)
        b.set_piece_at(bk, self.bk_p)
        b.turn = turn
        b.castling_rights = 0
        b.ep_square = None
        b.halfmove_clock = 0
        b.fullmove_number = 1

    def _mem_token(self, mem_id: int) -> str:
        # The id keeps two memories apart when their display strings match.
        return f"{mem_id}:{self.mem_show[mem_id]}"

    def white_node(self, wk: int, wr: int, bk: int, mem_id: int) -> int:
        return self.g.add_node(0, wk, wr, bk, self._mem_token(mem_id))

    def explore_squares(self, starts: list[tuple[int, int, int]]) -> Graph:
        start_mem = self.intern(Memory())
        queue = deque()
        seen: set[int] = set()
        for wk, wr, bk in starts:
            nid = self.white_node(wk, wr, bk, start_mem)
            if nid not in self.g.start_set:
                self.g.starts.append(nid)
                self.g.start_set.add(nid)
            if nid not in seen:
                seen.add(nid)
                queue.append((nid, wk, wr, bk, start_mem))
        expanded = 0
        t0 = time.perf_counter()
        while queue:
            nid, wk, wr, bk, mem_id = queue.popleft()
            self._expand_white(nid, wk, wr, bk, mem_id, queue, seen)
            expanded += 1
            if expanded % 20000 == 0:
                dt = time.perf_counter() - t0
                self.log(
                    f"expanded {expanded} nodes, queue {len(queue)}, "
                    f"selector {self.selector_calls}, {expanded/dt:.0f} nodes/s"
                )
        self.log(
            f"expand done nodes {expanded} graph {len(self.g.rep)} selector {self.selector_calls} "
            f"memories {len(self.mem_objs)} in {time.perf_counter()-t0:.1f}s"
        )
        return self.g

    def _expand_white(self, nid, wk, wr, bk, mem_id, queue, seen) -> None:
        self.place(wk, wr, bk, chess.WHITE)
        self.selector_calls += 1
        # Copy so a selector that mutated its memory argument could not change the interned state.
        dec = select_white(self.board, self.mem_objs[mem_id].copy())
        if dec.gap is not None:
            gap = dec.gap
            self.g.gap[nid] = (gap.rule, self.q(gap.quotation) or "", gap.message)
            return
        cands = dec.candidates
        if not cands:
            self.g.gap[nid] = ("selector-empty", "", "selector returned no move and no gap")
            return
        starred_several = len(cands) > 1 and is_starred(cands[0].rule)
        for finding in dec.findings:
            if finding.kind == "star-multi":
                starred_several = True
        if starred_several:
            moves = [c.uci() for c in cands]
            quote = self.q(cands[0].quotation) or ""
            self.g.star[nid] = (cands[0].rule, quote, ",".join(moves))
        for cand in cands:
            self.place(wk, wr, bk, chess.WHITE)
            move = cand.move
            quote = self.q(cand.quotation)
            if move not in self.board.legal_moves:
                self.g.add_edge(nid, (T_ILLEGAL, move.uci(), cand.rule, quote, False, None))
                continue
            self.board.push(move)
            ended = terminal_kind(self.board)
            acted = phase_of_rule(cand.rule)
            deep = bool(ended is not None and not cand.terminal_authorized)
            exit_msg = None
            if ended is not None and acted is not None:
                ok, why = exit_satisfied(acted, self.board, ended)
                if not ok:
                    exit_msg = why
            twk = self.board.king(chess.WHITE)
            twr = self.board.pieces(chess.ROOK, chess.WHITE)
            tbk = self.board.king(chess.BLACK)
            wr_sq = next(iter(twr)) if twr else None
            if ended == "checkmate":
                # An unauthorized mate is still checkmate. deep stays true.
                if not cand.terminal_authorized:
                    deep = True
                self.g.add_edge(nid, (T_MATE, move.uci(), cand.rule, quote, deep, exit_msg))
            elif ended == "stalemate":
                code = T_MATECLAIM if cand.terminal_authorized else T_STALE
                self.g.add_edge(nid, (code, move.uci(), cand.rule, quote, True, exit_msg))
            elif ended is not None:
                code = T_MATECLAIM if cand.terminal_authorized else T_OTHER
                self.g.add_edge(nid, (code, move.uci(), cand.rule, quote, True, exit_msg))
            elif twk is None or wr_sq is None or tbk is None:
                self.g.add_edge(nid, (T_OTHER, move.uci(), cand.rule, quote, deep, exit_msg))
            else:
                pend = self.intern(cand.continuation)
                bid = self.g.add_node(1, twk, wr_sq, tbk, self._mem_token(pend))
                reply_exit = self._link_black(bid, twk, wr_sq, tbk, pend, cand.rule, queue, seen)
                if exit_msg is None:
                    exit_msg = reply_exit
                self.g.add_edge(nid, (bid, move.uci(), cand.rule, quote, deep, exit_msg))
            # place() clears the move stack. Do not pop: a black reply may have cleared it.

    def _enqueue_white(self, queue, seen, wid, wk, wr, bk, mem_id) -> None:
        if wid not in seen:
            seen.add(wid)
            queue.append((wid, wk, wr, bk, mem_id))

    def _after_black(self, pending: Memory, acted: int | None):
        """Resolve the continuation on the position after Black's move.

        Returns (resolved or None, exit message or None, gap tuple or None).
        """
        try:
            resolved = resolve_memory(self.board, pending)
        except InstructionGap as gap:
            text = f"continuation could not be resolved ({gap.rule}: {gap.message})"
            return None, text, (gap.rule, gap.quotation or "", gap.message)
        if acted is None or resolved.phase is None or resolved.phase == acted:
            return resolved, None, None
        ok, why = exit_satisfied(acted, self.board, terminal_kind(self.board))
        if ok:
            return resolved, None, None
        return resolved, why, None

    def _link_black(self, nid, wk, wr, bk, mem_id, white_rule, queue, seen) -> str | None:
        """Add each legal black reply once. Return an exit-state failure, if any."""
        if self.g.edges[nid] or self.g.gap[nid] is not None:
            return self._exit_after_replies(wk, wr, bk, mem_id, white_rule)
        self.place(wk, wr, bk, chess.BLACK)
        moves = list(self.board.legal_moves)
        if not moves:
            self.g.add_edge(nid, (T_STALE, "none", None, None, True, "black has no move"))
            return "black has no move"
        pending = self.mem_objs[mem_id]
        exit_msg = None
        acted = phase_of_rule(white_rule) if white_rule else None
        for mv in moves:
            self.place(wk, wr, bk, chess.BLACK)
            self.board.push(mv)
            rook_alive = (
                self.board.king(chess.WHITE) is not None
                and bool(self.board.pieces(chess.ROOK, chess.WHITE))
                and self.board.king(chess.BLACK) is not None
            )
            if not rook_alive:
                _resolved, why, gap = self._after_black(pending, acted)
                edge_i = len(self.g.edges[nid])
                self.g.add_edge(nid, (T_ROOK, mv.uci(), None, None, False, why))
                if gap is not None:
                    self.g.edge_gaps[(nid, edge_i)] = gap
                if why and exit_msg is None:
                    exit_msg = why
                continue
            ended = terminal_kind(self.board)
            nwk = self.board.king(chess.WHITE)
            nwr = next(iter(self.board.pieces(chess.ROOK, chess.WHITE)))
            nbk = self.board.king(chess.BLACK)
            resolved, why, gap = self._after_black(pending, acted)
            if why and exit_msg is None:
                exit_msg = why
            if ended is not None:
                code = T_STALE if ended == "stalemate" else T_OTHER
                edge_i = len(self.g.edges[nid])
                self.g.add_edge(nid, (code, mv.uci(), None, None, False, why))
                if gap is not None:
                    self.g.edge_gaps[(nid, edge_i)] = gap
                continue
            if gap is not None or resolved is None:
                # Ongoing position, but the continuation could not be resolved.
                # -7 is not a chess terminal. The edge gap is the missing move.
                edge_i = len(self.g.edges[nid])
                self.g.add_edge(nid, (-7, mv.uci(), None, None, False, why))
                if gap is not None:
                    self.g.edge_gaps[(nid, edge_i)] = gap
                continue
            rid = self.intern(resolved)
            wid = self.white_node(nwk, nwr, nbk, rid)
            self.g.add_edge(nid, (wid, mv.uci(), None, None, False, None))
            self._enqueue_white(queue, seen, wid, nwk, nwr, nbk, rid)
        return exit_msg

    def _exit_after_replies(self, wk, wr, bk, mem_id, white_rule) -> str | None:
        """Black node already linked. Still audit this white rule's exit state."""
        acted = phase_of_rule(white_rule) if white_rule else None
        if acted is None:
            return None
        pending = self.mem_objs[mem_id]
        self.place(wk, wr, bk, chess.BLACK)
        for mv in list(self.board.legal_moves):
            self.place(wk, wr, bk, chess.BLACK)
            self.board.push(mv)
            _resolved, why, _gap = self._after_black(pending, acted)
            if why:
                return why
        return None


def adapter_check(log) -> None:
    """One real selector position: immediate corner mate. Tests the adapter only."""
    exp = Explorer(log)
    # king a3, rook d5, black a1
    wk, wr, bk = chess.parse_square("a3"), chess.parse_square("d5"), chess.parse_square("a1")
    g = exp.explore_squares([(wk, wr, bk)])
    result = analyze(g)
    row = result["starts"][0]
    if row["fail"] != 0 or row["max_white"] != 1:
        raise SystemExit(f"adapter check failed: {row}")
    line = _walk_best(g, row["node"], result["best_i"])
    if not line or line[0]["rule"] != "1.1/A-immediate":
        raise SystemExit(f"adapter line unexpected: {line}")
    log("adapter check mate-in-1 ok " + line[0]["white_uci"])


def run_measurement(log, summary_path: str) -> dict:
    log("counting legal starts")
    counted = count_starts()
    starts = counted.pop("starts")
    log(
        f"starts geometric {counted['geometric']} python-chess {counted['python_chess_valid']} "
        f"mismatch geo_not_chess {counted['geometric_not_valid']} chess_not_geo {counted['valid_not_geometric']}"
    )
    if counted["geometric"] != counted["python_chess_valid"] or counted["geometric_not_valid"] or counted["valid_not_geometric"]:
        raise SystemExit("start enumerations disagree")
    exp = Explorer(log)
    t0 = time.perf_counter()
    g = exp.explore_squares(starts)
    log("analyze")
    result = analyze(g)
    log(f"analyze done in {time.perf_counter()-t0:.1f}s total")
    summary = summarize(result)
    summary["start_count"] = counted
    summary["selector_calls"] = exp.selector_calls
    summary["memories"] = len(exp.mem_objs)
    summary["harness"] = HARNESS_VERSION
    summary["draw_checks"] = {
        "repetition_checked": True,
        "fifty_move_checked": True,
        "repetition": (
            "Repetition key is side to move plus the three squares. "
            "Method memory, halfmove clock and fullmove number are not part of the key. "
            "White-to-move nodes and black-to-move nodes are both counted. "
            "The second arrival of a key is not a draw. "
            "The third arrival on one path, before that side moves, is a claimable threefold draw. "
            "Checkmate positions are terminals and are not nodes, so a mating position is not counted as a later visit. "
            "A state-graph cycle is the same squares and the same memory. It is non-termination, and it is also tagged threefold and fifty-move."
        ),
        "fifty_move": (
            "The halfmove clock starts at 0. A rook capture ends the line as loss of the rook, so the clock never resets on a line that continues. "
            "Before White's k-th move the clock is 2*(k-1). That is at least 100 exactly when k is at least 51, which is white-node index 50. "
            "Black would first face a clock of at least 100 only after that White position. "
            "Reaching index 50 is a fifty-move failure even if the move from there is checkmate, because the side to move can claim the draw first."
        ),
    }
    summary["catalog_counts"] = {key: len(val) for key, val in result["catalog"].items()}
    # Featured line.
    rows = result["starts"]
    failures = [r for r in rows if r["fail"] != 0]
    featured = None
    if failures:
        # Prefer a gap, then deep red is not a fail. Use the first witness.
        wit = result["witnesses"]
        featured = {"kind": "failure", "witness_keys": list(wit.keys())[:12], "witnesses": {}}
        for k in list(wit.keys())[:8]:
            featured["witnesses"][k] = wit[k]
    success = [r for r in rows if r["fail"] == 0]
    longest = None
    if success:
        best = max(success, key=lambda r: r["max_white"])
        line = _walk_best(g, best["node"], result["best_i"])
        longest = {
            "fen": best["fen"],
            "L": best["max_white"],
            "line": line,
            "pgn": pgn_of(best["fen"], line),
        }
    # Drop huge arrays before json.
    payload = {
        "summary": summary,
        "featured_failure": featured,
        "longest_success": {
            "fen": None if longest is None else longest["fen"],
            "L": None if longest is None else longest["L"],
            "pgn": None if longest is None else longest["pgn"],
            "line": None if longest is None else longest["line"],
        },
        "witness_keys": list(result["witnesses"].keys()),
    }
    # Keep every witness, but cap path dumps if enormous.
    payload["witnesses"] = result["witnesses"]
    payload["catalog"] = result["catalog"]
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    log(f"wrote {summary_path}")
    log("SUMMARY " + json.dumps(summary))
    return payload


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls-only", action="store_true")
    parser.add_argument("--log", default="measure-logs/measurement-run.log")
    parser.add_argument("--summary", default="measure-logs/measurement-summary.json")
    args = parser.parse_args(argv)
    log, handle = log_factory(args.log)
    log(f"harness {HARNESS_VERSION} start")
    log("command: " + " ".join(sys.argv))
    try:
        log("controls")
        build_controls()
        log("controls passed")
        adapter_check(log)
        if args.controls_only:
            log("controls-only stop")
            return 0
        run_measurement(log, args.summary)
        log("measurement finished")
        return 0
    except Exception as exc:
        log(f"FAILED {type(exc).__name__}: {exc}")
        raise
    finally:
        handle.close()


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    raise SystemExit(main(sys.argv[1:]))
