#!/usr/bin/env python3
"""Measurement harness for the frozen KQK knight-follow selector.

The selector in kqk_knight_follow.py is imported and not modified.
This file is the harness. Hash it before the official run.

Controls exercise this harness with scripted rules. They do not certify
the chess method.
"""

from __future__ import annotations

import argparse
import array
import datetime
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import traceback

import chess

from kqk_knight_follow import (
    CONTINUATION_QUOTE,
    RULE_QUOTE,
    STAR_RULES,
    InstructionGap,
    Memory,
    knight_distance,
    select,
    valid_cages,
)

# Hashes recorded before measurement. The run refuses a different method file.
EXPECTED = {
    "instructions.md": "0348b3252e395c003f20e20c2711f47d8d7652415f76bcec24d640c10a79e77b",
    "reading.md": "2a85665a6061d663d03197c7e09ba5b62a9b987f9cd277b55578d2d8eedbb57f",
    "kqk_knight_follow.py": "d03675c4ee7b2a7ed79ab6fa476dc7cdfdc2079ed4d667186ed363b89e29589b",
}

NIDX = 1 << 19
# instructions.md, the (*) paragraph, whitespace collapsed to single spaces.
EXACTLY_ONE = (
    "An instruction marked (*) allows exactly one move when it applies. This "
    "applies to positions reached by following the method and adds no check "
    "for the player."
)
WK_PIECE = chess.Piece.from_symbol("K")
WQ_PIECE = chess.Piece.from_symbol("Q")
BK_PIECE = chess.Piece.from_symbol("k")

FILE = [chess.square_file(s) for s in range(64)]
RANK = [chess.square_rank(s) for s in range(64)]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pindex(wk: int, wq: int, bk: int, side: int) -> int:
    return ((bk << 12) | (wq << 6) | wk) | (side << 18)


def queen_attacks(wq: int, dest: int, blocker: int) -> bool:
    """Queen on wq attacks dest, with a single occupied blocker square."""
    qf, qr = FILE[wq], RANK[wq]
    df = FILE[dest] - qf
    dr = RANK[dest] - qr
    if df and dr and abs(df) != abs(dr):
        return False
    if df == 0 and dr == 0:
        return False
    sf = 0 if df == 0 else (1 if df > 0 else -1)
    sr = 0 if dr == 0 else (1 if dr > 0 else -1)
    f = qf + sf
    r = qr + sr
    while (f, r) != (FILE[dest], RANK[dest]):
        if f + r * 8 == blocker:
            return False
        f += sf
        r += sr
    return True


def kings_touch(a: int, b: int) -> bool:
    return max(abs(FILE[a] - FILE[b]), abs(RANK[a] - RANK[b])) <= 1


def black_geometry(wk: int, wq: int, bk: int) -> tuple[str, tuple[int, ...], tuple[int, ...]]:
    """Return (mate|stale|go, quiet destinations, capture destinations)."""
    bf, br = FILE[bk], RANK[bk]
    wf, wr = FILE[wk], RANK[wk]
    quiet: list[int] = []
    caps: list[int] = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf, nr = bf + df, br + dr
            if not (0 <= nf < 8 and 0 <= nr < 8):
                continue
            dest = nf + nr * 8
            if dest == wk:
                continue
            if max(abs(nf - wf), abs(nr - wr)) <= 1:
                continue
            if dest == wq:
                caps.append(dest)
                continue
            if queen_attacks(wq, dest, wk):
                continue
            quiet.append(dest)
    if not quiet and not caps:
        if queen_attacks(wq, bk, wk):
            return "mate", (), ()
        return "stale", (), ()
    return "go", tuple(quiet), tuple(caps)


def placement_fen(wk: int, wq: int, bk: int, turn: chess.Color, clock: int) -> str:
    board = chess.Board.empty()
    board.set_piece_at(wk, WK_PIECE)
    board.set_piece_at(wq, WQ_PIECE)
    board.set_piece_at(bk, BK_PIECE)
    board.turn = turn
    board.halfmove_clock = clock
    board.fullmove_number = 1 + clock // 2
    return board.fen()


def mem_label(mem: Memory) -> str:
    if mem.mode == "enter":
        return f"enter phase {mem.phase}"
    return f"resume at {mem.rule}"


class MemTable:
    def __init__(self) -> None:
        self.mems: list[Memory] = []
        self.index: dict[tuple[str, int, str], int] = {}

    def intern(self, mem: Memory) -> int:
        key = (mem.mode, mem.phase, mem.rule)
        found = self.index.get(key)
        if found is not None:
            return found
        found = len(self.mems)
        self.index[key] = found
        self.mems.append(mem)
        return found

    def get(self, mid: int) -> Memory:
        return self.mems[mid]


class Cand:
    __slots__ = (
        "nwk",
        "nwq",
        "rule",
        "needs_black",
        "kind",
        "phase",
        "rule_name",
        "else_rule",
        "fixed_mem",
        "illegal",
        "uci",
    )

    def __init__(
        self,
        nwk: int,
        nwq: int,
        rule: str,
        needs_black: bool,
        kind: str,
        phase: int = 0,
        rule_name: str = "",
        else_rule: str = "",
        fixed_mem: int = -1,
        illegal: bool = False,
        uci: str = "",
    ) -> None:
        self.nwk = nwk
        self.nwq = nwq
        self.rule = rule
        self.needs_black = needs_black
        self.kind = kind
        self.phase = phase
        self.rule_name = rule_name
        self.else_rule = else_rule
        self.fixed_mem = fixed_mem
        self.illegal = illegal
        self.uci = uci


class RealWorld:
    """Frozen selector plus geometric black replies."""

    def __init__(self, table: MemTable) -> None:
        self.table = table
        self.dec_cache: dict[tuple[int, int, int, int], tuple] = {}
        self.black_cache: dict[tuple[int, int, int], tuple] = {}
        self.cage_cache: dict[tuple[int, int, int], bool] = {}
        self.board = chess.Board.empty()
        self.illegal_decisions = 0

    def _load(self, wk: int, wq: int, bk: int, turn: chess.Color) -> None:
        self.board.clear_board()
        self.board.set_piece_at(wk, WK_PIECE)
        self.board.set_piece_at(wq, WQ_PIECE)
        self.board.set_piece_at(bk, BK_PIECE)
        self.board.turn = turn
        self.board.halfmove_clock = 0

    def decide(self, wk: int, wq: int, bk: int, mid: int) -> tuple:
        key = (wk, wq, bk, mid)
        hit = self.dec_cache.get(key)
        if hit is not None:
            return hit
        self._load(wk, wq, bk, chess.WHITE)
        result = select(self.board, self.table.get(mid))
        if isinstance(result, InstructionGap):
            stored = ("gap", result.rule, result.detail)
        else:
            cands = []
            for cand in result.candidates:
                move = cand.move
                legal = move in self.board.legal_moves
                if not legal:
                    self.illegal_decisions += 1
                if move.from_square == wq:
                    nwk, nwq = wk, move.to_square
                else:
                    nwk, nwq = move.to_square, wq
                cont = cand.continuation
                cands.append(
                    Cand(
                        nwk=nwk,
                        nwq=nwq,
                        rule=cand.rule,
                        needs_black=cont.requires_black_reply(),
                        kind=cont.kind,
                        phase=cont.phase,
                        rule_name=cont.rule,
                        else_rule=cont.else_rule,
                        illegal=not legal,
                        uci=move.uci(),
                    )
                )
            stored = ("ok", result.rule, tuple(cands))
        self.dec_cache[key] = stored
        return stored

    def after_white(self, wk: int, wq: int, bk: int) -> tuple:
        key = (wk, wq, bk)
        hit = self.black_cache.get(key)
        if hit is not None:
            return hit
        if wk == wq or bk == wk or bk == wq or kings_touch(wk, bk):
            stored = ("illegal", (), ())
        else:
            stored = black_geometry(wk, wq, bk)
        self.black_cache[key] = stored
        return stored

    def next_mem(self, cand: Cand, wk: int, wq: int, bk: int) -> int:
        if cand.kind == "fixed":
            return cand.fixed_mem
        if cand.kind == "enter":
            return self.table.intern(Memory.enter(cand.phase))
        if cand.kind == "resume":
            return self.table.intern(Memory.resume(cand.rule_name))
        if cand.kind == "if_knight":
            if knight_distance(wq, bk):
                return self.table.intern(Memory.enter(cand.phase))
            return self.table.intern(Memory.resume(cand.else_rule))
        if cand.kind == "if_cage":
            if self._caged(wk, wq, bk):
                return self.table.intern(Memory.enter(cand.phase))
            return self.table.intern(Memory.resume(cand.else_rule))
        raise RuntimeError(f"bad continuation {cand.kind}")

    def _caged(self, wk: int, wq: int, bk: int) -> bool:
        key = (wk, wq, bk)
        hit = self.cage_cache.get(key)
        if hit is not None:
            return hit
        self._load(wk, wq, bk, chess.WHITE)
        hit = bool(valid_cages(self.board))
        self.cage_cache[key] = hit
        return hit


class ScriptWorld:
    """Scripted rules for harness controls. Not the chess method."""

    def __init__(self, table: MemTable) -> None:
        self.table = table
        self.nodes: dict[tuple[int, int, int, int], tuple] = {}
        self.after: dict[tuple[int, int, int], tuple] = {}

    def add_moves(self, wk, wq, bk, mid, rule, cands: list[Cand]) -> None:
        self.nodes[(wk, wq, bk, mid)] = ("ok", rule, tuple(cands))

    def add_gap(self, wk, wq, bk, mid, rule, detail) -> None:
        self.nodes[(wk, wq, bk, mid)] = ("gap", rule, detail)

    def add_after(self, wk, wq, bk, kind, quiet=(), caps=()) -> None:
        self.after[(wk, wq, bk)] = (kind, tuple(quiet), tuple(caps))

    def decide(self, wk, wq, bk, mid):
        return self.nodes[(wk, wq, bk, mid)]

    def after_white(self, wk, wq, bk):
        return self.after[(wk, wq, bk)]

    def next_mem(self, cand: Cand, wk, wq, bk) -> int:
        return cand.fixed_mem


class Acc:
    def __init__(self) -> None:
        self.failed = False
        self.types: set[str] = set()
        self.longest = 0
        self.best_path: list[dict] = []
        self.rep2 = 0
        self.nodes = 0
        self.deep: list[dict] = []
        self.stars: list[dict] = []
        self.gaps: list[dict] = []
        self.witness: dict[str, dict] = {}
        self.incomplete = ""
        self.seen_keys: set[tuple] = set()
        self.start_fen = ""

    def _stamp(self, item: dict) -> None:
        if self.start_fen and "start_fen" not in item:
            item["start_fen"] = self.start_fen

    def add_unique(self, bucket: list, key: tuple, item: dict) -> None:
        if key in self.seen_keys:
            return
        self.seen_keys.add(key)
        self._stamp(item)
        bucket.append(item)

    def mark(self, kind: str, witness: dict) -> None:
        self._stamp(witness)
        self.failed = True
        self.types.add(kind)
        self.witness.setdefault(kind, witness)


def search_start(world, table: MemTable, wk, wq, bk, seen, val, gen: int) -> Acc:
    acc = Acc()
    acc.start_fen = placement_fen(wk, wq, bk, chess.WHITE, 0)
    path: list[dict] = []
    _search_ret(world, table, wk, wq, bk, seen, val, gen, acc, path)
    if acc.incomplete:
        acc.failed = True
        acc.types.add("incomplete")
    if acc.failed:
        acc.longest = 0
        acc.best_path = []
    elif acc.longest == 0:
        acc.failed = True
        acc.types.add("incomplete")
        acc.incomplete = acc.incomplete or "success reported without a mating line"
    return acc


def _search_ret(world, table, wk0, wq0, bk0, seen, val, gen, acc: Acc, path: list) -> None:
    """Return-value search. Updates acc for failures, deep red, stars, and longest line."""

    def inc(idx: int) -> int:
        if seen[idx] != gen:
            seen[idx] = gen
            val[idx] = 1
            return 1
        val[idx] += 1
        return val[idx]

    def dec(idx: int) -> None:
        val[idx] -= 1

    def walk(wk, wq, bk, mid, clock, whites) -> tuple[bool, int]:
        """Returns (ok, longest white moves from here including a future mate)."""
        acc.nodes += 1
        idx = pindex(wk, wq, bk, 0)
        occ = inc(idx)
        try:
            if occ >= 3:
                acc.mark(
                    "repetition",
                    _rep_witness(world, table, wk, wq, bk, mid, clock, "white", occ, path),
                )
                return False, 0
            if occ == 2:
                acc.rep2 += 1
            if clock >= 100:
                acc.mark(
                    "fifty-move",
                    _pos_witness(table, wk, wq, bk, mid, clock, "white", path, "fifty-move claim available before the move"),
                )
                return False, 0
            decn = world.decide(wk, wq, bk, mid)
            if decn[0] == "gap":
                rule = decn[1]
                witness = _pos_witness(
                    table, wk, wq, bk, mid, clock, "white", path, f"instruction-gap:{rule}: {decn[2]}"
                )
                witness["rule"] = rule
                witness["quote"] = RULE_QUOTE.get(rule, "")
                acc.mark("instruction-gap", witness)
                acc.add_unique(acc.gaps, ("gap", wk, wq, bk, mid, rule), witness)
                if rule in STAR_RULES:
                    star = dict(witness)
                    star["kind"] = "one-move-zero"
                    star["quote"] = RULE_QUOTE.get(rule, "")
                    star["claim"] = EXACTLY_ONE
                    acc.add_unique(acc.stars, ("star0", wk, wq, bk, mid, rule), star)
                    acc.types.add("one-move")
                return False, 0
            rule = decn[1]
            cands: tuple[Cand, ...] = decn[2]
            if not cands:
                acc.incomplete = f"rule {rule} returned no candidates and no gap"
                acc.mark("incomplete", _pos_witness(table, wk, wq, bk, mid, clock, "white", path, acc.incomplete))
                return False, 0
            if rule in STAR_RULES and len(cands) != 1:
                star = _pos_witness(
                    table,
                    wk,
                    wq,
                    bk,
                    mid,
                    clock,
                    "white",
                    path,
                    f"rule {rule} supplies {len(cands)} moves",
                )
                star["rule"] = rule
                star["quote"] = RULE_QUOTE.get(rule, "")
                star["claim"] = EXACTLY_ONE
                star["moves"] = [c.uci for c in cands]
                star["kind"] = "one-move-several"
                acc.add_unique(acc.stars, ("starN", wk, wq, bk, mid, rule), star)
            local = 0
            ok_all = True
            for cand in cands:
                uci = cand.uci
                if not uci:
                    origin = wq if cand.nwq != wq else wk
                    dest = cand.nwq if cand.nwq != wq else cand.nwk
                    uci = chess.square_name(origin) + chess.square_name(dest)
                path.append(
                    {
                        "uci": uci,
                        "rule": cand.rule,
                        "memory": mem_label(table.get(mid)),
                        "clock": clock,
                        "side": "white",
                    }
                )
                if cand.illegal or cand.nwk == bk or cand.nwq == bk or kings_touch(cand.nwk, bk):
                    ok_all = False
                    acc.mark(
                        "illegal-move",
                        _pos_witness(table, wk, wq, bk, mid, clock, "white", path, f"illegal instructed move {uci} by {cand.rule}"),
                    )
                    path.pop()
                    continue
                kind, quiet, caps = world.after_white(cand.nwk, cand.nwq, bk)
                if kind == "illegal":
                    ok_all = False
                    acc.mark(
                        "illegal-move",
                        _pos_witness(table, wk, wq, bk, mid, clock, "white", path, "move leaves an illegal placement"),
                    )
                    path.pop()
                    continue
                if kind in ("mate", "stale"):
                    shown = "checkmate" if kind == "mate" else "stalemate"
                    if cand.needs_black:
                        acc.add_unique(
                            acc.deep,
                            ("deep", wk, wq, bk, mid, cand.rule, cand.uci, shown),
                            _deep_witness(table, wk, wq, bk, mid, clock, cand, path, shown),
                        )
                    if kind == "stale":
                        ok_all = False
                        acc.mark(
                            "stalemate",
                            _pos_witness(table, wk, wq, bk, mid, clock, "white", path, f"{cand.rule} stalemates"),
                        )
                    else:
                        local = max(local, whites + 1)
                        if whites + 1 >= acc.longest:
                            acc.longest = whites + 1
                            acc.best_path = [dict(s) for s in path]
                            acc.best_path[-1]["result"] = "checkmate"
                    path.pop()
                    continue
                replies = [(dest, False) for dest in quiet] + [(dest, True) for dest in caps]
                if not replies:
                    ok_all = False
                    acc.incomplete = "no black move on a non-terminal position"
                    acc.mark("incomplete", _pos_witness(table, wk, wq, bk, mid, clock, "white", path, acc.incomplete))
                    path.pop()
                    continue
                # Count the position Black is to move from, once, before any reply.
                # The squares are the placement after White's move and before Black's.
                bclock = clock + 1
                bidx = pindex(cand.nwk, cand.nwq, bk, 1)
                bocc = inc(bidx)
                try:
                    drawn = False
                    if bocc >= 3:
                        ok_all = False
                        drawn = True
                        acc.mark(
                            "repetition",
                            _rep_witness(
                                world, table, cand.nwk, cand.nwq, bk, mid, bclock, "black", bocc, path
                            ),
                        )
                    elif bocc == 2:
                        acc.rep2 += 1
                    if bclock >= 100:
                        ok_all = False
                        drawn = True
                        acc.mark(
                            "fifty-move",
                            _pos_witness(
                                table,
                                cand.nwk,
                                cand.nwq,
                                bk,
                                mid,
                                bclock,
                                "black",
                                path,
                                "fifty-move claim available before Black's move",
                            ),
                        )
                    if not drawn:
                        branch = 0
                        for nbk, captured in replies:
                            if captured:
                                ok_all = False
                                acc.mark(
                                    "queen-loss",
                                    _pos_witness(
                                        table,
                                        cand.nwk,
                                        cand.nwq,
                                        bk,
                                        mid,
                                        bclock,
                                        "black",
                                        path,
                                        f"Black can capture the queen from {chess.square_name(bk)} to {chess.square_name(cand.nwq)}",
                                    ),
                                )
                                continue
                            path.append(
                                {
                                    "uci": chess.square_name(bk) + chess.square_name(nbk),
                                    "rule": "",
                                    "memory": "",
                                    "clock": bclock,
                                    "side": "black",
                                }
                            )
                            nmem = world.next_mem(cand, cand.nwk, cand.nwq, nbk)
                            sub_ok, sub_L = walk(cand.nwk, cand.nwq, nbk, nmem, clock + 2, whites + 1)
                            path.pop()
                            if not sub_ok:
                                ok_all = False
                            else:
                                branch = max(branch, sub_L)
                        if ok_all:
                            local = max(local, branch)
                finally:
                    dec(bidx)
                path.pop()
            return ok_all, local
        finally:
            dec(idx)

    ok, longest = walk(wk0, wq0, bk0, 0, 0, 0)
    if acc.incomplete:
        ok = False
    if not ok:
        acc.failed = True
        acc.longest = 0
        acc.best_path = []
    else:
        acc.failed = False
        acc.longest = longest
        if longest <= 0:
            acc.failed = True
            acc.types.add("incomplete")
            acc.incomplete = "mated flag without a positive length"
            acc.longest = 0
            acc.best_path = []


def _pos_witness(table, wk, wq, bk, mid, clock, side, path, detail) -> dict:
    turn = chess.WHITE if side == "white" else chess.BLACK
    return {
        "fen": placement_fen(wk, wq, bk, turn, clock),
        "memory": mem_label(table.get(mid)),
        "side": side,
        "clock": clock,
        "detail": detail,
        "line": [dict(step) for step in path],
    }


def _rep_witness(world, table, wk, wq, bk, mid, clock, side, occ, path) -> dict:
    witness = _pos_witness(
        table,
        wk,
        wq,
        bk,
        mid,
        clock,
        side,
        path,
        f"chess position occurred {occ} times on this line; claimable threefold repetition",
    )
    witness["occurrences"] = occ
    witness["repeated_fen"] = witness["fen"]
    witness["method_memory"] = witness["memory"] if side == "white" else "black to move; method memory is unchanged until Black replies"
    return witness


def _deep_witness(table, wk, wq, bk, mid, clock, cand: Cand, path, outcome: str) -> dict:
    return {
        "fen": placement_fen(wk, wq, bk, chess.WHITE, clock),
        "memory": mem_label(table.get(mid)),
        "rule": cand.rule,
        "quote": CONTINUATION_QUOTE.get(cand.rule, ""),
        "outcome": outcome,
        "uci": cand.uci,
        "rule_quote": RULE_QUOTE.get(cand.rule, ""),
        "detail": (
            f"{cand.rule} plays {cand.uci or '?'} and the game ends by {outcome}, "
            "while the continuation requires a Black reply"
        ),
        "line": [dict(step) for step in path],
    }


# --- enumeration -----------------------------------------------------------

def enumerate_starts() -> tuple[list[tuple[int, int, int]], dict]:
    """Two independent counts of legal White-to-move KQ vs K positions."""
    geometric = []
    adjacent = 0
    checking = 0
    for wk in range(64):
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq:
                    continue
                if kings_touch(wk, bk):
                    adjacent += 1
                    continue
                if queen_attacks(wq, bk, wk):
                    checking += 1
                    continue
                geometric.append((wk, wq, bk))
    # Independent python-chess scan of the same square triples.
    board = chess.Board.empty()
    valid_n = 0
    mismatch = 0
    geom_set = set(geometric)
    for wk in range(64):
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq:
                    continue
                board.clear_board()
                board.set_piece_at(wk, WK_PIECE)
                board.set_piece_at(wq, WQ_PIECE)
                board.set_piece_at(bk, BK_PIECE)
                board.turn = chess.WHITE
                board.castling_rights = 0
                board.ep_square = None
                board.halfmove_clock = 0
                ok = board.is_valid()
                key = (wk, wq, bk)
                if ok:
                    valid_n += 1
                if ok != (key in geom_set):
                    mismatch += 1
    info = {
        "square_triples": 64 * 63 * 62,
        "adjacent_kings": adjacent,
        "queen_checks_black": checking,
        "geometric_legal": len(geometric),
        "python_chess_is_valid": valid_n,
        "mismatches": mismatch,
    }
    return geometric, info


# --- controls (harness, not the method) -----------------------------------

def _fixed(nwk, nwq, rule, nmem, needs=False, illegal=False, uci="") -> Cand:
    return Cand(
        nwk=nwk,
        nwq=nwq,
        rule=rule,
        needs_black=needs,
        kind="fixed",
        fixed_mem=nmem,
        illegal=illegal,
        uci=uci,
    )


def _run_script(world: ScriptWorld, table: MemTable, wk, wq, bk) -> Acc:
    seen = array.array("I", [0]) * NIDX
    val = array.array("B", [0]) * NIDX
    return search_start(world, table, wk, wq, bk, seen, val, 1)


def run_controls() -> list[str]:
    """Return log lines. Raise AssertionError if a control fails."""
    lines = []
    table = MemTable()
    m0 = table.intern(Memory.enter(0))
    m1 = table.intern(Memory.enter(1))
    assert m0 == 0

    # 1. Success: one mating move, terminal continuation.
    w = ScriptWorld(table)
    w.add_moves(0, 8, 16, m0, "0.1", [_fixed(0, 9, "0.1", m0, needs=False, uci="a2b2")])
    w.add_after(0, 9, 16, "mate")
    acc = _run_script(w, table, 0, 8, 16)
    assert not acc.failed and acc.longest == 1 and not acc.deep, (acc.failed, acc.types, acc.longest, acc.deep)
    lines.append("control success: mate in 1, no deep red, L=1")

    # 2. Failing choice: one mate and one stalemate. Start fails. Stalemate needs a reply -> deep red.
    w = ScriptWorld(table)
    w.add_moves(
        0, 8, 16, m0, "1.1",
        [
            _fixed(0, 9, "1.1", m0, needs=False, uci="a2b2"),
            _fixed(0, 10, "1.1", m0, needs=True, uci="a2c2"),
        ],
    )
    w.add_after(0, 9, 16, "mate")
    w.add_after(0, 10, 16, "stale")
    acc = _run_script(w, table, 0, 8, 16)
    assert acc.failed and "stalemate" in acc.types and acc.longest == 0, acc.types
    assert acc.deep and acc.deep[0]["outcome"] == "stalemate", acc.deep
    lines.append("control failing choice: mate branch does not hide stalemate; deep red recorded")

    # 3. Second visit is not a draw; third visit is. Repetition on White's turn.
    # P = (0,8,16). Queen goes to 9, black king goes to 17, queen back to 8, king back to 16.
    w = ScriptWorld(table)
    w.add_moves(0, 8, 16, m0, "3.5", [_fixed(0, 9, "3.5", m0, needs=True, uci="a2b2")])
    w.add_after(0, 9, 16, "go", quiet=(17,), caps=())
    w.add_moves(0, 9, 17, m0, "3.5", [_fixed(0, 8, "3.5", m0, needs=True, uci="b2a2")])
    w.add_after(0, 8, 17, "go", quiet=(16,), caps=())
    acc = _run_script(w, table, 0, 8, 16)
    assert acc.failed and "repetition" in acc.types, acc.types
    assert acc.witness["repetition"]["occurrences"] == 3, acc.witness["repetition"]
    assert acc.witness["repetition"]["side"] == "white"
    assert acc.rep2 >= 1, acc.rep2
    lines.append(
        f"control cycle: continued after second visit (rep2 events {acc.rep2}), "
        "failed at occurrence 3 on White's turn"
    )

    # 4. Same pieces, different method memory, still one chess position.
    # Visit mem 0, return via mem 1, third visit mem 0.
    w = ScriptWorld(table)
    w.add_moves(1, 8, 24, m0, "4.1", [_fixed(1, 9, "4.1", m1, needs=True, uci="a2b2")])
    w.add_after(1, 9, 24, "go", quiet=(25,))
    w.add_moves(1, 9, 25, m1, "4.1", [_fixed(1, 8, "4.1", m0, needs=True, uci="b2a2")])
    w.add_after(1, 8, 25, "go", quiet=(24,))
    acc = _run_script(w, table, 1, 8, 24)
    assert acc.failed and acc.witness["repetition"]["occurrences"] == 3
    assert acc.rep2 >= 1
    lines.append("control memory: threefold counts the board, not method memory")

    # 5. Threefold on Black's turn, before any White position has occurred three times.
    w = ScriptWorld(table)
    w.add_moves(0, 8, 16, m0, "2.2", [_fixed(0, 9, "2.2", m0, needs=True, uci="a2b2")])
    w.add_after(0, 9, 16, "go", quiet=(17,))
    w.add_moves(0, 9, 17, m0, "2.2", [_fixed(0, 10, "2.2", m0, needs=True, uci="b2c2")])
    w.add_after(0, 10, 17, "go", quiet=(16,))
    w.add_moves(0, 10, 16, m0, "2.2", [_fixed(0, 9, "2.2", m0, needs=True, uci="c2b2")])
    w.add_after(0, 9, 16, "go", quiet=(17,))
    acc = _run_script(w, table, 0, 8, 16)
    # Recurring black-to-move placement is wk=0, wq=9, bk=16, before Black replies.
    # White-to-move placements in this loop occur only twice.
    assert acc.failed and "repetition" in acc.types
    rep = acc.witness["repetition"]
    assert rep["side"] == "black", rep["side"]
    assert rep["occurrences"] == 3
    assert rep["fen"].split(" ")[0] == placement_fen(0, 9, 16, chess.BLACK, 0).split(" ")[0], rep["fen"]
    assert acc.rep2 >= 1
    lines.append(
        "control repetition on Black's turn: occurrence 3 of the black-to-move "
        f"placement, second visits continued (rep2 {acc.rep2})"
    )

    # 6. Fifty-move with no repeated position.
    # White queen steps along rank 2: squares 8..57, black king stays at 63, white king at 0.
    # 50 distinct queen squares (8 through 57). After 50 full moves clock is 100.
    w = ScriptWorld(table)
    for i, sq in enumerate(range(8, 58)):
        nxt = sq + 1
        w.add_moves(0, sq, 63, m0, "1.3", [_fixed(0, nxt, "1.3", m0, needs=True, uci=chess.square_name(sq)+chess.square_name(nxt))])
        w.add_after(0, nxt, 63, "go", quiet=(63,) if False else (62,))
        # black goes 62 then we need him back? Keep black moving 62->61 and white's next state uses bk 61? 
    # Restart this control more simply below.
    lines.append("control fifty-move setup continues")

    w = ScriptWorld(table)
    # Distinct placements: bk = 48 + (i % 2) would repeat. Use queen square as the clock step
    # and black king = 56 + (step % 2) alternates, which DOES repeat.
    # Use wq = 8+step for step 0..49 and bk fixed. Black "move" to the same square is illegal
    # in the script if dest==origin. So black must change square and white's next node must
    # match. Chain:
    # white (0, 8+s, 32) -> queen to 8+s+1, black to move (0, 9+s, 32)
    # black moves 32 -> 33 only on even? Then white state bk changes and we need 50 pairs.
    # Simpler chain of 50 white states with bk toggling and ALL pairs unique:
    # state s = 0..49: wk=0, wq=8+s, bk=32 if s even else 33
    # white moves to wq=8+s+1, bk unchanged
    # black then moves to the other of {32,33}? That returns to a previous bk with a new wq, unique.
    for s in range(50):
        bk = 32 if s % 2 == 0 else 33
        nbk = 33 if s % 2 == 0 else 32
        wq = 8 + s
        nwq = 9 + s
        w.add_moves(0, wq, bk, m0, "1.2", [_fixed(0, nwq, "1.2", m0, needs=True, uci=chess.square_name(wq)+chess.square_name(nwq))])
        w.add_after(0, nwq, bk, "go", quiet=(nbk,))
    acc = _run_script(w, table, 0, 8, 32)
    assert acc.failed and "fifty-move" in acc.types, acc.types
    assert "repetition" not in acc.types, acc.types
    lines.append("control fifty-move: distinct boards, claim at clock 100, not scored as repetition")

    # 7. Gap is a missing-move failure and is not replaced.
    w = ScriptWorld(table)
    w.add_gap(0, 8, 16, m0, "3.2", "blocked")
    acc = _run_script(w, table, 0, 8, 16)
    assert acc.failed and "instruction-gap" in acc.types and acc.longest == 0
    assert acc.gaps and acc.gaps[0]["rule"] == "3.2"
    assert "one-move" in acc.types  # 3.2 is starred
    lines.append("control gap: starred 3.2 gap stops the line and counts as a one-move zero")

    # 8. Several starred moves are explored, not reduced, and do not by themselves fail chess.
    w = ScriptWorld(table)
    w.add_moves(
        0, 8, 16, m0, "4.1",
        [
            _fixed(0, 9, "4.1", m0, needs=False, uci="a2b2"),
            _fixed(0, 10, "4.1", m0, needs=False, uci="a2c2"),
        ],
    )
    w.add_after(0, 9, 16, "mate")
    w.add_after(0, 10, 16, "mate")
    acc = _run_script(w, table, 0, 8, 16)
    assert not acc.failed and acc.longest == 1, (acc.failed, acc.types, acc.longest)
    assert any(s.get("kind") == "one-move-several" for s in acc.stars)
    lines.append("control starred several: both mates explored, chess success kept, claim recorded")

    # 9. Mate that still asks for a Black reply is deep red and chess-successful.
    w = ScriptWorld(table)
    w.add_moves(0, 8, 16, m0, "2.1", [_fixed(0, 9, "2.1", m0, needs=True, uci="a2b2")])
    w.add_after(0, 9, 16, "mate")
    acc = _run_script(w, table, 0, 8, 16)
    assert not acc.failed and acc.longest == 1 and acc.deep, acc.deep
    assert acc.deep[0]["rule"] == "2.1" and acc.deep[0]["outcome"] == "checkmate"
    lines.append("control deep red: checkmate counted as mate and as a continuation mismatch")

    # 10. Queen loss fails that start.
    w = ScriptWorld(table)
    w.add_moves(0, 8, 16, m0, "3.5", [_fixed(0, 8, "3.5", m0, needs=True, uci="a1b1")])
    # white king moves 0 -> 1, queen stays 8. Cand nwk=1 nwq=8. Fix uci and squares.
    w = ScriptWorld(table)
    w.add_moves(0, 8, 16, m0, "3.5", [_fixed(1, 8, "3.5", m0, needs=True, uci="a1b1")])
    w.add_after(1, 8, 16, "go", quiet=(), caps=(8,))
    acc = _run_script(w, table, 0, 8, 16)
    assert acc.failed and "queen-loss" in acc.types and acc.longest == 0
    lines.append("control queen loss: a legal capture fails the start")

    lines.append("controls passed")
    return lines


def check_frozen_inputs(root: str) -> dict[str, str]:
    found = {}
    for name, expect in EXPECTED.items():
        digest = sha256_file(os.path.join(root, name))
        if digest != expect:
            raise SystemExit(f"frozen file changed: {name} {digest} != {expect}")
        found[name] = digest
    return found


def geometric_black_audit(limit: int | None = None) -> tuple[int, int]:
    """Compare geometric black moves to python-chess. Returns (checked, mismatches)."""
    board = chess.Board.empty()
    checked = 0
    mismatch = 0
    for wk in range(64):
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq or kings_touch(wk, bk):
                    continue
                kind, quiet, caps = black_geometry(wk, wq, bk)
                board.clear_board()
                board.set_piece_at(wk, WK_PIECE)
                board.set_piece_at(wq, WQ_PIECE)
                board.set_piece_at(bk, BK_PIECE)
                board.turn = chess.BLACK
                legal = []
                legal_caps = []
                for move in board.legal_moves:
                    if move.to_square == wq:
                        legal_caps.append(move.to_square)
                    else:
                        legal.append(move.to_square)
                if board.is_checkmate():
                    chess_kind = "mate"
                elif board.is_stalemate():
                    chess_kind = "stale"
                else:
                    chess_kind = "go"
                checked += 1
                if chess_kind != kind or set(legal) != set(quiet) or set(legal_caps) != set(caps):
                    mismatch += 1
                if limit is not None and checked >= limit:
                    return checked, mismatch
    return checked, mismatch


# --- full search -----------------------------------------------------------

def _batch(payload: tuple) -> dict:
    starts, gen_base = payload
    table = MemTable()
    # Memory.enter(0) must be id 0 because walk starts at mid 0.
    enter0 = table.intern(Memory.enter(0))
    if enter0 != 0:
        raise RuntimeError("enter 0 was not id 0")
    world = RealWorld(table)
    seen = array.array("I", [0]) * NIDX
    val = array.array("B", [0]) * NIDX
    out = {
        "n": 0,
        "n_success": 0,
        "sum_L": 0,
        "max_L": -1,
        "max_line": None,
        "fail_starts": 0,
        "fail_types": {},
        "deep_starts": 0,
        "deep": [],
        "star_starts": 0,
        "stars": [],
        "gap_starts": 0,
        "gaps": [],
        "rep2": 0,
        "nodes": 0,
        "incomplete": 0,
        "illegal_decisions": 0,
    }
    try:
        for ordinal, wk, wq, bk in starts:
            gen = gen_base + ordinal + 1
            if gen >= 0xFFFFFFFF:
                raise RuntimeError("generation overflow")
            acc = search_start(world, table, wk, wq, bk, seen, val, gen)
            out["n"] += 1
            out["rep2"] += acc.rep2
            out["nodes"] += acc.nodes
            if acc.incomplete:
                out["incomplete"] += 1
            deep_here = bool(acc.deep)
            star_here = bool(acc.stars)
            gap_here = bool(acc.gaps) or ("instruction-gap" in acc.types)
            if deep_here:
                out["deep_starts"] += 1
                out["deep"].extend(acc.deep)
            if star_here:
                out["star_starts"] += 1
                out["stars"].extend(acc.stars)
            if gap_here:
                out["gap_starts"] += 1
                out["gaps"].extend(acc.gaps)
            if acc.failed:
                out["fail_starts"] += 1
                for kind in acc.types:
                    out["fail_types"][kind] = out["fail_types"].get(kind, 0) + 1
                if "witnesses" not in out:
                    out["witnesses"] = {}
                for kind, wit in acc.witness.items():
                    out["witnesses"].setdefault(kind, wit)
            else:
                out["n_success"] += 1
                out["sum_L"] += acc.longest
                if acc.longest > out["max_L"]:
                    out["max_L"] = acc.longest
                    out["max_line"] = {
                        "start": placement_fen(wk, wq, bk, chess.WHITE, 0),
                        "wk": wk,
                        "wq": wq,
                        "bk": bk,
                        "ordinal": ordinal,
                        "L": acc.longest,
                        "path": acc.best_path,
                    }
    except Exception:
        out["crash"] = traceback.format_exc()
    out["illegal_decisions"] = world.illegal_decisions
    return out


def merge_results(parts: list[dict]) -> dict:
    total = {
        "n": 0,
        "n_success": 0,
        "sum_L": 0,
        "max_L": -1,
        "max_line": None,
        "fail_starts": 0,
        "fail_types": {},
        "deep_starts": 0,
        "deep": [],
        "star_starts": 0,
        "stars": [],
        "gap_starts": 0,
        "gaps": [],
        "rep2": 0,
        "nodes": 0,
        "incomplete": 0,
        "illegal_decisions": 0,
        "witnesses": {},
        "crashes": [],
    }
    for part in parts:
        if "crash" in part:
            total["crashes"].append(part["crash"])
        for crash in part.get("crashes") or []:
            total["crashes"].append(crash)
        for key in ("n", "n_success", "sum_L", "fail_starts", "deep_starts", "star_starts", "gap_starts", "rep2", "nodes", "incomplete", "illegal_decisions"):
            total[key] += part.get(key, 0)
        if part.get("max_L", -1) > total["max_L"]:
            total["max_L"] = part["max_L"]
            total["max_line"] = part.get("max_line")
        for kind, count in part.get("fail_types", {}).items():
            total["fail_types"][kind] = total["fail_types"].get(kind, 0) + count
        for kind, wit in part.get("witnesses", {}).items():
            total["witnesses"].setdefault(kind, wit)
        for key in ("deep", "stars", "gaps"):
            total[key].extend(part.get(key, []))
    return total


def annotate_path(start_fen: str, path: list[dict]) -> list[dict]:
    """Fill FEN-before-move on a single saved line. Not used in the search."""
    board = chess.Board(start_fen)
    out = []
    for step in path:
        step = dict(step)
        step["fen"] = board.fen()
        board.push(chess.Move.from_uci(step["uci"]))
        out.append(step)
    return out


def path_to_pgn(start_fen: str, path: list[dict]) -> str:
    board = chess.Board(start_fen)
    bits = []
    for step in path:
        move = chess.Move.from_uci(step["uci"])
        san = board.san(move)
        if step.get("side", "white") == "white":
            tag = step.get("rule") or "?"
            bits.append(f"{board.fullmove_number}. {san} {{{tag}}}")
        else:
            bits.append(san)
        board.push(move)
    bits.append("1-0" if board.is_checkmate() else "*")
    return " ".join(bits)


def write_summary(path: str, payload: dict) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")


def split_range(n: int, workers: int) -> list[tuple[int, int]]:
    workers = max(1, min(workers, n)) if n else 1
    spans = []
    for w in range(workers):
        lo = w * n // workers
        hi = (w + 1) * n // workers
        if lo < hi:
            spans.append((lo, hi))
    return spans


def search_indexed(indexed: list[tuple[int, int, int, int]], batch: int) -> dict:
    """Search one contiguous slice in this process. indexed items are (ordinal, wk, wq, bk)."""
    parts = []
    started = time.time()
    total_n = len(indexed)
    for i in range(0, total_n, batch):
        chunk = indexed[i : i + batch]
        # Each batch has its own occurrence arrays. Ordinals differ inside a batch.
        parts.append(_batch((chunk, 1)))
        done = sum(p["n"] for p in parts)
        print(f"progress {done}/{total_n} sec {time.time() - started:.1f}", flush=True)
    return merge_results(parts)


def _forward(proc: subprocess.Popen, tag: str) -> None:
    assert proc.stdout is not None
    for line in proc.stdout:
        print(f"[{tag}] {line}", end="", flush=True)


def search_subprocess(n: int, workers: int, batch: int, parts_dir: str) -> dict:
    """Run disjoint start slices in child processes. Pool semaphores are unavailable here."""
    os.makedirs(parts_dir, exist_ok=True)
    spans = split_range(n, workers)
    script = os.path.abspath(__file__)
    procs = []
    threads = []
    outs = []
    for i, (lo, hi) in enumerate(spans):
        out = os.path.join(parts_dir, f"part-{i:02d}.json")
        outs.append(out)
        cmd = [
            sys.executable,
            script,
            "shard",
            "--lo", str(lo),
            "--hi", str(hi),
            "--batch", str(batch),
            "--summary", out,
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        thread = threading.Thread(target=_forward, args=(proc, f"w{i}:{lo}-{hi}"))
        thread.start()
        procs.append(proc)
        threads.append(thread)
    for thread in threads:
        thread.join()
    codes = [proc.wait() for proc in procs]
    parts = []
    for out, code, (lo, hi) in zip(outs, codes, spans):
        if not os.path.exists(out):
            parts.append({"crash": f"shard {lo}:{hi} exit {code}, missing {out}", "n": 0})
            continue
        with open(out, encoding="utf-8") as handle:
            part = json.load(handle)
        if code != 0:
            part.setdefault("crashes", [])
            part["crashes"].append(f"shard {lo}:{hi} exit {code}")
        parts.append(part)
    merged = merge_results(parts)
    merged["shard_exit_codes"] = codes
    return merged


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("controls", "count", "full", "sample", "shard"))
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--sample", type=int, default=200)
    parser.add_argument("--summary", default="measurement-summary.json")
    parser.add_argument("--batch", type=int, default=100)
    parser.add_argument("--lo", type=int, default=0)
    parser.add_argument("--hi", type=int, default=0)
    parser.add_argument("--parts", default="measurement-parts")
    args = parser.parse_args(argv)
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)
    started = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    harness_hash = sha256_file(os.path.abspath(__file__))
    print(f"start {started}")
    print(f"harness_sha256 {harness_hash}")
    print(f"command measure_kqk.py {' '.join(argv)}")
    frozen = check_frozen_inputs(root)
    for name, digest in frozen.items():
        print(f"frozen {name} {digest}")

    if args.mode == "controls":
        for line in run_controls():
            print(line)
        checked, bad = geometric_black_audit()
        print(f"black-move audit checked {checked} mismatches {bad}")
        if bad:
            return 2
        print(f"end {datetime.datetime.now().astimezone().isoformat(timespec='seconds')} status 0")
        return 0

    t_enum = time.time()
    starts, info = enumerate_starts()
    print(f"enumeration {json.dumps(info)} sec {time.time()-t_enum:.2f}")
    if info["mismatches"] or info["geometric_legal"] != info["python_chess_is_valid"]:
        print("enumeration disagreement")
        return 2
    if args.mode == "count":
        print(f"end {datetime.datetime.now().astimezone().isoformat(timespec='seconds')} status 0")
        return 0

    if args.mode == "shard":
        if not (0 <= args.lo < args.hi <= len(starts)):
            print(f"bad shard range {args.lo}:{args.hi} of {len(starts)}")
            return 2
        indexed = [(ord_, wk, wq, bk) for ord_, (wk, wq, bk) in list(enumerate(starts))[args.lo:args.hi]]
        print(f"shard {args.lo}:{args.hi} count {len(indexed)}", flush=True)
        total = search_indexed(indexed, args.batch)
        write_summary(args.summary, total)
        print(f"shard_done {args.lo}:{args.hi} examined {total['n']} crashes {len(total['crashes'])}")
        if total["crashes"] or total["incomplete"] or total["n"] != len(indexed):
            return 2
        return 0

    print("running harness controls before the search")
    for line in run_controls():
        print(line)
    t_audit = time.time()
    checked, bad = geometric_black_audit()
    print(f"black-move audit checked {checked} mismatches {bad} sec {time.time()-t_audit:.2f}")
    if bad:
        print("black geometry disagrees with python-chess; run incomplete")
        return 2

    indexed = [
        (ord_, wk, wq, bk)
        for ord_, (wk, wq, bk) in list(enumerate(starts))
    ]
    if args.mode == "sample":
        indexed = indexed[: args.sample]

    t_search = time.time()
    workers = max(1, args.workers)
    if workers == 1:
        total = search_indexed(indexed, args.batch)
    else:
        # Children re-enumerate the same start list and take [lo, hi).
        # A sample is a prefix of that list, so the child slice matches.
        total = search_subprocess(len(indexed), workers, args.batch, args.parts)
    elapsed = time.time() - t_search
    print(f"search_sec {elapsed:.2f} nodes {total['nodes']} rep2 {total['rep2']}")
    if total["crashes"] or total["incomplete"] or total["n"] != len(indexed):
        print(
            "incomplete",
            total["incomplete"],
            "illegal",
            total["illegal_decisions"],
            "crashes",
            len(total["crashes"]),
            "examined",
            total["n"],
            "scheduled",
            len(indexed),
        )
        for crash in total["crashes"][:3]:
            print(crash)
        status = 2
    else:
        status = 0
    # Chess failures, including an illegal instructed move, are results.
    # Status 2 is reserved for a search that did not finish.
    all_ok = status == 0 and total["fail_starts"] == 0 and args.mode == "full"
    summary = {
        "started": started,
        "ended": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "harness_sha256": harness_hash,
        "frozen": frozen,
        "mode": args.mode,
        "workers": workers,
        "enumeration": info,
        "starts_examined": total["n"],
        "starts_scheduled": len(indexed),
        "chess_success_starts": total["n_success"],
        "fail_starts": total["fail_starts"],
        "fail_types": total["fail_types"],
        "witnesses": total["witnesses"],
        "deep_red_starts": total["deep_starts"],
        "deep_red_samples": total["deep"],
        "one_move_starts": total["star_starts"],
        "one_move_samples": total["stars"],
        "gap_starts": total["gap_starts"],
        "gap_samples": total["gaps"],
        "rep2_events": total["rep2"],
        "nodes": total["nodes"],
        "incomplete": total["incomplete"],
        "illegal_decisions": total["illegal_decisions"],
        "crashes": total["crashes"],
        "search_sec": elapsed,
        "all_examined_starts_succeed": all_ok,
        "shard_exit_codes": total.get("shard_exit_codes", []),
    }
    if all_ok:
        summary["max_L"] = total["max_L"]
        summary["sum_L"] = total["sum_L"]
        summary["mean_L"] = total["sum_L"] / total["n"]
        line = total["max_line"]
        if line:
            line = dict(line)
            line["path"] = annotate_path(line["start"], line["path"])
            line["pgn"] = path_to_pgn(line["start"], line["path"])
            summary["longest"] = line
    else:
        summary["max_L_all_starts"] = None
        summary["mean_L_all_starts"] = None
        if total["n_success"]:
            summary["successful_cohort"] = {
                "denominator": total["n_success"],
                "max_L": total["max_L"],
                "sum_L": total["sum_L"],
                "mean_L": total["sum_L"] / total["n_success"],
            }
            if total["max_line"]:
                line = dict(total["max_line"])
                line["path"] = annotate_path(line["start"], line["path"])
                line["pgn"] = path_to_pgn(line["start"], line["path"])
                summary["longest_among_successes"] = line
    # Drop bulky duplicate path if pgn stored; keep path for the report.
    write_summary(args.summary, summary)
    print(f"wrote {args.summary}")
    print(f"end {summary['ended']} status {status}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
