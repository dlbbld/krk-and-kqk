#!/usr/bin/env python3
"""Generic, memory-bounded exhaustive measurement harness for the frozen KRK selector.

Key design guarantees:
1. Calls the frozen `krk_quarter_board.py` unmodified (or any pluggable selector
   for positive/negative controls) on every reached (board, MethodState).
2. Explores EVERY permitted White candidate (including tied moves and identical
   UCI moves with distinct continuations/next memories) and EVERY legal Black reply.
3. Checks claimable threefold board repetition on ACTUAL board history on BOTH
   White's and Black's turns across distinct method memories, distinguishing a
   second board occurrence (non-draw) from a third occurrence (draw failure).
4. Checks the 50-move limit (halfmove clock >= 100 without checkmate) exactly to
   the half-move, `(board, state)` cycles, stalemate, rook capture, illegal moves,
   instruction gaps, and mate-claim failures.
5. Audits every DEEP RED continuation mismatch (including unauthorized checkmate
   when the rule requires a Black reply), every phase exit state, and every `(*)`
   one-move claim, propagating all audit events through shared cached ancestors.
6. Memoization is 100% sound via prefix-independence (`min_external_ply`) plus
   over-approximating piece/bloom bitmasks; any possible overlap or 50-move
   boundary falls back to exact path DFS. Bounded cache eviction cannot change
   results.
7. Writes incremental per-start JSONL records, progress logs, exact integer
   summaries (never relying on floating-point sums), SHA-256 provenance hashes,
   and complete reproducible witness lines with instruction quotations.
"""

from __future__ import annotations

import argparse
from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import os
import resource
import sys
import time
from typing import Any, Callable, Iterable, Protocol

import chess

import krk_quarter_board as kqb

# ---------------------------------------------------------------------------
# Bitmask flags for failures and instruction-audit events
# ---------------------------------------------------------------------------

FAIL_INSTRUCTION_GAP = 1 << 0
FAIL_ILLEGAL_MOVE = 1 << 1
FAIL_STALEMATE = 1 << 2
FAIL_ROOK_CAPTURED = 1 << 3
FAIL_FIFTY_MOVE_DRAW = 1 << 4
FAIL_THREEFOLD_WHITE = 1 << 5
FAIL_THREEFOLD_BLACK = 1 << 6
FAIL_STATE_CYCLE = 1 << 7
FAIL_MATE_CLAIM_FAILED = 1 << 8

FAILURE_NAMES: dict[int, str] = {
    FAIL_INSTRUCTION_GAP: "instruction_gap",
    FAIL_ILLEGAL_MOVE: "illegal_move",
    FAIL_STALEMATE: "stalemate",
    FAIL_ROOK_CAPTURED: "rook_captured",
    FAIL_FIFTY_MOVE_DRAW: "fifty_move_draw",
    FAIL_THREEFOLD_WHITE: "threefold_repetition_white",
    FAIL_THREEFOLD_BLACK: "threefold_repetition_black",
    FAIL_STATE_CYCLE: "state_cycle",
    FAIL_MATE_CLAIM_FAILED: "mate_claim_failed",
}

AUDIT_DEEP_RED_CONT_CHECKMATE = 1 << 0
AUDIT_DEEP_RED_CONT_STALEMATE = 1 << 1
AUDIT_DEEP_RED_CONT_NO_REPLY = 1 << 2
AUDIT_DEEP_RED_MATE_FAILED = 1 << 3
AUDIT_DEEP_RED_ROOK_CAPTURED = 1 << 4
AUDIT_EXIT_STATE_MISMATCH = 1 << 5
AUDIT_STAR_ZERO = 1 << 6
AUDIT_STAR_MULTI = 1 << 7
AUDIT_INSTRUCTION_GAP = 1 << 8

AUDIT_NAMES: dict[int, str] = {
    AUDIT_DEEP_RED_CONT_CHECKMATE: "deep_red_continuation_checkmate",
    AUDIT_DEEP_RED_CONT_STALEMATE: "deep_red_continuation_stalemate",
    AUDIT_DEEP_RED_CONT_NO_REPLY: "deep_red_continuation_no_reply",
    AUDIT_DEEP_RED_MATE_FAILED: "deep_red_mate_claim_failed",
    AUDIT_DEEP_RED_ROOK_CAPTURED: "deep_red_rook_captured",
    AUDIT_EXIT_STATE_MISMATCH: "exit_state_mismatch",
    AUDIT_STAR_ZERO: "star_violation_zero",
    AUDIT_STAR_MULTI: "star_violation_multi",
    AUDIT_INSTRUCTION_GAP: "instruction_gap",
}

BLOOM_BITS = 4096
BLOOM_MASK = BLOOM_BITS - 1


def flags_to_names(mask: int, table: dict[int, str]) -> list[str]:
    return [name for bit, name in table.items() if mask & bit]


def sha256_file(path: str) -> str | None:
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


# Exact quotations from /work/instructions.md for witness reporting
RULE_QUOTATIONS: dict[str, str] = {
    "1.1": "If Black's king is in a corner and the kings are in opposition, perform the corner mating task.",
    "1.2": "If the rook can move to a square guarded by our king so that there is a valid quarter cage, do so - Then after any Black move, proceed to phase three.",
    "1.3": "If the rook can move to a square guarded by our king, do so - Then after any Black move, proceed to phase two.",
    "1.4": "Move the rook to our king's file or an adjacent file, or to our king's rank or an adjacent rank, to a square not attacked by Black's king - Then after any Black move, continue with 1.1.",
    "2.1": "If Black's king is in a corner and the kings are in opposition, perform the corner mating task.",
    "2.2": "If the rook can move to a square guarded by our king which builds a valid quarter cage, do so - Then after any Black move, proceed to phase three.",
    "2.3": "If the rook is on our king's rank, move it one square along its file, in either direction. Otherwise the rook is on our king's file: move it one square along its rank, in either direction - Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1.",
    "3.1": "* If the rook can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage - Then if after White's move there is a one-rank quarter cage or a one-file quarter cage, after any Black move, proceed to phase four. Otherwise, after any Black move, continue with 3.1.",
    "3.2.1": "1. King to shrink target. Move our king to the king shrink target. *",
    "3.2.2": "2. Shrink with rook. After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file. * If after the rook move there is a one-rank quarter cage or a one-file quarter cage, then after Black's reply proceed to phase four. Otherwise, after Black's reply continue with 3.1.",
    "3.3": "* If our king is at king distance one from a king shrink target but cannot move onto it because Black's king attacks it: ... Then after any Black move, continue with 3.1.",
    "3.4": "Move our king along its rank onto the rook's file, or along its file onto the rook's rank. Either move may be chosen. Then after any Black move, continue with 3.1.",
    "4.R1": "* If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage - Then after any Black move, continue with 4.R1.",
    "4.R2": "* If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then after any Black move, continue with 5.R1.",
    "4.R3": "* If the kings share a file with one square between them, move our king onto the rook's file, guarding the rook - Then after any Black move, continue with 4.R1.",
    "4.R4": "* Approach the king cage lock square (4.R4) ... Then after any Black move, continue with 4.R1.",
    "4.F1": "* If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage - Then after any Black move, continue with 4.F1.",
    "4.F2": "* If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then after any Black move, continue with 5.F1.",
    "4.F3": "* If the kings share a rank with one square between them, move our king onto the rook's rank, guarding the rook - Then after any Black move, continue with 4.F1.",
    "4.F4": "* Approach the king cage lock square (4.F4) ... Then after any Black move, continue with 4.F1.",
    "5.R1": "* If Black's king is in the quarter cage's corner, move the rook along its file onto Black's king's rank. That is mate.",
    "5.R2.1": "1. Rook waiting move. Move the rook one square along its file to the square guarded by our king. *",
    "5.R2.2": "2. Rank mate. After Black's reply, move the rook along its file onto Black's king's rank. That is mate. *",
    "5.F1": "* If Black's king is in the quarter cage's corner, move the rook along its rank onto Black's king's file. That is mate.",
    "5.F2.1": "1. Rook waiting move. Move the rook one square along its rank to the square guarded by our king. *",
    "5.F2.2": "2. File mate. After Black's reply, move the rook along its rank onto Black's king's file. That is mate. *",
    "Corner.A.1": "1. Prepare rook waiting move. Move the rook along its rank to the file two files away from the kings' edge file. *",
    "Corner.A.2": "2. Rook waiting move. After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. *",
    "Corner.A.3": "3. Rank mate. After Black's reply, move the rook along its file onto Black's king's rank. This is mate. *",
    "Corner.A.mate": "1. Rank mate. Move the rook along its file onto Black's king's rank. This is mate. *",
    "Corner.B.1": "1. Prepare rook waiting move. Move the rook along its file to the rank two ranks away from the kings' edge rank. *",
    "Corner.B.2": "2. Rook waiting move. After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. *",
    "Corner.B.3": "3. File mate. After Black's reply, move the rook along its rank onto Black's king's file. This is mate. *",
    "Corner.B.mate": "1. File mate. Move the rook along its rank onto Black's king's file. This is mate. *",
}


def quote_for_rule(rule_id: str) -> str:
    if rule_id in RULE_QUOTATIONS:
        return RULE_QUOTATIONS[rule_id]
    if "->" in rule_id:
        tail = rule_id.split("->", 1)[1]
        if tail in RULE_QUOTATIONS:
            return RULE_QUOTATIONS[tail]
    return "(see instructions.md or control selector definition)"


# ---------------------------------------------------------------------------
# Fast KRK board keys & exact legal start enumeration
# ---------------------------------------------------------------------------

def pack_board_key(wk: int, wr: int | None, bk: int, is_black_turn: bool) -> int:
    wr_code = 64 if wr is None else wr
    return ((1 if is_black_turn else 0) << 19) | (wk << 13) | (wr_code << 6) | bk


def unpack_board_key(bkey: int) -> tuple[int, int | None, int, bool]:
    bk = bkey & 63
    wr_code = (bkey >> 6) & 127
    wk = (bkey >> 13) & 63
    is_black = bool(bkey >> 19)
    return wk, (None if wr_code == 64 else wr_code), bk, is_black


def board_key_from_board(board: chess.Board) -> int:
    if board.castling_rights or board.ep_square is not None:
        raise ValueError(f"Expected no castling/ep in KRK measurement: {board.fen()}")
    wk, wr, bk = kqb.get_krk_pieces(board)
    return pack_board_key(wk, wr, bk, board.turn == chess.BLACK)


def bloom_bit(bkey: int) -> int:
    # Full-width deterministic 32-bit avalanche mix of all bits (including turn_bit=19) into 3 bits of 4096-bit filter
    x = ((bkey ^ 0x5A3C96F1) * 0x45D9F3B) & 0xFFFFFFFF
    x = ((x ^ (x >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
    x = x ^ (x >> 16)
    h1 = x & BLOOM_MASK
    h2 = (x >> 12) & BLOOM_MASK
    y = ((x ^ 0x9E3779B1) * 0x27D4EB2D) & 0xFFFFFFFF
    h3 = (y >> 15) & BLOOM_MASK
    return (1 << h1) | (1 << h2) | (1 << h3)


def make_krk_board(wk: int, wr: int | None, bk: int, turn: bool = chess.WHITE, halfmove_clock: int = 0) -> chess.Board:
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    if wr is not None:
        b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.halfmove_clock = halfmove_clock
    b.fullmove_number = 1 + (halfmove_clock // 2)
    return b


def is_legal_krk_white_to_move(wk: int, wr: int, bk: int) -> bool:
    """Exact geometric legality test for KRK with White to move."""
    if wk == bk or wr == wk or wr == bk:
        return False
    wf, wrk = wk & 7, wk >> 3
    bf, br = bk & 7, bk >> 3
    if max(abs(wf - bf), abs(wrk - br)) <= 1:
        return False
    rf, rr = wr & 7, wr >> 3
    # Black king cannot be in check on White's turn:
    if rf == bf:
        # Legal iff WK lies strictly between WR and BK on this file
        if wf != bf:
            return False
        if not ((rr < wrk < br) or (br < wrk < rr)):
            return False
    elif rr == br:
        # Legal iff WK lies strictly between WR and BK on this rank
        if wrk != br:
            return False
        if not ((rf < wf < bf) or (bf < wf < rf)):
            return False
    return True


def enumerate_legal_krk_starts() -> list[tuple[int, int, int]]:
    """Return all legal KRK White-to-move triples (wk, wr, bk) in canonical order."""
    starts: list[tuple[int, int, int]] = []
    for wk in range(64):
        wf, wrk = wk & 7, wk >> 3
        for bk in range(64):
            bf, br = bk & 7, bk >> 3
            if max(abs(wf - bf), abs(wrk - br)) <= 1:
                continue
            for wr in range(64):
                if wr == wk or wr == bk:
                    continue
                rf, rr = wr & 7, wr >> 3
                if rf == bf:
                    if wf != bf or not ((rr < wrk < br) or (br < wrk < rr)):
                        continue
                elif rr == br:
                    if wrk != br or not ((rf < wf < bf) or (bf < wf < rf)):
                        continue
                starts.append((wk, wr, bk))
    return starts


def canonical_method_state(state: kqb.MethodState) -> kqb.MethodState:
    """Strip diagnostic `left_phase` so equivalent decision states share node keys."""
    if state.left_phase is None:
        return state
    return kqb.MethodState(
        mode=state.mode,
        phase=state.phase,
        rule=state.rule,
        manoeuvre=state.manoeuvre,
        manoeuvre_step=state.manoeuvre_step,
        phase4_branch=state.phase4_branch,
        rook_lock_sq=state.rook_lock_sq,
        king_lock_sq=state.king_lock_sq,
        left_phase=None,
    )


# ---------------------------------------------------------------------------
# Pluggable selector protocol (allows exact frozen selector OR control selectors)
# ---------------------------------------------------------------------------

class SelectorProtocol(Protocol):
    name: str

    def initial_state(self) -> Any: ...

    def canonical_state(self, state: Any) -> Any: ...

    def state_summary(self, state: Any) -> str: ...

    def evaluate_white_turn(self, board: chess.Board, state: Any) -> kqb.StepResult: ...

    def advance_after_black_reply(
        self, board_after_black: chess.Board, active_state: Any, cont: kqb.Continuation
    ) -> tuple[Any, tuple[str, ...]]: ...


class FrozenKRKSelector:
    """Direct unmodified wrapper around the frozen krk_quarter_board.py."""

    name = "frozen_krk_quarter_board"

    def initial_state(self) -> kqb.MethodState:
        return kqb.initial_state()

    def canonical_state(self, state: kqb.MethodState) -> kqb.MethodState:
        return canonical_method_state(state)

    def state_summary(self, state: kqb.MethodState) -> str:
        return state.summary()

    def evaluate_white_turn(self, board: chess.Board, state: kqb.MethodState) -> kqb.StepResult:
        return kqb.evaluate_white_turn(board, state)

    def advance_after_black_reply(
        self,
        board_after_black: chess.Board,
        active_state: kqb.MethodState,
        cont: kqb.Continuation,
    ) -> tuple[kqb.MethodState, tuple[str, ...]]:
        return kqb.advance_after_black_reply(board_after_black, active_state, cont)


# ---------------------------------------------------------------------------
# Compact cached transition & subgraph summary structures
# ---------------------------------------------------------------------------

class BlackReplyEdge:
    __slots__ = ("move_uci", "next_node_key", "rook_captured", "exit_mismatch_phase", "post_mismatches")

    def __init__(
        self,
        move_uci: str,
        next_node_key: int | None,
        rook_captured: bool,
        exit_mismatch_phase: int | None,
        post_mismatches: tuple[str, ...],
    ) -> None:
        self.move_uci = move_uci
        self.next_node_key = next_node_key
        self.rook_captured = rook_captured
        self.exit_mismatch_phase = exit_mismatch_phase
        self.post_mismatches = post_mismatches


class WhiteCandEdge:
    __slots__ = (
        "move_uci",
        "cont_kind",
        "cont_desc",
        "illegal",
        "post_w_bkey",
        "post_w_wk",
        "post_w_wr_code",
        "post_w_bk",
        "is_checkmate",
        "is_stalemate",
        "white_mismatches",
        "black_replies",
    )

    def __init__(
        self,
        move_uci: str,
        cont_kind: str,
        cont_desc: str,
        illegal: bool,
        post_w_bkey: int,
        post_w_wk: int,
        post_w_wr_code: int,
        post_w_bk: int,
        is_checkmate: bool,
        is_stalemate: bool,
        white_mismatches: tuple[str, ...],
        black_replies: tuple[BlackReplyEdge, ...],
    ) -> None:
        self.move_uci = move_uci
        self.cont_kind = cont_kind
        self.cont_desc = cont_desc
        self.illegal = illegal
        self.post_w_bkey = post_w_bkey
        self.post_w_wk = post_w_wk
        self.post_w_wr_code = post_w_wr_code
        self.post_w_bk = post_w_bk
        self.is_checkmate = is_checkmate
        self.is_stalemate = is_stalemate
        self.white_mismatches = white_mismatches
        self.black_replies = black_replies


class NodeTransition:
    __slots__ = (
        "selecting_rule",
        "active_state_summary",
        "single_move_claimed",
        "instruction_gap",
        "star_violation",
        "candidates",
    )

    def __init__(
        self,
        selecting_rule: str,
        active_state_summary: str,
        single_move_claimed: bool,
        instruction_gap: str | None,
        star_violation: bool,
        candidates: tuple[WhiteCandEdge, ...],
    ) -> None:
        self.selecting_rule = selecting_rule
        self.active_state_summary = active_state_summary
        self.single_move_claimed = single_move_claimed
        self.instruction_gap = instruction_gap
        self.star_violation = star_violation
        self.candidates = candidates


class SubgraphSummary:
    __slots__ = (
        "is_cycle_free",
        "no_50_cutoff",
        "all_branches_mate",
        "all_mates_authorized",
        "max_white_moves_mate",
        "max_plies_any",
        "failure_flags",
        "audit_flags",
        "audit_rule_pairs",
        "exit_mismatch_phases",
        "w_wk_mask",
        "w_wr_mask",
        "w_bk_mask",
        "b_wk_mask",
        "b_wr_mask",
        "b_bk_mask",
        "board_bloom",
    )

    def __init__(
        self,
        is_cycle_free: bool,
        no_50_cutoff: bool,
        all_branches_mate: bool,
        all_mates_authorized: bool,
        max_white_moves_mate: int,
        max_plies_any: int,
        failure_flags: int,
        audit_flags: int,
        audit_rule_pairs: frozenset[tuple[str, str]],
        exit_mismatch_phases: frozenset[int],
        w_wk_mask: int,
        w_wr_mask: int,
        w_bk_mask: int,
        b_wk_mask: int,
        b_wr_mask: int,
        b_bk_mask: int,
        board_bloom: int,
    ) -> None:
        self.is_cycle_free = is_cycle_free
        self.no_50_cutoff = no_50_cutoff
        self.all_branches_mate = all_branches_mate
        self.all_mates_authorized = all_mates_authorized
        self.max_white_moves_mate = max_white_moves_mate
        self.max_plies_any = max_plies_any
        self.failure_flags = failure_flags
        self.audit_flags = audit_flags
        self.audit_rule_pairs = audit_rule_pairs
        self.exit_mismatch_phases = exit_mismatch_phases
        self.w_wk_mask = w_wk_mask
        self.w_wr_mask = w_wr_mask
        self.w_bk_mask = w_bk_mask
        self.b_wk_mask = b_wk_mask
        self.b_wr_mask = b_wr_mask
        self.b_bk_mask = b_bk_mask
        self.board_bloom = board_bloom


# ---------------------------------------------------------------------------
# Exhaustive Measurement Engine
# ---------------------------------------------------------------------------

def _parse_exit_mismatch_phase(msg: str) -> int | None:
    if msg.startswith("EXIT_STATE_MISMATCH(Phase "):
        try:
            rest = msg[len("EXIT_STATE_MISMATCH(Phase "):]
            return int(rest.split(")", 1)[0])
        except ValueError:
            return None
    return None


class ExhaustiveHarness:
    """Memory-bounded exact exhaustive DFS/memoization engine."""

    def __init__(
        self,
        selector: SelectorProtocol,
        max_trans_cache: int = 400_000,
        max_memo_cache: int = 900_000,
        fifty_move_ply_limit: int = 100,
    ) -> None:
        self.selector = selector
        self.max_trans_cache = max_trans_cache
        self.max_memo_cache = max_memo_cache
        self.fifty_move_ply_limit = fifty_move_ply_limit

        # State interning table
        self._state_to_id: dict[Any, int] = {}
        self._id_to_state: list[Any] = []

        # Bounded LRU caches (eviction preserves exactness)
        self._trans_cache: OrderedDict[int, NodeTransition] = OrderedDict()
        self._memo_cache: OrderedDict[int, SubgraphSummary] = OrderedDict()

        # Telemetry
        self.trans_evals = 0
        self.trans_hits = 0
        self.trans_evictions = 0
        self.memo_hits = 0
        self.memo_misses = 0
        self.memo_prefix_overlap_fallbacks = 0
        self.memo_50_boundary_fallbacks = 0
        self.memo_evictions = 0

    def intern_state(self, state: Any) -> int:
        c = self.selector.canonical_state(state)
        sid = self._state_to_id.get(c)
        if sid is None:
            sid = len(self._id_to_state)
            self._state_to_id[c] = sid
            self._id_to_state.append(c)
        return sid

    def pack_node(self, wk: int, wr: int | None, bk: int, state: Any) -> int:
        sid = self.intern_state(state)
        wr_code = 64 if wr is None else wr
        return (sid << 19) | (wk << 13) | (wr_code << 6) | bk

    def unpack_node(self, node_key: int) -> tuple[int, int | None, int, Any]:
        bk = node_key & 63
        wr_code = (node_key >> 6) & 127
        wk = (node_key >> 13) & 63
        sid = node_key >> 19
        return wk, (None if wr_code == 64 else wr_code), bk, self._id_to_state[sid]

    def get_transitions(self, node_key: int) -> NodeTransition:
        nt = self._trans_cache.get(node_key)
        if nt is not None:
            self._trans_cache.move_to_end(node_key)
            self.trans_hits += 1
            return nt

        self.trans_evals += 1
        wk, wr, bk, state = self.unpack_node(node_key)
        board = make_krk_board(wk, wr, bk, chess.WHITE)
        step = self.selector.evaluate_white_turn(board, state)

        legal_moves_set = set(board.legal_moves)
        cand_edges: list[WhiteCandEdge] = []
        if step.instruction_gap is None:
            for cand in step.candidates:
                if cand.move not in legal_moves_set:
                    cand_edges.append(
                        WhiteCandEdge(
                            move_uci=cand.move.uci(),
                            cont_kind=cand.continuation.kind,
                            cont_desc=cand.continuation.description,
                            illegal=True,
                            post_w_bkey=0,
                            post_w_wk=wk,
                            post_w_wr_code=64 if wr is None else wr,
                            post_w_bk=bk,
                            is_checkmate=False,
                            is_stalemate=False,
                            white_mismatches=cand.white_move_mismatches,
                            black_replies=(),
                        )
                    )
                    continue

                b_after_w = board.copy(stack=False)
                b_after_w.push(cand.move)
                pwk, pwr, pbk = kqb.get_krk_pieces(b_after_w)
                pw_wr_code = 64 if pwr is None else pwr
                pw_bkey = pack_board_key(pwk, pwr, pbk, True)
                is_cm = b_after_w.is_checkmate()
                is_sm = b_after_w.is_stalemate()

                replies: list[BlackReplyEdge] = []
                if cand.continuation.kind != "expect_mate" and not is_cm and not is_sm:
                    for bmove in b_after_w.legal_moves:
                        b_after_b = b_after_w.copy(stack=False)
                        b_after_b.push(bmove)
                        next_state, post_mm = self.selector.advance_after_black_reply(
                            b_after_b, step.active_state, cand.continuation
                        )
                        nwk, nwr, nbk = kqb.get_krk_pieces(b_after_b)
                        rook_cap = nwr is None
                        exit_phase = None
                        for m in post_mm:
                            ep = _parse_exit_mismatch_phase(m)
                            if ep is not None:
                                exit_phase = ep
                        next_nk = None if rook_cap else self.pack_node(nwk, nwr, nbk, next_state)
                        replies.append(
                            BlackReplyEdge(
                                move_uci=bmove.uci(),
                                next_node_key=next_nk,
                                rook_captured=rook_cap,
                                exit_mismatch_phase=exit_phase,
                                post_mismatches=post_mm,
                            )
                        )

                cand_edges.append(
                    WhiteCandEdge(
                        move_uci=cand.move.uci(),
                        cont_kind=cand.continuation.kind,
                        cont_desc=cand.continuation.description,
                        illegal=False,
                        post_w_bkey=pw_bkey,
                        post_w_wk=pwk,
                        post_w_wr_code=pw_wr_code,
                        post_w_bk=pbk,
                        is_checkmate=is_cm,
                        is_stalemate=is_sm,
                        white_mismatches=cand.white_move_mismatches,
                        black_replies=tuple(replies),
                    )
                )

        nt = NodeTransition(
            selecting_rule=step.selecting_rule,
            active_state_summary=self.selector.state_summary(step.active_state),
            single_move_claimed=step.single_move_claimed,
            instruction_gap=step.instruction_gap,
            star_violation=step.star_violation,
            candidates=tuple(cand_edges),
        )

        if self.max_trans_cache > 0:
            if len(self._trans_cache) >= self.max_trans_cache:
                self._trans_cache.popitem(last=False)
                self.trans_evictions += 1
            self._trans_cache[node_key] = nt
        return nt

    @staticmethod
    def _prefix_disjoint(board_depths: dict[int, list[int]], m: SubgraphSummary) -> bool:
        w_wk_m = m.w_wk_mask
        w_wr_m = m.w_wr_mask
        w_bk_m = m.w_bk_mask
        b_wk_m = m.b_wk_mask
        b_wr_m = m.b_wr_mask
        b_bk_m = m.b_bk_mask
        bl_m = m.board_bloom
        for bkey in board_depths:
            pbk = bkey & 63
            pwr = (bkey >> 6) & 127
            pwk = (bkey >> 13) & 63
            if bkey >> 19:
                # Black-to-move prefix board: check Black-turn masks ONLY!
                if not (((b_bk_m >> pbk) & 1) and ((b_wr_m >> pwr) & 1) and ((b_wk_m >> pwk) & 1)):
                    continue
            else:
                # White-to-move prefix board: check White-turn masks ONLY!
                if not (((w_bk_m >> pbk) & 1) and ((w_wr_m >> pwr) & 1) and ((w_wk_m >> pwk) & 1)):
                    continue
            bb = bloom_bit(bkey)
            if (bl_m & bb) != bb:
                continue
            return False
        return True

    def evaluate_start(self, wk: int, wr: int, bk: int, start_halfmove_clock: int = 0) -> SubgraphSummary:
        """Exact exhaustive evaluation from a single KRK start."""
        init_st = self.selector.initial_state()
        root_nk = self.pack_node(wk, wr, bk, init_st)
        on_stack: dict[int, int] = {}
        board_depths: dict[int, list[int]] = {}
        summary, _ = self._dfs(root_nk, 0, start_halfmove_clock, on_stack, board_depths)
        return summary

    def _dfs(
        self,
        node_key: int,
        entry_ply: int,
        hmc: int,
        on_stack: dict[int, int],
        board_depths: dict[int, list[int]],
    ) -> tuple[SubgraphSummary, int]:
        """Return (SubgraphSummary, min_external_ply_touched)."""
        # 1. Exact (board, method_state) cycle check
        if node_key in on_stack:
            anc_ply = on_stack[node_key]
            return (
                SubgraphSummary(
                    is_cycle_free=False,
                    no_50_cutoff=True,
                    all_branches_mate=False,
                    all_mates_authorized=True,
                    max_white_moves_mate=-1,
                    max_plies_any=0,
                    failure_flags=FAIL_STATE_CYCLE,
                    audit_flags=0,
                    audit_rule_pairs=frozenset(),
                    exit_mismatch_phases=frozenset(),
                    w_wk_mask=0,
                    w_wr_mask=0,
                    w_bk_mask=0,
                    b_wk_mask=0,
                    b_wr_mask=0,
                    b_bk_mask=0,
                    board_bloom=0,
                ),
                anc_ply,
            )

        wk = (node_key >> 13) & 63
        wr_code = (node_key >> 6) & 127
        bk = node_key & 63
        w_bkey = (wk << 13) | (wr_code << 6) | bk  # turn_bit=0 (WHITE)
        w_wk_bit = 1 << wk
        w_wr_bit = 1 << wr_code
        w_bk_bit = 1 << bk
        w_bl_bit = bloom_bit(w_bkey)

        # 2. Fifty-move draw check on White's turn (hmc >= 100 without mate)
        if hmc >= self.fifty_move_ply_limit:
            return (
                SubgraphSummary(
                    is_cycle_free=True,
                    no_50_cutoff=False,
                    all_branches_mate=False,
                    all_mates_authorized=True,
                    max_white_moves_mate=-1,
                    max_plies_any=0,
                    failure_flags=FAIL_FIFTY_MOVE_DRAW,
                    audit_flags=0,
                    audit_rule_pairs=frozenset(),
                    exit_mismatch_phases=frozenset(),
                    w_wk_mask=w_wk_bit,
                    w_wr_mask=w_wr_bit,
                    w_bk_mask=w_bk_bit,
                    b_wk_mask=0,
                    b_wr_mask=0,
                    b_bk_mask=0,
                    board_bloom=w_bl_bit,
                ),
                entry_ply,
            )

        # 3. White-turn board-history repetition check (distinguish 2-fold vs 3-fold!)
        prev_list = board_depths.get(w_bkey)
        min_ext_ply = entry_ply
        if prev_list:
            earliest = prev_list[0]
            if earliest < min_ext_ply:
                min_ext_ply = earliest
            if len(prev_list) >= 2:
                # This occurrence is the 3rd appearance on White's turn -> claimable threefold!
                return (
                    SubgraphSummary(
                        is_cycle_free=True,
                        no_50_cutoff=True,
                        all_branches_mate=False,
                        all_mates_authorized=True,
                        max_white_moves_mate=-1,
                        max_plies_any=0,
                        failure_flags=FAIL_THREEFOLD_WHITE,
                        audit_flags=0,
                        audit_rule_pairs=frozenset(),
                        exit_mismatch_phases=frozenset(),
                        w_wk_mask=w_wk_bit,
                        w_wr_mask=w_wr_bit,
                        w_bk_mask=w_bk_bit,
                        b_wk_mask=0,
                        b_wr_mask=0,
                        b_bk_mask=0,
                        board_bloom=w_bl_bit,
                    ),
                    min_ext_ply,
                )

        # 4. Sound memo cache lookup (ONLY if White board has not appeared in prefix)
        cached = self._memo_cache.get(node_key)
        if cached is not None and not prev_list:
            if cached.is_cycle_free and cached.no_50_cutoff:
                if hmc + cached.max_plies_any < self.fifty_move_ply_limit:
                    if self._prefix_disjoint(board_depths, cached):
                        self._memo_cache.move_to_end(node_key)
                        self.memo_hits += 1
                        return cached, entry_ply
                    else:
                        self.memo_prefix_overlap_fallbacks += 1
                else:
                    self.memo_50_boundary_fallbacks += 1
        self.memo_misses += 1

        # 5. Full expansion of node_key
        on_stack[node_key] = entry_ply
        if prev_list is None:
            board_depths[w_bkey] = [entry_ply]
        else:
            prev_list.append(entry_ply)

        nt = self.get_transitions(node_key)
        rule_id = nt.selecting_rule

        is_cycle_free = True
        no_50_cutoff = True
        all_branches_mate = True
        all_mates_authorized = True
        max_w_mate = -1
        max_plies = 0
        fail_flags = 0
        audit_flags = 0
        audit_pairs: set[tuple[str, str]] = set()
        exit_phases: set[int] = set()
        w_wk_mask = w_wk_bit
        w_wr_mask = w_wr_bit
        w_bk_mask = w_bk_bit
        b_wk_mask = 0
        b_wr_mask = 0
        b_bk_mask = 0
        b_bloom = w_bl_bit

        if nt.star_violation:
            if len(nt.candidates) == 0:
                audit_flags |= AUDIT_STAR_ZERO
                audit_pairs.add(("star_violation_zero", rule_id))
            else:
                audit_flags |= AUDIT_STAR_MULTI
                audit_pairs.add(("star_violation_multi", rule_id))

        if nt.instruction_gap is not None or len(nt.candidates) == 0:
            fail_flags |= FAIL_INSTRUCTION_GAP
            audit_flags |= AUDIT_INSTRUCTION_GAP
            audit_pairs.add(("instruction_gap", rule_id))
            all_branches_mate = False
        else:
            for cand in nt.candidates:
                if cand.illegal:
                    fail_flags |= FAIL_ILLEGAL_MOVE
                    all_branches_mate = False
                    continue

                b_wk_mask |= 1 << cand.post_w_wk
                b_wr_mask |= 1 << cand.post_w_wr_code
                b_bk_mask |= 1 << cand.post_w_bk
                b_bloom |= bloom_bit(cand.post_w_bkey)

                if cand.cont_kind == "expect_mate":
                    if 1 > max_plies:
                        max_plies = 1
                    if cand.is_checkmate:
                        if 1 > max_w_mate:
                            max_w_mate = 1
                    else:
                        fail_flags |= FAIL_MATE_CLAIM_FAILED
                        audit_flags |= AUDIT_DEEP_RED_MATE_FAILED
                        audit_pairs.add(("deep_red_mate_claim_failed", rule_id))
                        all_branches_mate = False
                        all_mates_authorized = False
                else:
                    # Continuation explicitly requires Black's reply
                    if cand.is_checkmate:
                        if 1 > max_plies:
                            max_plies = 1
                        if 1 > max_w_mate:
                            max_w_mate = 1
                        # Chess outcome reached mate, BUT unauthorized by selecting rule!
                        audit_flags |= AUDIT_DEEP_RED_CONT_CHECKMATE
                        audit_pairs.add(("deep_red_continuation_checkmate", rule_id))
                        all_mates_authorized = False
                    elif cand.is_stalemate or len(cand.black_replies) == 0:
                        if 1 > max_plies:
                            max_plies = 1
                        fail_flags |= FAIL_STALEMATE
                        all_branches_mate = False
                        if cand.is_stalemate:
                            audit_flags |= AUDIT_DEEP_RED_CONT_STALEMATE
                            audit_pairs.add(("deep_red_continuation_stalemate", rule_id))
                        else:
                            audit_flags |= AUDIT_DEEP_RED_CONT_NO_REPLY
                            audit_pairs.add(("deep_red_continuation_no_reply", rule_id))
                    else:
                        # Check 50-move limit on Black's turn (after White's non-mating move)
                        if hmc + 1 >= self.fifty_move_ply_limit:
                            if 1 > max_plies:
                                max_plies = 1
                            fail_flags |= FAIL_FIFTY_MOVE_DRAW
                            no_50_cutoff = False
                            all_branches_mate = False
                            continue

                        # Check Black-turn board-history repetition (distinguish 2-fold vs 3-fold!)
                        b_bkey = cand.post_w_bkey
                        b_prev = board_depths.get(b_bkey)
                        if b_prev:
                            if b_prev[0] < min_ext_ply:
                                min_ext_ply = b_prev[0]
                            if len(b_prev) >= 2:
                                if 1 > max_plies:
                                    max_plies = 1
                                fail_flags |= FAIL_THREEFOLD_BLACK
                                all_branches_mate = False
                                continue
                            b_prev.append(entry_ply + 1)
                        else:
                            board_depths[b_bkey] = [entry_ply + 1]

                        for br in cand.black_replies:
                            if br.exit_mismatch_phase is not None:
                                audit_flags |= AUDIT_EXIT_STATE_MISMATCH
                                exit_phases.add(br.exit_mismatch_phase)
                                audit_pairs.add(("exit_state_mismatch", f"Phase{br.exit_mismatch_phase}:{rule_id}"))
                            if br.rook_captured or br.next_node_key is None:
                                if 2 > max_plies:
                                    max_plies = 2
                                fail_flags |= FAIL_ROOK_CAPTURED
                                audit_flags |= AUDIT_DEEP_RED_ROOK_CAPTURED
                                audit_pairs.add(("deep_red_rook_captured", rule_id))
                                all_branches_mate = False
                                continue

                            child_sum, child_ext = self._dfs(
                                br.next_node_key,
                                entry_ply + 2,
                                hmc + 2,
                                on_stack,
                                board_depths,
                            )
                            if child_ext < min_ext_ply:
                                min_ext_ply = child_ext
                            if not child_sum.is_cycle_free:
                                is_cycle_free = False
                            if not child_sum.no_50_cutoff:
                                no_50_cutoff = False
                            if not child_sum.all_branches_mate:
                                all_branches_mate = False
                            if not child_sum.all_mates_authorized:
                                all_mates_authorized = False
                            if child_sum.max_white_moves_mate >= 0:
                                cand_m = 1 + child_sum.max_white_moves_mate
                                if cand_m > max_w_mate:
                                    max_w_mate = cand_m
                            cand_p = 2 + child_sum.max_plies_any
                            if cand_p > max_plies:
                                max_plies = cand_p
                            fail_flags |= child_sum.failure_flags
                            audit_flags |= child_sum.audit_flags
                            if child_sum.audit_rule_pairs:
                                audit_pairs.update(child_sum.audit_rule_pairs)
                            if child_sum.exit_mismatch_phases:
                                exit_phases.update(child_sum.exit_mismatch_phases)
                            w_wk_mask |= child_sum.w_wk_mask
                            w_wr_mask |= child_sum.w_wr_mask
                            w_bk_mask |= child_sum.w_bk_mask
                            b_wk_mask |= child_sum.b_wk_mask
                            b_wr_mask |= child_sum.b_wr_mask
                            b_bk_mask |= child_sum.b_bk_mask
                            b_bloom |= child_sum.board_bloom

                        # Pop Black board occurrence
                        blist = board_depths[b_bkey]
                        blist.pop()
                        if not blist:
                            del board_depths[b_bkey]

        # Pop White board occurrence and stack entry
        del on_stack[node_key]
        wlist = board_depths[w_bkey]
        wlist.pop()
        if not wlist:
            del board_depths[w_bkey]

        res = SubgraphSummary(
            is_cycle_free=is_cycle_free,
            no_50_cutoff=no_50_cutoff,
            all_branches_mate=all_branches_mate,
            all_mates_authorized=all_mates_authorized,
            max_white_moves_mate=max_w_mate,
            max_plies_any=max_plies,
            failure_flags=fail_flags,
            audit_flags=audit_flags,
            audit_rule_pairs=frozenset(audit_pairs),
            exit_mismatch_phases=frozenset(exit_phases),
            w_wk_mask=w_wk_mask,
            w_wr_mask=w_wr_mask,
            w_bk_mask=w_bk_mask,
            b_wk_mask=b_wk_mask,
            b_wr_mask=b_wr_mask,
            b_bk_mask=b_bk_mask,
            board_bloom=b_bloom,
        )

        # Cache ONLY if completely independent of caller's prefix/stack and 50-move depth!
        if self.max_memo_cache > 0 and min_ext_ply >= entry_ply and is_cycle_free and no_50_cutoff:
            if node_key in self._memo_cache:
                self._memo_cache.move_to_end(node_key)
            else:
                if len(self._memo_cache) >= self.max_memo_cache:
                    self._memo_cache.popitem(last=False)
                    self.memo_evictions += 1
                self._memo_cache[node_key] = res

        return res, min_ext_ply

    # -----------------------------------------------------------------------
    # Reproducible single-start witness line extraction (exact _dfs-guided walk)
    # -----------------------------------------------------------------------

    def extract_longest_mating_witness(
        self, wk: int, wr: int, bk: int, target_L: int, start_halfmove_clock: int = 0
    ) -> dict[str, Any] | None:
        """Reconstruct one complete longest mating witness line of exact length `target_L`."""
        init_st = self.selector.initial_state()
        nk = self.pack_node(wk, wr, bk, init_st)
        on_stack: dict[int, int] = {}
        board_depths: dict[int, list[int]] = {}
        path: list[dict[str, Any]] = []
        ply = 0
        hmc = start_halfmove_clock
        rem = target_L

        while rem >= 1:
            if nk in on_stack or hmc >= self.fifty_move_ply_limit:
                return None
            cwk, cwr, cbk, cstate = self.unpack_node(nk)
            wbkey = pack_board_key(cwk, cwr, cbk, False)
            if len(board_depths.get(wbkey, ())) >= 2:
                return None

            on_stack[nk] = ply
            board_depths.setdefault(wbkey, []).append(ply)
            nt = self.get_transitions(nk)
            if nt.instruction_gap is not None:
                return None
            fen_w = make_krk_board(cwk, cwr, cbk, chess.WHITE, hmc).fen()

            stepped = False
            for cand in nt.candidates:
                if cand.illegal:
                    continue
                if cand.is_checkmate:
                    if rem == 1:
                        path.append({
                            "move_number": (ply // 2) + 1,
                            "fen_before_white": fen_w,
                            "method_state": self.selector.state_summary(cstate),
                            "active_state": nt.active_state_summary,
                            "selecting_rule": nt.selecting_rule,
                            "single_move_claimed": nt.single_move_claimed,
                            "white_move": cand.move_uci,
                            "continuation": cand.cont_desc,
                            "checkmate_authorized": cand.cont_kind == "expect_mate",
                            "black_move": None,
                        })
                        rem = 0
                        stepped = True
                        break
                    continue
                if cand.cont_kind == "expect_mate" or cand.is_stalemate or not cand.black_replies:
                    continue
                if rem <= 1 or hmc + 1 >= self.fifty_move_ply_limit:
                    continue
                bbkey = cand.post_w_bkey
                if len(board_depths.get(bbkey, ())) >= 2:
                    continue
                board_depths.setdefault(bbkey, []).append(ply + 1)
                chosen_br = None
                for br in cand.black_replies:
                    if br.rook_captured or br.next_node_key is None:
                        continue
                    csum, _ = self._dfs(br.next_node_key, ply + 2, hmc + 2, on_stack, board_depths)
                    if csum.max_white_moves_mate >= rem - 1:
                        chosen_br = br
                        break
                if chosen_br is not None:
                    path.append({
                        "move_number": (ply // 2) + 1,
                        "fen_before_white": fen_w,
                        "method_state": self.selector.state_summary(cstate),
                        "active_state": nt.active_state_summary,
                        "selecting_rule": nt.selecting_rule,
                        "single_move_claimed": nt.single_move_claimed,
                        "white_move": cand.move_uci,
                        "continuation": cand.cont_desc,
                        "black_move": chosen_br.move_uci,
                    })
                    assert chosen_br.next_node_key is not None
                    nk = chosen_br.next_node_key
                    ply += 2
                    hmc += 2
                    rem -= 1
                    stepped = True
                    break
                board_depths[bbkey].pop()
                if not board_depths[bbkey]:
                    del board_depths[bbkey]
            if not stepped:
                return None

        start_fen = make_krk_board(wk, wr, bk, chess.WHITE, start_halfmove_clock).fen()
        return {
            "kind": "longest_mating_line",
            "start_fen": start_fen,
            "white_moves": target_L,
            "pgn_with_rules": _format_pgn_with_rules(start_fen, path),
            "steps": path,
        }

    def extract_event_witness(
        self,
        wk: int,
        wr: int,
        bk: int,
        target_kind: str,
        target_rule: str | None = None,
        start_halfmove_clock: int = 0,
    ) -> dict[str, Any] | None:
        """Reconstruct a concrete reproducible witness line via exact _dfs-guided walk."""
        init_st = self.selector.initial_state()
        nk = self.pack_node(wk, wr, bk, init_st)
        on_stack: dict[int, int] = {}
        board_depths: dict[int, list[int]] = {}
        path: list[dict[str, Any]] = []
        witness_detail: dict[str, Any] = {}

        fail_bit_map = {v: k for k, v in FAILURE_NAMES.items()}
        audit_bit_map = {v: k for k, v in AUDIT_NAMES.items()}
        req_fail_bit = fail_bit_map.get(target_kind, 0)
        req_audit_bit = audit_bit_map.get(target_kind, 0)

        def child_matches(csum: SubgraphSummary) -> bool:
            if req_fail_bit and not (csum.failure_flags & req_fail_bit):
                return False
            if req_audit_bit and not (csum.audit_flags & req_audit_bit):
                return False
            if target_rule is not None and (target_kind, target_rule) not in csum.audit_rule_pairs:
                return False
            return True

        ply = 0
        hmc = start_halfmove_clock
        found = False

        while True:
            cwk, cwr, cbk, cstate = self.unpack_node(nk)
            fen_w = make_krk_board(cwk, cwr, cbk, chess.WHITE, hmc).fen()
            wbkey = pack_board_key(cwk, cwr, cbk, False)

            if nk in on_stack:
                if target_kind == "state_cycle":
                    witness_detail.update({
                        "event_kind": "state_cycle",
                        "repeated_fen": fen_w,
                        "repeated_method_state": self.selector.state_summary(cstate),
                        "first_seen_ply": on_stack[nk],
                        "repeated_at_ply": ply,
                    })
                    found = True
                break

            if hmc >= self.fifty_move_ply_limit:
                if target_kind == "fifty_move_draw":
                    witness_detail.update({
                        "event_kind": "fifty_move_draw",
                        "event_fen": fen_w,
                        "method_state": self.selector.state_summary(cstate),
                        "halfmove_clock": hmc,
                    })
                    found = True
                break

            prev_w = board_depths.get(wbkey)
            if prev_w and len(prev_w) >= 2:
                if target_kind == "threefold_repetition_white":
                    witness_detail.update({
                        "event_kind": "threefold_repetition_white",
                        "repeated_fen": fen_w,
                        "method_state_at_3rd": self.selector.state_summary(cstate),
                        "occurrence_plies": list(prev_w) + [ply],
                    })
                    found = True
                break

            on_stack[nk] = ply
            board_depths.setdefault(wbkey, []).append(ply)
            nt = self.get_transitions(nk)
            rid = nt.selecting_rule

            if target_kind == "star_violation_zero" and nt.star_violation and len(nt.candidates) == 0:
                if target_rule is None or target_rule == rid:
                    witness_detail.update({
                        "event_kind": target_kind,
                        "event_fen": fen_w,
                        "method_state": self.selector.state_summary(cstate),
                        "active_state": nt.active_state_summary,
                        "selecting_rule": rid,
                        "quotation": quote_for_rule(rid),
                        "candidates": [],
                    })
                    found = True
                    break
            elif target_kind == "star_violation_multi" and nt.star_violation and len(nt.candidates) > 1:
                if target_rule is None or target_rule == rid:
                    witness_detail.update({
                        "event_kind": target_kind,
                        "event_fen": fen_w,
                        "method_state": self.selector.state_summary(cstate),
                        "active_state": nt.active_state_summary,
                        "selecting_rule": rid,
                        "quotation": quote_for_rule(rid),
                        "candidates": [c.move_uci for c in nt.candidates],
                    })
                    found = True
                    break
            elif target_kind == "instruction_gap" and (nt.instruction_gap is not None or len(nt.candidates) == 0):
                if target_rule is None or target_rule == rid:
                    witness_detail.update({
                        "event_kind": target_kind,
                        "event_fen": fen_w,
                        "method_state": self.selector.state_summary(cstate),
                        "active_state": nt.active_state_summary,
                        "selecting_rule": rid,
                        "quotation": quote_for_rule(rid),
                        "detail": nt.instruction_gap,
                    })
                    found = True
                    break

            if nt.instruction_gap is not None:
                break

            stepped = False
            for cand in nt.candidates:
                if cand.illegal:
                    if target_kind == "illegal_move":
                        witness_detail.update({
                            "event_kind": "illegal_move",
                            "event_fen": fen_w,
                            "method_state": self.selector.state_summary(cstate),
                            "selecting_rule": rid,
                            "illegal_move": cand.move_uci,
                        })
                        found = True
                        break
                    continue

                step_entry = {
                    "move_number": (ply // 2) + 1,
                    "fen_before_white": fen_w,
                    "method_state": self.selector.state_summary(cstate),
                    "active_state": nt.active_state_summary,
                    "selecting_rule": rid,
                    "white_move": cand.move_uci,
                    "continuation": cand.cont_desc,
                    "black_move": None,
                }

                if cand.cont_kind == "expect_mate":
                    if not cand.is_checkmate and target_kind in ("mate_claim_failed", "deep_red_mate_claim_failed"):
                        if target_rule is None or target_rule == rid:
                            path.append(step_entry)
                            witness_detail.update({
                                "event_kind": target_kind,
                                "event_fen": fen_w,
                                "method_state": self.selector.state_summary(cstate),
                                "selecting_rule": rid,
                                "quotation": quote_for_rule(rid),
                                "white_move": cand.move_uci,
                                "white_mismatches": list(cand.white_mismatches),
                            })
                            found = True
                            break
                    continue

                if cand.is_checkmate:
                    if target_kind == "deep_red_continuation_checkmate" and (target_rule is None or target_rule == rid):
                        path.append(step_entry)
                        witness_detail.update({
                            "event_kind": target_kind,
                            "event_fen": fen_w,
                            "method_state": self.selector.state_summary(cstate),
                            "selecting_rule": rid,
                            "quotation": quote_for_rule(rid),
                            "white_move": cand.move_uci,
                            "continuation": cand.cont_desc,
                            "white_mismatches": list(cand.white_mismatches),
                        })
                        found = True
                        break
                    continue

                if cand.is_stalemate or not cand.black_replies:
                    if target_kind in ("stalemate", "deep_red_continuation_stalemate", "deep_red_continuation_no_reply"):
                        if target_rule is None or target_rule == rid:
                            path.append(step_entry)
                            witness_detail.update({
                                "event_kind": target_kind,
                                "event_fen": fen_w,
                                "method_state": self.selector.state_summary(cstate),
                                "selecting_rule": rid,
                                "quotation": quote_for_rule(rid),
                                "white_move": cand.move_uci,
                                "continuation": cand.cont_desc,
                                "white_mismatches": list(cand.white_mismatches),
                            })
                            found = True
                            break
                    continue

                if hmc + 1 >= self.fifty_move_ply_limit:
                    if target_kind == "fifty_move_draw":
                        path.append(step_entry)
                        witness_detail.update({
                            "event_kind": "fifty_move_draw",
                            "event_fen": fen_w,
                            "method_state": self.selector.state_summary(cstate),
                            "halfmove_clock": hmc + 1,
                        })
                        found = True
                        break
                    continue

                bbkey = cand.post_w_bkey
                prev_b = board_depths.get(bbkey)
                if prev_b and len(prev_b) >= 2:
                    if target_kind == "threefold_repetition_black":
                        path.append(step_entry)
                        pwk, pwr, pbk, _ = unpack_board_key(bbkey)
                        witness_detail.update({
                            "event_kind": "threefold_repetition_black",
                            "repeated_fen": make_krk_board(pwk, pwr, pbk, chess.BLACK, hmc + 1).fen(),
                            "white_move_causing_3rd": cand.move_uci,
                            "occurrence_plies": list(prev_b) + [ply + 1],
                        })
                        found = True
                        break
                    continue

                board_depths.setdefault(bbkey, []).append(ply + 1)
                chosen_br = None
                for br in cand.black_replies:
                    entry = dict(step_entry)
                    entry["black_move"] = br.move_uci
                    if (
                        target_kind == "exit_state_mismatch"
                        and br.exit_mismatch_phase is not None
                        and (target_rule is None or target_rule == f"Phase{br.exit_mismatch_phase}:{rid}")
                    ):
                        path.append(entry)
                        witness_detail.update({
                            "event_kind": "exit_state_mismatch",
                            "phase": br.exit_mismatch_phase,
                            "selecting_rule": rid,
                            "quotation": quote_for_rule(rid),
                            "post_mismatches": list(br.post_mismatches),
                        })
                        found = True
                        break
                    if br.rook_captured or br.next_node_key is None:
                        if target_kind in ("rook_captured", "deep_red_rook_captured") and (
                            target_rule is None or target_rule == rid
                        ):
                            path.append(entry)
                            witness_detail.update({
                                "event_kind": target_kind,
                                "selecting_rule": rid,
                                "quotation": quote_for_rule(rid),
                                "post_mismatches": list(br.post_mismatches),
                            })
                            found = True
                            break
                        continue

                    csum, _ = self._dfs(br.next_node_key, ply + 2, hmc + 2, on_stack, board_depths)
                    if child_matches(csum):
                        chosen_br = br
                        path.append(entry)
                        break

                if found:
                    break
                if chosen_br is not None:
                    assert chosen_br.next_node_key is not None
                    nk = chosen_br.next_node_key
                    ply += 2
                    hmc += 2
                    stepped = True
                    break

                board_depths[bbkey].pop()
                if not board_depths[bbkey]:
                    del board_depths[bbkey]

            if found or not stepped:
                break

        if not found:
            return None

        start_fen = make_krk_board(wk, wr, bk, chess.WHITE, start_halfmove_clock).fen()
        return {
            "kind": target_kind,
            "target_rule": target_rule,
            "start_fen": start_fen,
            "detail": witness_detail,
            "pgn_with_rules": _format_pgn_with_rules(start_fen, path),
            "steps": path,
        }


def _format_pgn_with_rules(start_fen: str, steps: list[dict[str, Any]]) -> str:
    board = chess.Board(start_fen)
    parts: list[str] = [f'[SetUp "1"]\n[FEN "{start_fen}"]\n']
    tokens: list[str] = []
    for st in steps:
        mno = st["move_number"]
        w_uci = st.get("white_move")
        rule = st.get("selecting_rule", "")
        if w_uci:
            wm = chess.Move.from_uci(w_uci)
            w_san = board.san(wm) if wm in board.legal_moves else w_uci
            if wm in board.legal_moves:
                board.push(wm)
            tokens.append(f"{mno}. {w_san} {{{rule}}}")
        b_uci = st.get("black_move")
        if b_uci:
            bm = chess.Move.from_uci(b_uci)
            b_san = board.san(bm) if bm in board.legal_moves else b_uci
            if bm in board.legal_moves:
                board.push(bm)
            tokens.append(b_san)
    parts.append(" ".join(tokens))
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Full / bounded sweep driver
# ---------------------------------------------------------------------------

def run_sweep(
    selector: SelectorProtocol,
    starts: list[tuple[int, int, int]],
    *,
    is_full_domain: bool,
    command_str: str,
    summary_path: str | None = None,
    per_start_jsonl_path: str | None = None,
    log_path: str | None = None,
    progress_every: int = 2000,
    max_trans_cache: int = 400_000,
    max_memo_cache: int = 900_000,
    fifty_move_ply_limit: int = 100,
    start_halfmove_clock: int = 0,
) -> dict[str, Any]:
    """Run exhaustive evaluation over `starts`, producing exact integer totals and witnesses."""
    start_utc = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()

    hashes = {
        "instructions.md": sha256_file("/work/instructions.md"),
        "reading.md": sha256_file("/work/reading.md"),
        "reading-addendum.md": sha256_file("/work/reading-addendum.md"),
        "krk_quarter_board.py": sha256_file("/work/krk_quarter_board.py"),
        "measure_krk.py": sha256_file(os.path.abspath(__file__)),
    }

    log_fp = open(log_path, "w", encoding="utf-8") if log_path else None
    jsonl_fp = open(per_start_jsonl_path, "w", encoding="utf-8") if per_start_jsonl_path else None

    def emit(msg: str) -> None:
        print(msg, flush=True)
        if log_fp is not None:
            log_fp.write(msg + "\n")
            log_fp.flush()

    harness = ExhaustiveHarness(
        selector,
        max_trans_cache=max_trans_cache,
        max_memo_cache=max_memo_cache,
        fifty_move_ply_limit=fifty_move_ply_limit,
    )

    total_starts = len(starts)
    emit(f"[{start_utc}] Starting measurement: selector={selector.name}, starts={total_starts}, full_domain={is_full_domain}")
    emit(f"Hashes: {json.dumps(hashes, sort_keys=True)}")

    # Exact integer accumulators
    succeeding_count = 0
    sum_L_succeeding = 0
    max_L_succeeding = -1
    max_L_start_triple: tuple[int, int, int] | None = None

    authorized_mate_starts = 0
    failure_start_counts: dict[str, int] = {name: 0 for name in FAILURE_NAMES.values()}
    audit_start_counts: dict[str, int] = {name: 0 for name in AUDIT_NAMES.values()}
    any_failure_starts = 0
    any_deep_red_starts = 0
    any_star_viol_starts = 0
    any_gap_starts = 0

    rule_audit_counts: dict[str, int] = {}  # "audit_kind|rule_id" -> affected starts
    exit_phase_counts: dict[str, int] = {}

    # Sample start triples for witness reconstruction (one per failure/audit/rule)
    failure_sample_start: dict[str, tuple[int, int, int]] = {}
    audit_rule_sample_start: dict[tuple[str, str], tuple[int, int, int]] = {}

    DEEP_RED_MASK = (
        AUDIT_DEEP_RED_CONT_CHECKMATE
        | AUDIT_DEEP_RED_CONT_STALEMATE
        | AUDIT_DEEP_RED_CONT_NO_REPLY
        | AUDIT_DEEP_RED_MATE_FAILED
        | AUDIT_DEEP_RED_ROOK_CAPTURED
        | AUDIT_EXIT_STATE_MISMATCH
    )
    STAR_MASK = AUDIT_STAR_ZERO | AUDIT_STAR_MULTI

    try:
        for idx, (wk, wr, bk) in enumerate(starts, start=1):
            s = harness.evaluate_start(wk, wr, bk, start_halfmove_clock=start_halfmove_clock)
            succeeds = s.all_branches_mate and s.failure_flags == 0
            L_val = s.max_white_moves_mate if succeeds else None

            if succeeds:
                succeeding_count += 1
                assert L_val is not None
                sum_L_succeeding += L_val
                if L_val > max_L_succeeding:
                    max_L_succeeding = L_val
                    max_L_start_triple = (wk, wr, bk)
            else:
                any_failure_starts += 1

            if succeeds and s.all_mates_authorized:
                authorized_mate_starts += 1

            f_names = flags_to_names(s.failure_flags, FAILURE_NAMES)
            for fn in f_names:
                failure_start_counts[fn] += 1
                if fn not in failure_sample_start:
                    failure_sample_start[fn] = (wk, wr, bk)

            a_names = flags_to_names(s.audit_flags, AUDIT_NAMES)
            for an in a_names:
                audit_start_counts[an] += 1

            if s.audit_flags & DEEP_RED_MASK:
                any_deep_red_starts += 1
            if s.audit_flags & STAR_MASK:
                any_star_viol_starts += 1
            if s.audit_flags & AUDIT_INSTRUCTION_GAP:
                any_gap_starts += 1

            for akind, rid in s.audit_rule_pairs:
                key = f"{akind}|{rid}"
                rule_audit_counts[key] = rule_audit_counts.get(key, 0) + 1
                if (akind, rid) not in audit_rule_sample_start:
                    audit_rule_sample_start[(akind, rid)] = (wk, wr, bk)

            for ep in s.exit_mismatch_phases:
                ek = f"Phase{ep}"
                exit_phase_counts[ek] = exit_phase_counts.get(ek, 0) + 1

            if jsonl_fp is not None:
                fen = make_krk_board(wk, wr, bk, chess.WHITE, start_halfmove_clock).fen()
                rec = {
                    "fen": fen,
                    "succeeds_all_branches": succeeds,
                    "L": L_val,
                    "all_mates_authorized": s.all_mates_authorized,
                    "failures": f_names,
                    "audits": a_names,
                    "audit_rules": sorted(f"{a}|{r}" for a, r in s.audit_rule_pairs),
                }
                jsonl_fp.write(json.dumps(rec) + "\n")

            if progress_every > 0 and (idx % progress_every == 0 or idx == total_starts):
                if jsonl_fp is not None:
                    jsonl_fp.flush()
                dt = time.perf_counter() - t0
                rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
                emit(
                    f"[progress {idx}/{total_starts}] elapsed={dt:.1f}s rate={idx/max(dt,1e-6):.1f}/s "
                    f"ok={succeeding_count} fail={any_failure_starts} maxL={max_L_succeeding} "
                    f"deep_red={any_deep_red_starts} star_v={any_star_viol_starts} gaps={any_gap_starts} "
                    f"trans={len(harness._trans_cache)}(ev={harness.trans_evictions}) "
                    f"memo={len(harness._memo_cache)}(ev={harness.memo_evictions}) rss={rss_mb:.1f}MiB"
                )

        # Reconstruct complete reproducible witnesses
        witnesses: dict[str, Any] = {
            "longest_mating_line": None,
            "failures": {},
            "audit_rules": {},
        }
        if max_L_start_triple is not None and max_L_succeeding >= 0:
            emit(f"Extracting longest-line witness (L={max_L_succeeding})...")
            witnesses["longest_mating_line"] = harness.extract_longest_mating_witness(
                *max_L_start_triple, max_L_succeeding, start_halfmove_clock=start_halfmove_clock
            )
        for fn, triple in sorted(failure_sample_start.items()):
            emit(f"Extracting failure witness for {fn}...")
            witnesses["failures"][fn] = harness.extract_event_witness(
                *triple, fn, target_rule=None, start_halfmove_clock=start_halfmove_clock
            )
        for (akind, rid), triple in sorted(audit_rule_sample_start.items()):
            emit(f"Extracting audit witness for {akind}|{rid}...")
            witnesses["audit_rules"][f"{akind}|{rid}"] = harness.extract_event_witness(
                *triple, akind, target_rule=rid, start_halfmove_clock=start_halfmove_clock
            )

        end_utc = datetime.now(timezone.utc).isoformat()
        elapsed_sec = time.perf_counter() - t0
        rss_mib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

        all_succeed = (succeeding_count == total_starts) and (total_starts > 0)
        full_complete = is_full_domain and (total_starts > 0)
        mean_cohort_exact = Fraction(sum_L_succeeding, succeeding_count) if succeeding_count > 0 else None

        summary: dict[str, Any] = {
            "selector_name": selector.name,
            "command": command_str,
            "start_utc": start_utc,
            "end_utc": end_utc,
            "elapsed_seconds": round(elapsed_sec, 4),
            "peak_rss_mib": round(rss_mib, 2),
            "exit_status": 0,
            "hashes_sha256": hashes,
            "domain": {
                "is_full_domain": is_full_domain,
                "legal_starts_examined": total_starts,
                "start_halfmove_clock": start_halfmove_clock,
                "fifty_move_ply_limit": fifty_move_ply_limit,
            },
            "chess_outcomes": {
                "starts_mating_under_every_choice_and_reply": succeeding_count,
                "starts_failing_at_least_one_branch": any_failure_starts,
                "starts_mating_with_all_checkmates_authorized_by_rule": authorized_mate_starts,
                # All-start stats MUST be null/undefined if any start fails or run is incomplete
                "all_start_max_L": max_L_succeeding if (all_succeed and full_complete) else None,
                "all_start_mean_L_rational": (
                    f"{mean_cohort_exact.numerator}/{mean_cohort_exact.denominator}"
                    if (all_succeed and full_complete and mean_cohort_exact is not None)
                    else None
                ),
                "all_start_mean_L_decimal": (
                    f"{float(mean_cohort_exact):.10f}"
                    if (all_succeed and full_complete and mean_cohort_exact is not None)
                    else None
                ),
                # Cohort stats over universally succeeding starts (always exact integer sum/denominator)
                "succeeding_cohort_denominator": succeeding_count,
                "succeeding_cohort_sum_L_exact": sum_L_succeeding,
                "succeeding_cohort_max_L": max_L_succeeding if succeeding_count > 0 else None,
                "succeeding_cohort_mean_L_rational": (
                    f"{mean_cohort_exact.numerator}/{mean_cohort_exact.denominator}"
                    if mean_cohort_exact is not None
                    else None
                ),
                "succeeding_cohort_mean_L_decimal": (
                    f"{float(mean_cohort_exact):.10f}"
                    if mean_cohort_exact is not None
                    else None
                ),
            },
            "failures": {
                "note": "Failure categories may overlap; do not sum them to obtain a total.",
                "starts_with_any_failure": any_failure_starts,
                "affected_starts_by_category": failure_start_counts,
            },
            "instruction_audit": {
                "note": "Audit categories may overlap and are counted separately from chess-outcome failures.",
                "starts_with_any_deep_red": any_deep_red_starts,
                "starts_with_any_star_violation": any_star_viol_starts,
                "starts_with_any_instruction_gap": any_gap_starts,
                "affected_starts_by_audit_category": audit_start_counts,
                "affected_starts_by_audit_and_rule": dict(sorted(rule_audit_counts.items())),
                "affected_starts_by_exit_mismatch_phase": dict(sorted(exit_phase_counts.items())),
                "instructions_fully_confirmed": (
                    full_complete
                    and all_succeed
                    and any_deep_red_starts == 0
                    and any_star_viol_starts == 0
                    and any_gap_starts == 0
                ),
            },
            "draw_and_completeness_checks": {
                "exhaustive_domain_complete": full_complete,
                "stalemate_checked": True,
                "rook_capture_checked": True,
                "state_cycle_checked": True,
                "threefold_repetition_white_turn_checked": True,
                "threefold_repetition_black_turn_checked": True,
                "twofold_distinguished_from_threefold": True,
                "fifty_move_limit_checked": True,
                "all_permitted_white_variants_explored": True,
                "all_legal_black_replies_explored": True,
            },
            "cache_telemetry": {
                "max_trans_cache": max_trans_cache,
                "max_memo_cache": max_memo_cache,
                "distinct_states_interned": len(harness._id_to_state),
                "trans_evals": harness.trans_evals,
                "trans_hits": harness.trans_hits,
                "trans_evictions": harness.trans_evictions,
                "memo_hits": harness.memo_hits,
                "memo_misses": harness.memo_misses,
                "memo_prefix_overlap_fallbacks": harness.memo_prefix_overlap_fallbacks,
                "memo_50_boundary_fallbacks": harness.memo_50_boundary_fallbacks,
                "memo_evictions": harness.memo_evictions,
            },
            "witnesses": witnesses,
        }

        if summary_path is not None:
            with open(summary_path, "w", encoding="utf-8") as sf:
                json.dump(summary, sf, indent=2)
            emit(f"Wrote summary JSON to {summary_path}")

        emit(
            f"[{end_utc}] Finished in {elapsed_sec:.2f}s | ok={succeeding_count}/{total_starts} "
            f"| sum_L={sum_L_succeeding} | max_L={max_L_succeeding} | deep_red={any_deep_red_starts} "
            f"| star_viol={any_star_viol_starts} | gaps={any_gap_starts}"
        )
        return summary
    finally:
        if log_fp is not None:
            log_fp.close()
        if jsonl_fp is not None:
            jsonl_fp.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Exhaustive measurement harness for frozen KRK quarter-board selector.")
    parser.add_argument("--mode", choices=("full", "fens", "count-only"), required=True)
    parser.add_argument("--fen", action="append", default=[], help="FEN(s) for --mode fens.")
    parser.add_argument("--summary", default="measurement-summary.json", help="Path to machine-readable summary JSON.")
    parser.add_argument("--per-start-jsonl", default="per-start-records.jsonl", help="Path to incremental per-start JSONL.")
    parser.add_argument("--log", default="measurement-progress.log", help="Path to preserve original stdout/progress log.")
    parser.add_argument("--progress-every", type=int, default=2000)
    parser.add_argument("--max-trans-cache", type=int, default=400_000)
    parser.add_argument("--max-memo-cache", type=int, default=900_000)
    args = parser.parse_args()

    if args.mode == "count-only":
        starts = enumerate_legal_krk_starts()
        print(json.dumps({
            "legal_krk_white_to_move_starts": len(starts),
            "measure_krk_sha256": sha256_file(os.path.abspath(__file__)),
            "krk_quarter_board_sha256": sha256_file("/work/krk_quarter_board.py"),
            "instructions_sha256": sha256_file("/work/instructions.md"),
            "reading_sha256": sha256_file("/work/reading.md"),
            "reading_addendum_sha256": sha256_file("/work/reading-addendum.md"),
        }, indent=2))
        return

    cmd_str = " ".join(sys.argv)
    selector = FrozenKRKSelector()

    if args.mode == "fens":
        if not args.fen:
            raise SystemExit("Provide at least one --fen for --mode fens.")
        starts = []
        for f in args.fen:
            b = chess.Board(f)
            if not b.is_valid() or b.turn != chess.WHITE:
                raise ValueError(f"Illegal or non-White-to-move FEN: {f}")
            wk, wr, bk = kqb.get_krk_pieces(b)
            assert wr is not None
            starts.append((wk, wr, bk))
        run_sweep(
            selector,
            starts,
            is_full_domain=False,
            command_str=cmd_str,
            summary_path=args.summary,
            per_start_jsonl_path=args.per_start_jsonl,
            log_path=args.log,
            progress_every=max(1, min(args.progress_every, len(starts))),
            max_trans_cache=args.max_trans_cache,
            max_memo_cache=args.max_memo_cache,
        )
    elif args.mode == "full":
        starts = enumerate_legal_krk_starts()
        run_sweep(
            selector,
            starts,
            is_full_domain=True,
            command_str=cmd_str,
            summary_path=args.summary,
            per_start_jsonl_path=args.per_start_jsonl,
            log_path=args.log,
            progress_every=args.progress_every,
            max_trans_cache=args.max_trans_cache,
            max_memo_cache=args.max_memo_cache,
        )


if __name__ == "__main__":
    main()
