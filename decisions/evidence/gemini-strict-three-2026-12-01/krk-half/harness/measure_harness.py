#!/usr/bin/env python3
"""Generic bounded-graph measurement and compliance-audit harness for KRK half-board.

Measures the frozen `selector.py` (or a supplied control selector) over a set of
starting positions (or all independently enumerated legal KRK starts) by building
the finite reachable `(turn, board, MethodMemory)` state graph in compact CSR arrays.

Audits:
  - Universal checkmate success across all permitted White candidates & Black replies
  - Longest mating line L(s) in White moves (including mating move) per start
  - Exact fifty-move limit (`halfmove_clock >= 100` non-capture plies / `L > 50`)
  - Directed `(turn, board, memory)` cycles via iterative Tarjan SCC
  - Actual board repetition across distinct `MethodMemory` states on BOTH White's
    and Black's turns, distinguishing 2nd board occurrence (informational, non-draw)
    from 3rd board occurrence (claimable threefold repetition draw = failure)
  - Missing/illegal moves (`InstructionGap`), stalemate, and loss of the rook
  - `DEEP RED` instruction/continuation mismatches
  - `(*)` one-move claim violations (0 moves or >1 moves on starred rules)
  - Full ancestor propagation across shared/cached subgraphs to every affected start
"""

from __future__ import annotations

from array import array
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import json
import os
from pathlib import Path
import pickle
import resource
import sys
import time
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import chess
from selector import (
    Candidate,
    InstructionGap,
    MethodMemory,
    SelectionResult,
    select_candidates as frozen_select_candidates,
)


# ---------------------------------------------------------------------------
# Verbatim rule quotations from `/work/instructions.md` for audit reports
# ---------------------------------------------------------------------------

STARRED_RULES: Set[str] = {
    "0.1.1", "0.1.2", "0.1.3",
    "0.2.1", "0.2.2", "0.2.3",
    "2.R1", "2.R2", "2.R3", "2.R4", "2.R5", "2.R6", "2.R7",
    "2.R5.1", "2.R5.2",
    "2.F1", "2.F2", "2.F3", "2.F4", "2.F5", "2.F6", "2.F7",
    "2.F5.1", "2.F5.2",
}

RULE_QUOTATIONS: Dict[str, str] = {
    "0.1.1": (
        "1. Prepare rook waiting move. Move the rook to file c if the kings are "
        "on file a, or to file f if the kings are on file h. *"
    ),
    "0.1.2": (
        "2. Rook waiting move. After Black's reply, move the rook one square along "
        "its file farther from Black's king's rank. If that would leave the board, "
        "move it one square the other way instead. *"
    ),
    "0.1.3": "3. Rank mate. After Black's reply, move the rook onto Black's king's rank: mate. *",
    "0.2.1": (
        "1. Prepare rook waiting move. Move the rook to rank 3 if the kings are "
        "on rank 1, or to rank 6 if the kings are on rank 8. *"
    ),
    "0.2.2": (
        "2. Rook waiting move. After Black's reply, move the rook one square along "
        "its rank farther from Black's king's file. If that would leave the board, "
        "move it one square the other way instead. *"
    ),
    "0.2.3": "3. File mate. After Black's reply, move the rook onto Black's king's file: mate. *",
    "1.1": (
        "1.1 Half cage now. If the rook can make a half cage by moving to a square "
        "that Black's king does not attack or that our king guards, make the smallest "
        "rank cage or the smallest file cage such a move can make. If both can be "
        "made, either may be chosen, even when their depths differ - Then after any "
        "Black move, proceed to phase two."
    ),
    "1.2": (
        "1.2 Reach the edge. If the rook is off the edge, move it to any edge square "
        "that Black's king does not attack - Then after any Black move, continue with 1.1."
    ),
    "1.3": (
        "1.3 Go to a corner. If the rook is not in a corner, move it to a corner "
        "where Black's king does not attack it - Then after any Black move, continue with 1.1."
    ),
    "1.4": (
        "1.4 Go to another corner. Move the rook to another corner where Black's "
        "king does not attack it - Then after any Black move, continue with 1.1."
    ),
    "PHASE_2_SELECT_DIRECTION": (
        "Before your first move in this phase, select the playing direction: "
        "- If only a rank cage exists, the playing direction is rank play. "
        "- Otherwise, if only a file cage exists, it is file play. "
        "- Otherwise, both half cages exist: choose either direction."
    ),
    "2.R1": (
        "2.R1 Tighten the rank cage. * If you can tighten the rank cage by moving "
        "the rook to a square Black's king does not attack, tighten as much as "
        "possible - Then after any Black move, continue with 2.R1."
    ),
    "2.R2": (
        "2.R2 Tightening square attacked. * If Black's king is a knight's move "
        "from the rook and there is one rank between them, move the rook to the "
        "edge file farthest from Black's king's file - Then after any Black move, "
        "continue with 2.R1."
    ),
    "2.R3": (
        "2.R3 Evade rook. * If Black's king attacks the rook (it does not matter "
        "whether our own king guards it or not), move the rook to the edge file "
        "farthest from Black's king's file - Then after any Black move, continue with 2.R1."
    ),
    "2.R4": (
        "2.R4 Check in king opposition. * If the kings stand in opposition, move "
        "the rook onto Black's king's rank to check. A check on rank 1 or rank 8 "
        "is mate. If the check is on another rank, then after any Black move, "
        "continue with 2.R1."
    ),
    "2.R5": (
        "2.R5 Check with mate trap. * If our king, the rook and Black's king stand "
        "on three consecutive ranks with the rook on the middle one, Black's king "
        "is not on rank 1 or rank 8, and either our king is on file c with Black's "
        "king on file a or b, or our king is on file f with Black's king on file g "
        "or h, move the rook onto Black's king's rank to check - Then after Black's "
        "reply, if we still have a rank cage, continue with 2.R1. Otherwise perform "
        "the trap mate in rank play (2.R5)."
    ),
    "2.R6": (
        "2.R6 King approach. * Determine the king approach square anew from Black's "
        "king's current position. If our king is elsewhere, move it towards that "
        "square - Then after any Black move, continue with 2.R1."
    ),
    "2.R7": (
        "2.R7 Rook waiting move. * Move the rook to the edge file farthest from "
        "Black's king's file. If it is already on that file, move it one square "
        "inward instead - Then after any Black move, continue with 2.R1."
    ),
    "2.R5.1": (
        "1. Rook waiting move. Move the rook to the edge file farthest from Black's "
        "king's file. If it is already on that file, move it one square inward instead. *"
    ),
    "2.R5.2": "2. File mate. After Black's reply, move the rook onto Black's king's file: mate. *",
    "2.F1": (
        "2.F1 Tighten the file cage. * If you can tighten the file cage by moving "
        "the rook to a square Black's king does not attack, tighten as much as "
        "possible - Then after any Black move, continue with 2.F1."
    ),
    "2.F2": (
        "2.F2 Tightening square attacked. * If Black's king is a knight's move "
        "from the rook and there is one file between them, move the rook to the "
        "edge rank farthest from Black's king's rank - Then after any Black move, "
        "continue with 2.F1."
    ),
    "2.F3": (
        "2.F3 Evade rook. * If Black's king attacks the rook (it does not matter "
        "whether our own king guards it or not), move the rook to the edge rank "
        "farthest from Black's king's rank - Then after any Black move, continue with 2.F1."
    ),
    "2.F4": (
        "2.F4 Check in king opposition. * If the kings stand in opposition, move "
        "the rook onto Black's king's file to check. A check on the a-file or h-file "
        "is mate. If the check is on another file, then after any Black move, "
        "continue with 2.F1."
    ),
    "2.F5": (
        "2.F5 Check with mate trap. * If our king, the rook and Black's king stand "
        "on three consecutive files with the rook on the middle one, Black's king "
        "is not on file a or file h, and either our king is on rank 3 with Black's "
        "king on rank 1 or 2, or our king is on rank 6 with Black's king on rank 7 "
        "or 8, move the rook onto Black's king's file to check - Then after Black's "
        "reply, if we still have a file cage, continue with 2.F1. Otherwise perform "
        "the trap mate in file play (2.F5)."
    ),
    "2.F6": (
        "2.F6 King approach. * Determine the king approach square anew from Black's "
        "king's current position. If our king is elsewhere, move it towards that "
        "square - Then after any Black move, continue with 2.F1."
    ),
    "2.F7": (
        "2.F7 Rook waiting move. * Move the rook to the edge rank farthest from "
        "Black's king's rank. If it is already on that rank, move it one square "
        "inward instead - Then after any Black move, continue with 2.F1."
    ),
    "2.F5.1": (
        "1. Rook waiting move. Move the rook to the edge rank farthest from Black's "
        "king's rank. If it is already on that rank, move it one square inward instead. *"
    ),
    "2.F5.2": "2. Rank mate. After Black's reply, move the rook onto Black's king's rank: mate. *",
}


# ---------------------------------------------------------------------------
# Compact state / edge constants
# ---------------------------------------------------------------------------

TURN_WHITE = 0
TURN_BLACK = 1

TERM_NONE = 0
TERM_CHECKMATE = 1
TERM_STALEMATE = 2
TERM_GAP = 3
TERM_ROOK_LOST = 4
TERM_ILLEGAL_MOVE = 5

TERM_NAMES = {
    TERM_NONE: "NON_TERMINAL",
    TERM_CHECKMATE: "CHECKMATE",
    TERM_STALEMATE: "STALEMATE_OR_INSUFFICIENT",
    TERM_GAP: "INSTRUCTION_GAP",
    TERM_ROOK_LOST: "ROOK_LOST",
    TERM_ILLEGAL_MOVE: "ILLEGAL_MOVE",
}

EFLAG_DEEP_RED_UNEXPECTED_MATE = 1 << 0
EFLAG_DEEP_RED_STALEMATE = 1 << 1
EFLAG_DEEP_RED_MATE_FAILED = 1 << 2
EFLAG_NON_CHECKING_CHECK = 1 << 3
EFLAG_DEEP_RED_ANY = (
    EFLAG_DEEP_RED_UNEXPECTED_MATE
    | EFLAG_DEEP_RED_STALEMATE
    | EFLAG_DEEP_RED_MATE_FAILED
    | EFLAG_NON_CHECKING_CHECK
)

FAIL_GAP = 1 << 0
FAIL_ILLEGAL_MOVE = 1 << 1
FAIL_STALEMATE = 1 << 2
FAIL_ROOK_LOST = 1 << 3
FAIL_CYCLE = 1 << 4
FAIL_THREEFOLD_REP = 1 << 5
FAIL_FIFTY_MOVE = 1 << 6

FAILURE_CATEGORIES: List[Tuple[int, str]] = [
    (FAIL_GAP, "instruction_gap_missing_move"),
    (FAIL_ILLEGAL_MOVE, "illegal_instructed_move"),
    (FAIL_STALEMATE, "stalemate_or_insufficient_material"),
    (FAIL_ROOK_LOST, "loss_of_rook"),
    (FAIL_CYCLE, "state_memory_cycle_non_terminating"),
    (FAIL_THREEFOLD_REP, "claimable_threefold_repetition"),
    (FAIL_FIFTY_MOVE, "fifty_move_limit_reached"),
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rss_mib() -> float:
    # ru_maxrss on Linux is in KiB
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def pack_board(turn: int, wk: int, wr: int, bk: int) -> int:
    """Pack `(turn, wk, wr, bk)` into a 20-bit integer (`wr == 64` for captured/none)."""
    return (turn << 19) | (wk << 13) | (wr << 6) | bk


def unpack_board(bkey: int) -> Tuple[int, int, int, int]:
    turn = (bkey >> 19) & 1
    wk = (bkey >> 13) & 0x3F
    wr = (bkey >> 6) & 0x7F
    bk = bkey & 0x3F
    return turn, wk, wr, bk


def board_from_key(bkey: int) -> chess.Board:
    turn, wk, wr, bk = unpack_board(bkey)
    b = chess.Board(None)
    b.turn = chess.WHITE if turn == TURN_WHITE else chess.BLACK
    b.castling_rights = 0
    b.ep_square = None
    b.halfmove_clock = 0
    b.fullmove_number = 1
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    if wr < 64:
        b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    return b


def fen_from_key(bkey: int) -> str:
    return board_from_key(bkey).fen()


def encode_move_u16(from_sq: int, to_sq: int) -> int:
    return (from_sq << 6) | to_sq


def decode_move_uci(code: int) -> str:
    if code == 0xFFFF:
        return "0000"
    from_sq = (code >> 6) & 0x3F
    to_sq = code & 0x3F
    return chess.Move(from_sq, to_sq).uci()


# ---------------------------------------------------------------------------
# Independent enumeration of all legal KRK starting positions (White to move)
# ---------------------------------------------------------------------------


def enumerate_all_legal_krk_starts() -> List[int]:
    """Independently enumerate every legal KRK position with White to move.

    Uses half-move clock 0, no castling rights, and no en-passant square.
    Returns packed `bkey` ints (`turn == TURN_WHITE`).
    """
    starts: List[int] = []
    b = chess.Board(None)
    b.turn = chess.WHITE
    b.castling_rights = 0
    b.ep_square = None
    b.halfmove_clock = 0
    b.fullmove_number = 1
    wk_piece = chess.Piece(chess.KING, chess.WHITE)
    wr_piece = chess.Piece(chess.ROOK, chess.WHITE)
    bk_piece = chess.Piece(chess.KING, chess.BLACK)

    for wk in range(64):
        b.set_piece_at(wk, wk_piece)
        for wr in range(64):
            if wr == wk:
                continue
            b.set_piece_at(wr, wr_piece)
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                b.set_piece_at(bk, bk_piece)
                if b.is_valid():
                    starts.append(pack_board(TURN_WHITE, wk, wr, bk))
                b.remove_piece_at(bk)
            b.remove_piece_at(wr)
        b.remove_piece_at(wk)
    return starts


def parse_fen_to_bkey(fen: str) -> int:
    b = chess.Board(fen)
    if b.turn != chess.WHITE or b.castling_rights or b.ep_square is not None or not b.is_valid():
        raise ValueError(f"Invalid KRK White-to-move start FEN: {fen}")
    pm = b.piece_map()
    wks = [sq for sq, p in pm.items() if p == chess.Piece(chess.KING, chess.WHITE)]
    wrs = [sq for sq, p in pm.items() if p == chess.Piece(chess.ROOK, chess.WHITE)]
    bks = [sq for sq, p in pm.items() if p == chess.Piece(chess.KING, chess.BLACK)]
    if len(pm) != 3 or len(wks) != 1 or len(wrs) != 1 or len(bks) != 1:
        raise ValueError(f"Expected exact KRK pieces in start FEN: {fen}")
    return pack_board(TURN_WHITE, wks[0], wrs[0], bks[0])


# ---------------------------------------------------------------------------
# Compact Reachable Graph Data Structure & Resumable Builder
# ---------------------------------------------------------------------------


@dataclass
class ReachableGraph:
    """Compact CSR graph of reachable `(turn, board, MethodMemory)` states."""

    memories: List[MethodMemory]
    rules: List[str]
    start_node_ids: array  # 'I': node_ids corresponding to starting positions
    node_bkey: array       # 'I': packed `(turn, wk, wr, bk)` per node
    node_mem_id: array     # 'H': index into `memories` per node
    node_term: array       # 'B': TERM_* code per node
    out_offsets: array     # 'I': length num_nodes + 1
    edge_dst: array        # 'I': destination node_id per edge
    edge_move: array       # 'H': encoded `(from_sq << 6) | to_sq` per edge
    edge_rule_id: array    # 'H': index into `rules` per edge (0 for Black reply)
    edge_flags: array      # 'B': EFLAG_* bitmask per edge
    # Sparse metadata maps keyed by node_id:
    gap_info: Dict[int, Tuple[str, str]]         # node_id -> (rule, reason)
    star_violations: Dict[int, Tuple[str, int]]  # node_id -> (rule, move_count; 0 or >1)
    rook_lost_node_id: Optional[int]
    illegal_move_node_id: Optional[int]


def build_reachable_graph(
    start_bkeys: Sequence[int],
    selector_fn: Callable[[chess.Board, MethodMemory], SelectionResult] = frozen_select_candidates,
    checkpoint_path: Optional[Path] = None,
    resume: bool = False,
    log_every_nodes: int = 50000,
    checkpoint_every_white: int = 50000,
    log_fn: Callable[[str], None] = print,
) -> ReachableGraph:
    """Build the complete reachable `(turn, board, memory)` graph from `start_bkeys`."""
    memories: List[MethodMemory] = []
    mem_to_id: Dict[MethodMemory, int] = {}

    def intern_mem(m: MethodMemory) -> int:
        mid = mem_to_id.get(m)
        if mid is None:
            mid = len(memories)
            memories.append(m)
            mem_to_id[m] = mid
        return mid

    rules: List[str] = ["BLACK_REPLY"]
    rule_to_id: Dict[str, int] = {"BLACK_REPLY": 0}

    def intern_rule(r: str) -> int:
        rid = rule_to_id.get(r)
        if rid is None:
            rid = len(rules)
            rules.append(r)
            rule_to_id[r] = rid
        return rid

    # Compact White-eval cache for optional checkpointing:
    # bkey -> mem -> (term_code, gap_pair_or_None, star_pair_or_None, tuple of (move_u16, rule_str, next_mem, eflags, after_bkey, after_term))
    white_eval_cache: Dict[Tuple[int, MethodMemory], Tuple] = {}
    if resume and checkpoint_path is not None and checkpoint_path.exists():
        with checkpoint_path.open("rb") as f:
            white_eval_cache = pickle.load(f)
        log_fn(
            f"[{utc_now_iso()}] Loaded checkpoint with {len(white_eval_cache):,} "
            f"evaluated White states from {checkpoint_path}"
        )

    # Black board cache: bkey_without_mem -> (term_code, tuple of (move_u16, is_rook_capture, next_white_bkey))
    black_board_cache: Dict[int, Tuple[int, Tuple[Tuple[int, bool, int], ...]]] = {}

    def eval_black_board(bkey: int) -> Tuple[int, Tuple[Tuple[int, bool, int], ...]]:
        cached = black_board_cache.get(bkey)
        if cached is not None:
            return cached
        b = board_from_key(bkey)
        if b.is_checkmate():
            res_t = (TERM_CHECKMATE, ())
        elif b.is_stalemate() or b.is_insufficient_material():
            res_t = (TERM_STALEMATE, ())
        else:
            _, wk, wr, _ = unpack_board(bkey)
            replies: List[Tuple[int, bool, int]] = []
            for bm in b.legal_moves:
                mcode = encode_move_u16(bm.from_square, bm.to_square)
                if bm.to_square == wr:
                    replies.append((mcode, True, pack_board(TURN_WHITE, wk, 64, bm.to_square)))
                else:
                    replies.append((mcode, False, pack_board(TURN_WHITE, wk, wr, bm.to_square)))
            res_t = (TERM_NONE, tuple(replies))
        black_board_cache[bkey] = res_t
        return res_t

    node_key_to_id: Dict[int, int] = {}
    node_bkey = array("I")
    node_mem_id = array("H")
    node_term = array("B")
    adj_temp: List[Tuple[Tuple[int, int, int, int], ...]] = []  # per node: tuple of (dst, move_u16, rule_id, eflags)

    gap_info: Dict[int, Tuple[str, str]] = {}
    star_violations: Dict[int, Tuple[str, int]] = {}

    queue: deque[int] = deque()

    def get_or_create_node(bkey: int, mem_id: int) -> Tuple[int, bool]:
        state_key = (mem_id << 20) | bkey
        nid = node_key_to_id.get(state_key)
        if nid is not None:
            return nid, False
        nid = len(node_bkey)
        node_key_to_id[state_key] = nid
        node_bkey.append(bkey)
        node_mem_id.append(mem_id)
        node_term.append(TERM_NONE)
        adj_temp.append(())
        queue.append(nid)
        return nid, True

    rook_lost_node_id: Optional[int] = None
    illegal_move_node_id: Optional[int] = None
    sink_mem_id = intern_mem(MethodMemory("INITIAL", None))

    def get_rook_lost_sink() -> int:
        nonlocal rook_lost_node_id
        if rook_lost_node_id is None:
            rook_lost_node_id = len(node_bkey)
            node_bkey.append(pack_board(TURN_WHITE, 0, 64, 2))
            node_mem_id.append(sink_mem_id)
            node_term.append(TERM_ROOK_LOST)
            adj_temp.append(())
        return rook_lost_node_id

    def get_illegal_move_sink() -> int:
        nonlocal illegal_move_node_id
        if illegal_move_node_id is None:
            illegal_move_node_id = len(node_bkey)
            node_bkey.append(pack_board(TURN_BLACK, 0, 64, 2))
            node_mem_id.append(sink_mem_id)
            node_term.append(TERM_ILLEGAL_MOVE)
            adj_temp.append(())
        return illegal_move_node_id

    init_mem_id = intern_mem(MethodMemory("INITIAL", None))
    start_node_ids = array("I")
    for sbk in start_bkeys:
        snid, _ = get_or_create_node(sbk, init_mem_id)
        start_node_ids.append(snid)

    log_fn(
        f"[{utc_now_iso()}] Seeded {len(start_node_ids):,} starting positions; "
        f"beginning reachable graph expansion (RSS={rss_mib():.1f} MiB)..."
    )

    white_evals_new = 0
    expanded_count = 0

    def save_checkpoint() -> None:
        if checkpoint_path is None:
            return
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = checkpoint_path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            pickle.dump(white_eval_cache, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, checkpoint_path)

    while queue:
        nid = queue.popleft()
        bkey = node_bkey[nid]
        mid = node_mem_id[nid]
        turn, wk, wr, bk = unpack_board(bkey)
        expanded_count += 1

        if log_every_nodes > 0 and expanded_count % log_every_nodes == 0:
            log_fn(
                f"[{utc_now_iso()}] Expanded {expanded_count:,}/{len(node_bkey):,} nodes "
                f"(white_cache={len(white_eval_cache):,}, black_boards={len(black_board_cache):,}, "
                f"RSS={rss_mib():.1f} MiB)"
            )

        if turn == TURN_WHITE:
            mem_obj = memories[mid]
            ckey = (bkey, mem_obj)
            cached_w = white_eval_cache.get(ckey)
            if cached_w is None:
                board = board_from_key(bkey)
                res = selector_fn(board, mem_obj)
                white_evals_new += 1

                if res.gap is not None or len(res.candidates) == 0:
                    g_rule = res.gap.rule if res.gap is not None else "EMPTY_CANDIDATES"
                    g_reason = res.gap.reason if res.gap is not None else "Selector returned 0 candidates without gap label."
                    star_v = (g_rule, 0) if g_rule in STARRED_RULES and "0 legal moves" in g_reason else None
                    cached_w = (TERM_GAP, (g_rule, g_reason), star_v, ())
                else:
                    # Check (*)-claim multiplicity across candidates
                    star_v = None
                    by_rule_counts: Dict[str, int] = defaultdict(int)
                    starred_by_rule: Dict[str, bool] = {}
                    for c in res.candidates:
                        by_rule_counts[c.rule] += 1
                        if c.starred or c.rule in STARRED_RULES:
                            starred_by_rule[c.rule] = True
                    for rname, cnt in by_rule_counts.items():
                        if starred_by_rule.get(rname, False) and cnt > 1:
                            star_v = (rname, cnt)
                            break
                    if star_v is None and res.multiplicity_violations:
                        parts = res.multiplicity_violations[0].split(":")
                        if len(parts) == 3:
                            star_v = (parts[1], int(parts[2]))

                    legal_set = set(board.legal_moves)
                    out_specs = []
                    for c in res.candidates:
                        if c.move not in legal_set:
                            out_specs.append(
                                (encode_move_u16(c.move.from_square, c.move.to_square), c.rule, c.next_memory, 0, -1, TERM_ILLEGAL_MOVE)
                            )
                            continue
                        b_after = board.copy(stack=False)
                        b_after.push(c.move)
                        # Compute piece locations after White's move
                        n_wk = c.move.to_square if c.move.from_square == wk else wk
                        n_wr = c.move.to_square if c.move.from_square == wr else wr
                        after_bkey = pack_board(TURN_BLACK, n_wk, n_wr, bk)
                        b_term, _ = eval_black_board(after_bkey)

                        eflags = 0
                        if "NON_CHECKING_CHECK_MOVE" in c.compliance_flags:
                            eflags |= EFLAG_NON_CHECKING_CHECK
                        if b_term == TERM_CHECKMATE:
                            if (not c.authorizes_termination) or ("DEEP_RED_UNEXPECTED_CHECKMATE" in c.compliance_flags):
                                eflags |= EFLAG_DEEP_RED_UNEXPECTED_MATE
                        elif b_term == TERM_STALEMATE:
                            eflags |= EFLAG_DEEP_RED_STALEMATE
                        else:
                            if c.authorizes_termination or ("DEEP_RED_PRESCRIBED_MATE_FAILED" in c.compliance_flags):
                                eflags |= EFLAG_DEEP_RED_MATE_FAILED

                        out_specs.append(
                            (
                                encode_move_u16(c.move.from_square, c.move.to_square),
                                c.rule,
                                c.next_memory,
                                eflags,
                                after_bkey,
                                b_term,
                            )
                        )
                    cached_w = (TERM_NONE, None, star_v, tuple(out_specs))

                if checkpoint_path is not None:
                    white_eval_cache[ckey] = cached_w
                    if checkpoint_every_white > 0 and white_evals_new % checkpoint_every_white == 0:
                        save_checkpoint()

            w_term, gap_pair, star_pair, out_specs = cached_w
            node_term[nid] = w_term
            if gap_pair is not None:
                gap_info[nid] = gap_pair
            if star_pair is not None:
                star_violations[nid] = star_pair

            if out_specs:
                edges_for_nid: List[Tuple[int, int, int, int]] = []
                for mcode, r_str, next_mem, eflags, after_bkey, after_term in out_specs:
                    rid = intern_rule(r_str)
                    if after_term == TERM_ILLEGAL_MOVE:
                        dst_id = get_illegal_move_sink()
                    else:
                        next_mid = intern_mem(next_mem)
                        dst_id, _ = get_or_create_node(after_bkey, next_mid)
                    edges_for_nid.append((dst_id, mcode, rid, eflags))
                adj_temp[nid] = tuple(edges_for_nid)

        else:
            # Black's turn
            b_term, replies = eval_black_board(bkey)
            node_term[nid] = b_term
            if b_term == TERM_NONE and replies:
                edges_for_nid = []
                for mcode, is_rook_cap, next_w_bkey in replies:
                    if is_rook_cap:
                        dst_id = get_rook_lost_sink()
                    else:
                        dst_id, _ = get_or_create_node(next_w_bkey, mid)
                    edges_for_nid.append((dst_id, mcode, 0, 0))
                adj_temp[nid] = tuple(edges_for_nid)

    if checkpoint_path is not None and white_evals_new > 0:
        save_checkpoint()
    white_eval_cache.clear()
    black_board_cache.clear()

    # Flatten `adj_temp` into CSR arrays and release `adj_temp`
    num_nodes = len(node_bkey)
    out_offsets = array("I", [0])
    edge_dst = array("I")
    edge_move = array("H")
    edge_rule_id = array("H")
    edge_flags = array("B")

    for nid in range(num_nodes):
        for dst_id, mcode, rid, eflags in adj_temp[nid]:
            edge_dst.append(dst_id)
            edge_move.append(mcode)
            edge_rule_id.append(rid)
            edge_flags.append(eflags)
        out_offsets.append(len(edge_dst))

    del adj_temp
    log_fn(
        f"[{utc_now_iso()}] Reachable graph complete: {num_nodes:,} nodes, "
        f"{len(edge_dst):,} edges, {len(memories)} memory states (RSS={rss_mib():.1f} MiB)."
    )

    return ReachableGraph(
        memories=memories,
        rules=rules,
        start_node_ids=start_node_ids,
        node_bkey=node_bkey,
        node_mem_id=node_mem_id,
        node_term=node_term,
        out_offsets=out_offsets,
        edge_dst=edge_dst,
        edge_move=edge_move,
        edge_rule_id=edge_rule_id,
        edge_flags=edge_flags,
        gap_info=gap_info,
        star_violations=star_violations,
        rook_lost_node_id=rook_lost_node_id,
        illegal_move_node_id=illegal_move_node_id,
    )


# ---------------------------------------------------------------------------
# Reverse CSR, Iterative Tarjan SCC, DAG DP, and Exact Board Repetition Audit
# ---------------------------------------------------------------------------


@dataclass
class ReverseCSR:
    in_offsets: array    # 'I': length num_nodes + 1
    in_src: array        # 'I': source node_id per incoming edge
    in_edge_idx: array   # 'I': forward edge index `e` in `g.edge_dst`


def build_reverse_csr(g: ReachableGraph) -> ReverseCSR:
    num_nodes = len(g.node_bkey)
    num_edges = len(g.edge_dst)
    in_deg = array("I", [0]) * num_nodes
    for e in range(num_edges):
        in_deg[g.edge_dst[e]] += 1

    in_offsets = array("I", [0]) * (num_nodes + 1)
    running = 0
    for u in range(num_nodes):
        in_offsets[u] = running
        running += in_deg[u]
    in_offsets[num_nodes] = running

    cursors = array("I", in_offsets[:-1])
    in_src = array("I", [0]) * num_edges
    in_edge_idx = array("I", [0]) * num_edges

    for u in range(num_nodes):
        start_e = g.out_offsets[u]
        end_e = g.out_offsets[u + 1]
        for e in range(start_e, end_e):
            v = g.edge_dst[e]
            pos = cursors[v]
            in_src[pos] = u
            in_edge_idx[pos] = e
            cursors[v] = pos + 1

    return ReverseCSR(in_offsets=in_offsets, in_src=in_src, in_edge_idx=in_edge_idx)


NO_EDGE = 0xFFFFFFFF


def reverse_bfs(
    num_nodes: int,
    rev: ReverseCSR,
    seeds: Iterable[int],
) -> Tuple[bytearray, array]:
    """Find all ancestors of `seeds` in `G`, recording one forward witness edge per node."""
    reached = bytearray(num_nodes)
    next_edge = array("I", [NO_EDGE]) * num_nodes
    q: deque[int] = deque()
    for s in seeds:
        if not reached[s]:
            reached[s] = 1
            q.append(s)
    in_offsets = rev.in_offsets
    in_src = rev.in_src
    in_edge_idx = rev.in_edge_idx
    while q:
        v = q.popleft()
        p_start = in_offsets[v]
        p_end = in_offsets[v + 1]
        for pos in range(p_start, p_end):
            u = in_src[pos]
            if not reached[u]:
                reached[u] = 1
                next_edge[u] = in_edge_idx[pos]
                q.append(u)
    return reached, next_edge


def find_cycle_sccs(g: ReachableGraph) -> Tuple[List[int], array]:
    """Iterative Tarjan SCC over `g`.

    Returns `(cycle_seed_nodes, scc_id)` where `cycle_seed_nodes` are all nodes
    belonging to any non-trivial SCC (`|SCC| >= 2` or self-loop).
    """
    n = len(g.node_bkey)
    out_offsets = g.out_offsets
    edge_dst = g.edge_dst

    index_arr = array("I", [NO_EDGE]) * n
    lowlink = array("I", [0]) * n
    on_stack = bytearray(n)
    scc_id = array("I", [NO_EDGE]) * n

    tarjan_stack: List[int] = []
    call_stack: List[Tuple[int, int]] = []
    current_index = 0
    num_sccs = 0
    cycle_seeds: List[int] = []

    for root in range(n):
        if index_arr[root] != NO_EDGE:
            continue
        index_arr[root] = current_index
        lowlink[root] = current_index
        current_index += 1
        on_stack[root] = 1
        tarjan_stack.append(root)
        call_stack.append((root, out_offsets[root]))

        while call_stack:
            u, e_cur = call_stack[-1]
            e_end = out_offsets[u + 1]
            if e_cur < e_end:
                call_stack[-1] = (u, e_cur + 1)
                v = edge_dst[e_cur]
                if index_arr[v] == NO_EDGE:
                    index_arr[v] = current_index
                    lowlink[v] = current_index
                    current_index += 1
                    on_stack[v] = 1
                    tarjan_stack.append(v)
                    call_stack.append((v, out_offsets[v]))
                elif on_stack[v]:
                    if index_arr[v] < lowlink[u]:
                        lowlink[u] = index_arr[v]
            else:
                call_stack.pop()
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]

                if lowlink[u] == index_arr[u]:
                    comp: List[int] = []
                    while True:
                        w = tarjan_stack.pop()
                        on_stack[w] = 0
                        scc_id[w] = num_sccs
                        comp.append(w)
                        if w == u:
                            break
                    is_cycle = len(comp) >= 2
                    if not is_cycle:
                        only = comp[0]
                        for e in range(out_offsets[only], out_offsets[only + 1]):
                            if edge_dst[e] == only:
                                is_cycle = True
                                break
                    if is_cycle:
                        cycle_seeds.extend(comp)
                    num_sccs += 1

    return cycle_seeds, scc_id


def compute_dag_topo_and_dp(
    g: ReachableGraph,
    can_reach_cycle: bytearray,
) -> Tuple[array, array, array, array]:
    """Kahn topological sort and longest non-capture ply DP on `G_DAG`."""
    n = len(g.node_bkey)
    out_offsets = g.out_offsets
    edge_dst = g.edge_dst
    node_term = g.node_term

    in_deg = array("I", [0]) * n
    dag_count = 0
    for u in range(n):
        if can_reach_cycle[u]:
            continue
        dag_count += 1

    for u in range(n):
        if can_reach_cycle[u]:
            continue
        for e in range(out_offsets[u], out_offsets[u + 1]):
            v = edge_dst[e]
            assert not can_reach_cycle[v], "DAG node cannot have an edge to a cycle-reaching node"
            in_deg[v] += 1

    q: deque[int] = deque(u for u in range(n) if (not can_reach_cycle[u]) and in_deg[u] == 0)
    dag_topo = array("I")
    topo_rank = array("I", [NO_EDGE]) * n

    while q:
        u = q.popleft()
        topo_rank[u] = len(dag_topo)
        dag_topo.append(u)
        for e in range(out_offsets[u], out_offsets[u + 1]):
            v = edge_dst[e]
            in_deg[v] -= 1
            if in_deg[v] == 0:
                q.append(v)

    if len(dag_topo) != dag_count:
        raise RuntimeError(
            f"Internal error: DAG topological sort visited {len(dag_topo)} of {dag_count} non-cycle nodes."
        )

    max_noncapture_plies = array("I", [0]) * n
    best_max_edge = array("I", [NO_EDGE]) * n

    for idx in range(len(dag_topo) - 1, -1, -1):
        u = dag_topo[idx]
        e_start = out_offsets[u]
        e_end = out_offsets[u + 1]
        if e_start == e_end:
            # Verify every sink in G_DAG is an explicit terminal state
            if node_term[u] not in (
                TERM_CHECKMATE,
                TERM_STALEMATE,
                TERM_GAP,
                TERM_ROOK_LOST,
                TERM_ILLEGAL_MOVE,
            ):
                raise RuntimeError(f"Unexpected non-terminal sink node {u} with term={node_term[u]}")
            max_noncapture_plies[u] = 0
            continue

        best_p = -1
        best_e = NO_EDGE
        for e in range(e_start, e_end):
            v = edge_dst[e]
            # A rook capture resets halfmove_clock in chess rather than incrementing it to 100
            inc = 0 if node_term[v] == TERM_ROOK_LOST else 1
            cand_p = inc + max_noncapture_plies[v]
            if cand_p > best_p:
                best_p = cand_p
                best_e = e
        max_noncapture_plies[u] = best_p
        best_max_edge[u] = best_e

    return dag_topo, topo_rank, max_noncapture_plies, best_max_edge


def detect_dag_board_repetitions(
    g: ReachableGraph,
    can_reach_cycle: bytearray,
    dag_topo: array,
    topo_rank: array,
    max_noncapture_plies: array,
    log_fn: Callable[[str], None] = print,
) -> Tuple[Dict[int, List[int]], List[Tuple[int, int, int]]]:
    """Detect exact 2nd and 3rd board occurrences across distinct memories in `G_DAG`.

    Checks BOTH White-turn and Black-turn positions (`node_bkey` encodes `(turn, wk, wr, bk)`).
    Returns:
        - `rep2_pairs`: mapping `v_i -> [v_j, ...]` where `v_i` and `v_j` have identical
          `(turn, wk, wr, bk)` and distinct `MethodMemory`, and `v_j` is reachable from `v_i` in `G_DAG`.
        - `rep3_triples`: list of `(v_i, v_j, v_k)` where `v_i => v_j => v_k` in `G_DAG`
          with identical `(turn, wk, wr, bk)` (a claimable threefold repetition without any state-memory cycle).
    """
    groups: Dict[int, List[int]] = defaultdict(list)
    node_bkey = g.node_bkey
    node_term = g.node_term

    for u in dag_topo:
        if node_term[u] in (TERM_ROOK_LOST, TERM_ILLEGAL_MOVE):
            continue
        groups[node_bkey[u]].append(u)

    # Filter to groups with >= 2 distinct-memory nodes and collect candidate targets `v_j`
    target_to_sources: Dict[int, List[int]] = {}
    for bkey, members in groups.items():
        if len(members) < 2:
            continue
        # `dag_topo` iteration already appended members in ascending `topo_rank`!
        for j_idx in range(1, len(members)):
            vj = members[j_idx]
            rj = topo_rank[vj]
            pj = max_noncapture_plies[vj]
            srcs = [
                members[i_idx]
                for i_idx in range(j_idx)
                if topo_rank[members[i_idx]] < rj and max_noncapture_plies[members[i_idx]] > pj
            ]
            if srcs:
                target_to_sources[vj] = srcs

    del groups
    targets = list(target_to_sources.keys())
    log_fn(
        f"[{utc_now_iso()}] Auditing cross-memory board repetition in DAG: "
        f"{len(targets):,} candidate multi-memory target nodes..."
    )

    rep2_pairs: Dict[int, List[int]] = defaultdict(list)
    if not targets:
        return {}, []

    out_offsets = g.out_offsets
    edge_dst = g.edge_dst
    num_nodes = len(node_bkey)
    batch_size = 2048

    for b_start in range(0, len(targets), batch_size):
        batch = targets[b_start : b_start + batch_size]
        masks = [0] * num_nodes
        max_target_rank = 0
        min_source_rank = len(dag_topo)
        for bit_idx, vj in enumerate(batch):
            masks[vj] |= 1 << bit_idx
            if topo_rank[vj] > max_target_rank:
                max_target_rank = topo_rank[vj]
            for vi in target_to_sources[vj]:
                if topo_rank[vi] < min_source_rank:
                    min_source_rank = topo_rank[vi]

        # Only nodes in [min_source_rank .. max_target_rank] can lie on a path from a batch source to a batch target
        for t_idx in range(max_target_rank, min_source_rank - 1, -1):
            u = dag_topo[t_idx]
            m_u = masks[u]
            for e in range(out_offsets[u], out_offsets[u + 1]):
                m_u |= masks[edge_dst[e]]
            masks[u] = m_u

        for bit_idx, vj in enumerate(batch):
            bit = 1 << bit_idx
            for vi in target_to_sources[vj]:
                if masks[vi] & bit:
                    rep2_pairs[vi].append(vj)

    rep3_triples: List[Tuple[int, int, int]] = []
    for vi, vjs in rep2_pairs.items():
        for vj in vjs:
            vks = rep2_pairs.get(vj)
            if vks:
                rep3_triples.append((vi, vj, vks[0]))

    return dict(rep2_pairs), rep3_triples


# ---------------------------------------------------------------------------
# Concrete Witness Path & PGN Reconstruction Helpers
# ---------------------------------------------------------------------------


def shortest_dag_path(g: ReachableGraph, src: int, dst: int) -> List[int]:
    """Return a list of forward edge indices from `src` to `dst` via BFS."""
    if src == dst:
        return []
    parent_node: Dict[int, int] = {src: -1}
    parent_edge: Dict[int, int] = {}
    q: deque[int] = deque([src])
    while q:
        u = q.popleft()
        for e in range(g.out_offsets[u], g.out_offsets[u + 1]):
            v = g.edge_dst[e]
            if v not in parent_node:
                parent_node[v] = u
                parent_edge[v] = e
                if v == dst:
                    edges: List[int] = []
                    cur = dst
                    while cur != src:
                        edges.append(parent_edge[cur])
                        cur = parent_node[cur]
                    edges.reverse()
                    return edges
                q.append(v)
    raise RuntimeError(f"Target node {dst} not reachable from {src}")


def follow_witness_edges(start_nid: int, next_edge: array, g: ReachableGraph) -> Tuple[List[int], int]:
    """Follow `next_edge` pointers produced by `reverse_bfs` from `start_nid` to a seed."""
    edges: List[int] = []
    cur = start_nid
    seen: Set[int] = {cur}
    while next_edge[cur] != NO_EDGE:
        e = next_edge[cur]
        edges.append(e)
        cur = g.edge_dst[e]
        if cur in seen:
            break
        seen.add(cur)
    return edges, cur


def reconstruct_cycle_edges(
    g: ReachableGraph,
    start_nid: int,
    cycle_next_edge: array,
    scc_id: array,
) -> Tuple[List[int], int]:
    """Return `(edge_indices, repeated_node_id)` showing stem + closed cycle loop."""
    stem_edges, entry_nid = follow_witness_edges(start_nid, cycle_next_edge, g)
    target_scc = scc_id[entry_nid]

    visited_order: Dict[int, int] = {entry_nid: len(stem_edges)}
    cur = entry_nid
    all_edges = list(stem_edges)

    while True:
        chosen_e = NO_EDGE
        for e in range(g.out_offsets[cur], g.out_offsets[cur + 1]):
            v = g.edge_dst[e]
            if scc_id[v] == target_scc:
                chosen_e = e
                if v in visited_order:
                    break
        if chosen_e == NO_EDGE:
            break
        all_edges.append(chosen_e)
        nxt = g.edge_dst[chosen_e]
        if nxt in visited_order:
            return all_edges, nxt
        visited_order[nxt] = len(all_edges)
        cur = nxt

    return all_edges, cur


def format_edge_sequence(
    g: ReachableGraph,
    start_nid: int,
    edges: Sequence[int],
) -> Dict[str, object]:
    """Convert a node + edge sequence into SAN/UCI steps and a rule-annotated PGN string."""
    start_fen = fen_from_key(g.node_bkey[start_nid])
    board = board_from_key(g.node_bkey[start_nid])
    cur_nid = start_nid
    steps: List[Dict[str, object]] = []
    pgn_tokens: List[str] = []
    move_no = 1

    for e in edges:
        mcode = g.edge_move[e]
        uci = decode_move_uci(mcode)
        move = chess.Move.from_uci(uci)
        rule_str = g.rules[g.edge_rule_id[e]]
        mem_str = g.memories[g.node_mem_id[cur_nid]].short_label()
        fen_before = board.fen()

        if move in board.legal_moves:
            san = board.san(move)
            if board.turn == chess.WHITE:
                pgn_tokens.append(f"{move_no}. {san} {{{rule_str}}}")
            else:
                pgn_tokens.append(f"{san}")
                move_no += 1
            board.push(move)
        else:
            san = f"ILLEGAL({uci})"
            pgn_tokens.append(f"{move_no}. {san} {{{rule_str}}}")

        dst_nid = g.edge_dst[e]
        steps.append(
            {
                "ply": len(steps) + 1,
                "fen_before": fen_before,
                "memory_before": mem_str,
                "uci": uci,
                "san": san,
                "rule": rule_str,
                "dst_node_id": dst_nid,
                "dst_memory": g.memories[g.node_mem_id[dst_nid]].short_label(),
            }
        )
        cur_nid = dst_nid

    result_tok = board.result() if board.is_game_over(claim_draw=False) else "*"
    pgn_headers = [
        '[Event "KRK Half-Board Measurement Witness"]',
        '[Site "/work"]',
        f'[FEN "{start_fen}"]',
        '[SetUp "1"]',
        f'[Result "{result_tok}"]',
        "",
        " ".join(pgn_tokens + [result_tok]),
    ]
    return {
        "start_fen": start_fen,
        "final_fen": board.fen(),
        "total_plies": len(steps),
        "white_moves": sum(1 for s in steps if s["rule"] != "BLACK_REPLY"),
        "steps": steps,
        "pgn": "\n".join(pgn_headers),
    }


# ---------------------------------------------------------------------------
# Complete Measurement & Audit Pipeline + Artifact Emission
# ---------------------------------------------------------------------------


@dataclass
class MeasurementArtifacts:
    summary: Dict[str, object]
    witnesses: Dict[str, object]


def analyze_and_export(
    g: ReachableGraph,
    out_dir: Path,
    report_md_path: Optional[Path] = None,
    export_graph: bool = True,
    exhaustive_domain: bool = False,
    started_at_utc: str = "",
    command_str: str = "",
    file_hashes: Optional[Dict[str, str]] = None,
    log_fn: Callable[[str], None] = print,
) -> MeasurementArtifacts:
    """Run all exact graph audits and write `blind-results` + optional `measurement.md`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    num_nodes = len(g.node_bkey)
    num_edges = len(g.edge_dst)
    num_starts = len(g.start_node_ids)

    log_fn(f"[{utc_now_iso()}] Building reverse CSR...")
    rev = build_reverse_csr(g)

    log_fn(f"[{utc_now_iso()}] Running iterative Tarjan SCC cycle detection...")
    cycle_seeds, scc_id = find_cycle_sccs(g)
    can_reach_cycle, cycle_next_edge = reverse_bfs(num_nodes, rev, cycle_seeds)

    log_fn(f"[{utc_now_iso()}] Running Kahn topological sort and 50-move DP on DAG...")
    dag_topo, topo_rank, max_noncapture_plies, best_max_edge = compute_dag_topo_and_dp(
        g, can_reach_cycle
    )

    rep2_pairs, rep3_triples = detect_dag_board_repetitions(
        g, can_reach_cycle, dag_topo, topo_rank, max_noncapture_plies, log_fn=log_fn
    )

    rep2_dag_white = [u for u in rep2_pairs if unpack_board(g.node_bkey[u])[0] == TURN_WHITE]
    rep2_dag_black = [u for u in rep2_pairs if unpack_board(g.node_bkey[u])[0] == TURN_BLACK]
    rep3_dag_seeds = {vi for vi, _, _ in rep3_triples}
    rep3_dag_white = [vi for vi in rep3_dag_seeds if unpack_board(g.node_bkey[vi])[0] == TURN_WHITE]
    rep3_dag_black = [vi for vi in rep3_dag_seeds if unpack_board(g.node_bkey[vi])[0] == TURN_BLACK]

    log_fn(f"[{utc_now_iso()}] Propagating failure and compliance flags to all starts...")
    gap_seeds = [u for u in range(num_nodes) if g.node_term[u] == TERM_GAP]
    illegal_seeds = [g.illegal_move_node_id] if g.illegal_move_node_id is not None else []
    stalemate_seeds = [u for u in range(num_nodes) if g.node_term[u] == TERM_STALEMATE]
    rook_lost_seeds = [g.rook_lost_node_id] if g.rook_lost_node_id is not None else []

    reached_gap, gap_next_e = reverse_bfs(num_nodes, rev, gap_seeds)
    reached_illegal, illegal_next_e = reverse_bfs(num_nodes, rev, illegal_seeds)
    reached_stalemate, stalemate_next_e = reverse_bfs(num_nodes, rev, stalemate_seeds)
    reached_rook_lost, rook_lost_next_e = reverse_bfs(num_nodes, rev, rook_lost_seeds)

    threefold_seeds = list(set(cycle_seeds) | rep3_dag_seeds)
    reached_threefold, threefold_next_e = reverse_bfs(num_nodes, rev, threefold_seeds)

    rep2_any_seeds = list(set(cycle_seeds) | set(rep2_pairs.keys()))
    reached_rep2_any, rep2_next_e = reverse_bfs(num_nodes, rev, rep2_any_seeds)

    # DEEP RED edges
    deep_red_node_to_edge: Dict[int, int] = {}
    deep_red_by_rule_seeds: Dict[str, List[int]] = defaultdict(list)
    for u in range(num_nodes):
        for e in range(g.out_offsets[u], g.out_offsets[u + 1]):
            if g.edge_flags[e] & EFLAG_DEEP_RED_ANY:
                if u not in deep_red_node_to_edge:
                    deep_red_node_to_edge[u] = e
                rname = g.rules[g.edge_rule_id[e]]
                deep_red_by_rule_seeds[rname].append(u)

    reached_deep_red, deep_red_next_e = reverse_bfs(num_nodes, rev, deep_red_node_to_edge.keys())
    deep_red_affected_by_rule: Dict[str, int] = {}
    for rname, rseeds in sorted(deep_red_by_rule_seeds.items()):
        r_reached, _ = reverse_bfs(num_nodes, rev, rseeds)
        deep_red_affected_by_rule[rname] = sum(1 for s in g.start_node_ids if r_reached[s])

    # (*)-one-move violations
    star_by_rule_seeds: Dict[str, List[int]] = defaultdict(list)
    for u, (rname, _cnt) in g.star_violations.items():
        star_by_rule_seeds[rname].append(u)

    reached_star, star_next_e = reverse_bfs(num_nodes, rev, g.star_violations.keys())
    star_affected_by_rule: Dict[str, int] = {}
    for rname, rseeds in sorted(star_by_rule_seeds.items()):
        r_reached, _ = reverse_bfs(num_nodes, rev, rseeds)
        star_affected_by_rule[rname] = sum(1 for s in g.start_node_ids if r_reached[s])

    # Instruction-gap per-rule breakdown
    gap_by_rule_seeds: Dict[str, List[int]] = defaultdict(list)
    for u, (rname, _reason) in g.gap_info.items():
        gap_by_rule_seeds[rname].append(u)
    gap_affected_by_rule: Dict[str, int] = {}
    for rname, rseeds in sorted(gap_by_rule_seeds.items()):
        r_reached, _ = reverse_bfs(num_nodes, rev, rseeds)
        gap_affected_by_rule[rname] = sum(1 for s in g.start_node_ids if r_reached[s])

    # Rule usage counts across all reachable White nodes/edges
    rule_edge_counts: Dict[str, int] = defaultdict(int)
    for e in range(num_edges):
        rname = g.rules[g.edge_rule_id[e]]
        if rname != "BLACK_REPLY":
            rule_edge_counts[rname] += 1

    # Per-start evaluation & `per-start.tsv` emission
    per_start_path = out_dir / "per-start.tsv"
    succ_count = 0
    sum_L_succ = 0
    max_L_succ: Optional[int] = None
    min_L_succ: Optional[int] = None
    max_L_start_nid: Optional[int] = None
    L_hist: Dict[int, int] = defaultdict(int)

    fail_type_counts: Dict[str, int] = {name: 0 for _, name in FAILURE_CATEGORIES}
    failed_union_count = 0
    deep_red_starts_count = 0
    star_starts_count = 0
    gap_starts_count = 0
    rep2_starts_count = 0
    rep2_winning_starts_count = 0

    first_start_for_fail: Dict[int, int] = {}
    first_start_deep_red: Optional[int] = None
    first_start_star: Optional[int] = None
    first_start_gap: Optional[int] = None

    with per_start_path.open("w", encoding="utf-8") as tsv:
        tsv.write(
            "start_idx\tfen\tinitial_rules\tchess_success\tL_white_moves\t"
            "max_noncapture_plies\tfailure_types\tdeep_red\tone_move_violation\t"
            "instruction_gap\tsecond_board_occurrence\n"
        )
        for s_idx, snid in enumerate(g.start_node_ids):
            fmask = 0
            if reached_gap[snid]:
                fmask |= FAIL_GAP
            if reached_illegal[snid]:
                fmask |= FAIL_ILLEGAL_MOVE
            if reached_stalemate[snid]:
                fmask |= FAIL_STALEMATE
            if reached_rook_lost[snid]:
                fmask |= FAIL_ROOK_LOST
            if can_reach_cycle[snid]:
                fmask |= FAIL_CYCLE
            if reached_threefold[snid]:
                fmask |= FAIL_THREEFOLD_REP
            if can_reach_cycle[snid] or max_noncapture_plies[snid] >= 100:
                fmask |= FAIL_FIFTY_MOVE

            is_succ = (fmask == 0)
            if is_succ:
                plies = max_noncapture_plies[snid]
                L_val = (plies + 1) // 2
                succ_count += 1
                sum_L_succ += L_val
                L_hist[L_val] += 1
                if max_L_succ is None or L_val > max_L_succ:
                    max_L_succ = L_val
                    max_L_start_nid = snid
                if min_L_succ is None or L_val < min_L_succ:
                    min_L_succ = L_val
                L_str = str(L_val)
                plies_str = str(plies)
                fail_str = ""
            else:
                failed_union_count += 1
                L_str = "NA"
                plies_str = "INF" if can_reach_cycle[snid] else str(max_noncapture_plies[snid])
                fnames = []
                for bit, name in FAILURE_CATEGORIES:
                    if fmask & bit:
                        fail_type_counts[name] += 1
                        fnames.append(name)
                        if bit not in first_start_for_fail:
                            first_start_for_fail[bit] = snid
                fail_str = ",".join(fnames)

            dr_flag = bool(reached_deep_red[snid])
            st_flag = bool(reached_star[snid])
            gp_flag = bool(reached_gap[snid])
            r2_flag = bool(reached_rep2_any[snid])

            if dr_flag:
                deep_red_starts_count += 1
                if first_start_deep_red is None:
                    first_start_deep_red = snid
            if st_flag:
                star_starts_count += 1
                if first_start_star is None:
                    first_start_star = snid
            if gp_flag:
                gap_starts_count += 1
                if first_start_gap is None:
                    first_start_gap = snid
            if r2_flag:
                rep2_starts_count += 1
                if is_succ:
                    rep2_winning_starts_count += 1

            init_rules_list: List[str] = []
            if g.node_term[snid] == TERM_GAP:
                init_rules_list.append(f"GAP:{g.gap_info[snid][0]}")
            else:
                for e in range(g.out_offsets[snid], g.out_offsets[snid + 1]):
                    rn = g.rules[g.edge_rule_id[e]]
                    if rn not in init_rules_list:
                        init_rules_list.append(rn)

            tsv.write(
                f"{s_idx}\t{fen_from_key(g.node_bkey[snid])}\t{','.join(init_rules_list)}\t"
                f"{1 if is_succ else 0}\t{L_str}\t{plies_str}\t{fail_str}\t"
                f"{1 if dr_flag else 0}\t{1 if st_flag else 0}\t"
                f"{1 if gp_flag else 0}\t{1 if r2_flag else 0}\n"
            )

    # Reconstruct concrete witnesses
    witnesses: Dict[str, object] = {}

    if max_L_start_nid is not None:
        longest_edges: List[int] = []
        cur = max_L_start_nid
        while best_max_edge[cur] != NO_EDGE:
            e = best_max_edge[cur]
            longest_edges.append(e)
            cur = g.edge_dst[e]
        longest_w = format_edge_sequence(g, max_L_start_nid, longest_edges)
        longest_w["L_white_moves"] = max_L_succ
        witnesses["longest_mating_line"] = longest_w
        (out_dir / "longest-witness.pgn").write_text(str(longest_w["pgn"]) + "\n", encoding="utf-8")

    # Failure witnesses
    failure_witnesses: Dict[str, object] = {}
    if FAIL_GAP in first_start_for_fail:
        snid = first_start_for_fail[FAIL_GAP]
        w_edges, seed_nid = follow_witness_edges(snid, gap_next_e, g)
        g_rule, g_reason = g.gap_info[seed_nid]
        w_obj = format_edge_sequence(g, snid, w_edges)
        w_obj.update(
            {
                "gap_fen": fen_from_key(g.node_bkey[seed_nid]),
                "gap_memory": g.memories[g.node_mem_id[seed_nid]].short_label(),
                "gap_rule": g_rule,
                "gap_reason": g_reason,
                "rule_quotation": RULE_QUOTATIONS.get(g_rule, ""),
            }
        )
        failure_witnesses["instruction_gap_missing_move"] = w_obj

    if FAIL_CYCLE in first_start_for_fail:
        snid = first_start_for_fail[FAIL_CYCLE]
        c_edges, rep_nid = reconstruct_cycle_edges(g, snid, cycle_next_edge, scc_id)
        w_obj = format_edge_sequence(g, snid, c_edges)
        w_obj.update(
            {
                "repeated_fen": fen_from_key(g.node_bkey[rep_nid]),
                "repeated_memory": g.memories[g.node_mem_id[rep_nid]].short_label(),
            }
        )
        failure_witnesses["state_memory_cycle_non_terminating"] = w_obj

    if FAIL_THREEFOLD_REP in first_start_for_fail and rep3_triples:
        # Show an explicit cross-memory 3rd-occurrence witness if one exists in DAG
        rep3_map = {vi: (vj, vk) for vi, vj, vk in rep3_triples}
        r3_reached, r3_next_e = reverse_bfs(num_nodes, rev, rep3_map.keys())
        r3_starts = [s for s in g.start_node_ids if r3_reached[s]]
        if r3_starts:
            snid = r3_starts[0]
            stem_e, vi = follow_witness_edges(snid, r3_next_e, g)
            vj, vk = rep3_map[vi]
            seg1 = shortest_dag_path(g, vi, vj)
            seg2 = shortest_dag_path(g, vj, vk)
            w_obj = format_edge_sequence(g, snid, list(stem_e) + seg1 + seg2)
            w_obj.update(
                {
                    "repeated_board_fen": fen_from_key(g.node_bkey[vi]),
                    "repeated_turn": "WHITE" if unpack_board(g.node_bkey[vi])[0] == TURN_WHITE else "BLACK",
                    "occurrence_memories": [
                        g.memories[g.node_mem_id[vi]].short_label(),
                        g.memories[g.node_mem_id[vj]].short_label(),
                        g.memories[g.node_mem_id[vk]].short_label(),
                    ],
                }
            )
            failure_witnesses["claimable_threefold_repetition_distinct_memories"] = w_obj

    if FAIL_STALEMATE in first_start_for_fail:
        snid = first_start_for_fail[FAIL_STALEMATE]
        w_edges, _ = follow_witness_edges(snid, stalemate_next_e, g)
        failure_witnesses["stalemate_or_insufficient_material"] = format_edge_sequence(g, snid, w_edges)

    if FAIL_ROOK_LOST in first_start_for_fail:
        snid = first_start_for_fail[FAIL_ROOK_LOST]
        w_edges, _ = follow_witness_edges(snid, rook_lost_next_e, g)
        failure_witnesses["loss_of_rook"] = format_edge_sequence(g, snid, w_edges)

    if FAIL_FIFTY_MOVE in first_start_for_fail and not can_reach_cycle[first_start_for_fail[FAIL_FIFTY_MOVE]]:
        snid = first_start_for_fail[FAIL_FIFTY_MOVE]
        f50_edges: List[int] = []
        cur = snid
        while best_max_edge[cur] != NO_EDGE:
            e = best_max_edge[cur]
            f50_edges.append(e)
            cur = g.edge_dst[e]
        failure_witnesses["fifty_move_limit_reached"] = format_edge_sequence(g, snid, f50_edges)

    witnesses["failures"] = failure_witnesses

    # DEEP RED witness
    if first_start_deep_red is not None:
        snid = first_start_deep_red
        stem_e, dr_nid = follow_witness_edges(snid, deep_red_next_e, g)
        off_e = deep_red_node_to_edge[dr_nid]
        rname = g.rules[g.edge_rule_id[off_e]]
        ef = g.edge_flags[off_e]
        flag_labels = []
        if ef & EFLAG_DEEP_RED_UNEXPECTED_MATE:
            flag_labels.append("DEEP_RED_UNEXPECTED_CHECKMATE")
        if ef & EFLAG_DEEP_RED_STALEMATE:
            flag_labels.append("DEEP_RED_STALEMATE_OR_DRAW")
        if ef & EFLAG_DEEP_RED_MATE_FAILED:
            flag_labels.append("DEEP_RED_PRESCRIBED_MATE_FAILED")
        if ef & EFLAG_NON_CHECKING_CHECK:
            flag_labels.append("NON_CHECKING_CHECK_MOVE")
        dr_w = format_edge_sequence(g, snid, list(stem_e) + [off_e])
        dr_w.update(
            {
                "mismatch_fen": fen_from_key(g.node_bkey[dr_nid]),
                "mismatch_memory": g.memories[g.node_mem_id[dr_nid]].short_label(),
                "selecting_rule": rname,
                "flags": flag_labels,
                "rule_quotation": RULE_QUOTATIONS.get(rname, ""),
            }
        )
        witnesses["deep_red_mismatch"] = dr_w

    # (*)-one-move claim violation witness
    if first_start_star is not None:
        snid = first_start_star
        stem_e, st_nid = follow_witness_edges(snid, star_next_e, g)
        rname, mcnt = g.star_violations[st_nid]
        st_w = format_edge_sequence(g, snid, stem_e)
        cands_at_node = [
            decode_move_uci(g.edge_move[e])
            for e in range(g.out_offsets[st_nid], g.out_offsets[st_nid + 1])
            if g.rules[g.edge_rule_id[e]] == rname
        ]
        st_w.update(
            {
                "violation_fen": fen_from_key(g.node_bkey[st_nid]),
                "violation_memory": g.memories[g.node_mem_id[st_nid]].short_label(),
                "rule": rname,
                "move_count": mcnt,
                "moves_supplied": cands_at_node,
                "rule_quotation": RULE_QUOTATIONS.get(rname, ""),
            }
        )
        witnesses["one_move_claim_violation"] = st_w

    if export_graph:
        log_fn(f"[{utc_now_iso()}] Exporting reachable graph with MethodMemory to {out_dir}...")
        mem_tsv = out_dir / "graph-memories.tsv"
        with mem_tsv.open("w", encoding="utf-8") as mf:
            mf.write("mem_id\tpointer\tdirection\n")
            for mid, m in enumerate(g.memories):
                mf.write(f"{mid}\t{m.pointer}\t{m.direction or ''}\n")

        nodes_gz = out_dir / "graph-nodes.tsv.gz"
        with gzip.open(nodes_gz, "wt", encoding="utf-8", compresslevel=3) as nf:
            nf.write("node_id\tturn\twk\twr\tbk\tmem_id\tterminal\tgap_rule\tstar_violation\n")
            for nid in range(num_nodes):
                turn, wk, wr, bk = unpack_board(g.node_bkey[nid])
                wr_s = chess.SQUARE_NAMES[wr] if wr < 64 else "-"
                gp_r = g.gap_info[nid][0] if nid in g.gap_info else ""
                st_r = f"{g.star_violations[nid][0]}:{g.star_violations[nid][1]}" if nid in g.star_violations else ""
                nf.write(
                    f"{nid}\t{'W' if turn == TURN_WHITE else 'B'}\t"
                    f"{chess.SQUARE_NAMES[wk]}\t{wr_s}\t{chess.SQUARE_NAMES[bk]}\t"
                    f"{g.node_mem_id[nid]}\t{TERM_NAMES[g.node_term[nid]]}\t{gp_r}\t{st_r}\n"
                )

        edges_gz = out_dir / "graph-edges.tsv.gz"
        with gzip.open(edges_gz, "wt", encoding="utf-8", compresslevel=3) as ef:
            ef.write("src_node_id\tdst_node_id\tmove_uci\trule\tedge_flags\n")
            for u in range(num_nodes):
                for e in range(g.out_offsets[u], g.out_offsets[u + 1]):
                    ef.write(
                        f"{u}\t{g.edge_dst[e]}\t{decode_move_uci(g.edge_move[e])}\t"
                        f"{g.rules[g.edge_rule_id[e]]}\t{g.edge_flags[e]}\n"
                    )

    completed_at_utc = utc_now_iso()
    all_starts_valid = exhaustive_domain and (num_starts > 0) and (succ_count == num_starts)
    all_max_L = max_L_succ if all_starts_valid else None
    all_sum_L = sum_L_succ if all_starts_valid else None
    all_mean_L = (sum_L_succ / num_starts) if all_starts_valid else None
    all_mean_L_rat = f"{sum_L_succ}/{num_starts}" if all_starts_valid else None

    summary: Dict[str, object] = {
        "schema_version": "1.0",
        "started_at_utc": started_at_utc or completed_at_utc,
        "completed_at_utc": completed_at_utc,
        "command": command_str,
        "cwd": os.getcwd(),
        "python_version": sys.version,
        "python_chess_version": chess.__version__,
        "peak_rss_mib": round(rss_mib(), 2),
        "sha256_hashes": file_hashes or {},
        "exhaustive_domain": exhaustive_domain,
        "draw_checks_complete": {
            "state_memory_cycles_checked": True,
            "board_repetition_both_turns_distinct_memories_checked": True,
            "fifty_move_limit_checked": True,
            "stalemate_and_rook_loss_checked": True,
            "complete": True,
        },
        "graph_totals": {
            "reachable_nodes": num_nodes,
            "reachable_edges": num_edges,
            "distinct_method_memories": len(g.memories),
            "cycle_seed_nodes": len(cycle_seeds),
        },
        "counts_and_denominators": {
            "legal_starting_positions_examined": num_starts,
            "starts_that_mate_under_every_choice_and_reply": succ_count,
            "failed_starts_union": failed_union_count,
            "all_starts_max_L": all_max_L,
            "all_starts_sum_L": all_sum_L,
            "all_starts_denominator": num_starts if all_starts_valid else None,
            "all_starts_mean_L": all_mean_L,
            "all_starts_mean_L_rational": all_mean_L_rat,
        },
        "universally_successful_cohort": {
            "cohort_name": "universally_successful_starts",
            "denominator": succ_count,
            "sum_L": sum_L_succ,
            "min_L": min_L_succ,
            "max_L": max_L_succ,
            "mean_L": (sum_L_succ / succ_count) if succ_count > 0 else None,
            "mean_L_rational": f"{sum_L_succ}/{succ_count}" if succ_count > 0 else None,
            "L_distribution": {str(k): L_hist[k] for k in sorted(L_hist)},
        },
        "failure_types_affected_starts": fail_type_counts,
        "failure_categories_overlap_note": (
            "Failure categories may overlap on a single starting position; "
            "do not sum category counts to obtain failed_starts_union."
        ),
        "second_board_occurrence_audit": {
            "starts_reaching_second_occurrence_any": rep2_starts_count,
            "starts_with_second_occurrence_only_and_winning": rep2_winning_starts_count,
            "dag_rep2_seed_nodes_white": len(rep2_dag_white),
            "dag_rep2_seed_nodes_black": len(rep2_dag_black),
            "dag_rep3_seed_nodes_white": len(rep3_dag_white),
            "dag_rep3_seed_nodes_black": len(rep3_dag_black),
        },
        "deep_red_mismatches": {
            "offending_state_nodes": len(deep_red_node_to_edge),
            "affected_starts": deep_red_starts_count,
            "affected_starts_by_rule": deep_red_affected_by_rule,
        },
        "one_move_claim_violations": {
            "offending_state_nodes": len(g.star_violations),
            "affected_starts": star_starts_count,
            "affected_starts_by_rule": star_affected_by_rule,
        },
        "instruction_gap_results": {
            "offending_state_nodes": len(g.gap_info),
            "affected_starts": gap_starts_count,
            "affected_starts_by_rule": gap_affected_by_rule,
        },
        "rule_edge_usage_counts": dict(sorted(rule_edge_counts.items())),
    }

    (out_dir / "measurement-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "witnesses.json").write_text(
        json.dumps(witnesses, indent=2) + "\n", encoding="utf-8"
    )

    if report_md_path is not None:
        write_measurement_markdown(report_md_path, summary, witnesses)

    log_fn(f"[{utc_now_iso()}] Wrote summary, per-start TSV, and witnesses to {out_dir}.")
    return MeasurementArtifacts(summary=summary, witnesses=witnesses)


def write_measurement_markdown(
    report_path: Path,
    summary: Dict[str, object],
    witnesses: Dict[str, object],
) -> None:
    c = summary["counts_and_denominators"]
    sc = summary["universally_successful_cohort"]
    ft = summary["failure_types_affected_starts"]
    dr = summary["deep_red_mismatches"]
    om = summary["one_move_claim_violations"]
    ig = summary["instruction_gap_results"]
    hashes = summary["sha256_hashes"]

    max_l_str = str(c["all_starts_max_L"]) if c["all_starts_max_L"] is not None else "Undefined (failures present or non-exhaustive)"
    mean_l_str = (
        f"{c['all_starts_mean_L']:.6f} ({c['all_starts_mean_L_rational']})"
        if c["all_starts_mean_L"] is not None
        else "Undefined (failures present or non-exhaustive)"
    )

    nonzero_fails = [f"`{k}`: {v}" for k, v in ft.items() if v > 0]
    fail_summary_str = "; ".join(nonzero_fails) if nonzero_fails else "None (0 affected starts)"

    dr_str = (
        f"{dr['offending_state_nodes']} nodes, {dr['affected_starts']} affected starts "
        f"({dr['affected_starts_by_rule']})"
    )
    om_str = (
        f"{om['offending_state_nodes']} nodes, {om['affected_starts']} affected starts "
        f"({om['affected_starts_by_rule']})"
    )
    ig_str = (
        f"{ig['offending_state_nodes']} nodes, {ig['affected_starts']} affected starts "
        f"({ig['affected_starts_by_rule']})"
    )
    complete_str = (
        "Yes (exhaustive KRK start enumeration; cycles, cross-memory 2nd/3rd board repetition on both turns, and 50-move limit all checked)"
        if summary["exhaustive_domain"]
        else "Bounded subset / control run (draw checks complete on examined starts; full enumeration not run)"
    )

    lines = [
        "# Measurement Report: KRK Half-Board (`measurement.md`)",
        "",
        "## Summary Table",
        "",
        "| Indicator | Result |",
        "| --- | --- |",
        f"| Legal starting positions examined | {c['legal_starting_positions_examined']:,} |",
        f"| Starts that mate under every choice and reply | {c['starts_that_mate_under_every_choice_and_reply']:,} |",
        f"| Maximum L(s) across all starts | {max_l_str} |",
        f"| Mean L(s), weighting each starting position once | {mean_l_str} |",
        f"| Failure types and number of affected starts | {fail_summary_str} (union failed starts: {c['failed_starts_union']:,}) |",
        f"| DEEP RED instruction/continuation mismatches and affected starts | {dr_str} |",
        f"| One-move claim violations, rules and affected starts | {om_str} |",
        f"| Instruction-gap results, rules and affected starts | {ig_str} |",
        f"| Exhaustive run and draw checks complete? | {complete_str} |",
        "",
        "## Universally Successful Starts Cohort",
        "",
        f"- **Cohort:** `{sc['cohort_name']}`",
        f"- **Denominator:** `{sc['denominator']:,}`",
        f"- **Exact sum of L(s):** `{sc['sum_L']:,}`",
        f"- **Range of L(s):** min `{sc['min_L']}`, max `{sc['max_L']}`",
        f"- **Mean L(s) on cohort:** `{sc['mean_L']:.6f}` (`{sc['mean_L_rational']}`)"
        if sc["mean_L"] is not None
        else "- **Mean L(s) on cohort:** `NA` (`None`)",
        "",
        "## Frozen Input and Harness SHA-256 Hashes",
        "",
    ]
    for fname, hval in hashes.items():
        lines.append(f"- `{fname}`: `{hval}`")

    lines.extend(
        [
            "",
            "## Run Provenance",
            "",
            f"- **Command:** `{summary['command']}`",
            f"- **Started (UTC):** `{summary['started_at_utc']}`",
            f"- **Completed (UTC):** `{summary['completed_at_utc']}`",
            f"- **Peak RSS:** `{summary['peak_rss_mib']} MiB`",
            "",
        ]
    )

    if witnesses.get("failures"):
        lines.append("## Priority Failure Witnesses")
        lines.append("")
        for fk, fw in witnesses["failures"].items():
            lines.append(f"### Failure Category: `{fk}`")
            lines.append(f"- **Start FEN:** `{fw['start_fen']}`")
            if "gap_rule" in fw:
                lines.append(f"- **Gap Rule:** `{fw['gap_rule']}` — `{fw['gap_reason']}`")
                lines.append(f"- **Gap FEN / Memory:** `{fw['gap_fen']}` (`{fw['gap_memory']}`)")
                lines.append(f"- **Exact Quotation:** *{fw['rule_quotation']}*")
            if "repeated_fen" in fw:
                lines.append(f"- **Repeated State FEN / Memory:** `{fw['repeated_fen']}` (`{fw['repeated_memory']}`)")
            if "occurrence_memories" in fw:
                lines.append(
                    f"- **Repeated Board (`{fw['repeated_turn']}`):** `{fw['repeated_board_fen']}` "
                    f"across memories `{fw['occurrence_memories']}`"
                )
            lines.append("```pgn")
            lines.append(fw["pgn"])
            lines.append("```")
            lines.append("")

    if "deep_red_mismatch" in witnesses:
        dw = witnesses["deep_red_mismatch"]
        lines.extend(
            [
                "## DEEP RED Instruction/Continuation Mismatch Witness",
                "",
                f"- **FEN:** `{dw['mismatch_fen']}`",
                f"- **Method Memory:** `{dw['mismatch_memory']}`",
                f"- **Selecting Rule:** `{dw['selecting_rule']}` (`{dw['flags']}`)",
                f"- **Exact Quotation:** *{dw['rule_quotation']}*",
                "```pgn",
                dw["pgn"],
                "```",
                "",
            ]
        )

    if "one_move_claim_violation" in witnesses:
        ow = witnesses["one_move_claim_violation"]
        lines.extend(
            [
                "## One-Move (`*`) Claim Violation Witness",
                "",
                f"- **FEN:** `{ow['violation_fen']}`",
                f"- **Method Memory:** `{ow['violation_memory']}`",
                f"- **Rule:** `{ow['rule']}` (supplied `{ow['move_count']}` moves: `{ow['moves_supplied']}`)",
                f"- **Exact Quotation:** *{ow['rule_quotation']}*",
                "```pgn",
                ow["pgn"],
                "```",
                "",
            ]
        )

    if "longest_mating_line" in witnesses:
        lw = witnesses["longest_mating_line"]
        lines.extend(
            [
                "## Longest Permitted Mating Line Witness",
                "",
                f"- **Starting FEN:** `{lw['start_fen']}`",
                f"- **Length L(s):** `{lw['L_white_moves']}` White moves (`{lw['total_plies']}` plies)",
                f"- **Final FEN:** `{lw['final_fen']}`",
                "```pgn",
                lw["pgn"],
                "```",
                "",
            ]
        )

    lines.extend(
        [
            "## Untested Claims and Required Interpretations",
            "",
            "- **Interpretations inherited from Stage-1 frozen `selector.py`:** See `reading.md` Sections 2–5 (candidate legality filtering via `python-chess`, scoping `'such a move'` over safe rook moves in `1.1`, evaluating rule conditions separately from candidate generation so broken guarantees raise `InstructionGap`, and tracking `(move, rule, next_memory)` branches separately when both half cages exist at Phase two entry).",
            "- **Human usability claims:** Not tested by algorithmic enumeration (`usability.md` predictions remain empirical hypotheses about human play).",
        ]
    )

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def collect_project_hashes(work_dir: Path) -> Dict[str, str]:
    tracked = [
        "instructions.md",
        "prompt.md",
        "02-measure.md",
        "reading.md",
        "selector.py",
        "measure_harness.py",
        "run-measure.sh",
    ]
    out: Dict[str, str] = {}
    for rel in tracked:
        p = work_dir / rel
        if p.exists():
            out[rel] = sha256_file(p)
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Generic bounded-graph measurement harness for KRK half-board."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--all-starts",
        action="store_true",
        help="Independently enumerate and measure all legal KRK White-to-move starts.",
    )
    group.add_argument(
        "--fens-file",
        type=Path,
        help="Measure only the newline-delimited start FENs in this file.",
    )
    group.add_argument(
        "--fen",
        action="append",
        dest="fens",
        help="Measure one or more explicit start FEN strings.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("/work/blind-results"),
        help="Output directory for measurement artifacts (default: /work/blind-results).",
    )
    parser.add_argument(
        "--report-md",
        type=Path,
        default=None,
        help="Optional path to write Markdown report (e.g. /work/measurement.md).",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume White-state selector evaluations from checkpoint if present.",
    )
    parser.add_argument(
        "--checkpoint-every",
        type=int,
        default=50000,
        help="Save White-evaluation checkpoint every N evaluations (0 to disable).",
    )
    parser.add_argument(
        "--no-export-graph",
        action="store_true",
        help="Skip writing gzipped graph-nodes.tsv.gz and graph-edges.tsv.gz.",
    )
    args = parser.parse_args(argv)

    started_utc = utc_now_iso()
    cmd_str = " ".join([sys.executable, *sys.argv])
    work_dir = Path("/work")
    hashes = collect_project_hashes(work_dir)

    print(f"[{started_utc}] Starting KRK half-board measurement harness")
    for k, v in hashes.items():
        print(f"  SHA256({k}) = {v}")

    if args.all_starts:
        t0 = time.monotonic()
        start_bkeys = enumerate_all_legal_krk_starts()
        print(
            f"[{utc_now_iso()}] Independently enumerated {len(start_bkeys):,} legal KRK "
            f"White-to-move starts in {time.monotonic() - t0:.2f}s."
        )
        exhaustive = True
    elif args.fens_file is not None:
        raw_lines = [
            ln.strip()
            for ln in args.fens_file.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        start_bkeys = [parse_fen_to_bkey(fn) for fn in raw_lines]
        exhaustive = False
    else:
        start_bkeys = [parse_fen_to_bkey(fn) for fn in (args.fens or [])]
        exhaustive = False

    ckpt_path = (args.out_dir / "checkpoint-white-evals.pkl") if args.checkpoint_every > 0 else None
    g = build_reachable_graph(
        start_bkeys=start_bkeys,
        selector_fn=frozen_select_candidates,
        checkpoint_path=ckpt_path,
        resume=args.resume,
        checkpoint_every_white=args.checkpoint_every,
        log_fn=print,
    )

    analyze_and_export(
        g=g,
        out_dir=args.out_dir,
        report_md_path=args.report_md,
        export_graph=(not args.no_export_graph),
        exhaustive_domain=exhaustive,
        started_at_utc=started_utc,
        command_str=cmd_str,
        file_hashes=hashes,
        log_fn=print,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
