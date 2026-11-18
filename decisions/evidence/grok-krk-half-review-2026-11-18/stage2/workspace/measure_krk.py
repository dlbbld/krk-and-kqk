#!/usr/bin/env python3
"""Exhaustive measurement of the frozen KRK half-board selector.

The selector in krk_half.py is not modified. This file only enumerates and
audits. Hash this file before the full run; that digest is the harness identity.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import chess

import krk_half as k

ROOT = Path(__file__).resolve().parent
MAX_WHITE = 50  # white move 51 would be played at halfmove clock 100

# Failure bits. Deep-red, star and false claims are separate and may overlap.
GAP = 1
STALE = 2
ROOK = 4
FIFTY = 8
REP = 16
ILLEGAL = 32

STAR_QUOTE = (
    "An instruction marked (*) allows exactly one move when it applies. "
    "This applies to positions reached by following the method and adds no check for the player."
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def pack(wk: int, bk: int, rook: int) -> int:
    return (wk << 12) | (bk << 6) | rook


def unpack(p: int) -> tuple[int, int, int]:
    return (p >> 12) & 63, (p >> 6) & 63, p & 63


def king_adj(a: int, b: int) -> bool:
    df = (a & 7) - (b & 7)
    dr = (a >> 3) - (b >> 3)
    if df < 0:
        df = -df
    if dr < 0:
        dr = -dr
    return df <= 1 and dr <= 1 and a != b


def rook_attacks(rook: int, target: int, blocker: int) -> bool:
    rf, rr = rook & 7, rook >> 3
    tf, tr = target & 7, target >> 3
    if rf != tf and rr != tr:
        return False
    if rook == target:
        return False
    df = (tf > rf) - (tf < rf)
    dr = (tr > rr) - (tr < rr)
    f = rf + df
    r = rr + dr
    while (f, r) != (tf, tr):
        if f + (r << 3) == blocker:
            return False
        f += df
        r += dr
    return True


def black_legal(wk: int, bk: int, rook: int) -> list[int]:
    bf, br = bk & 7, bk >> 3
    out = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf = bf + df
            nr = br + dr
            if nf < 0 or nf > 7 or nr < 0 or nr > 7:
                continue
            dst = nf + (nr << 3)
            if dst == wk or king_adj(dst, wk):
                continue
            if dst != rook and rook_attacks(rook, dst, wk):
                continue
            out.append(dst)
    return out


def in_check(wk: int, bk: int, rook: int) -> bool:
    return king_adj(wk, bk) or rook_attacks(rook, bk, wk)


def fen_of(wk: int, bk: int, rook: int, turn: str = "w", half: int = 0, full: int = 1) -> str:
    chars = ["."] * 64
    chars[wk] = "K"
    chars[bk] = "k"
    chars[rook] = "R"
    rows = []
    for rank in range(7, -1, -1):
        empty = 0
        row = []
        for file in range(8):
            ch = chars[rank * 8 + file]
            if ch == ".":
                empty += 1
            else:
                if empty:
                    row.append(str(empty))
                    empty = 0
                row.append(ch)
        if empty:
            row.append(str(empty))
        rows.append("".join(row))
    return f"{'/'.join(rows)} {turn} - - {half} {full}"


def sq_name(sq: int) -> str:
    return chr(ord("a") + (sq & 7)) + str((sq >> 3) + 1)


class Ctx:
    def __init__(self) -> None:
        self.sel: dict = {}
        self.memo: dict = {}
        self.path: list = []
        self.start_fen = ""
        self.record = True
        self.witness: dict = {}
        self.gaps: dict = {}
        self.stars: dict = {}
        self.deeps: dict = {}
        self.false_mates: dict = {}
        self.false_checks: dict = {}
        self.primary = None
        self.hits = 0
        self.nodes = 0
        self.second = 0
        self.third = 0
        self.selects = 0
        self.next_step = {}

    def remember(self, kind: str, payload: dict) -> None:
        if not self.record:
            return
        if kind not in self.witness:
            self.witness[kind] = payload
        if self.primary is None and kind in {"gap", "stalemate", "rook", "fifty", "repetition", "illegal"}:
            self.primary = payload


CTX = Ctx()


def decide_krk(pos: int, mem_label: str, mem_obj: k.Memory):
    key = (pos, mem_label)
    hit = CTX.sel.get(key)
    if hit is not None:
        return hit
    CTX.selects += 1
    wk, bk, rook = unpack(pos)
    board = k.make_krk(wk, bk, rook)
    decision = k.select(board, mem_obj)
    cands = []
    if decision.gap is None:
        for cand in decision.candidates:
            cands.append(
                (
                    cand.move.from_square,
                    cand.move.to_square,
                    cand.rule,
                    cand.memory_after,
                    cand.memory_after.label(),
                    bool(cand.needs_reply),
                    bool(cand.authorizes_end),
                    bool(cand.claims_mate),
                    bool(cand.claims_check),
                    bool(cand.starred),
                    cand.continuation_quote,
                    cand.move.uci(),
                )
            )
        cands.sort(key=lambda item: (item[11], item[2]))
    gap = None
    if decision.gap is not None:
        g = decision.gap
        gap = (g.rule, g.quotation, g.detail, bool(g.starred))
    optional = tuple(
        (g.rule, g.quotation, g.detail, bool(g.starred)) for g in decision.optional_gaps
    )
    rec = (tuple(cands), gap, optional)
    CTX.sel[key] = rec
    return rec


def empty_extra():
    return (False, frozenset(), frozenset(), frozenset(), frozenset(), frozenset())


def union_extra(parts):
    deep = set()
    star = set()
    fm = set()
    fc = set()
    gaps = set()
    any_double = False
    for double, d, s, f1, f2, g in parts:
        any_double = any_double or double
        deep |= d
        star |= s
        fm |= f1
        fc |= f2
        gaps |= g
    return (
        any_double,
        frozenset(deep),
        frozenset(star),
        frozenset(fm),
        frozenset(fc),
        frozenset(gaps),
    )


def search(pos, mem_obj, mem_label, whites, counts, dirty):
    """All-branches result from a White-to-move state.

    Return (ok, remaining, bits, has_double, deep, star, false_mate, false_check, gap_rules).
    remaining is the longest mating line in White moves from this node, or 0.
    """
    CTX.nodes += 1
    bkey = ("w", pos)
    count = counts.get(bkey, 0) + 1
    if count >= 3:
        CTX.third += 1
        payload = _leaf("repetition", pos, mem_label, whites, "This White-to-move position is the third occurrence.")
        CTX.remember("repetition", payload)
        return (False, 0, REP, True, frozenset(), frozenset(), frozenset(), frozenset(), frozenset())
    if whites >= MAX_WHITE:
        payload = _leaf(
            "fifty",
            pos,
            mem_label,
            whites,
            "White is to move with 50 White moves already played (halfmove clock 100). A fifty-move claim is available.",
        )
        CTX.remember("fifty", payload)
        return (False, 0, FIFTY, False, frozenset(), frozenset(), frozenset(), frozenset(), frozenset())

    counts[bkey] = count
    became = False
    if count == 2:
        dirty[0] += 1
        became = True
        CTX.second += 1
    try:
        mkey = (pos, mem_label, whites)
        if count == 1 and dirty[0] == 0 and mkey in CTX.memo:
            CTX.hits += 1
            return CTX.memo[mkey]

        cands, gap, optional = decide_krk(pos, mem_label, mem_obj)
        bits = 0
        extras = []
        deep = set()
        star = set()
        fm = set()
        fc = set()
        gap_rules = set()
        has_double = count == 2

        if gap is not None:
            bits |= GAP
            gap_rules.add(gap[0])
            _note_gap(pos, mem_label, whites, gap)
            if gap[3]:
                star.add(("none", gap[0]))
                _note_star(pos, mem_label, whites, "none", gap[0], gap[1], [])
        for item in optional:
            bits |= GAP
            gap_rules.add(item[0])
            _note_gap(pos, mem_label, whites, item)
            if item[3]:
                star.add(("none", item[0]))
                _note_star(pos, mem_label, whites, "none", item[0], item[1], [])

        by_rule = {}
        for cand in cands:
            if cand[9]:
                by_rule.setdefault(cand[2], []).append(cand[11])
        for rule, moves in by_rule.items():
            if len(moves) != 1:
                star.add(("several", rule))
                _note_star(pos, mem_label, whites, "several", rule, STAR_QUOTE, moves)

        ok_all = gap is None and not optional and bool(cands)
        if not cands and gap is None and not optional:
            bits |= GAP
            gap_rules.add("selector-empty")
            _note_gap(
                pos,
                mem_label,
                whites,
                ("selector-empty", "", "the selector returned no candidate and no gap", False),
            )
            ok_all = False
        best = 0
        best_step = None
        wk, bk, rook = unpack(pos)
        for cand in cands:
            frm, to = cand[0], cand[1]
            if frm == wk:
                nwk, nrk = to, rook
            elif frm == rook:
                nwk, nrk = wk, to
            else:
                bits |= ILLEGAL
                ok_all = False
                _note_simple("illegal", pos, mem_label, whites, f"move {cand[11]} does not touch the king or the rook")
                continue
            if king_adj(nwk, bk) or nwk in (bk, nrk) or nrk in (nwk, bk):
                bits |= ILLEGAL
                ok_all = False
                _note_simple("illegal", pos, mem_label, whites, f"move {cand[11]} leaves an illegal placement")
                continue
            np = pack(nwk, bk, nrk)
            moves = black_legal(nwk, bk, nrk)
            checked = in_check(nwk, bk, nrk)
            gives = checked
            is_mate = gives and not moves
            is_stale = (not gives) and (not moves)
            quote = cand[10]
            rule = cand[2]
            if cand[7] and not is_mate:
                fm.add(rule)
                _note_false(CTX.false_mates, pos, mem_label, whites, cand, "The instruction states that this move is mate.")
            if cand[8] and not gives:
                fc.add(rule)
                _note_false(CTX.false_checks, pos, mem_label, whites, cand, "The instruction says the move is a check, and the position is not check.")
            ended = is_mate or is_stale
            if ended and cand[5] and not (cand[6] and is_mate):
                deep.add(rule)
                _note_deep(pos, mem_label, whites, cand, "checkmate" if is_mate else "stalemate")
            if is_mate:
                if 1 > best:
                    best = 1
                    best_step = (cand[11], rule, quote, None, None, None, None)
                continue
            if is_stale:
                bits |= STALE
                ok_all = False
                _note_simple("stalemate", pos, mem_label, whites, f"{cand[11]} stalemates. Rule {rule}.")
                continue

            bkeyb = ("b", np)
            cb = counts.get(bkeyb, 0) + 1
            if cb >= 3:
                CTX.third += 1
                bits |= REP
                ok_all = False
                has_double = True
                CTX.path.append(("w", cand[11], rule, mem_label, quote))
                payload = _leaf(
                    "repetition",
                    np,
                    cand[4],
                    whites,
                    "After the White move the Black-to-move position is the third occurrence.",
                    turn="b",
                )
                CTX.remember("repetition", payload)
                CTX.path.pop()
                continue
            counts[bkeyb] = cb
            bdirty = False
            if cb == 2:
                dirty[0] += 1
                bdirty = True
                has_double = True
                CTX.second += 1
            CTX.path.append(("w", cand[11], rule, mem_label, quote))
            try:
                any_reply = False
                for dst in moves:
                    any_reply = True
                    CTX.path.append(("b", sq_name(bk) + sq_name(dst) if dst != nrk else sq_name(bk) + sq_name(dst), dst == nrk))
                    if dst == nrk:
                        bits |= ROOK
                        ok_all = False
                        _note_simple("rook", pos, mem_label, whites, f"Black captures the rook with {sq_name(bk)}{sq_name(dst)} after {cand[11]}.")
                        CTX.path.pop()
                        continue
                    child = pack(nwk, dst, nrk)
                    sub = search(child, cand[3], cand[4], whites + 1, counts, dirty)
                    bits |= sub[2]
                    has_double = has_double or sub[3]
                    extras.append((sub[3], sub[4], sub[5], sub[6], sub[7], sub[8]))
                    if sub[0]:
                        reach = 1 + sub[1]
                        if reach > best:
                            best = reach
                            buci = sq_name(bk) + sq_name(dst)
                            best_step = (cand[11], rule, quote, buci, child, cand[3], cand[4])
                    else:
                        ok_all = False
                    CTX.path.pop()
                if not any_reply:
                    ok_all = False
                    bits |= ILLEGAL
            finally:
                CTX.path.pop()
                if cb == 1:
                    del counts[bkeyb]
                else:
                    counts[bkeyb] = cb - 1
                if bdirty:
                    dirty[0] -= 1

        merged = union_extra(extras) if extras else (False, frozenset(), frozenset(), frozenset(), frozenset(), frozenset())
        has_double = has_double or merged[0]
        deep_fs = frozenset(deep) | merged[1]
        star_fs = frozenset(star) | merged[2]
        fm_fs = frozenset(fm) | merged[3]
        fc_fs = frozenset(fc) | merged[4]
        gap_fs = frozenset(gap_rules) | merged[5]
        if not ok_all:
            best = 0
            best_step = None
        rec = (ok_all, best if ok_all else 0, bits, has_double, deep_fs, star_fs, fm_fs, fc_fs, gap_fs)
        if ok_all and best_step is not None and count == 1 and dirty[0] == 0:
            CTX.next_step[mkey] = best_step
        if count == 1 and dirty[0] == 0 and (not rec[0] or not rec[3]):
            CTX.memo[mkey] = rec
        return rec
    finally:
        if count == 1:
            del counts[bkey]
        else:
            counts[bkey] = count - 1
        if became:
            dirty[0] -= 1


def _fen_now(pos: int, mem_label: str, whites: int, turn: str = "w") -> str:
    wk, bk, rook = unpack(pos)
    half = whites * 2 if turn == "w" else whites * 2 + 1
    full = whites + 1
    return fen_of(wk, bk, rook, turn, half, full)


def _path_snapshot() -> list:
    return list(CTX.path)


def _leaf(kind: str, pos: int, mem_label: str, whites: int, detail: str, turn: str = "w") -> dict:
    return {
        "kind": kind,
        "start_fen": CTX.start_fen,
        "fen": _fen_now(pos, mem_label, whites, turn),
        "memory": mem_label,
        "detail": detail,
        "line": _path_snapshot(),
    }


def _note_simple(kind: str, pos: int, mem_label: str, whites: int, detail: str) -> None:
    CTX.remember(kind, _leaf(kind, pos, mem_label, whites, detail))


def _note_gap(pos, mem_label, whites, gap) -> None:
    rule, quote, detail, starred = gap
    fen = _fen_now(pos, mem_label, whites)
    key = (fen, mem_label, rule, quote)
    if CTX.record and key not in CTX.gaps:
        CTX.gaps[key] = {
            "fen": fen,
            "memory": mem_label,
            "rule": rule,
            "quotation": quote,
            "detail": detail,
            "starred": starred,
            "start_fen": CTX.start_fen,
            "line": _path_snapshot(),
        }
    CTX.remember(
        "gap",
        {
            "kind": "gap",
            "start_fen": CTX.start_fen,
            "fen": fen,
            "memory": mem_label,
            "rule": rule,
            "quotation": quote,
            "detail": detail,
            "line": _path_snapshot(),
        },
    )


def _note_star(pos, mem_label, whites, kind, rule, quote, moves) -> None:
    fen = _fen_now(pos, mem_label, whites)
    key = (fen, mem_label, rule, kind)
    if CTX.record and key not in CTX.stars:
        CTX.stars[key] = {
            "fen": fen,
            "memory": mem_label,
            "rule": rule,
            "kind": kind,
            "quotation": quote,
            "moves": list(moves),
            "start_fen": CTX.start_fen,
            "line": _path_snapshot(),
        }


def _note_deep(pos, mem_label, whites, cand, outcome: str) -> None:
    fen = _fen_now(pos, mem_label, whites)
    rule = cand[2]
    key = (fen, mem_label, rule, cand[11], outcome)
    payload = {
        "fen": fen,
        "memory": mem_label,
        "rule": rule,
        "move": cand[11],
        "quotation": cand[10],
        "outcome": outcome,
        "needs_reply": cand[5],
        "authorizes_end": cand[6],
        "start_fen": CTX.start_fen,
        "line": _path_snapshot() + [("w", cand[11], rule, mem_label, cand[10])],
    }
    if CTX.record and key not in CTX.deeps:
        CTX.deeps[key] = payload
    CTX.remember("deep-red", payload)


def _note_false(bucket, pos, mem_label, whites, cand, sentence: str) -> None:
    fen = _fen_now(pos, mem_label, whites)
    rule = cand[2]
    key = (fen, mem_label, rule, cand[11], sentence)
    if CTX.record and key not in bucket:
        bucket[key] = {
            "fen": fen,
            "memory": mem_label,
            "rule": rule,
            "move": cand[11],
            "quotation": cand[10] or sentence,
            "claim": sentence,
            "start_fen": CTX.start_fen,
            "line": _path_snapshot() + [("w", cand[11], rule, mem_label, cand[10])],
        }


def line_to_uci(line: list) -> list[str]:
    out = []
    for item in line:
        if item[0] == "w":
            out.append(item[1])
        elif item[0] == "b":
            out.append(item[1])
    return out


def pgn_from(start_fen: str, line: list) -> str:
    board = chess.Board(start_fen)
    parts = []
    for item in line:
        if item[0] == "w":
            move = chess.Move.from_uci(item[1])
            san = board.san(move)
            board.push(move)
            # After a White move the turn is Black and fullmove_number is the move just played.
            parts.append(f"{board.fullmove_number}. {san} {{{item[2]}}}")
        elif item[0] == "b":
            move = chess.Move.from_uci(item[1])
            san = board.san(move)
            board.push(move)
            parts.append(san)
    headers = [
        '[Event "KRK half-board measurement"]',
        '[Site "local"]',
        f'[FEN "{start_fen}"]',
        '[SetUp "1"]',
        "",
        " ".join(parts),
    ]
    return "\n".join(headers)


def _ensure_step(pos: int, mem_obj, mem_label: str, whites: int):
    """Next step of one longest mating line from a universally mating node.

    A clean first visit stores the step. A later clean visit can refill it
    from an empty history: for a node that mates on every branch, repetition
    against earlier history can only remove lines, so the empty-history
    longest line is the same line the successful search measured.
    """
    key = (pos, mem_label, whites)
    step = CTX.next_step.get(key)
    if step is not None:
        return step
    CTX.memo.pop(key, None)
    CTX.record = False
    search(pos, mem_obj, mem_label, whites, {}, [0])
    return CTX.next_step.get(key)


def _trace(pos: int, mem_obj, mem_label: str, whites: int, seen: set) -> list | None:
    key = (pos, mem_label, whites)
    if key in seen or len(seen) > MAX_WHITE:
        return None
    step = _ensure_step(pos, mem_obj, mem_label, whites)
    if step is None:
        return None
    w_uci, rule, quote, b_uci, child_pos, child_mem, child_label = step
    head = [("w", w_uci, rule, mem_label, quote)]
    if b_uci is None:
        return head
    seen.add(key)
    rest = _trace(child_pos, child_mem, child_label, whites + 1, seen)
    if rest is None:
        return None
    return head + [("b", b_uci, False)] + rest


def trace_line(pos: int, mem_obj, mem_label: str, whites: int, target: int) -> list | None:
    """Rebuild one longest mating line. Returns None if the line cannot be recovered."""
    line = _trace(pos, mem_obj, mem_label, whites, set())
    if line is None:
        return None
    if sum(1 for item in line if item[0] == "w") != target:
        return None
    return line


def enumerate_starts() -> tuple[list[int], dict]:
    adj_pairs = 0
    check_illegal = 0
    overlap = 0
    legal = []
    my_check = 0
    for wk in range(64):
        for bk in range(64):
            if wk == bk:
                overlap += 1
                continue
            if king_adj(wk, bk):
                adj_pairs += 1
                continue
            for rook in range(64):
                if rook == wk or rook == bk:
                    continue
                if in_check(wk, bk, rook):
                    my_check += 1
                    board = k.make_krk(wk, bk, rook)
                    if board.is_valid():
                        # Predicate and python-chess disagree. Keep the library.
                        legal.append(pack(wk, bk, rook))
                    continue
                board = k.make_krk(wk, bk, rook)
                if board.is_valid():
                    legal.append(pack(wk, bk, rook))
                else:
                    check_illegal += 1
    placements = 64 * 63 * 62
    info = {
        "piece_placements": placements,
        "ordered_adjacent_king_pairs": adj_pairs,
        "adjacent_times_rook_squares": adj_pairs * 62,
        "same_square_king_pairs": overlap,
        "predicate_black_in_check": my_check,
        "library_rejected_nonadjacent": check_illegal,
        "legal_starts": len(legal),
        "identity": "white king, white rook, black king, white to move, "
        "halfmove clock 0, no castling, no en passant, python-chess is_valid",
    }
    return legal, info


def reset_runtime() -> None:
    CTX.sel.clear()
    CTX.memo.clear()
    CTX.path.clear()
    CTX.witness.clear()
    CTX.gaps.clear()
    CTX.stars.clear()
    CTX.deeps.clear()
    CTX.false_mates.clear()
    CTX.false_checks.clear()
    CTX.primary = None
    CTX.hits = CTX.nodes = CTX.second = CTX.third = CTX.selects = 0
    CTX.next_step.clear()
    CTX.record = True
    CTX.start_fen = ""


def run_start(pos: int) -> tuple:
    wk, bk, rook = unpack(pos)
    CTX.start_fen = fen_of(wk, bk, rook)
    CTX.path.clear()
    return search(pos, k.Memory(), "mode=start", 0, {}, [0])


def bit_names(bits: int) -> list[str]:
    names = []
    for bit, name in (
        (GAP, "instruction-gap"),
        (STALE, "stalemate"),
        (ROOK, "rook-loss"),
        (FIFTY, "fifty-move"),
        (REP, "threefold"),
        (ILLEGAL, "illegal-move"),
    ):
        if bits & bit:
            names.append(name)
    return names


def controls() -> None:
    """Harness controls. These do not measure the chess method."""
    print("CONTROL second-visit is not a draw, third visit is")
    # Implemented as direct checks of the same count rule the search uses,
    # then as scripted positions driven through search via a temporary decide.
    assert _count_class(1) == "continue"
    assert _count_class(2) == "continue"
    assert _count_class(3) == "draw"

    # Scripted boards share the KRK search by masquerading as positions whose
    # decide/resolve are patched. Use the helper runner below.
    _script_controls()
    print("controls ok")


def _count_class(count: int) -> str:
    if count >= 3:
        return "draw"
    if count == 2:
        return "continue"
    return "continue"


class Script:
    def __init__(self) -> None:
        self.nodes = {}

    def add(self, pos, mem, cands, gap=None, optional=()):
        self.nodes[(pos, mem)] = (tuple(cands), gap, tuple(optional))


def _script_controls() -> None:
    """Drive the real search through a patched decide on integer tokens.

    Token positions are outside the packed-square range. Geometry helpers are
    patched for the duration of each scenario and restored afterwards.
    """
    saved = {
        "decide_krk": decide_krk,
        "black_legal": black_legal,
        "in_check": in_check,
        "unpack": unpack,
        "pack": pack,
        "king_adj": king_adj,
    }
    try:
        _scenario_success()
        _scenario_hidden_failure()
        _scenario_repetition_both_turns()
        _scenario_white_third_distinct_memory()
        _scenario_second_then_mate()
        _scenario_cycle_distinct_boards()
        _scenario_fifty()
        _scenario_deep_red_mate()
        _scenario_star_several()
    finally:
        globals().update(saved)


def _install(script: Script, geometry: dict) -> None:
    def decide(pos, mem_label, mem_obj):
        return script.nodes[(pos, mem_label)]

    def bl(wk, bk, rook):
        return geometry["black"][(wk, bk, rook)]

    def chk(wk, bk, rook):
        return geometry["check"][(wk, bk, rook)]

    # Monkeypatch the names used inside search. search looks up globals.
    globals()["decide_krk"] = decide
    globals()["black_legal"] = bl
    globals()["in_check"] = chk
    globals()["king_adj"] = lambda a, b: False
    globals()["unpack"] = lambda p: geometry["pieces"][p]
    globals()["pack"] = lambda wk, bk, rook: geometry["rev"][(wk, bk, rook)]


def _scenario_success() -> None:
    reset_runtime()
    # pos 1 white pieces (0,1,2). One move from rook 2 to 3, black has no move, in check.
    script = Script()
    mem = "mode=start"
    cand = (2, 3, "mate-rule", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "a1a2")
    script.add(1, mem, [cand])
    geometry = {
        "pieces": {1: (0, 1, 2), 9: (0, 1, 3)},
        "rev": {(0, 1, 3): 9},
        "black": {(0, 1, 3): []},
        "check": {(0, 1, 3): True, (0, 1, 2): False},
    }
    _install(script, geometry)
    CTX.start_fen = "start"
    rec = search(1, k.Memory(), mem, 0, {}, [0])
    assert rec[0] and rec[1] == 1 and rec[2] == 0 and not rec[4], rec
    print(" control success L=1")


def _scenario_hidden_failure() -> None:
    reset_runtime()
    mem = "mode=start"
    mate = (2, 3, "mate-rule", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "a1a2")
    stale = (2, 4, "stale-rule", k.Memory(), "mode=done", True, False, False, False, False, "then after any Black move, continue", "a1a3")
    script = Script()
    script.add(1, mem, [mate, stale])
    geometry = {
        "pieces": {1: (0, 1, 2)},
        "rev": {(0, 1, 3): 9, (0, 1, 4): 10},
        "black": {(0, 1, 3): [], (0, 1, 4): []},
        "check": {(0, 1, 3): True, (0, 1, 4): False, (0, 1, 2): False},
    }
    _install(script, geometry)
    CTX.start_fen = "start"
    rec = search(1, k.Memory(), mem, 0, {}, [0])
    assert not rec[0] and (rec[2] & STALE), rec
    assert "stalemate" in CTX.witness
    print(" control failing choice is not hidden by the mating choice")


def _scenario_repetition_both_turns() -> None:
    reset_runtime()
    # White A moves rook, black returns to A. Memories differ, board key repeats.
    # Third arrival at A is a draw. Also the black-to-move position repeats.
    mems = ["mode=start", "mode=m1", "mode=m2", "mode=m3"]
    script = Script()
    # Each white state id 100+i uses mems[i], moves to black position pieces (0,1,8),
    # black's only reply goes to white state 100+i+1.
    geometry = {"pieces": {}, "rev": {}, "black": {}, "check": {}}
    geometry["pieces"][200] = (0, 1, 8)
    for i, mem in enumerate(mems):
        wid = 100 + i
        geometry["pieces"][wid] = (0, 1, 2)
        bid_pieces = (0, 1, 8)
        geometry["rev"][bid_pieces] = 200  # same black board every time
        geometry["black"][bid_pieces] = [7]  # a reply square, not the rook
        geometry["check"][bid_pieces] = False
        geometry["check"][(0, 1, 2)] = False
        child_mem = mems[i + 1] if i + 1 < len(mems) else mems[-1]
        cand = (2, 8, "loop", k.Memory(mode=child_mem), child_mem, True, False, False, False, False, "continue", "c1a2")
        script.add(wid, mem, [cand])
    # black destination 7 means pack(0,7,8) must be the next white id
    def fake_pack(wk, bk, rook):
        if (wk, bk, rook) == (0, 7, 8):
            # distinguished by call order: use a counter
            fake_pack.n += 1
            return 100 + fake_pack.n
        return geometry["rev"][(wk, bk, rook)]

    fake_pack.n = 0
    globals()["pack"] = fake_pack
    _install(script, geometry)
    globals()["pack"] = fake_pack
    CTX.start_fen = "A"
    rec = search(100, k.Memory(), "mode=start", 0, {}, [0])
    assert not rec[0] and (rec[2] & REP), rec
    assert CTX.second > 0 and CTX.third > 0
    assert CTX.witness["repetition"]["fen"].split()[1] == "b"
    print(" control black-to-move third occurrence draws; a second occurrence was continued")


def _scenario_white_third_distinct_memory() -> None:
    reset_runtime()
    # Same White-to-move placement, three arrivals, a different method memory
    # on each arrival. The board key ignores memory, so the third arrival draws
    # before the mating memory can be used.
    script = Script()
    geometry = {
        "pieces": {1: (0, 1, 2), 8: (0, 1, 8)},
        "rev": {},
        "black": {(0, 1, 8): [7]},
        "check": {(0, 1, 8): False, (0, 1, 2): False},
    }
    for mem, nxt in (("mode=start", "mode=m1"), ("mode=m1", "mode=m2"), ("mode=m2", "mode=m3")):
        cand = (2, 8, "loop", k.Memory(mode=nxt), nxt, True, False, False, False, False, "continue", "c1a2")
        script.add(1, mem, [cand])

    def fake_pack(wk, bk, rook):
        if (wk, bk, rook) == (0, 1, 8):
            return 8
        if (wk, bk, rook) == (0, 7, 8):
            return 1
        raise KeyError((wk, bk, rook))

    _install(script, geometry)
    globals()["pack"] = fake_pack
    globals()["unpack"] = lambda p: geometry["pieces"][p]
    CTX.start_fen = "W"
    rec = search(1, k.Memory(), "mode=start", 0, {}, [0])
    assert not rec[0] and (rec[2] & REP), rec
    assert CTX.second > 0 and CTX.third > 0
    assert CTX.witness["repetition"]["fen"].split()[1] == "w"
    print(" control white-to-move third occurrence draws across distinct method states")


def _scenario_second_then_mate() -> None:
    reset_runtime()
    script = Script()
    geometry = {"pieces": {}, "rev": {}, "black": {}, "check": {}}
    # First A: move to B, black goes to A2. Second A (same board key via pieces) mates.
    geometry["pieces"][1] = (0, 1, 2)
    geometry["pieces"][2] = (0, 1, 2)  # same pieces, different token; board key is pieces
    # board key in search is ("w", pos) where pos is the TOKEN, not the pieces.
    # For this control, repetition identity must be the chess board. The real search
    # uses the packed piece placement as pos, so the same pieces are the same pos.
    # Two tokens would be two positions. Rebuild: one pos, two memories.
    geometry["pieces"][1] = (0, 1, 2)
    geometry["rev"][(0, 1, 5)] = 3
    geometry["black"][(0, 1, 5)] = [6]
    geometry["check"][(0, 1, 5)] = False
    geometry["check"][(0, 1, 2)] = False
    geometry["rev"][(0, 6, 5)] = 1  # black returns to the same white placement
    # Mate alternative stored on memory m2 at the SAME pos 1.
    mate = (2, 4, "mate-rule", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "a1a2")
    loop = (2, 5, "loop", k.Memory(mode="m2"), "mode=m2", True, False, False, False, False, "continue", "c1a3")
    script.add(1, "mode=start", [loop])
    script.add(1, "mode=m2", [mate])
    geometry["check"][(0, 1, 4)] = True
    geometry["black"][(0, 1, 4)] = []
    geometry["pieces"][1] = (0, 1, 2)

    def fake_pack(wk, bk, rook):
        return {(0, 1, 5): 3, (0, 6, 5): 1, (0, 1, 4): 4}[(wk, bk, rook)]

    globals()["pack"] = fake_pack
    _install(script, geometry)
    globals()["pack"] = fake_pack
    # unpack(1) is pieces (0,1,2). unpack(4) must exist for the mate destination.
    geometry["pieces"][4] = (0, 1, 4)
    globals()["unpack"] = lambda p: geometry["pieces"].get(p, (0, 1, 2))
    CTX.start_fen = "A"
    rec = search(1, k.Memory(), "mode=start", 0, {}, [0])
    assert rec[0] and rec[1] == 2, rec
    assert CTX.third == 0 and CTX.second >= 1
    print(" control second occurrence can still mate; not treated as threefold")


def _scenario_cycle_distinct_boards() -> None:
    reset_runtime()
    # Two different boards alternate once and then mate. Same memory label
    # must not by itself be a repetition.
    script = Script()
    geometry = {
        "pieces": {1: (0, 1, 2), 2: (0, 3, 4)},
        "rev": {(0, 1, 4): 5, (0, 6, 4): 2, (0, 3, 6): 7},
        "black": {(0, 1, 4): [6], (0, 3, 6): []},
        "check": {(0, 1, 4): False, (0, 3, 6): True, (0, 1, 2): False, (0, 3, 4): False},
    }
    c1 = (2, 4, "go", k.Memory(), "mode=loop", True, False, False, False, False, "continue", "a1b1")
    mate = (4, 6, "mate-rule", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "b1c1")
    script.add(1, "mode=start", [c1])
    script.add(2, "mode=loop", [mate])

    def fake_pack(wk, bk, rook):
        return geometry["rev"][(wk, bk, rook)]

    globals()["pack"] = fake_pack
    globals()["unpack"] = lambda p: geometry["pieces"].get(p, (0, 0, 0))
    _install(script, geometry)
    globals()["pack"] = fake_pack
    globals()["unpack"] = lambda p: geometry["pieces"].get(p, (0, 0, 0))
    CTX.start_fen = "cycle"
    rec = search(1, k.Memory(), "mode=start", 0, {}, [0])
    assert rec[0] and rec[1] == 2 and not (rec[2] & REP), rec
    print(" control distinct boards with one shared memory are not a repetition")


def _scenario_fifty() -> None:
    reset_runtime()
    script = Script()
    mate = (2, 3, "mate-rule", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "a1a2")
    script.add(1, "mode=start", [mate])
    geometry = {
        "pieces": {1: (0, 1, 2)},
        "rev": {(0, 1, 3): 9},
        "black": {(0, 1, 3): []},
        "check": {(0, 1, 3): True},
    }
    globals()["unpack"] = lambda p: (0, 1, 2)
    globals()["pack"] = lambda wk, bk, rook: 9
    _install(script, geometry)
    globals()["unpack"] = lambda p: (0, 1, 2)
    globals()["pack"] = lambda wk, bk, rook: 9
    CTX.start_fen = "fifty"
    # Entering with 50 white moves already played is a fifty-move failure
    # before the mating move. Entering with 49 still allows the mate.
    early = search(1, k.Memory(), "mode=start", 49, {}, [0])
    assert early[0] and early[1] == 1, early
    late = search(1, k.Memory(), "mode=start", 50, {}, [0])
    assert not late[0] and (late[2] & FIFTY), late
    print(" control fifty-move: mate on White's 50th move stands; the next turn is a draw")


def _scenario_deep_red_mate() -> None:
    reset_runtime()
    script = Script()
    mate = (2, 3, "needs-reply", k.Memory(), "mode=done", True, False, False, True, False, "Then after any Black move, continue with 2.R1.", "a1a2")
    script.add(1, "mode=start", [mate])
    geometry = {
        "pieces": {1: (0, 1, 2)},
        "rev": {},
        "black": {(0, 1, 3): []},
        "check": {(0, 1, 3): True},
    }
    globals()["unpack"] = lambda p: (0, 1, 2)
    globals()["pack"] = lambda wk, bk, rook: 9
    _install(script, geometry)
    globals()["unpack"] = lambda p: (0, 1, 2)
    globals()["pack"] = lambda wk, bk, rook: 9
    CTX.start_fen = "red"
    rec = search(1, k.Memory(), "mode=start", 0, {}, [0])
    assert rec[0] and rec[1] == 1 and rec[4], rec
    assert CTX.deeps, "deep red mate was not recorded"
    print(" control deep-red mate still counts as checkmate and is recorded")


def _scenario_star_several() -> None:
    reset_runtime()
    script = Script()
    a = (2, 3, "2.R1", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "a1a2")
    b = (2, 4, "2.R1", k.Memory(), "mode=done", False, True, True, True, True, "mate.", "a1a3")
    script.add(1, "mode=start", [a, b])
    geometry = {
        "pieces": {1: (0, 1, 2)},
        "rev": {},
        "black": {(0, 1, 3): [], (0, 1, 4): []},
        "check": {(0, 1, 3): True, (0, 1, 4): True},
    }
    globals()["unpack"] = lambda p: (0, 1, 2)
    globals()["pack"] = lambda wk, bk, rook: 9 if rook == 3 else 10
    _install(script, geometry)
    globals()["unpack"] = lambda p: (0, 1, 2)
    globals()["pack"] = lambda wk, bk, rook: 9 if rook == 3 else 10
    CTX.start_fen = "star"
    rec = search(1, k.Memory(), "mode=start", 0, {}, [0])
    assert rec[0] and rec[1] == 1 and rec[5], rec
    assert CTX.stars, "star violation was not recorded"
    print(" control starred rule with two mates is explored both ways and flagged")


def smoke() -> None:
    reset_runtime()
    # Restore real geometry in case controls patched globals.
    _restore_geometry()
    mismatches = 0
    checked = 0
    for wk in range(0, 64, 5):
        for bk in range(0, 64, 6):
            if wk == bk or king_adj(wk, bk):
                continue
            for rook in range(0, 64, 7):
                if rook in (wk, bk):
                    continue
                board = k.make_krk(wk, bk, rook)
                if not board.is_valid():
                    continue
                board.turn = chess.BLACK
                exp = sorted(m.to_square for m in board.generate_legal_moves())
                got = sorted(black_legal(wk, bk, rook))
                checked += 1
                if exp != got:
                    mismatches += 1
    if mismatches:
        raise SystemExit(f"smoke: black generator mismatches {mismatches} of {checked}")
    print(f"smoke black-generator {checked} positions, 0 mismatches")

    board = chess.Board("k7/1R6/K7/8/8/8/8/8 w - - 0 1")
    pos = pack(board.king(chess.WHITE), board.king(chess.BLACK), next(iter(board.pieces(chess.ROOK, chess.WHITE))))
    rec = run_start(pos)
    if not (rec[0] and rec[1] == 3):
        raise SystemExit(f"smoke: game 1 expected mate in 3, got {rec}")
    line = trace_line(pos, k.Memory(), "mode=start", 0, 3)
    if line is None:
        raise SystemExit("smoke: could not trace game 1")
    ucis = [item[1] for item in line if item[0] == "w"]
    if ucis != ["b7c7", "c7c6", "c6c8"]:
        raise SystemExit(f"smoke: game 1 line {ucis}")
    print("smoke game 1 mates in 3:", " ".join(item[1] for item in line))


_REAL = {
    "decide": decide_krk,
    "black": black_legal,
    "check": in_check,
    "unpack": unpack,
    "pack": pack,
    "adj": king_adj,
}


def _restore_geometry() -> None:
    globals()["black_legal"] = _REAL["black"]
    globals()["in_check"] = _REAL["check"]
    globals()["unpack"] = _REAL["unpack"]
    globals()["pack"] = _REAL["pack"]
    globals()["king_adj"] = _REAL["adj"]
    globals()["decide_krk"] = _REAL["decide"]


def full(log_path: Path, summary_path: Path, findings_path: Path) -> int:
    _restore_geometry()
    reset_runtime()
    started = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log = log_path.open("w", encoding="utf-8")

    def emit(msg: str) -> None:
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()

    harness = sha256_file(Path(__file__).resolve())
    frozen = {
        "instructions.md": sha256_file(ROOT / "instructions.md"),
        "reading.md": sha256_file(ROOT / "reading.md"),
        "krk_half.py": sha256_file(ROOT / "krk_half.py"),
        "measure_krk.py": harness,
    }
    emit(f"start {started}")
    emit("command PYTHONPATH=" + str(ROOT) + " python3 -u " + str(Path(__file__).resolve()) + " full")
    emit("argv " + " ".join(sys.argv))
    emit(f"python {sys.version}")
    emit(f"chess {chess.__version__} {chess.__file__}")
    for name, digest in frozen.items():
        emit(f"sha256 {name} {digest}")

    emit("enumerating legal starts")
    starts, info = enumerate_starts()
    emit(json.dumps(info, sort_keys=True))
    if info["legal_starts"] != 175168:
        emit(f"note: legal count {info['legal_starts']} differs from the earlier independent count 175168")

    ok_n = 0
    sum_L = 0
    max_L = -1
    max_pos = None
    fail_starts = Counter()
    deep_starts = 0
    star_starts = 0
    fm_starts = 0
    fc_starts = 0
    gap_rule_starts = Counter()
    star_rule_starts = Counter()
    any_fail = False
    n = len(starts)
    for index, pos in enumerate(starts):
        rec = run_start(pos)
        ok, rem, bits, _double, deep, star, fm, fc, gaps = rec
        if ok and bits == 0:
            ok_n += 1
            sum_L += rem
            if rem > max_L:
                max_L = rem
                max_pos = pos
        else:
            any_fail = True
            for name in bit_names(bits):
                fail_starts[name] += 1
            if ok and bits:
                # Defensive: ok should already be false when bits are set.
                any_fail = True
        if deep:
            deep_starts += 1
        if star:
            star_starts += 1
            for kind, rule in star:
                star_rule_starts[f"{kind}:{rule}"] += 1
        if fm:
            fm_starts += 1
        if fc:
            fc_starts += 1
        if gaps:
            for rule in gaps:
                gap_rule_starts[rule] += 1
        if index % 5000 == 0 or index + 1 == n:
            emit(
                f"progress {index + 1}/{n} ok {ok_n} fail {dict(fail_starts)} "
                f"deep {deep_starts} star {star_starts} "
                f"memo {len(CTX.memo)} sel {len(CTX.sel)} sec {time.perf_counter() - t0:.1f}"
            )
    elapsed = time.perf_counter() - t0
    ended = datetime.now(timezone.utc).isoformat()
    runtime = {
        "memo": len(CTX.memo),
        "select_cache": len(CTX.sel),
        "selects": CTX.selects,
        "nodes": CTX.nodes,
        "memo_hits": CTX.hits,
        "second_visits": CTX.second,
        "third_visits": CTX.third,
        "next_steps": len(CTX.next_step),
    }

    longest = None
    if max_pos is not None and max_L > 0:
        CTX.record = False
        wk, bk, rook = unpack(max_pos)
        start_fen = fen_of(wk, bk, rook)
        traced = trace_line(max_pos, k.Memory(), "mode=start", 0, max_L)
        if traced:
            longest = {
                "fen": start_fen,
                "L": max_L,
                "line": traced,
                "pgn": pgn_from(start_fen, traced),
            }
        else:
            longest = {"fen": start_fen, "L": max_L, "line": None, "pgn": None, "trace": "failed"}

    primary = CTX.primary
    primary_pgn = None
    if primary and primary.get("start_fen") and primary.get("line") is not None:
        try:
            primary_pgn = pgn_from(primary["start_fen"], primary["line"])
        except Exception as exc:  # noqa: BLE001 — keep the raw line if SAN fails
            primary_pgn = f"pgn-error {exc}"

    summary = {
        "started": started,
        "ended": ended,
        "elapsed_sec": round(elapsed, 3),
        "exit_status": 0,
        "command": "PYTHONPATH=" + str(ROOT) + " python3 -u " + str(Path(__file__).resolve()) + " full",
        "hashes": frozen,
        "enumeration": info,
        "starts": n,
        "universally_successful_starts": ok_n,
        "any_failure": any_fail or ok_n != n,
        "max_L_all_starts": None if any_fail or ok_n != n else max_L,
        "mean_L_all_starts": None if any_fail or ok_n != n else (sum_L / ok_n if ok_n else None),
        "successful_cohort": {
            "denominator": ok_n,
            "universe": n,
            "max_L": max_L if ok_n else None,
            "sum_L": sum_L,
            "mean_L": (sum_L / ok_n) if ok_n else None,
        },
        "failure_starts": dict(fail_starts),
        "deep_red_starts": deep_starts,
        "deep_red_positions": len(CTX.deeps),
        "star_starts": star_starts,
        "star_positions": len(CTX.stars),
        "star_rules": dict(star_rule_starts),
        "false_mate_starts": fm_starts,
        "false_mate_positions": len(CTX.false_mates),
        "false_check_starts": fc_starts,
        "false_check_positions": len(CTX.false_checks),
        "gap_starts_by_rule": dict(gap_rule_starts),
        "gap_positions": len(CTX.gaps),
        "runtime": runtime,
        "repetition_check": "actual board occupancy and side to move, both turns; second occurrence continues; third occurrence is a draw",
        "fifty_move_check": "halfmove clock starts at 0 and increases on every non-capture; a White node reached after 50 White moves is a fifty-move claim; mate on White move 50 is still a mate",
        "longest": longest,
        "primary_failure": primary,
        "primary_failure_pgn": primary_pgn,
    }
    summary_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    with findings_path.open("w", encoding="utf-8") as handle:
        for bucket, kind in (
            (CTX.gaps, "gap"),
            (CTX.deeps, "deep-red"),
            (CTX.stars, "star"),
            (CTX.false_mates, "false-mate"),
            (CTX.false_checks, "false-check"),
            (CTX.witness, "witness"),
        ):
            if isinstance(bucket, dict) and kind == "witness":
                for key, value in bucket.items():
                    handle.write(json.dumps({"type": key, **_jsonable(value)}) + "\n")
                continue
            for value in bucket.values():
                handle.write(json.dumps({"type": kind, **_jsonable(value)}) + "\n")
    emit(f"end {ended} elapsed {elapsed:.3f}")
    emit(f"successful {ok_n}/{n} max_cohort {max_L} mean_cohort {summary['successful_cohort']['mean_L']}")
    emit(f"failure_starts {dict(fail_starts)}")
    emit(f"deep {deep_starts} star {star_starts} gaps {dict(gap_rule_starts)}")
    emit("EXIT 0")
    log.close()
    return 0


def _jsonable(value):
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, frozenset):
        return sorted(_jsonable(v) for v in value)
    return value


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "full"
    if cmd == "controls":
        controls()
        _restore_geometry()
        return 0
    if cmd == "smoke":
        _restore_geometry()
        smoke()
        return 0
    if cmd == "full":
        return full(
            ROOT / "measurement_run.log",
            ROOT / "measurement_summary.json",
            ROOT / "measurement_findings.jsonl",
        )
    raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv))
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(1)
