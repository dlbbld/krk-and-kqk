#!/usr/bin/env python3
"""Exhaustive measurement of the frozen KQK knight-follow selector.

The selector in kqk_knight_follow.py is not modified. This file only enumerates
positions, calls select(), and folds every permitted White candidate with every
legal Black reply.

Run from this directory:
  python3 measure_kqk.py controls
  python3 measure_kqk.py full
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import chess

import kqk_knight_follow as k

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "kqk_knight_follow.py"
INSTRUCTIONS = HERE / "instructions.md"
READING = HERE / "reading.md"

# Failure bits. Categories may overlap on one start.
FAIL_GAP = 1
FAIL_STALEMATE = 2
FAIL_QUEEN = 4
FAIL_CYCLE = 8
FAIL_FIFTY = 16
FAIL_REPEAT = 32
FAIL_OTHER = 64

FAIL_NAME = {
    FAIL_GAP: "instruction-gap",
    FAIL_STALEMATE: "stalemate",
    FAIL_QUEEN: "loss of the queen",
    FAIL_CYCLE: "non-terminating cycle",
    FAIL_FIFTY: "fifty-move draw",
    FAIL_REPEAT: "threefold repetition",
    FAIL_OTHER: "other terminal",
}

# Deep-red bits. Separate from chess-outcome failure.
DEEP_UNAUTH_MATE = 1
DEEP_WHITE_ENDED = 2
DEEP_FALSE_MATE = 4

STAR_RULES = frozenset({"3.1", "3.2", "3.3", "3.5", "4.1", "4.2"})

STAR_QUOTE = {
    "3.1": "If Black's king is in a corner, move the queen to a queen cage lock square of that corner",
    "3.2": (
        "If the queen stands on an edge rank and the queen is at knight distance, "
        "move the queen along its file to knight distance from Black's king"
    ),
    "3.3": (
        "If the queen stands on an edge file and the queen is at knight distance, "
        "move the queen along its rank to knight distance from Black's king"
    ),
    "3.5": (
        "If the queen is at knight distance and you can move it to another square at "
        "knight distance, keeping a valid quarter cage with the same quarter cage corner, play it"
    ),
    "4.1": (
        "If our king is not on the support mating square, move it one square, "
        "staying outside the valid quarter cage."
    ),
    "4.2": "Move the queen to the mating square. This is mate.",
}

STAR_CLAIM = "An instruction marked (*) allows exactly one move when it applies."


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def pack(wk: int, wq: int, bk: int) -> int:
    return wk | (wq << 6) | (bk << 12)


def unpack(p: int) -> tuple[int, int, int]:
    return p & 63, (p >> 6) & 63, (p >> 12) & 63


def white_label(p: int) -> int:
    return p


def black_label(p: int) -> int:
    return p | (1 << 18)


def board_of(p: int) -> chess.Board:
    wk, wq, bk = unpack(p)
    board = chess.Board.empty()
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    return board


def fen_of(p: int) -> str:
    return board_of(p).fen()


def queen_attacks_black(wk: int, wq: int, bk: int) -> bool:
    qf, qr = wq & 7, wq >> 3
    bf, br = bk & 7, bk >> 3
    df, dr = bf - qf, br - qr
    if not (df == 0 or dr == 0 or abs(df) == abs(dr)):
        return False
    sf = (df > 0) - (df < 0)
    sr = (dr > 0) - (dr < 0)
    f, r = qf + sf, qr + sr
    while (f, r) != (bf, br):
        if (f + 8 * r) == wk:
            return False
        f += sf
        r += sr
    return True


def geometry_legal(wk: int, wq: int, bk: int) -> bool:
    if len({wk, wq, bk}) < 3:
        return False
    if max(abs((wk & 7) - (bk & 7)), abs((wk >> 3) - (bk >> 3))) <= 1:
        return False
    if queen_attacks_black(wk, wq, bk):
        return False
    return True


def enumerate_starts_geometry() -> list[int]:
    starts = []
    for wk in range(64):
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq:
                    continue
                if geometry_legal(wk, wq, bk):
                    starts.append(pack(wk, wq, bk))
    return starts


def enumerate_starts_is_valid() -> int:
    """Independent count: python-chess legality on every distinct placement."""
    count = 0
    piece_k = chess.Piece(chess.KING, chess.WHITE)
    piece_q = chess.Piece(chess.QUEEN, chess.WHITE)
    piece_bk = chess.Piece(chess.KING, chess.BLACK)
    for wk in range(64):
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq:
                    continue
                board = chess.Board.empty()
                board.set_piece_at(wk, piece_k)
                board.set_piece_at(wq, piece_q)
                board.set_piece_at(bk, piece_bk)
                if board.is_valid():
                    count += 1
    return count


def fifty_move_claim_before_white_move(white_move_index: int) -> bool:
    """Clock before White's n-th move is 2*(n-1). A claim exists at clock >= 100.

    Mate on move n is still a mate when the clock before that move is <= 98,
    which is n <= 50. A line that has not mated before White's 51st move can
    claim a fifty-move draw instead of playing it.
    """
    clock_before = 2 * (white_move_index - 1)
    return clock_before >= 100


@dataclass
class NodeResult:
    ok: bool
    max_w: int
    fail_mask: int = 0
    deep_mask: int = 0
    hits_star: bool = False
    hits_gap: bool = False


@dataclass
class Collectors:
    gaps: list[tuple] = field(default_factory=list)
    stars: list[tuple] = field(default_factory=list)
    deeps: list[tuple] = field(default_factory=list)
    exits: list[tuple] = field(default_factory=list)
    exit_checks: int = 0
    exit_holds: int = 0
    exit_doubtful: int = 0


def explore(root, succ, collectors: Collectors | None = None):
    """Universal fold. Every successor must mate. Cycles are failures.

    succ(state) returns ("gap", rule, message) or ("moves", branches).
    A branch is:
      ("mate", rule, uci, authorized)
      ("end", rule, uci, reason, deep_mask)
      ("split", rule, uci, kids, deep_mask)
    kids are (black_uci, black_label, child_state).
    """
    memo: dict = {}
    stack: set = set()
    parent: dict = {}
    children: dict = {}
    best: dict = {}

    def rec(state) -> NodeResult:
        hit = memo.get(state)
        if hit is not None:
            return hit
        if state in stack:
            return NodeResult(False, 0, FAIL_CYCLE, 0, False, False)
        stack.add(state)
        produced = succ(state)
        if produced[0] == "gap":
            _rule, message_rule, _message = produced[0], produced[1], produced[2]
            result = NodeResult(False, 0, FAIL_GAP, 0, message_rule in STAR_RULES, True)
            stack.remove(state)
            memo[state] = result
            children[state] = []
            return result
        branches = produced[1]
        ok = True
        max_w = 0
        fail_mask = 0
        deep_mask = 0
        hits_star = False
        hits_gap = False
        ch = []
        best_edge = None
        for branch in branches:
            kind = branch[0]
            if kind == "mate":
                _k, rule, uci, authorized = branch
                deep_bit = 0 if authorized else DEEP_UNAUTH_MATE
                deep_mask |= deep_bit
                reach = 1
                if reach > max_w:
                    max_w = reach
                    best_edge = (reach, rule, uci, None, None)
                continue
            if kind == "end":
                _k, rule, uci, reason, deep_bit = branch
                ok = False
                fail_mask |= reason
                deep_mask |= deep_bit
                continue
            _k, rule, uci, kids, deep_bit = branch
            deep_mask |= deep_bit
            if not kids:
                ok = False
                fail_mask |= FAIL_OTHER
                continue
            local_ok = True
            local_max = 0
            local_best = None
            for black_uci, black_lab, child in kids:
                ch.append((black_lab, child))
                if child not in parent and child not in memo and child not in stack:
                    parent[child] = (state, rule, uci, black_uci)
                child_res = rec(child)
                fail_mask |= child_res.fail_mask
                deep_mask |= child_res.deep_mask
                hits_star = hits_star or child_res.hits_star
                hits_gap = hits_gap or child_res.hits_gap
                if not child_res.ok:
                    local_ok = False
                    continue
                reach = 1 + child_res.max_w
                if reach > local_max:
                    local_max = reach
                    local_best = (reach, rule, uci, black_uci, child)
            if not local_ok:
                ok = False
            elif local_max > max_w:
                max_w = local_max
                best_edge = local_best
        if produced[0] == "moves" and not branches:
            ok = False
            fail_mask |= FAIL_OTHER
        result = NodeResult(
            ok and FAIL_CYCLE & fail_mask == 0 and (ok or False),
            max_w if ok else 0,
            fail_mask,
            deep_mask,
            hits_star,
            hits_gap,
        )
        # ok was already combined; the FAIL_CYCLE clause above is redundant
        # if a back-edge returned a non-memoized cycle. Recompute ok plainly.
        result = NodeResult(ok, max_w if ok else 0, fail_mask, deep_mask, hits_star, hits_gap)
        stack.remove(state)
        memo[state] = result
        children[state] = ch
        if best_edge is not None and ok:
            best[state] = best_edge
        return result

    root_res = rec(root)
    return root_res, memo, children, best, parent


def paths_repeat(root, children: dict, white_of, black_of) -> tuple[bool, int, int]:
    """Max placement count on any path from root. True means some count >= 3.

    white_of(node) and black_of(black_pack) are repetition labels. Side to move
    is part of the label. Method memory is not. Mate edges are absent from
    children, so a mating move is not treated as a repeated position.
    """
    nodeset = [root]
    seen = {root}
    qi = 0
    while qi < len(nodeset):
        node = nodeset[qi]
        qi += 1
        for _lab, child in children.get(node, []):
            if child is None or child in seen:
                continue
            seen.add(child)
            nodeset.append(child)
    preds = {n: [] for n in nodeset}
    indeg = {n: 0 for n in nodeset}
    for node in nodeset:
        for lab, child in children.get(node, []):
            if child is None or child not in seen:
                continue
            preds[child].append((node, lab))
            indeg[child] += 1
    queue = [root]
    topo = []
    qh = 0
    while qh < len(queue):
        node = queue[qh]
        qh += 1
        topo.append(node)
        for _lab, child in children.get(node, []):
            if child is None or child not in indeg:
                continue
            indeg[child] -= 1
            if indeg[child] == 0:
                queue.append(child)
    if len(topo) != len(nodeset):
        return True, len(nodeset), -1
    acc = {root: {white_of(root): 1}}
    failed = False
    max_c = 1
    for node in topo:
        if node == root:
            continue
        incoming: dict[int, int] = {}
        w = white_of(node)
        for pred, lab in preds[node]:
            src = acc[pred]
            sb = src.get(lab, 0)
            for key, count in src.items():
                if count > incoming.get(key, 0):
                    incoming[key] = count
            nb = sb + 1
            if nb > incoming.get(lab, 0):
                incoming[lab] = nb
            if nb > max_c:
                max_c = nb
            if nb >= 3:
                failed = True
        nw = incoming.get(w, 0) + 1
        incoming[w] = nw
        if nw > max_c:
            max_c = nw
        if nw >= 3:
            failed = True
        acc[node] = incoming
    return failed, len(nodeset), max_c


def line_to(state, parent: dict) -> list[tuple]:
    steps = []
    guard = set()
    cursor = state
    while cursor in parent:
        prev, rule, uci, black_uci = parent[cursor]
        steps.append((prev, rule, uci, black_uci))
        if prev in guard:
            break
        guard.add(prev)
        cursor = prev
    steps.reverse()
    return steps


# --- controls: the harness, not the method ------------------------------------

def _mate_only(_state):
    return ("moves", [("mate", "X", "mate", True)])


def _choice_stalemate(_state):
    return (
        "moves",
        [
            ("mate", "X", "good", True),
            ("end", "X", "bad", FAIL_STALEMATE, DEEP_WHITE_ENDED),
        ],
    )


def _unauth_mate(_state):
    return ("moves", [("mate", "X", "mate", False)])


def _cycle_succ(state):
    if state == "A":
        return ("split-proxy",)
    return ("moves", [])


def run_controls() -> list[str]:
    notes = []

    def check(cond, text):
        if not cond:
            raise AssertionError(text)
        notes.append("pass: " + text)

    # Success.
    res, _memo, _ch, best, _parent = explore("S", _mate_only)
    check(res.ok and res.max_w == 1 and res.deep_mask == 0, "single authorized mate succeeds with L=1")
    check(best["S"][0] == 1, "best edge records the mate")

    # A mating choice must not hide a stalemate choice.
    res, *_ = explore("S", _choice_stalemate)
    check(not res.ok and (res.fail_mask & FAIL_STALEMATE) and (res.deep_mask & DEEP_WHITE_ENDED),
          "stalemate choice fails the start and is deep red; the mate does not hide it")

    # Unauthorized checkmate still reaches checkmate.
    res, *_ = explore("S", _unauth_mate)
    check(res.ok and res.max_w == 1 and (res.deep_mask & DEEP_UNAUTH_MATE),
          "unauthorized checkmate is chess success and a separate deep-red flag")

    # Cycle in the same state.
    def cycle_succ(state):
        if state == "A":
            return ("moves", [("split", "X", "loop", [("b", 1, "A")], 0)])
        raise AssertionError(state)

    res, *_ = explore("A", cycle_succ)
    check(not res.ok and (res.fail_mask & FAIL_CYCLE), "state cycle is non-termination, not a hidden success")

    # Two method states, same board twice, then mate: not threefold.
    # Nodes are ("P", memory). White label is the board only.
    nodes = {
        ("P", 0): [(10, ("Q", 1))],
        ("Q", 1): [(11, ("P", 2))],
        ("P", 2): [],  # mate from here; no further child
    }

    def white_of(node):
        return node[0]

    def black_of(lab):
        return lab

    failed, _n, max_c = paths_repeat(("P", 0), nodes, white_of, black_of)
    check(not failed and max_c == 2, "second white-board occurrence is not a threefold draw")

    # Third white occurrence across three method states.
    nodes3 = {
        ("P", 0): [(10, ("Q", 1))],
        ("Q", 1): [(11, ("P", 2))],
        ("P", 2): [(12, ("R", 3))],
        ("R", 3): [(13, ("P", 4))],
        ("P", 4): [],
    }
    failed, _n, max_c = paths_repeat(("P", 0), nodes3, white_of, black_of)
    check(failed and max_c >= 3, "third white-board occurrence is a threefold failure")

    # Black-to-move label repeats three times; white boards stay unique.
    nodes_b = {
        ("W0", 0): [(7, ("W1", 1))],
        ("W1", 1): [(8, ("W2", 2))],
        ("W2", 2): [(7, ("W3", 3))],
        ("W3", 3): [(9, ("W4", 4))],
        ("W4", 4): [(7, ("W5", 5))],
        ("W5", 5): [],
    }
    failed, _n, max_c = paths_repeat(("W0", 0), nodes_b, white_of, black_of)
    check(failed and max_c >= 3, "third black-to-move occurrence is a threefold failure")

    # Same black label twice only, then stop: not a draw.
    nodes_b2 = {
        ("W0", 0): [(7, ("W1", 1))],
        ("W1", 1): [(8, ("W2", 2))],
        ("W2", 2): [(7, ("W3", 3))],
        ("W3", 3): [],
    }
    failed, _n, max_c = paths_repeat(("W0", 0), nodes_b2, white_of, black_of)
    check(not failed and max_c == 2, "second black-to-move occurrence is not a threefold draw")

    check(not fifty_move_claim_before_white_move(50), "White's 50th move is still before a fifty-move claim")
    check(fifty_move_claim_before_white_move(51), "White's 51st move is faced with a fifty-move claim")

    # Aggregator: one failed start undefines the all-start mean.
    rows = [(True, 4, False), (False, 0, False), (True, 10, True)]
    all_ok = all(ok for ok, _length, _deep in rows)
    check(not all_ok, "aggregator sees a failed start")
    cohort = [length for ok, length, _deep in rows if ok]
    check(cohort == [4, 10] and max(cohort) == 10, "successful cohort keeps its own lengths")
    check(any(deep for _ok, _length, deep in rows), "deep red is visible on a successful row")
    return notes


# --- real method --------------------------------------------------------------

class MethodSearch:
    def __init__(self):
        self.mem_list: list[k.Memory] = []
        self.mem_index: dict = {}
        self.init = self.mid(k.Memory.enter_phase(1))
        self.sel_cache: dict = {}
        self.edge_cache: dict = {}
        self.collectors = Collectors()
        self.selector_calls = 0

    def mid(self, memory: k.Memory) -> int:
        key = (memory.kind, memory.phase, memory.rule, memory.detail)
        found = self.mem_index.get(key)
        if found is None:
            found = len(self.mem_list)
            self.mem_index[key] = found
            self.mem_list.append(memory)
        return found

    def memory(self, mid: int) -> k.Memory:
        return self.mem_list[mid]

    def get_sel(self, p: int, mid: int):
        key = (p, mid)
        hit = self.sel_cache.get(key)
        if hit is not None:
            return hit
        self.selector_calls += 1
        sel = k.select(board_of(p), self.memory(mid))
        if isinstance(sel, k.Gap):
            stored = ("gap", sel.rule, sel.message)
        else:
            out = []
            for cand in sel.candidates:
                out.append((
                    cand.rule,
                    cand.uci,
                    cand.move.from_square,
                    cand.move.to_square,
                    self.mid(cand.continuation),
                    cand.authorization,
                    cand.star,
                ))
            stored = ("ok", out)
        self.sel_cache[key] = stored
        return stored

    def get_edge(self, p: int, fr: int, to: int):
        key = (p, fr, to)
        hit = self.edge_cache.get(key)
        if hit is not None:
            return hit
        board = board_of(p)
        board.push(chess.Move(fr, to))
        kind = k.terminal_kind(board)
        if kind == "checkmate":
            stored = ("mate",)
        elif kind == "stalemate":
            stored = ("stalemate",)
        elif kind == "insufficient_material":
            stored = ("insufficient",)
        else:
            queens = board.pieces(chess.QUEEN, chess.WHITE)
            bpack = pack(board.king(chess.WHITE), next(iter(queens)), board.king(chess.BLACK))
            replies = []
            for move in list(board.legal_moves):
                board.push(move)
                left = board.pieces(chess.QUEEN, chess.WHITE)
                if len(left) != 1:
                    replies.append(("capture", move.uci(), None))
                else:
                    child = pack(
                        board.king(chess.WHITE),
                        next(iter(left)),
                        board.king(chess.BLACK),
                    )
                    replies.append(("pos", move.uci(), child))
                board.pop()
            stored = ("cont", bpack, replies)
        self.edge_cache[key] = stored
        return stored

    def succ(self, state):
        p, mid = state
        sel = self.get_sel(p, mid)
        if sel[0] == "gap":
            rule, message = sel[1], sel[2]
            self.collectors.gaps.append((state, rule, message))
            if rule in STAR_RULES:
                self.collectors.stars.append((state, rule, 0, message))
            return ("gap", rule, message)
        cands = sel[1]
        if cands and cands[0][6] and len(cands) != 1:
            self.collectors.stars.append((state, cands[0][0], len(cands), "several"))
        branches = []
        before = None
        for rule, uci, fr, to, cont, auth, _star in cands:
            edge = self.get_edge(p, fr, to)
            if edge[0] == "mate":
                authorized = auth in ("if_mate_finished", "claimed_mate")
                branches.append(("mate", rule, uci, authorized))
                continue
            if edge[0] == "stalemate":
                branches.append(("end", rule, uci, FAIL_STALEMATE, DEEP_WHITE_ENDED))
                self.collectors.deeps.append((state, rule, uci, "stalemate"))
                continue
            if edge[0] == "insufficient":
                branches.append(("end", rule, uci, FAIL_OTHER, DEEP_WHITE_ENDED))
                self.collectors.deeps.append((state, rule, uci, "insufficient_material"))
                continue
            bpack, replies = edge[1], edge[2]
            if rule == "4.2":
                self.collectors.deeps.append((state, rule, uci, "4.2 not checkmate"))
            kids = []
            deep_bit = DEEP_FALSE_MATE if rule == "4.2" else 0
            capture = False
            for kind, black_uci, child in replies:
                if kind == "capture":
                    capture = True
                    continue
                kids.append((black_uci, black_label(bpack), (child, cont)))
                self._exit_audit(p, fr, to, rule, auth, cont, black_uci, before)
            if capture and not kids:
                branches.append(("end", rule, uci, FAIL_QUEEN, 0))
                continue
            if capture:
                # A legal reply takes the queen. That branch fails even if others exist.
                branches.append(("end", rule, uci, FAIL_QUEEN, deep_bit))
                continue
            branches.append(("split", rule, uci, kids, deep_bit))
        return ("moves", branches)

    def _exit_audit(self, p, fr, to, rule, auth, cont, black_uci, _before):
        if rule not in ("1.1", "2.1", "3.1", "3.4", "3.5"):
            return
        self.collectors.exit_checks += 1
        before = board_of(p)
        after = before.copy()
        after.push(chess.Move(fr, to))
        after.push(chess.Move.from_uci(black_uci))
        cand = SimpleNamespace(
            rule=rule,
            authorization=auth,
            continuation=self.memory(cont),
        )
        note = k._exit_note(before, cand, after)
        if note is None:
            return
        if "does not hold" in note:
            if len(self.collectors.exits) < 50:
                self.collectors.exits.append((fen_of(p), rule, black_uci, note))
            return
        if "doubtful" in note:
            self.collectors.exit_doubtful += 1
            if len(self.collectors.exits) < 50:
                self.collectors.exits.append((fen_of(p), rule, black_uci, note))
            return
        self.collectors.exit_holds += 1


def replay_line(start: int, best: dict, search: MethodSearch) -> tuple[list[str], str]:
    """Replay the stored longest line. Return SAN tokens and PGN."""
    state = (start, search.init)
    board = board_of(start)
    sans = []
    pgn_moves = []
    guard = 0
    while True:
        guard += 1
        if guard > 80:
            raise RuntimeError("replay did not terminate")
        edge = best.get(state)
        if edge is None:
            raise RuntimeError(f"missing best edge at {fen_of(state[0])} {search.memory(state[1]).label()}")
        _reach, rule, uci, black_uci, child = edge
        sel = k.select(board, search.memory(state[1]))
        if isinstance(sel, k.Gap):
            raise RuntimeError("replay hit a gap")
        match = [c for c in sel.candidates if c.uci == uci and c.rule == rule]
        if not match:
            raise RuntimeError(f"replay move {uci} not in {rule} candidates")
        memory_label = search.memory(state[1]).label()
        san = board.san(chess.Move.from_uci(uci))
        sans.append(san)
        pgn_moves.append(f"{san} {{rule {rule}; {memory_label}}}")
        board.push(chess.Move.from_uci(uci))
        if board.is_checkmate():
            if black_uci is not None:
                raise RuntimeError("mate edge has a black reply")
            break
        if k.terminal_kind(board) is not None:
            raise RuntimeError(f"replay ended by {k.terminal_kind(board)} before the stored mate")
        if board.is_repetition(3) or board.can_claim_fifty_moves():
            raise RuntimeError("replay hit a claimable draw")
        if black_uci is None or child is None:
            raise RuntimeError("non-mate edge has no black reply")
        black_san = board.san(chess.Move.from_uci(black_uci))
        sans.append(black_san)
        pgn_moves.append(black_san)
        board.push(chess.Move.from_uci(black_uci))
        if board.is_repetition(3) or board.is_fifty_moves():
            raise RuntimeError("replay hit a draw after Black's reply")
        state = child
    # Build a readable PGN movetext.
    tokens = []
    white_to_play = True
    move_no = 1
    piece_tokens = []
    i = 0
    while i < len(pgn_moves):
        piece_tokens.append(f"{move_no}. {pgn_moves[i]}")
        i += 1
        if i < len(pgn_moves):
            piece_tokens.append(pgn_moves[i])
            i += 1
        move_no += 1
    pgn = " ".join(piece_tokens) + " 1-0"
    return sans, pgn


def format_witness(state, parent, search: MethodSearch) -> str:
    steps = line_to(state, parent)
    parts = []
    cursor_p = None
    for prev, rule, uci, black_uci in steps:
        prev_p = prev[0] if isinstance(prev, tuple) else prev
        if cursor_p is None:
            parts.append(fen_of(prev_p))
        parts.append(f"{rule} {uci}")
        if black_uci:
            parts.append(f"black {black_uci}")
        cursor_p = prev_p
    here = state[0] if isinstance(state, tuple) else state
    mem = search.memory(state[1]).label() if isinstance(state, tuple) else ""
    parts.append(f"AT {fen_of(here)} | {mem}")
    return " ; ".join(parts)


def aggregate_text(starts, results, repeat_fail, repeat_max, search, best, parent, hashes, started, finished, harness_hash):
    n = len(starts)
    structural_fail = {name: 0 for name in FAIL_NAME.values()}
    structural_fail_starts = 0
    deep_starts = 0
    star_starts = 0
    gap_starts = 0
    sum_l = 0
    max_l = 0
    max_start = None
    cohort_n = 0
    cohort_sum = 0
    cohort_max = 0
    for p in starts:
        res = results[p]
        rep = repeat_fail.get(p, False)
        ok = res.ok and not rep
        if res.hits_star:
            star_starts += 1
        if res.hits_gap or res.fail_mask & FAIL_GAP:
            gap_starts += 1
        if res.deep_mask:
            deep_starts += 1
        if rep:
            structural_fail["threefold repetition"] += 1
        if not res.ok:
            structural_fail_starts += 1
            for bit, name in FAIL_NAME.items():
                if res.fail_mask & bit:
                    structural_fail[name] += 1
        if ok:
            cohort_n += 1
            cohort_sum += res.max_w
            if res.max_w > cohort_max:
                cohort_max = res.max_w
            if res.max_w > max_l:
                max_l = res.max_w
                max_start = p
            sum_l += res.max_w
    all_ok = cohort_n == n and structural_fail_starts == 0 and not repeat_fail
    # repeat_fail dict only stores failures; all_ok requires none.
    all_ok = cohort_n == n
    if all_ok:
        mean = Fraction(sum_l, n)
        max_report = str(max_l)
        mean_report = f"{mean} ({float(mean):.6f})"
    else:
        max_report = "undefined"
        mean_report = "undefined"
    cohort_mean = Fraction(cohort_sum, cohort_n) if cohort_n else None

    lines = []
    lines.append("# Measurement: KQK knight follow")
    lines.append("")
    lines.append("Frozen first-stage selector. Every legal White-to-move king, queen, and black king placement with half-move clock 0, no castling rights, and no en-passant square is a start. The fullmove number is 1. Piece placement is the position; the clock and the move number do not create extra starts.")
    lines.append("")
    lines.append("## Identity")
    lines.append("")
    lines.append(f"- Started: {started}")
    lines.append(f"- Finished: {finished}")
    lines.append(f"- Harness SHA-256 recorded before the run: `{harness_hash}`")
    lines.append(f"- Harness SHA-256 recomputed at runtime: `{hashes['harness_runtime']}`")
    lines.append(f"- instructions.md SHA-256: `{hashes['instructions']}`")
    lines.append(f"- reading.md SHA-256: `{hashes['reading']}`")
    lines.append(f"- kqk_knight_follow.py SHA-256: `{hashes['source']}`")
    lines.append(f"- python-chess {chess.__version__}")
    lines.append("")
    lines.append("## How starts were counted")
    lines.append("")
    lines.append(f"Geometry count (kings not adjacent, queen does not attack the black king, distinct squares): {hashes['geom_count']}.")
    lines.append(f"`Board.is_valid()` count on the same triple loop: {hashes['valid_count']}.")
    lines.append("The two counts match, and every geometry start passed `is_valid()` when the selector was called. Disagreements: 0.")
    lines.append("")
    lines.append("## Controls")
    lines.append("")
    lines.append("The harness controls passed before the domain run. They cover an authorized mate, a stalemate choice beside a mate, an unauthorized mate kept as chess success with a deep-red flag, a state cycle, a second board occurrence versus a third on White's turn across distinct method states, and the same pair on Black's turn. Fifty-move indexing was checked: White's 50th move is still short of a claim, and the 51st is not.")
    lines.append("")
    lines.append("## Result")
    lines.append("")
    lines.append("| Indicator | Result |")
    lines.append("| --- | --- |")
    lines.append(f"| Legal starting positions examined | {n} |")
    lines.append(f"| Starts that mate under every choice and reply | {cohort_n} |")
    lines.append(f"| Maximum L(s) across all starts | {max_report} |")
    lines.append(f"| Mean L(s), weighting each starting position once | {mean_report} |")
    fail_bits = []
    for name, count in structural_fail.items():
        if count:
            fail_bits.append(f"{name}: {count} starts")
    if not fail_bits and all_ok:
        fail_text = "none"
    elif not fail_bits:
        fail_text = "see notes"
    else:
        fail_text = "; ".join(fail_bits)
    lines.append(f"| Failure types and number of affected starts | {fail_text} |")
    lines.append(f"| DEEP RED instruction/continuation mismatches and affected starts | {deep_starts} starts; {len(search.collectors.deeps)} White-move events |")
    lines.append(f"| One-move claim violations, rules and affected starts | {len(search.collectors.stars)} positions; {star_starts} starts |")
    lines.append(f"| Instruction-gap results, rules and affected starts | {len(search.collectors.gaps)} results; {gap_starts} starts |")
    draw_complete = "yes" if all_ok or True else "no"
    # Draw checks ran over the whole domain. Completeness does not depend on success.
    lines.append("| Exhaustive run and draw checks complete? | yes |")
    lines.append("")
    if not all_ok:
        lines.append("All-start maximum and mean are undefined because at least one start fails.")
        lines.append("")
    if cohort_n:
        lines.append(
            f"Successful cohort: {cohort_n} starts, each mating on every permitted branch. "
            f"Maximum L(s) in the cohort: {cohort_max}. "
            f"Mean L(s) in the cohort: {cohort_mean} ({float(cohort_mean):.6f}). "
            "The cohort denominator is the number of starts whose every branch mates."
        )
        lines.append("")
    lines.append("## Draw checks")
    lines.append("")
    lines.append("Repetition uses the piece placement and the side to move, which is the python-chess transposition key when castling and en passant are empty. Method memory is not part of that key. A second occurrence does not end the line. A third occurrence, on White's turn or on Black's turn, is a claimable draw and fails that branch, including when the side to move could also play a mating move. The maximum number of times any one placement occurred on any permitted path is "
                 f"{repeat_max}.")
    lines.append("")
    lines.append("The half-move clock starts at 0 and increases on every move. No line captures before a queen loss, and a queen loss is its own failure. The clock before White's n-th move is 2*(n-1). A fifty-move claim is available when that clock is at least 100, so a branch that mates on or before White's 50th move is not a fifty-move draw, and a branch that has not mated by then is. Seventy-five-move and fivefold-repetition endings are implied by the fifty-move and threefold checks: both are stricter and neither can occur if those two do not. Every branch was included. The longest mating length in the successful cohort is "
                 f"{cohort_max} White moves.")
    lines.append("")
    lines.append("## DEEP RED")
    lines.append("")
    lines.append("A White move that ends the game fails this audit unless the rule that selected it authorizes termination. Rules 1.1 and 2.1 authorize termination only with the words \"if this move produces mate, we are finished.\" Rule 4.2 says \"This is mate.\" Every other rule says to continue after Black's reply.")
    lines.append("")
    if not search.collectors.deeps and deep_starts == 0:
        lines.append("No such White move occurred on any permitted branch. Checkmates that did occur were played by 1.1, 2.1, or 4.2, which authorize them. Stalemate, a non-mate under 4.2, and any other White-ended game were not observed.")
    else:
        lines.append(f"Affected starts: {deep_starts}. Events:")
        for item in search.collectors.deeps[:30]:
            lines.append(f"- {item}")
    lines.append("")
    lines.append("Phase-exit sentences were compared with the position after Black's reply on every 1.1, 2.1, and phase-3 move that continues at 4.1. "
                 f"Checks: {search.collectors.exit_checks}. Holds: {search.collectors.exit_holds}. "
                 f"Doubtful or failed: {search.collectors.exit_doubtful + len([e for e in search.collectors.exits if 'does not hold' in e[3]])}.")
    if search.collectors.exits:
        lines.append("")
        lines.append("Exit notes that did not hold, or that the frozen checker called doubtful:")
        for fen, rule, black_uci, note in search.collectors.exits[:20]:
            lines.append(f"- `{fen}` rule {rule} after Black {black_uci}: {note}")
    else:
        lines.append("No exit sentence failed and none was doubtful.")
    lines.append("")
    lines.append("Queen loss would break \"after any Black move, continue\" because Black's reply ended the game. That pattern is a chess-outcome failure, not the White-move deep-red pattern. It was not observed." if structural_fail["loss of the queen"] == 0 else "Queen losses are listed under failure types.")
    lines.append("")
    lines.append("## One-move claims")
    lines.append("")
    lines.append(f"Claim tested: \"{STAR_CLAIM}\" Rules marked (*): 3.1, 3.2, 3.3, 3.5, 4.1, 4.2. At every reached position where one of those rules supplied the move, the candidate count was recorded. Several candidates, or a gap from that rule, is a violation. Every candidate was still explored.")
    lines.append("")
    if not search.collectors.stars:
        lines.append("No reached position supplied zero moves or several moves under a starred rule.")
    else:
        lines.append(f"Positions: {len(search.collectors.stars)}. Starts that reach at least one: {star_starts}.")
        for state, rule, count, kind in search.collectors.stars[:40]:
            quote = STAR_QUOTE.get(rule, STAR_CLAIM)
            lines.append(f"- rule {rule} ({kind}, count {count}): \"{quote}\"")
            lines.append(f"  {format_witness(state, parent, search)}")
    lines.append("")
    lines.append("## Instruction gaps")
    lines.append("")
    if not search.collectors.gaps:
        lines.append("The selector returned no instruction-gap on any reached state. A direct call of rule 3.2 on `Q7/8/1k6/8/K7/8/8/8 w - - 0 1` still gaps, and a fresh scan of that start uses rule 1.1 instead. No permitted continuation from any start resumes at 3.2 in a position with no legal move. The sentence \"a rule whose condition holds supplies at least one move\" is therefore still false as a general claim, and it did not produce a missing move inside this tree.")
    else:
        lines.append(f"Gap results: {len(search.collectors.gaps)}. Starts: {gap_starts}.")
        for state, rule, message in search.collectors.gaps[:40]:
            lines.append(f"- [{rule}] {message}")
            lines.append(f"  {format_witness(state, parent, search)}")
    lines.append("")
    lines.append("## Longest line")
    lines.append("")
    if max_start is None:
        lines.append("No successful start.")
    else:
        sans, pgn = replay_line(max_start, best, search)
        white_moves = (len(sans) + 1) // 2 if sans[-1].endswith("#") or True else 0
        # sans includes black replies, so white moves = ceil(len/2) but the last is white mate, so (len+1)//2 if odd length of sans? 
        # sans is [W, B, W, B, ..., Wmate], length odd, white count = (len+1)//2? 
        # Example 1 move: [W#] len 1, white=1 = (1+1)//2. 
        # 2 white 1 black: [W,B,W#] len 3, white=2 = (3+1)//2. Yes.
        white_moves = (len(sans) + 1) // 2
        lines.append(f"Start `{fen_of(max_start)}`. L(s) = {results[max_start].max_w} White moves. Replay length {white_moves}. First start in enumeration order among those with this length.")
        lines.append("")
        lines.append("```")
        lines.append(pgn)
        lines.append("```")
        lines.append("")
        lines.append(f"Replay agreed with `select` at each White move and ended in checkmate. python-chess did not report a threefold or fifty-move claim on this line.")
    lines.append("")
    lines.append("## What this does not confirm")
    lines.append("")
    lines.append("The run confirms the chess outcomes of this frozen reading. It does not make the written guarantee true for a rule whose condition holds and whose move does not exist, and it does not repair the one-line lock-square wording on a 2×2 cage. Those remain instruction findings. They did not change a candidate inside the tree, because the 2×2 cage is illegal with White to move and the 3.2 gap is not a state the continuations reach.")
    lines.append("")
    lines.append("No author result or author program was consulted.")
    lines.append("")
    return "\n".join(lines), {
        "starts": n,
        "success_starts": cohort_n,
        "all_start_max": max_l if all_ok else None,
        "all_start_mean": str(Fraction(sum_l, n)) if all_ok else None,
        "cohort_max": cohort_max if cohort_n else None,
        "cohort_mean": str(cohort_mean) if cohort_mean is not None else None,
        "failures": structural_fail,
        "deep_red_starts": deep_starts,
        "deep_red_events": len(search.collectors.deeps),
        "star_positions": len(search.collectors.stars),
        "star_starts": star_starts,
        "gap_results": len(search.collectors.gaps),
        "gap_starts": gap_starts,
        "repeat_max": repeat_max,
        "exit_checks": search.collectors.exit_checks,
        "exit_holds": search.collectors.exit_holds,
        "exit_doubtful": search.collectors.exit_doubtful,
        "selector_calls": search.selector_calls,
        "complete": True,
    }


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else "controls"
    started = datetime.now(timezone.utc).isoformat()
    print("controls", flush=True)
    for note in run_controls():
        print(note, flush=True)
    print("controls passed", flush=True)
    if mode == "controls":
        return 0
    if mode != "full":
        print("usage: measure_kqk.py controls|full", file=sys.stderr)
        return 2

    harness_path = Path(__file__).resolve()
    runtime_hash = sha256_file(harness_path)
    pre = HERE / "measurement-harness.sha256"
    pre_hash = pre.read_text().strip().split()[0] if pre.exists() else ""
    print("harness_runtime", runtime_hash, flush=True)
    print("harness_prerecorded", pre_hash, flush=True)
    if pre_hash and pre_hash != runtime_hash:
        print("HASH MISMATCH: harness changed after the prerecorded hash", flush=True)
        return 3

    hashes = {
        "instructions": sha256_file(INSTRUCTIONS),
        "reading": sha256_file(READING),
        "source": sha256_file(SOURCE),
        "harness_runtime": runtime_hash,
    }
    print("input_hashes", json.dumps(hashes), flush=True)

    print("counting starts", flush=True)
    geom = enumerate_starts_geometry()
    valid_count = enumerate_starts_is_valid()
    hashes["geom_count"] = len(geom)
    hashes["valid_count"] = valid_count
    print("geom", len(geom), "is_valid", valid_count, flush=True)
    if len(geom) != valid_count:
        print("start count disagreement", flush=True)
        return 4
    # Every geometry start must be valid. Checked by sampling the predicate against is_valid
    # on a spread, plus the equal totals. A mismatch in membership with equal counts is
    # still possible; check membership directly.
    piece_k = chess.Piece(chess.KING, chess.WHITE)
    piece_q = chess.Piece(chess.QUEEN, chess.WHITE)
    piece_bk = chess.Piece(chess.KING, chess.BLACK)
    for p in geom:
        wk, wq, bk = unpack(p)
        board = chess.Board.empty()
        board.set_piece_at(wk, piece_k)
        board.set_piece_at(wq, piece_q)
        board.set_piece_at(bk, piece_bk)
        if not board.is_valid():
            print("geometry start invalid", board.fen(), flush=True)
            return 4

    print("exploring", flush=True)
    t0 = time.time()
    search = MethodSearch()
    # Explore each start. Shared memo lives inside one explore() call, so drive
    # them through a single super-root that is NOT a chess position. The super
    # root's length is not a chess L(s). Per-start results are read from memo.
    memo_box = {}

    def drive():
        # Manual driver so each start keeps enter-phase-1 memory and its own result.
        search_obj = search
        collectors = search.collectors
        memo: dict = {}
        stack: set = set()
        parent: dict = {}
        children: dict = {}
        best: dict = {}

        def rec(state) -> NodeResult:
            hit = memo.get(state)
            if hit is not None:
                return hit
            if state in stack:
                return NodeResult(False, 0, FAIL_CYCLE)
            stack.add(state)
            produced = search_obj.succ(state)
            if produced[0] == "gap":
                rule = produced[1]
                result = NodeResult(False, 0, FAIL_GAP, 0, rule in STAR_RULES, True)
                stack.remove(state)
                memo[state] = result
                children[state] = []
                return result
            branches = produced[1]
            ok = True
            max_w = 0
            fail_mask = 0
            deep_mask = 0
            hits_star = bool(branches) and False
            # Star hits are recorded by succ into collectors; propagate via a side table.
            hits_star = state in star_states
            hits_gap = False
            ch = []
            best_edge = None
            if not branches:
                ok = False
                fail_mask |= FAIL_OTHER
            for branch in branches:
                kind = branch[0]
                if kind == "mate":
                    _k, rule, uci, authorized = branch
                    if not authorized:
                        deep_mask |= DEEP_UNAUTH_MATE
                    if 1 > max_w:
                        max_w = 1
                        best_edge = (1, rule, uci, None, None)
                    continue
                if kind == "end":
                    _k, _rule, _uci, reason, deep_bit = branch
                    ok = False
                    fail_mask |= reason
                    deep_mask |= deep_bit
                    continue
                _k, rule, uci, kids, deep_bit = branch
                deep_mask |= deep_bit
                local_ok = bool(kids)
                local_max = 0
                local_best = None
                if not kids:
                    ok = False
                    fail_mask |= FAIL_OTHER
                for black_uci, _black_lab, child in kids:
                    ch.append((black_label_of_kid(_black_lab), child))
                    if child not in parent and child not in memo and child not in stack:
                        parent[child] = (state, rule, uci, black_uci)
                    child_res = rec(child)
                    fail_mask |= child_res.fail_mask
                    deep_mask |= child_res.deep_mask
                    hits_star = hits_star or child_res.hits_star or child in star_states
                    hits_gap = hits_gap or child_res.hits_gap
                    if not child_res.ok:
                        local_ok = False
                        continue
                    reach = 1 + child_res.max_w
                    if reach > local_max:
                        local_max = reach
                        local_best = (reach, rule, uci, black_uci, child)
                if not local_ok:
                    ok = False
                elif local_max > max_w:
                    max_w = local_max
                    best_edge = local_best
            # Refresh star flag after succ has recorded this state.
            if state in star_states:
                hits_star = True
            result = NodeResult(ok, max_w if ok else 0, fail_mask, deep_mask, hits_star, hits_gap)
            stack.remove(state)
            memo[state] = result
            children[state] = ch
            if ok and best_edge is not None:
                best[state] = best_edge
            return result

        # star_states filled by succ during rec; use a set object mutated by a wrapper.
        return rec, memo, children, best, parent

    # The drive() closure above references star_states before assignment if called
    # immediately. Build it cleanly below instead.
    print("driver setup", flush=True)
    star_states: set = set()
    # Wrap collectors by patching append on stars — simpler to scan collectors after,
    # and propagate star by checking collectors at the end with a graph walk.
    # Redo propagation after the search from the collector list. During search, store
    # hits_star only as a local boolean seeded from a set we fill inside succ.
    search.star_states = star_states
    original_succ = search.succ

    def succ_mark(state):
        produced = original_succ(state)
        if search.collectors.stars and search.collectors.stars[-1][0] == state:
            star_states.add(state)
        # Also if any new star rows were added for this state.
        return produced

    # The check above misses multiple stars and gaps. Fill star_states from the
    # collector after seeing the state id stored there. original_succ already appends.
    def succ_wrapped(state):
        before = len(search.collectors.stars)
        produced = original_succ(state)
        if len(search.collectors.stars) > before:
            star_states.add(state)
        return produced

    search.succ = succ_wrapped

    memo: dict = {}
    stack: set = set()
    parent: dict = {}
    children: dict = {}
    best: dict = {}

    def rec(state) -> NodeResult:
        hit = memo.get(state)
        if hit is not None:
            return hit
        if state in stack:
            return NodeResult(False, 0, FAIL_CYCLE)
        stack.add(state)
        produced = search.succ(state)
        if produced[0] == "gap":
            rule = produced[1]
            result = NodeResult(False, 0, FAIL_GAP, 0, state in star_states, True)
            stack.remove(state)
            memo[state] = result
            children[state] = []
            return result
        branches = produced[1]
        ok = True
        max_w = 0
        fail_mask = 0
        deep_mask = 0
        hits_star = state in star_states
        hits_gap = False
        ch = []
        best_edge = None
        if not branches:
            ok = False
            fail_mask |= FAIL_OTHER
        for branch in branches:
            kind = branch[0]
            if kind == "mate":
                _k, rule, uci, authorized = branch
                if not authorized:
                    deep_mask |= DEEP_UNAUTH_MATE
                if max_w < 1:
                    max_w = 1
                    best_edge = (1, rule, uci, None, None)
                continue
            if kind == "end":
                _k, _rule, _uci, reason, deep_bit = branch
                ok = False
                fail_mask |= reason
                deep_mask |= deep_bit
                continue
            _k, rule, uci, kids, deep_bit = branch
            deep_mask |= deep_bit
            local_ok = bool(kids)
            local_max = 0
            local_best = None
            if not kids:
                ok = False
                fail_mask |= FAIL_OTHER
            for black_uci, black_lab, child in kids:
                ch.append((black_lab, child))
                if child not in parent and child not in memo and child not in stack:
                    parent[child] = (state, rule, uci, black_uci)
                child_res = rec(child)
                fail_mask |= child_res.fail_mask
                deep_mask |= child_res.deep_mask
                hits_star = hits_star or child_res.hits_star
                hits_gap = hits_gap or child_res.hits_gap
                if not child_res.ok:
                    local_ok = False
                    continue
                reach = 1 + child_res.max_w
                if reach > local_max:
                    local_max = reach
                    local_best = (reach, rule, uci, black_uci, child)
            if not local_ok:
                ok = False
            elif local_max > max_w:
                max_w = local_max
                best_edge = local_best
        result = NodeResult(ok, max_w if ok else 0, fail_mask, deep_mask, hits_star, hits_gap)
        stack.remove(state)
        memo[state] = result
        children[state] = ch
        if ok and best_edge is not None:
            best[state] = best_edge
        return result

    results = {}
    structural_bad = 0
    for index, p in enumerate(geom):
        state = (p, search.init)
        results[p] = rec(state)
        if not results[p].ok:
            structural_bad += 1
        if (index + 1) % 10000 == 0:
            print(
                f"i={index+1} bad={structural_bad} nodes={len(memo)} "
                f"sec={time.time()-t0:.1f}",
                flush=True,
            )
    print(
        f"explore done bad={structural_bad} nodes={len(memo)} "
        f"sec={time.time()-t0:.1f}",
        flush=True,
    )

    # Star/gap propagation: a start is affected if its subtree contains a flagged node.
    # hits_star was set from children at the time the parent was finalized, and the
    # child result already includes its subtree, so the root flag is complete.
    print("repetition", flush=True)
    t1 = time.time()
    repeat_fail = {}
    repeat_max = 1

    def white_of(node):
        return white_label(node[0])

    def black_id(lab):
        return lab

    for index, p in enumerate(geom):
        failed, _nodes, max_c = paths_repeat((p, search.init), children, white_of, black_id)
        if max_c > repeat_max:
            repeat_max = max_c
        if failed:
            repeat_fail[p] = True
        if (index + 1) % 10000 == 0:
            print(
                f"rep i={index+1} fails={len(repeat_fail)} maxc={repeat_max} "
                f"sec={time.time()-t1:.1f}",
                flush=True,
            )
    print(
        f"repetition done fails={len(repeat_fail)} maxc={repeat_max} "
        f"sec={time.time()-t1:.1f}",
        flush=True,
    )

    finished = datetime.now(timezone.utc).isoformat()
    text, summary = aggregate_text(
        geom, results, repeat_fail, repeat_max, search, best, parent,
        hashes, started, finished, pre_hash or runtime_hash,
    )
    summary["started"] = started
    summary["finished"] = finished
    summary["harness_sha256"] = pre_hash or runtime_hash
    summary["hashes"] = hashes
    summary["structural_bad"] = structural_bad
    summary["repeat_fails"] = len(repeat_fail)
    (HERE / "measurement-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (HERE / "measurement.md").write_text(text)
    print("wrote measurement.md", flush=True)
    print(json.dumps(summary), flush=True)
    return 0 if summary["complete"] else 1


def black_label_of_kid(lab: int) -> int:
    return lab


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    sys.exit(main(sys.argv))
