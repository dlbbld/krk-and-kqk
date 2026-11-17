#!/usr/bin/env python3
"""
Audited verification and exhaustive enumeration program (v2) for the KRK
half-board method (/work/prompt.md Tasks 1 and 2).

Addresses all 7 coordinator measurement-quality verification requirements:
1. Explicit legality checking of every SelectedMove against board.legal_moves;
   distinguishes illegal_move, missing_move, and instruction_gap; preserves all
   failure reasons across sibling choices and child branches without masking.
2. Full both-turn board-history repetition checking (distinguishing twofold
   from threefold repetition, across different MethodStates and cycles),
   propagating threefold_repetition and fifty_move_exceeded (L(s) > 50 /
   halfmove_clock >= 100) into per-start failure and L(s) values. Validates
   exact DAG-invariant pruning against an unpruned BFS reference.
3. Leaves all-start Maximum L(s) and Mean L(s) undefined whenever any start
   fails or the run is incomplete; labels successful-cohort statistics and
   strict instruction-continuation compliance figures explicitly.
4. Separates continuation_checkmates from continuation_stalemates; computes
   exact affected-start counts for every failure type, instruction gap,
   one-move (*) violation, continuation ending, and repetition; reconstructs
   true reachable prefixes from move 1 so reached states at move k > 1 are
   never mislabelled as move 1.
5. Dynamically derives every number in the starting-position count explanation
   (including adjacent-king exclusions by corner/edge/interior and rook-check
   exclusions) from the live enumeration loop; ensures reached.tsv includes
   reached White boards even when their permitted move set is empty.
6. Provides periodic progress logging, JSON progress checkpoints, atomic
   .tmp-to-final file writes, and clean interruption/incomplete-run handling.
7. Exposes a modular `run_analysis(...)` API used by standalone positive and
   negative controls in /work/test_verification_controls.py.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Set, Tuple

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
if WORK_DIR not in sys.path:
    sys.path.insert(0, WORK_DIR)

import chess

from krk_method import (
    InstructionGap,
    MethodState,
    SelectedMove,
    TurnResult,
    get_krk_squares,
    get_permitted_moves,
)


# ---------------------------------------------------------------------------
# Verbatim Rule Quotations from /work/method.md (lines 139-267)
# ---------------------------------------------------------------------------

RULE_QUOTATIONS: Dict[str, str] = {
    "Phase 0 Entry": (
        "**Enter if:** Black's king is in a corner, the kings are in opposition, "
        "and either the kings share a file and the rook stands on the neighbouring "
        "file, or the kings share a rank and the rook stands on the neighbouring rank."
    ),
    "0.1": (
        "**0.1 Stalemate prevention - sharing a file.** If the kings share a file, "
        "perform this three-move manoeuvre: 1. Move the rook along its rank one square "
        "further from the kings' file. * 2. After Black's reply, move the rook one "
        "square along its file farther from Black's king's rank. If that would leave "
        "the board, move it one square the other way instead. * 3. After Black's reply, "
        "move the rook along its file onto Black's king's rank: mate. *"
    ),
    "0.1(1)": (
        "1. Move the rook along its rank one square further from the kings' file. *"
    ),
    "0.1(2)": (
        "2. After Black's reply, move the rook one square along its file farther from "
        "Black's king's rank. If that would leave the board, move it one square the "
        "other way instead. *"
    ),
    "0.1(3)": (
        "3. After Black's reply, move the rook along its file onto Black's king's rank: mate. *"
    ),
    "0.2": (
        "**0.2 Stalemate prevention - sharing a rank.** Perform this three-move "
        "manoeuvre: 1. Move the rook along its file one square further from the kings' "
        "rank. * 2. After Black's reply, move the rook one square along its rank farther "
        "from Black's king's file. If that would leave the board, move it one square "
        "the other way instead. * 3. After Black's reply, move the rook along its rank "
        "onto Black's king's file: mate. *"
    ),
    "0.2(1)": (
        "1. Move the rook along its file one square further from the kings' rank. *"
    ),
    "0.2(2)": (
        "2. After Black's reply, move the rook one square along its rank farther from "
        "Black's king's file. If that would leave the board, move it one square the "
        "other way instead. *"
    ),
    "0.2(3)": (
        "3. After Black's reply, move the rook along its rank onto Black's king's file: mate. *"
    ),
    "1.1": (
        "**1.1 Half cage now.** If the rook can make a half cage by moving to a square "
        "that Black's king does not attack or that our king guards, make the smallest "
        "rank cage or the smallest file cage such a move can make. If both can be made, "
        "either may be chosen, even when their depths differ - Then after any Black move, "
        "proceed to phase two."
    ),
    "1.2": (
        "**1.2 Reach a king-free edge line.** If the rook is not on a king-free edge "
        "line and can move to a king-free edge line where Black's king does not attack "
        "it, move it to any such square, including a corner - Then after any Black move, "
        "continue with 1.1."
    ),
    "1.3": (
        "**1.3 Go to a corner.** If the rook is not in a corner, move it to a corner "
        "where Black's king does not attack it - Then after any Black move, continue with 1.1."
    ),
    "1.4": (
        "**1.4 Go to another corner.** Move the rook to another corner where Black's "
        "king does not attack it - Then after any Black move, continue with 1.1."
    ),
    "Phase 2 Entry": (
        "**Enter if:** there is a half cage. **Select rank or file:** Before your first "
        "move in this phase, select the playing direction: If only a rank cage exists, "
        "the playing direction is rank play. Otherwise, if only a file cage exists, it "
        "is file play. Otherwise, both half cages exist: choose either direction."
    ),
    "2.R1": (
        "**2.R1 Tighten the rank cage.** * If you can tighten the rank cage by moving "
        "the rook to a square Black's king does not attack, tighten as much as possible "
        "- Then after any Black move, continue with 2.R1."
    ),
    "2.R2": (
        "**2.R2 Tightening square attacked.** * If moving the rook one square along its "
        "file towards Black's king would tighten the rank cage, but that square is "
        "attacked, move the rook along its rank to the edge file farthest from Black's "
        "king's file - Then after any Black move, continue with 2.R1."
    ),
    "2.R3": (
        "**2.R3 Evade rook.** * If Black's king attacks the rook (it does not matter "
        "whether our own king guards it or not), move the rook along its rank to the "
        "edge file farthest from Black's king's file - Then after any Black move, "
        "continue with 2.R1."
    ),
    "2.R4": (
        "**2.R4 Check in king opposition.** * If the kings stand in opposition, move "
        "the rook along its file onto Black's king's rank to check. A check on rank 1 "
        "or rank 8 is mate. If the check is on another rank, then after any Black move, "
        "continue with 2.R1."
    ),
    "2.R5": (
        "**2.R5 Check with mate trap.** * If the rank cage has depth greater than two, "
        "Black's king is two ranks from our king with the rook on the rank between them, "
        "and either our king is on file c with Black's king on file a or b, or our king "
        "is on file f with Black's king on file g or h, move the rook along its file "
        "onto Black's king's rank to check - Then after Black's reply, if we still have "
        "a rank cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre: "
        "1. Move the rook along its rank to the edge file farthest from Black's king's "
        "file. If it is already on that file, move it one square inward instead. * "
        "2. After Black's reply, move the rook along its rank onto Black's king's file: mate. *"
    ),
    "2.R5(1)": (
        "1. Move the rook along its rank to the edge file farthest from Black's king's "
        "file. If it is already on that file, move it one square inward instead. *"
    ),
    "2.R5(2)": (
        "2. After Black's reply, move the rook along its rank onto Black's king's file: mate. *"
    ),
    "2.R6": (
        "**2.R6 King approach.** * Determine the king approach square anew from Black's "
        "king's current position. If our king is not on it, move it towards that square "
        "- Then after any Black move, continue with 2.R1."
    ),
    "2.R7": (
        "**2.R7 Rook waiting move.** * Move the rook along its rank to the edge file "
        "farthest from Black's king's file. If it is already on that file, move it one "
        "square inward instead - Then after any Black move, continue with 2.R1."
    ),
    "2.F1": (
        "**2.F1 Tighten the file cage.** * If you can tighten the file cage by moving "
        "the rook to a square Black's king does not attack, tighten as much as possible "
        "- Then after any Black move, continue with 2.F1."
    ),
    "2.F2": (
        "**2.F2 Tightening square attacked.** * If moving the rook one square along its "
        "rank towards Black's king would tighten the file cage, but that square is "
        "attacked, move the rook along its file to the edge rank farthest from Black's "
        "king's rank - Then after any Black move, continue with 2.F1."
    ),
    "2.F3": (
        "**2.F3 Evade rook.** * If Black's king attacks the rook (it does not matter "
        "whether our own king guards it or not), move the rook along its file to the "
        "edge rank farthest from Black's king's rank - Then after any Black move, "
        "continue with 2.F1."
    ),
    "2.F4": (
        "**2.F4 Check in king opposition.** * If the kings stand in opposition, move "
        "the rook along its rank onto Black's king's file to check. A check on the "
        "a-file or h-file is mate. If the check is on another file, then after any "
        "Black move, continue with 2.F1."
    ),
    "2.F5": (
        "**2.F5 Check with mate trap.** * If the file cage has depth greater than two, "
        "Black's king is two files from our king with the rook on the file between them, "
        "and either our king is on rank 3 with Black's king on rank 1 or 2, or our king "
        "is on rank 6 with Black's king on rank 7 or 8, move the rook along its rank "
        "onto Black's king's file to check - Then after Black's reply, if we still have "
        "a file cage, continue with 2.F1. Otherwise continue with this two-move manoeuvre: "
        "1. Move the rook along its file to the edge rank farthest from Black's king's "
        "rank. If it is already on that rank, move it one square inward instead. * "
        "2. After Black's reply, move the rook along its file onto Black's king's rank: mate. *"
    ),
    "2.F5(1)": (
        "1. Move the rook along its file to the edge rank farthest from Black's king's "
        "rank. If it is already on that rank, move it one square inward instead. *"
    ),
    "2.F5(2)": (
        "2. After Black's reply, move the rook along its file onto Black's king's rank: mate. *"
    ),
    "2.F6": (
        "**2.F6 King approach.** * Determine the king approach square anew from Black's "
        "king's current position. If our king is not on it, move it towards that square "
        "- Then after any Black move, continue with 2.F1."
    ),
    "2.F7": (
        "**2.F7 Rook waiting move.** * Move the rook along its file to the edge rank "
        "farthest from Black's king's rank. If it is already on that rank, move it one "
        "square inward instead - Then after any Black move, continue with 2.F1."
    ),
}


def get_rule_quote(rule_key: str) -> str:
    return RULE_QUOTATIONS.get(
        rule_key,
        RULE_QUOTATIONS.get(rule_key.split("(")[0], f"Rule {rule_key}"),
    )


# ---------------------------------------------------------------------------
# Board Encoding and Dynamic Starting-Position Enumeration
# ---------------------------------------------------------------------------

def encode_pos(wk: int, wr: int, bk: int) -> int:
    """Encode (wk, wr, bk) into an integer 0..262143."""
    return (wk << 12) | (wr << 6) | bk


def decode_pos(pos_id: int) -> Tuple[int, int, int]:
    """Decode pos_id into (wk, wr, bk)."""
    return (pos_id >> 12) & 63, (pos_id >> 6) & 63, pos_id & 63


def make_board(
    wk: int,
    wr: int,
    bk: int,
    turn: bool = chess.WHITE,
    halfmove_clock: int = 0,
    fullmove_number: int = 1,
) -> chess.Board:
    """Construct a KRK board."""
    b = chess.Board(None)
    b.turn = turn
    b.halfmove_clock = halfmove_clock
    b.fullmove_number = fullmove_number
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    return b


def pos_id_to_fen(
    pos_id: int,
    turn: bool = chess.WHITE,
    halfmove_clock: int = 0,
    fullmove_number: int = 1,
) -> str:
    wk, wr, bk = decode_pos(pos_id)
    return make_board(wk, wr, bk, turn, halfmove_clock, fullmove_number).fen()


@dataclass
class StartEnumerationStats:
    total_squares: int = 64
    total_distinct_triples: int = 0
    bk_corner_squares: int = 0
    bk_edge_non_corner_squares: int = 0
    bk_interior_squares: int = 0
    adj_king_pairs_corner: int = 0
    adj_king_pairs_edge: int = 0
    adj_king_pairs_interior: int = 0
    adj_king_pairs_total: int = 0
    excluded_adjacent_kings: int = 0
    non_adjacent_triples: int = 0
    excluded_black_in_check: int = 0
    legal_starts_count: int = 0
    starts: List[Tuple[int, str]] = field(default_factory=list)


def enumerate_legal_starts_with_stats(
    limit: Optional[int] = None,
) -> StartEnumerationStats:
    """
    Enumerate every legal KRK position with White to move and half-move clock 0,
    deriving every exclusion count directly from the enumeration loop.
    """
    stats = StartEnumerationStats()
    seen_king_pairs: Set[Tuple[int, int]] = set()
    corner_set: Set[int] = set()
    edge_set: Set[int] = set()
    interior_set: Set[int] = set()

    for bk in range(64):
        f_b, r_b = chess.square_file(bk), chess.square_rank(bk)
        if f_b in (0, 7) and r_b in (0, 7):
            corner_set.add(bk)
        elif f_b in (0, 7) or r_b in (0, 7):
            edge_set.add(bk)
        else:
            interior_set.add(bk)

    stats.bk_corner_squares = len(corner_set)
    stats.bk_edge_non_corner_squares = len(edge_set)
    stats.bk_interior_squares = len(interior_set)

    for wk in range(64):
        wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                stats.total_distinct_triples += 1
                bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
                if max(abs(wk_f - bk_f), abs(wk_r - bk_r)) == 1:
                    stats.excluded_adjacent_kings += 1
                    if (bk, wk) not in seen_king_pairs:
                        seen_king_pairs.add((bk, wk))
                        if bk in corner_set:
                            stats.adj_king_pairs_corner += 1
                        elif bk in edge_set:
                            stats.adj_king_pairs_edge += 1
                        else:
                            stats.adj_king_pairs_interior += 1
                    continue

                stats.non_adjacent_triples += 1
                b = make_board(wk, wr, bk, chess.WHITE)
                if not b.is_valid():
                    stats.excluded_black_in_check += 1
                    continue

                stats.legal_starts_count += 1
                if limit is None or len(stats.starts) < limit:
                    stats.starts.append((encode_pos(wk, wr, bk), b.fen()))

    stats.adj_king_pairs_total = (
        stats.adj_king_pairs_corner
        + stats.adj_king_pairs_edge
        + stats.adj_king_pairs_interior
    )
    assert (
        stats.total_distinct_triples
        - stats.excluded_adjacent_kings
        - stats.excluded_black_in_check
        == stats.legal_starts_count
    ), "Enumeration accounting mismatch"
    stats.starts.sort(key=lambda item: item[1])
    return stats


# ---------------------------------------------------------------------------
# Data Structures for Edges, Witnesses, and Analysis Results
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WhiteEdge:
    sm: SelectedMove
    is_illegal: bool
    is_checkmate: bool
    is_stalemate: bool
    next_black_key: Optional[Tuple[int, MethodState]]


@dataclass(frozen=True)
class BlackEdge:
    move_uci: str
    is_rook_captured: bool
    is_stalemate: bool
    next_white_key: Optional[Tuple[int, MethodState]]


@dataclass
class WitnessRecord:
    category: str
    rule: str
    quoted_instruction: str
    start_fen: str
    prefix_tokens: List[str]
    witness_move_number: int
    witness_fen: str
    witness_state_str: str
    continuation_tokens: List[str]
    full_line_str: str
    notes: str = ""


@dataclass
class AnalysisResult:
    enum_stats: StartEnumerationStats
    num_starts_examined: int
    complete: bool
    incomplete_reason: Optional[str]
    successful_starts: int
    all_starts_max_l: Optional[int]
    all_starts_mean_l: Optional[float]
    cohort_max_l: Optional[int]
    cohort_mean_l: Optional[float]
    strict_continuation_successful_starts: int
    strict_continuation_cohort_max_l: Optional[int]
    strict_continuation_cohort_mean_l: Optional[float]
    num_white_states: int
    num_black_states: int
    reached_white_boards: Set[int]
    reached_board_moves: Dict[int, Set[Tuple[str, str]]]
    start_l_values: Dict[int, Optional[int]]
    start_moves_uci: Dict[int, List[str]]
    failure_affected_starts: Dict[str, Set[int]]
    failure_witnesses: Dict[str, WitnessRecord]
    gap_states_by_rule: Dict[str, List[Tuple[int, MethodState, InstructionGap]]]
    gap_affected_starts_by_rule: Dict[str, Set[int]]
    gap_witnesses_by_rule: Dict[str, WitnessRecord]
    one_move_states_by_rule: Dict[
        str, List[Tuple[int, MethodState, int, List[str]]]
    ]
    one_move_affected_starts_by_rule: Dict[str, Set[int]]
    one_move_witnesses_by_rule: Dict[str, WitnessRecord]
    cont_checkmates_by_rule: Dict[
        str, List[Tuple[int, MethodState, SelectedMove]]
    ]
    cont_checkmates_affected_starts_by_rule: Dict[str, Set[int]]
    cont_checkmate_witnesses_by_rule: Dict[str, WitnessRecord]
    cont_stalemates_by_rule: Dict[
        str, List[Tuple[int, MethodState, SelectedMove]]
    ]
    cont_stalemates_affected_starts_by_rule: Dict[str, Set[int]]
    cont_stalemate_witnesses_by_rule: Dict[str, WitnessRecord]
    has_threefold: bool
    threefold_affected_starts: Set[int]
    threefold_witness: Optional[WitnessRecord]
    has_twofold: bool
    twofold_affected_starts: Set[int]
    twofold_witness: Optional[WitnessRecord]
    longest_witness: Optional[WitnessRecord]


# ---------------------------------------------------------------------------
# Prefix & Continuation Reconstruction Helpers
# ---------------------------------------------------------------------------

def _reconstruct_prefix_to_w(
    target_w: Tuple[int, MethodState],
    parent_w: Dict[
        Tuple[int, MethodState],
        Optional[Tuple[Tuple[int, MethodState], SelectedMove, str]],
    ],
) -> Tuple[int, List[str], int]:
    """
    Reconstruct the path from a starting state (start_pos, START) to target_w.
    Returns (start_pos_id, prefix_tokens, white_move_number_at_target).
    """
    chain: List[Tuple[Tuple[int, MethodState], SelectedMove, str]] = []
    curr = target_w
    visited: Set[Tuple[int, MethodState]] = {curr}
    while True:
        p = parent_w.get(curr)
        if p is None:
            break
        prev_w, sm, b_uci = p
        chain.append((prev_w, sm, b_uci))
        if prev_w in visited:
            break
        visited.add(prev_w)
        curr = prev_w

    chain.reverse()
    start_pos_id = curr[0]
    tokens: List[str] = []
    for idx, (_, sm, b_uci) in enumerate(chain, start=1):
        tokens.append(f"{idx}. {sm.move.uci()}:{sm.rule}")
        tokens.append(b_uci)
    return start_pos_id, tokens, len(chain) + 1


def _reconstruct_prefix_to_b(
    target_b: Tuple[int, MethodState],
    parent_b: Dict[Tuple[int, MethodState], Tuple[Tuple[int, MethodState], SelectedMove]],
    parent_w: Dict[
        Tuple[int, MethodState],
        Optional[Tuple[Tuple[int, MethodState], SelectedMove, str]],
    ],
) -> Tuple[int, List[str], int]:
    """
    Reconstruct the path from a starting state (start_pos, START) to target_b.
    Returns (start_pos_id, prefix_tokens, move_number_of_black_turn).
    """
    prev_w, sm = parent_b[target_b]
    start_pos_id, tokens, move_no = _reconstruct_prefix_to_w(prev_w, parent_w)
    tokens.append(f"{move_no}. {sm.move.uci()}:{sm.rule}")
    return start_pos_id, tokens, move_no


def _format_path_between_states(
    start_move_no: int,
    start_turn: str,
    step_list: List[Tuple[str, str]],
) -> List[str]:
    """
    Format a sequence of alternating ('W', 'uci:rule') and ('B', 'uci') steps
    into numbered game tokens starting at start_move_no and start_turn.
    """
    tokens: List[str] = []
    move_no = start_move_no
    for kind, label in step_list:
        if kind == "W":
            tokens.append(f"{move_no}. {label}")
        else:
            tokens.append(label)
            move_no += 1
    return tokens


def _backward_reachable_starts(
    seed_w: Set[Tuple[int, MethodState]],
    seed_b: Set[Tuple[int, MethodState]],
    rev_from_b_to_w: Dict[
        Tuple[int, MethodState], List[Tuple[int, MethodState]]
    ],
    rev_from_w_to_b: Dict[
        Tuple[int, MethodState], List[Tuple[int, MethodState]]
    ],
) -> Set[int]:
    """
    Return the set of starting board pos_ids (where state == MethodState('START', None))
    that can reach any state in seed_w or seed_b.
    """
    vis_w: Set[Tuple[int, MethodState]] = set(seed_w)
    vis_b: Set[Tuple[int, MethodState]] = set(seed_b)
    q: deque[Tuple[str, Tuple[int, MethodState]]] = deque()
    for w in seed_w:
        q.append(("W", w))
    for b in seed_b:
        q.append(("B", b))

    affected_starts: Set[int] = set()
    start_state = MethodState("START", None)
    while q:
        kind, curr = q.popleft()
        if kind == "W":
            if curr[1] == start_state:
                affected_starts.add(curr[0])
            for pb in rev_from_w_to_b.get(curr, []):
                if pb not in vis_b:
                    vis_b.add(pb)
                    q.append(("B", pb))
        else:
            for pw in rev_from_b_to_w.get(curr, []):
                if pw not in vis_w:
                    vis_w.add(pw)
                    q.append(("W", pw))
    return affected_starts


# ---------------------------------------------------------------------------
# Core Enumeration & Verification Engine
# ---------------------------------------------------------------------------

def run_analysis(
    starts_override: Optional[List[Tuple[int, str]]] = None,
    smoke_limit: Optional[int] = None,
    selector_fn: Callable[[chess.Board, MethodState], TurnResult] = get_permitted_moves,
    max_white_moves: int = 50,
    max_states: Optional[int] = None,
    time_limit_sec: Optional[float] = None,
    use_dag_pruning: bool = True,
    progress_callback: Optional[Callable[[str, Dict], None]] = None,
) -> AnalysisResult:
    """
    Execute the complete state-space exploration and verification audit.
    """
    t0 = time.time()
    interrupted_reason: Optional[str] = None

    def check_interrupted() -> bool:
        nonlocal interrupted_reason
        if interrupted_reason is not None:
            return True
        if time_limit_sec is not None and (time.time() - t0) > time_limit_sec:
            interrupted_reason = f"Time limit ({time_limit_sec}s) exceeded"
            return True
        return False

    if starts_override is not None:
        enum_stats = StartEnumerationStats(
            legal_starts_count=len(starts_override),
            starts=list(starts_override),
        )
    else:
        if progress_callback:
            progress_callback("IN_PROGRESS_START_ENUM", {"elapsed_sec": 0.0})
        enum_stats = enumerate_legal_starts_with_stats(limit=smoke_limit)

    starts = enum_stats.starts
    num_starts = len(starts)
    start_state = MethodState("START", None)

    white_states: Dict[Tuple[int, MethodState], TurnResult] = {}
    white_edges: Dict[Tuple[int, MethodState], List[WhiteEdge]] = {}
    black_edges: Dict[Tuple[int, MethodState], List[BlackEdge]] = {}

    # Parent pointers for exact prefix reconstruction from move 1
    parent_w: Dict[
        Tuple[int, MethodState],
        Optional[Tuple[Tuple[int, MethodState], SelectedMove, str]],
    ] = {}
    parent_b: Dict[
        Tuple[int, MethodState], Tuple[Tuple[int, MethodState], SelectedMove]
    ] = {}

    queue: deque[Tuple[int, MethodState]] = deque()
    for pos_id, _ in starts:
        st_key = (pos_id, start_state)
        white_states[st_key] = None  # type: ignore
        parent_w[st_key] = None
        queue.append(st_key)

    reached_white_boards: Set[int] = set()
    reached_board_moves: Dict[int, Set[Tuple[str, str]]] = defaultdict(set)
    start_moves_uci: Dict[int, List[str]] = {}

    gap_states_by_rule: Dict[
        str, List[Tuple[int, MethodState, InstructionGap]]
    ] = defaultdict(list)
    one_move_states_by_rule: Dict[
        str, List[Tuple[int, MethodState, int, List[str]]]
    ] = defaultdict(list)
    cont_checkmates_by_rule: Dict[
        str, List[Tuple[int, MethodState, SelectedMove]]
    ] = defaultdict(list)
    cont_stalemates_by_rule: Dict[
        str, List[Tuple[int, MethodState, SelectedMove]]
    ] = defaultdict(list)

    # Cache legal Black replies per pos_id (with Black to move)
    black_board_cache: Dict[
        int, Tuple[bool, bool, List[Tuple[str, bool, bool, int]]]
    ] = {}

    def get_black_replies(
        pos_id: int,
    ) -> Tuple[bool, bool, List[Tuple[str, bool, bool, int]]]:
        cached = black_board_cache.get(pos_id)
        if cached is not None:
            return cached
        wk, wr, bk = decode_pos(pos_id)
        b = make_board(wk, wr, bk, chess.BLACK)
        legal = list(b.legal_moves)
        if not legal:
            is_cm = b.is_checkmate()
            is_sm = not is_cm
            res_tuple = (is_cm, is_sm, [])
            black_board_cache[pos_id] = res_tuple
            return res_tuple
        replies: List[Tuple[str, bool, bool, int]] = []
        for mv in legal:
            to_sq = mv.to_square
            if to_sq == wr:
                replies.append((mv.uci(), True, False, -1))
            else:
                next_pos = encode_pos(wk, wr, to_sq)
                # Check if White is stalemated after Black's reply
                b_after = make_board(wk, wr, to_sq, chess.WHITE)
                w_is_sm = not any(b_after.legal_moves) and not b_after.is_check()
                replies.append((mv.uci(), False, w_is_sm, next_pos))
        res_tuple = (False, False, replies)
        black_board_cache[pos_id] = res_tuple
        return res_tuple

    explored_count = 0
    last_log_time = time.time()

    while queue:
        if check_interrupted():
            break
        if max_states is not None and explored_count >= max_states:
            interrupted_reason = f"Max states limit ({max_states}) reached"
            break

        w_key = queue.popleft()
        pos_id, mstate = w_key
        reached_white_boards.add(pos_id)
        # Ensure key exists in reached_board_moves even if move set is empty
        _ = reached_board_moves[pos_id]

        wk, wr, bk = decode_pos(pos_id)
        board = make_board(wk, wr, bk, chess.WHITE)
        legal_moves_set = set(board.legal_moves)
        res = selector_fn(board, mstate)
        white_states[w_key] = res
        explored_count += 1

        if progress_callback and (
            explored_count % 25000 == 0 or (time.time() - last_log_time) >= 5.0
        ):
            last_log_time = time.time()
            progress_callback(
                "IN_PROGRESS_BFS",
                {
                    "explored_white_states": explored_count,
                    "queued_white_states": len(queue),
                    "black_states": len(black_edges),
                    "elapsed_sec": round(time.time() - t0, 2),
                },
            )

        if res.gaps:
            for g in res.gaps:
                gap_states_by_rule[g.rule].append((pos_id, mstate, g))

        if res.one_move_violations:
            for crule, cnt, mvs in res.one_move_violations:
                one_move_states_by_rule[crule].append(
                    (pos_id, mstate, cnt, [m.uci() for m in mvs])
                )

        if mstate == start_state:
            start_moves_uci[pos_id] = sorted({sm.move.uci() for sm in res.moves})

        edges_for_w: List[WhiteEdge] = []
        for sm in res.moves:
            mv = sm.move
            mv_uci = mv.uci()
            reached_board_moves[pos_id].add((mv_uci, sm.rule))

            # Concern 1: Explicitly verify legality of every SelectedMove!
            if mv not in legal_moves_set or mv.from_square not in (wk, wr):
                edges_for_w.append(
                    WhiteEdge(
                        sm=sm,
                        is_illegal=True,
                        is_checkmate=False,
                        is_stalemate=False,
                        next_black_key=None,
                    )
                )
                continue

            if mv.from_square == wk:
                next_pos_id = encode_pos(mv.to_square, wr, bk)
            else:
                next_pos_id = encode_pos(wk, mv.to_square, bk)

            is_cm, is_sm, replies = get_black_replies(next_pos_id)

            # Concern 4: Keep terminal checkmate and stalemate under continuation
            # rules strictly distinct!
            if sm.text_requires_reply_and_continuation:
                if is_cm:
                    cont_checkmates_by_rule[sm.rule].append((pos_id, mstate, sm))
                elif is_sm:
                    cont_stalemates_by_rule[sm.rule].append((pos_id, mstate, sm))

            if is_cm:
                edges_for_w.append(
                    WhiteEdge(
                        sm=sm,
                        is_illegal=False,
                        is_checkmate=True,
                        is_stalemate=False,
                        next_black_key=None,
                    )
                )
            elif is_sm:
                edges_for_w.append(
                    WhiteEdge(
                        sm=sm,
                        is_illegal=False,
                        is_checkmate=False,
                        is_stalemate=True,
                        next_black_key=None,
                    )
                )
            else:
                b_key = (next_pos_id, sm.next_state)
                edges_for_w.append(
                    WhiteEdge(
                        sm=sm,
                        is_illegal=False,
                        is_checkmate=False,
                        is_stalemate=False,
                        next_black_key=b_key,
                    )
                )
                if b_key not in black_edges:
                    parent_b[b_key] = (w_key, sm)
                    b_edges: List[BlackEdge] = []
                    for r_uci, is_cap, w_is_sm, after_b_pos in replies:
                        if is_cap:
                            b_edges.append(
                                BlackEdge(
                                    move_uci=r_uci,
                                    is_rook_captured=True,
                                    is_stalemate=False,
                                    next_white_key=None,
                                )
                            )
                        elif w_is_sm:
                            b_edges.append(
                                BlackEdge(
                                    move_uci=r_uci,
                                    is_rook_captured=False,
                                    is_stalemate=True,
                                    next_white_key=None,
                                )
                            )
                        else:
                            next_w_key = (after_b_pos, sm.next_state)
                            b_edges.append(
                                BlackEdge(
                                    move_uci=r_uci,
                                    is_rook_captured=False,
                                    is_stalemate=False,
                                    next_white_key=next_w_key,
                                )
                            )
                            if next_w_key not in white_states:
                                white_states[next_w_key] = None  # type: ignore
                                parent_w[next_w_key] = (w_key, sm, r_uci)
                                queue.append(next_w_key)
                    black_edges[b_key] = b_edges

        white_edges[w_key] = edges_for_w

    if interrupted_reason is not None:
        return _build_incomplete_result(
            enum_stats=enum_stats,
            interrupted_reason=interrupted_reason,
            white_states=white_states,
            black_edges=black_edges,
            reached_white_boards=reached_white_boards,
            reached_board_moves=reached_board_moves,
            start_moves_uci=start_moves_uci,
        )

    if progress_callback:
        progress_callback(
            "IN_PROGRESS_TOPO",
            {
                "explored_white_states": len(white_states),
                "black_states": len(black_edges),
                "elapsed_sec": round(time.time() - t0, 2),
            },
        )

    # -----------------------------------------------------------------------
    # Topological Evaluation, Failure Propagation, and DAG Invariants
    # -----------------------------------------------------------------------
    out_deg_w: Dict[Tuple[int, MethodState], int] = {}
    out_deg_b: Dict[Tuple[int, MethodState], int] = {}
    rev_from_b_to_w: Dict[
        Tuple[int, MethodState], List[Tuple[int, MethodState]]
    ] = defaultdict(list)
    rev_from_w_to_b: Dict[
        Tuple[int, MethodState], List[Tuple[int, MethodState]]
    ] = defaultdict(list)

    w_fail_reasons: Dict[Tuple[int, MethodState], Set[str]] = defaultdict(set)
    b_fail_reasons: Dict[Tuple[int, MethodState], Set[str]] = defaultdict(set)

    # Track direct state witnesses for each failure type
    direct_fail_w_nodes: Dict[str, List[Tuple[int, MethodState]]] = defaultdict(
        list
    )
    direct_fail_b_nodes: Dict[str, List[Tuple[int, MethodState]]] = defaultdict(
        list
    )

    ready_w: deque[Tuple[int, MethodState]] = deque()
    ready_b: deque[Tuple[int, MethodState]] = deque()

    for w_key, edges in white_edges.items():
        res = white_states[w_key]
        if res.gaps:
            w_fail_reasons[w_key].add("instruction_gap")
            direct_fail_w_nodes["instruction_gap"].append(w_key)
        if not edges and not res.gaps:
            w_fail_reasons[w_key].add("missing_move")
            direct_fail_w_nodes["missing_move"].append(w_key)
        deg = 0
        for we in edges:
            if we.is_illegal:
                w_fail_reasons[w_key].add("illegal_move")
                direct_fail_w_nodes["illegal_move"].append(w_key)
            elif we.is_stalemate:
                w_fail_reasons[w_key].add("stalemate")
                direct_fail_w_nodes["stalemate"].append(w_key)
            elif we.next_black_key is not None:
                deg += 1
                rev_from_b_to_w[we.next_black_key].append(w_key)
        out_deg_w[w_key] = deg
        if deg == 0:
            ready_w.append(w_key)

    for b_key, edges in black_edges.items():
        if not edges:
            b_fail_reasons[b_key].add("stalemate")
            direct_fail_b_nodes["stalemate"].append(b_key)
        deg = 0
        for be in edges:
            if be.is_rook_captured:
                b_fail_reasons[b_key].add("loss_of_rook")
                direct_fail_b_nodes["loss_of_rook"].append(b_key)
            elif be.is_stalemate:
                b_fail_reasons[b_key].add("stalemate")
                direct_fail_b_nodes["stalemate"].append(b_key)
            elif be.next_white_key is not None:
                deg += 1
                rev_from_w_to_b[be.next_white_key].append(b_key)
        out_deg_b[b_key] = deg
        if deg == 0:
            ready_b.append(b_key)

    # Assign bitmask indices to all observed MethodStates for exact DAG reachability
    all_mstates = sorted(
        {mst for _, mst in white_states} | {mst for _, mst in black_edges},
        key=lambda m: (m.pointer, m.direction or ""),
    )
    mstate_to_bit: Dict[MethodState, int] = {
        m: (1 << i) for i, m in enumerate(all_mstates)
    }

    w_longest: Dict[Tuple[int, MethodState], Optional[int]] = {}
    b_longest: Dict[Tuple[int, MethodState], Optional[int]] = {}
    w_any_mating_max_l: Dict[Tuple[int, MethodState], int] = defaultdict(
        lambda: -1
    )
    b_any_mating_max_l: Dict[Tuple[int, MethodState], int] = defaultdict(
        lambda: -1
    )
    w_best_child: Dict[
        Tuple[int, MethodState],
        Tuple[SelectedMove, Optional[Tuple[int, MethodState]]],
    ] = {}
    b_best_child: Dict[
        Tuple[int, MethodState], Tuple[str, Tuple[int, MethodState]]
    ] = {}

    # Exact DAG invariants for lossless repetition pruning
    reach_mask_w: Dict[Tuple[int, MethodState], int] = defaultdict(int)
    reach_mask_b: Dict[Tuple[int, MethodState], int] = defaultdict(int)
    max_plies_w: Dict[Tuple[int, MethodState], int] = defaultdict(int)
    max_plies_b: Dict[Tuple[int, MethodState], int] = defaultdict(int)

    while ready_w or ready_b:
        while ready_w:
            w_key = ready_w.popleft()
            max_l = -1
            best_edge = None
            any_child_failed = False
            mask_acc = 0
            max_p = 0

            # Concern 1: Always inspect ALL outgoing edges so sibling failures
            # are never masked by an already-present immediate failure!
            for we in white_edges[w_key]:
                if we.is_illegal or we.is_stalemate:
                    any_child_failed = True
                elif we.is_checkmate:
                    cand_l = 1
                    if cand_l > max_l:
                        max_l = cand_l
                        best_edge = (we.sm, None)
                    if 1 > max_p:
                        max_p = 1
                elif we.next_black_key is not None:
                    b_key = we.next_black_key
                    mask_acc |= mstate_to_bit[b_key[1]] | reach_mask_b[b_key]
                    if 1 + max_plies_b[b_key] > max_p:
                        max_p = 1 + max_plies_b[b_key]
                    b_any = b_any_mating_max_l[b_key]
                    if b_any > 0 and (1 + b_any) > max_l:
                        max_l = 1 + b_any
                        best_edge = (we.sm, b_key)
                    bl = b_longest.get(b_key)
                    if bl is None:
                        any_child_failed = True
                        w_fail_reasons[w_key].update(b_fail_reasons[b_key])

            reach_mask_w[w_key] = mask_acc
            max_plies_w[w_key] = max_p
            w_any_mating_max_l[w_key] = max_l
            if best_edge is not None:
                w_best_child[w_key] = best_edge

            if w_fail_reasons[w_key] or any_child_failed or max_l < 0:
                w_longest[w_key] = None
            else:
                w_longest[w_key] = max_l

            for parent_b_key in rev_from_w_to_b[w_key]:
                out_deg_b[parent_b_key] -= 1
                if out_deg_b[parent_b_key] == 0:
                    ready_b.append(parent_b_key)

        while ready_b:
            b_key = ready_b.popleft()
            max_l = -1
            best_edge_b = None
            any_child_failed = False
            mask_acc = 0
            max_p = 0

            for be in black_edges[b_key]:
                if be.is_rook_captured or be.is_stalemate:
                    any_child_failed = True
                elif be.next_white_key is not None:
                    nw_key = be.next_white_key
                    mask_acc |= mstate_to_bit[nw_key[1]] | reach_mask_w[nw_key]
                    if 1 + max_plies_w[nw_key] > max_p:
                        max_p = 1 + max_plies_w[nw_key]
                    w_any = w_any_mating_max_l[nw_key]
                    if w_any > 0 and w_any > max_l:
                        max_l = w_any
                        best_edge_b = (be.move_uci, nw_key)
                    wl = w_longest.get(nw_key)
                    if wl is None:
                        any_child_failed = True
                        b_fail_reasons[b_key].update(w_fail_reasons[nw_key])

            reach_mask_b[b_key] = mask_acc
            max_plies_b[b_key] = max_p
            b_any_mating_max_l[b_key] = max_l
            if best_edge_b is not None:
                b_best_child[b_key] = best_edge_b

            if b_fail_reasons[b_key] or any_child_failed or max_l < 0:
                b_longest[b_key] = None
            else:
                b_longest[b_key] = max_l

            for parent_w_key in rev_from_b_to_w[b_key]:
                out_deg_w[parent_w_key] -= 1
                if out_deg_w[parent_w_key] == 0:
                    ready_w.append(parent_w_key)

    # Identify cycle states (states with out_deg > 0 after Kahn's peeling)
    cycle_w = {k for k, d in out_deg_w.items() if d > 0}
    cycle_b = {k for k, d in out_deg_b.items() if d > 0}
    for cw in cycle_w:
        w_fail_reasons[cw].add("non_terminating_cycle")
        w_fail_reasons[cw].add("threefold_repetition")
        w_longest[cw] = None
    for cb in cycle_b:
        b_fail_reasons[cb].add("non_terminating_cycle")
        b_fail_reasons[cb].add("threefold_repetition")
        b_longest[cb] = None

    if progress_callback:
        progress_callback(
            "IN_PROGRESS_REPETITION",
            {
                "cycle_w": len(cycle_w),
                "cycle_b": len(cycle_b),
                "elapsed_sec": round(time.time() - t0, 2),
            },
        )

    # -----------------------------------------------------------------------
    # Concern 2: Both-Turn Board Repetition (Twofold & Threefold) + Propagation
    # -----------------------------------------------------------------------
    (
        twofold_w_seeds,
        twofold_b_seeds,
        twofold_witness,
        threefold_w_seeds,
        threefold_b_seeds,
        threefold_witness,
        cycle_witness,
    ) = _audit_board_repetitions(
        cycle_w=cycle_w,
        cycle_b=cycle_b,
        white_states=white_states,
        white_edges=white_edges,
        black_edges=black_edges,
        parent_w=parent_w,
        parent_b=parent_b,
        mstate_to_bit=mstate_to_bit,
        reach_mask_w=reach_mask_w,
        reach_mask_b=reach_mask_b,
        max_plies_w=max_plies_w,
        max_plies_b=max_plies_b,
        use_dag_pruning=use_dag_pruning,
    )

    twofold_affected_starts = _backward_reachable_starts(
        twofold_w_seeds, twofold_b_seeds, rev_from_b_to_w, rev_from_w_to_b
    )
    threefold_affected_starts = _backward_reachable_starts(
        threefold_w_seeds, threefold_b_seeds, rev_from_b_to_w, rev_from_w_to_b
    )
    cycle_affected_starts = _backward_reachable_starts(
        cycle_w, cycle_b, rev_from_b_to_w, rev_from_w_to_b
    )

    # Propagate threefold_repetition to all affected starts!
    for st_pos in threefold_affected_starts:
        st_key = (st_pos, start_state)
        w_fail_reasons[st_key].add("threefold_repetition")
        w_longest[st_key] = None
    for st_pos in cycle_affected_starts:
        st_key = (st_pos, start_state)
        w_fail_reasons[st_key].add("non_terminating_cycle")
        w_longest[st_key] = None

    # Check fifty-move requirement (L(s) > max_white_moves from zero-clock start)
    fifty_move_starts: Set[int] = set()
    fifty_move_witness: Optional[WitnessRecord] = None
    for pos_id, fen in starts:
        st_key = (pos_id, start_state)
        any_l = w_any_mating_max_l.get(st_key, -1)
        if any_l > max_white_moves:
            fifty_move_starts.add(pos_id)
            w_fail_reasons[st_key].add("fifty_move_exceeded")
            if fifty_move_witness is None:
                line_tokens = _reconstruct_longest_line_from_w(
                    st_key, w_best_child, b_best_child, start_move_no=1
                )
                first_sm = w_best_child[st_key][0]
                fifty_move_witness = WitnessRecord(
                    category="fifty_move_exceeded",
                    rule=first_sm.rule,
                    quoted_instruction=get_rule_quote(first_sm.rule),
                    start_fen=fen,
                    prefix_tokens=[],
                    witness_move_number=1,
                    witness_fen=fen,
                    witness_state_str=start_state.describe(),
                    continuation_tokens=line_tokens,
                    full_line_str=" ".join(line_tokens),
                    notes=f"Line requires {any_l} White moves (> {max_white_moves} move bound; reaches halfmove_clock >= {2 * max_white_moves}).",
                )
            w_longest[st_key] = None

    # -----------------------------------------------------------------------
    # Compute Summary Statistics & Cohort Separation (Concern 3)
    # -----------------------------------------------------------------------
    start_l_values: Dict[int, Optional[int]] = {}
    successful_starts = 0
    total_l = 0
    cohort_max_l: Optional[int] = None
    max_l_start: Optional[Tuple[int, MethodState]] = None

    # Also compute strict instruction-continuation compliance cohort
    all_cont_w_seeds: Set[Tuple[int, MethodState]] = set()
    for items in cont_checkmates_by_rule.values():
        for p_id, mst, _ in items:
            all_cont_w_seeds.add((p_id, mst))
    for items in cont_stalemates_by_rule.values():
        for p_id, mst, _ in items:
            all_cont_w_seeds.add((p_id, mst))
    cont_affected_all = _backward_reachable_starts(
        all_cont_w_seeds, set(), rev_from_b_to_w, rev_from_w_to_b
    )

    strict_successful_starts = 0
    strict_total_l = 0
    strict_max_l: Optional[int] = None

    failure_affected_starts: Dict[str, Set[int]] = defaultdict(set)
    for pos_id, _ in starts:
        st_key = (pos_id, start_state)
        l_val = w_longest.get(st_key)
        start_l_values[pos_id] = l_val
        if l_val is not None:
            successful_starts += 1
            total_l += l_val
            if cohort_max_l is None or l_val > cohort_max_l:
                cohort_max_l = l_val
                max_l_start = st_key
            if pos_id not in cont_affected_all:
                strict_successful_starts += 1
                strict_total_l += l_val
                if strict_max_l is None or l_val > strict_max_l:
                    strict_max_l = l_val
        else:
            reasons = set(w_fail_reasons.get(st_key, set()))
            if not reasons:
                reasons.add("non_terminating_cycle")
            for r in reasons:
                failure_affected_starts[r].add(pos_id)

    cohort_mean_l = (
        total_l / successful_starts if successful_starts > 0 else None
    )
    # Concern 3: Leave all-start values undefined if ANY start fails!
    if successful_starts == num_starts and num_starts > 0:
        all_starts_max_l = cohort_max_l
        all_starts_mean_l = cohort_mean_l
    else:
        all_starts_max_l = None
        all_starts_mean_l = None

    strict_cohort_mean_l = (
        strict_total_l / strict_successful_starts
        if strict_successful_starts > 0
        else None
    )

    # -----------------------------------------------------------------------
    # Build Complete Replayable Witnesses (Concern 4)
    # -----------------------------------------------------------------------
    longest_witness: Optional[WitnessRecord] = None
    if max_l_start is not None:
        s_fen = pos_id_to_fen(max_l_start[0], chess.WHITE, 0, 1)
        line_tokens = _reconstruct_longest_line_from_w(
            max_l_start, w_best_child, b_best_child, start_move_no=1
        )
        first_sm = w_best_child[max_l_start][0]
        longest_witness = WitnessRecord(
            category="longest_mating_line",
            rule=first_sm.rule,
            quoted_instruction=get_rule_quote(first_sm.rule),
            start_fen=s_fen,
            prefix_tokens=[],
            witness_move_number=1,
            witness_fen=s_fen,
            witness_state_str=start_state.describe(),
            continuation_tokens=line_tokens,
            full_line_str=" ".join(line_tokens),
            notes=f"Longest permitted mating line ({cohort_max_l} White moves).",
        )

    # Gap witnesses and affected starts per rule
    gap_affected_starts_by_rule: Dict[str, Set[int]] = {}
    gap_witnesses_by_rule: Dict[str, WitnessRecord] = {}
    for r_name, items in sorted(gap_states_by_rule.items()):
        seeds = {(p, m) for p, m, _ in items}
        gap_affected_starts_by_rule[r_name] = _backward_reachable_starts(
            seeds, set(), rev_from_b_to_w, rev_from_w_to_b
        )
        p_id, mst, g_obj = items[0]
        gap_witnesses_by_rule[r_name] = _build_white_node_witness(
            category=f"instruction_gap:{r_name}",
            rule=r_name,
            w_key=(p_id, mst),
            parent_w=parent_w,
            continuation_tokens=[],
            notes=g_obj.reason,
        )

    # One-move (*) violation witnesses and affected starts per rule
    one_move_affected_starts_by_rule: Dict[str, Set[int]] = {}
    one_move_witnesses_by_rule: Dict[str, WitnessRecord] = {}
    for crule, items in sorted(one_move_states_by_rule.items()):
        seeds = {(p, m) for p, m, _, _ in items}
        one_move_affected_starts_by_rule[crule] = _backward_reachable_starts(
            seeds, set(), rev_from_b_to_w, rev_from_w_to_b
        )
        p_id, mst, cnt, mvs_uci = items[0]
        cont_toks: List[str] = []
        _, _, mv_no = _reconstruct_prefix_to_w((p_id, mst), parent_w)
        if mvs_uci:
            base_rule = crule.split("(")[0]
            cont_toks = [f"{mv_no}. {mvs_uci[0]}:{base_rule}"]
        one_move_witnesses_by_rule[crule] = _build_white_node_witness(
            category=f"one_move_violation:{crule}",
            rule=crule,
            w_key=(p_id, mst),
            parent_w=parent_w,
            continuation_tokens=cont_toks,
            notes=f"Rule {crule} marked with (*) supplied {cnt} moves: {mvs_uci}.",
        )

    # Continuation checkmates & stalemates witnesses and affected starts per rule
    cont_checkmates_affected_starts_by_rule: Dict[str, Set[int]] = {}
    cont_checkmate_witnesses_by_rule: Dict[str, WitnessRecord] = {}
    for r_name, items in sorted(cont_checkmates_by_rule.items()):
        seeds = {(p, m) for p, m, _ in items}
        cont_checkmates_affected_starts_by_rule[r_name] = (
            _backward_reachable_starts(
                seeds, set(), rev_from_b_to_w, rev_from_w_to_b
            )
        )
        # Prefer a start-state witness if one exists, otherwise use the first reached state with its full prefix
        chosen = items[0]
        for cand in items:
            if cand[1] == start_state:
                chosen = cand
                break
        p_id, mst, sm = chosen
        _, _, mv_no = _reconstruct_prefix_to_w((p_id, mst), parent_w)
        cont_checkmate_witnesses_by_rule[r_name] = _build_white_node_witness(
            category=f"continuation_checkmate:{r_name}",
            rule=sm.companion_rule,
            w_key=(p_id, mst),
            parent_w=parent_w,
            continuation_tokens=[f"{mv_no}. {sm.move.uci()}:{sm.rule}"],
            notes=f"Move {sm.move.uci()} delivers immediate checkmate (#) under rule {sm.companion_rule}, whose text requires a Black reply and continuation.",
        )

    cont_stalemates_affected_starts_by_rule: Dict[str, Set[int]] = {}
    cont_stalemate_witnesses_by_rule: Dict[str, WitnessRecord] = {}
    for r_name, items in sorted(cont_stalemates_by_rule.items()):
        seeds = {(p, m) for p, m, _ in items}
        cont_stalemates_affected_starts_by_rule[r_name] = (
            _backward_reachable_starts(
                seeds, set(), rev_from_b_to_w, rev_from_w_to_b
            )
        )
        p_id, mst, sm = items[0]
        _, _, mv_no = _reconstruct_prefix_to_w((p_id, mst), parent_w)
        cont_stalemate_witnesses_by_rule[r_name] = _build_white_node_witness(
            category=f"continuation_stalemate:{r_name}",
            rule=sm.companion_rule,
            w_key=(p_id, mst),
            parent_w=parent_w,
            continuation_tokens=[f"{mv_no}. {sm.move.uci()}:{sm.rule}"],
            notes=f"Move {sm.move.uci()} produces immediate stalemate under rule {sm.companion_rule}, whose text requires a Black reply and continuation.",
        )

    # Failure witnesses for each non-zero failure category
    failure_witnesses: Dict[str, WitnessRecord] = {}
    for f_type, aff_set in sorted(failure_affected_starts.items()):
        if not aff_set:
            continue
        if f_type == "threefold_repetition" and threefold_witness is not None:
            failure_witnesses[f_type] = threefold_witness
        elif f_type == "non_terminating_cycle" and cycle_witness is not None:
            failure_witnesses[f_type] = cycle_witness
        elif f_type == "fifty_move_exceeded" and fifty_move_witness is not None:
            failure_witnesses[f_type] = fifty_move_witness
        elif f_type == "instruction_gap" and gap_witnesses_by_rule:
            first_r = sorted(gap_witnesses_by_rule.keys())[0]
            failure_witnesses[f_type] = gap_witnesses_by_rule[first_r]
        elif f_type in direct_fail_w_nodes and direct_fail_w_nodes[f_type]:
            w_node = direct_fail_w_nodes[f_type][0]
            _, _, mv_no = _reconstruct_prefix_to_w(w_node, parent_w)
            cont_toks = []
            r_label = w_node[1].pointer
            for we in white_edges.get(w_node, []):
                if (f_type == "illegal_move" and we.is_illegal) or (
                    f_type == "stalemate" and we.is_stalemate
                ):
                    r_label = we.sm.companion_rule
                    cont_toks = [f"{mv_no}. {we.sm.move.uci()}:{we.sm.rule}"]
                    break
            failure_witnesses[f_type] = _build_white_node_witness(
                category=f"failure:{f_type}",
                rule=r_label,
                w_key=w_node,
                parent_w=parent_w,
                continuation_tokens=cont_toks,
                notes=f"Failure type '{f_type}' triggered at White state.",
            )
        elif f_type in direct_fail_b_nodes and direct_fail_b_nodes[f_type]:
            b_node = direct_fail_b_nodes[f_type][0]
            prev_w, sm = parent_b[b_node]
            _, _, mv_no = _reconstruct_prefix_to_w(prev_w, parent_w)
            b_reply_tok = ""
            for be in black_edges.get(b_node, []):
                if (f_type == "loss_of_rook" and be.is_rook_captured) or (
                    f_type == "stalemate" and be.is_stalemate
                ):
                    b_reply_tok = be.move_uci
                    break
            cont_toks = [f"{mv_no}. {sm.move.uci()}:{sm.rule}"]
            if b_reply_tok:
                cont_toks.append(b_reply_tok)
            failure_witnesses[f_type] = _build_white_node_witness(
                category=f"failure:{f_type}",
                rule=sm.companion_rule,
                w_key=prev_w,
                parent_w=parent_w,
                continuation_tokens=cont_toks,
                notes=f"Failure type '{f_type}' triggered on Black's reply ({b_reply_tok}).",
            )

    return AnalysisResult(
        enum_stats=enum_stats,
        num_starts_examined=num_starts,
        complete=True,
        incomplete_reason=None,
        successful_starts=successful_starts,
        all_starts_max_l=all_starts_max_l,
        all_starts_mean_l=all_starts_mean_l,
        cohort_max_l=cohort_max_l,
        cohort_mean_l=cohort_mean_l,
        strict_continuation_successful_starts=strict_successful_starts,
        strict_continuation_cohort_max_l=strict_max_l,
        strict_continuation_cohort_mean_l=strict_cohort_mean_l,
        num_white_states=len(white_states),
        num_black_states=len(black_edges),
        reached_white_boards=reached_white_boards,
        reached_board_moves=reached_board_moves,
        start_l_values=start_l_values,
        start_moves_uci=start_moves_uci,
        failure_affected_starts=failure_affected_starts,
        failure_witnesses=failure_witnesses,
        gap_states_by_rule=gap_states_by_rule,
        gap_affected_starts_by_rule=gap_affected_starts_by_rule,
        gap_witnesses_by_rule=gap_witnesses_by_rule,
        one_move_states_by_rule=one_move_states_by_rule,
        one_move_affected_starts_by_rule=one_move_affected_starts_by_rule,
        one_move_witnesses_by_rule=one_move_witnesses_by_rule,
        cont_checkmates_by_rule=cont_checkmates_by_rule,
        cont_checkmates_affected_starts_by_rule=cont_checkmates_affected_starts_by_rule,
        cont_checkmate_witnesses_by_rule=cont_checkmate_witnesses_by_rule,
        cont_stalemates_by_rule=cont_stalemates_by_rule,
        cont_stalemates_affected_starts_by_rule=cont_stalemates_affected_starts_by_rule,
        cont_stalemate_witnesses_by_rule=cont_stalemate_witnesses_by_rule,
        has_threefold=bool(threefold_affected_starts),
        threefold_affected_starts=threefold_affected_starts,
        threefold_witness=threefold_witness,
        has_twofold=bool(twofold_affected_starts),
        twofold_affected_starts=twofold_affected_starts,
        twofold_witness=twofold_witness,
        longest_witness=longest_witness,
    )


def _build_incomplete_result(
    enum_stats: StartEnumerationStats,
    interrupted_reason: str,
    white_states: Dict[Tuple[int, MethodState], TurnResult],
    black_edges: Dict[Tuple[int, MethodState], List[BlackEdge]],
    reached_white_boards: Set[int],
    reached_board_moves: Dict[int, Set[Tuple[str, str]]],
    start_moves_uci: Dict[int, List[str]],
) -> AnalysisResult:
    return AnalysisResult(
        enum_stats=enum_stats,
        num_starts_examined=len(enum_stats.starts),
        complete=False,
        incomplete_reason=interrupted_reason,
        successful_starts=0,
        all_starts_max_l=None,
        all_starts_mean_l=None,
        cohort_max_l=None,
        cohort_mean_l=None,
        strict_continuation_successful_starts=0,
        strict_continuation_cohort_max_l=None,
        strict_continuation_cohort_mean_l=None,
        num_white_states=len(white_states),
        num_black_states=len(black_edges),
        reached_white_boards=reached_white_boards,
        reached_board_moves=reached_board_moves,
        start_l_values={},
        start_moves_uci=start_moves_uci,
        failure_affected_starts={},
        failure_witnesses={},
        gap_states_by_rule={},
        gap_affected_starts_by_rule={},
        gap_witnesses_by_rule={},
        one_move_states_by_rule={},
        one_move_affected_starts_by_rule={},
        one_move_witnesses_by_rule={},
        cont_checkmates_by_rule={},
        cont_checkmates_affected_starts_by_rule={},
        cont_checkmate_witnesses_by_rule={},
        cont_stalemates_by_rule={},
        cont_stalemates_affected_starts_by_rule={},
        cont_stalemate_witnesses_by_rule={},
        has_threefold=False,
        threefold_affected_starts=set(),
        threefold_witness=None,
        has_twofold=False,
        twofold_affected_starts=set(),
        twofold_witness=None,
        longest_witness=None,
    )


def _reconstruct_longest_line_from_w(
    start_w: Tuple[int, MethodState],
    w_best_child: Dict[
        Tuple[int, MethodState],
        Tuple[SelectedMove, Optional[Tuple[int, MethodState]]],
    ],
    b_best_child: Dict[
        Tuple[int, MethodState], Tuple[str, Tuple[int, MethodState]]
    ],
    start_move_no: int = 1,
) -> List[str]:
    tokens: List[str] = []
    curr_w: Optional[Tuple[int, MethodState]] = start_w
    move_num = start_move_no
    while curr_w is not None and curr_w in w_best_child:
        sm, next_b = w_best_child[curr_w]
        tokens.append(f"{move_num}. {sm.move.uci()}:{sm.rule}")
        if next_b is None:
            break
        b_uci, next_w = b_best_child[next_b]
        tokens.append(b_uci)
        curr_w = next_w
        move_num += 1
    return tokens


def _build_white_node_witness(
    category: str,
    rule: str,
    w_key: Tuple[int, MethodState],
    parent_w: Dict[
        Tuple[int, MethodState],
        Optional[Tuple[Tuple[int, MethodState], SelectedMove, str]],
    ],
    continuation_tokens: List[str],
    notes: str,
) -> WitnessRecord:
    start_pos_id, prefix_toks, move_no = _reconstruct_prefix_to_w(
        w_key, parent_w
    )
    start_fen = pos_id_to_fen(start_pos_id, chess.WHITE, 0, 1)
    hm_clock = 2 * (move_no - 1)
    w_fen = pos_id_to_fen(w_key[0], chess.WHITE, hm_clock, move_no)
    all_toks = prefix_toks + continuation_tokens
    return WitnessRecord(
        category=category,
        rule=rule,
        quoted_instruction=get_rule_quote(rule),
        start_fen=start_fen,
        prefix_tokens=prefix_toks,
        witness_move_number=move_no,
        witness_fen=w_fen,
        witness_state_str=w_key[1].describe(),
        continuation_tokens=continuation_tokens,
        full_line_str=" ".join(all_toks) if all_toks else "(no moves)",
        notes=notes,
    )


# ---------------------------------------------------------------------------
# Full Both-Turn Repetition & Cycle Auditor (Pruned & Unpruned Modes)
# ---------------------------------------------------------------------------

def _audit_board_repetitions(
    cycle_w: Set[Tuple[int, MethodState]],
    cycle_b: Set[Tuple[int, MethodState]],
    white_states: Dict[Tuple[int, MethodState], TurnResult],
    white_edges: Dict[Tuple[int, MethodState], List[WhiteEdge]],
    black_edges: Dict[Tuple[int, MethodState], List[BlackEdge]],
    parent_w: Dict[
        Tuple[int, MethodState],
        Optional[Tuple[Tuple[int, MethodState], SelectedMove, str]],
    ],
    parent_b: Dict[
        Tuple[int, MethodState], Tuple[Tuple[int, MethodState], SelectedMove]
    ],
    mstate_to_bit: Dict[MethodState, int],
    reach_mask_w: Dict[Tuple[int, MethodState], int],
    reach_mask_b: Dict[Tuple[int, MethodState], int],
    max_plies_w: Dict[Tuple[int, MethodState], int],
    max_plies_b: Dict[Tuple[int, MethodState], int],
    use_dag_pruning: bool = True,
) -> Tuple[
    Set[Tuple[int, MethodState]],
    Set[Tuple[int, MethodState]],
    Optional[WitnessRecord],
    Set[Tuple[int, MethodState]],
    Set[Tuple[int, MethodState]],
    Optional[WitnessRecord],
    Optional[WitnessRecord],
]:
    """
    Audit actual board history on both White's and Black's turns for:
    - Twofold repetition (a board occurring twice on the same side's turn)
    - Threefold repetition (a board occurring three times on the same side's turn)
    - Directed cycles in the state transition graph.

    Supports both `use_dag_pruning=True` (using exact domain-independent DAG
    invariants `reach_mask` and `max_plies`) and `use_dag_pruning=False`
    (completely unpruned BFS reference).
    """
    twofold_w_seeds: Set[Tuple[int, MethodState]] = set(cycle_w)
    twofold_b_seeds: Set[Tuple[int, MethodState]] = set(cycle_b)
    threefold_w_seeds: Set[Tuple[int, MethodState]] = set(cycle_w)
    threefold_b_seeds: Set[Tuple[int, MethodState]] = set(cycle_b)

    twofold_witness: Optional[WitnessRecord] = None
    threefold_witness: Optional[WitnessRecord] = None
    cycle_witness: Optional[WitnessRecord] = None

    # 1. If any cycle exists, extract a concrete cycle witness first
    if cycle_w:
        cw_witness_rec = _extract_cycle_witness(
            cycle_w, cycle_b, white_edges, black_edges, parent_w
        )
        cycle_witness = cw_witness_rec
        threefold_witness = cw_witness_rec
        twofold_witness = cw_witness_rec

    # 2. Group acyclic White states and Black states by pos_id
    w_by_pos: Dict[int, List[MethodState]] = defaultdict(list)
    for pos_id, mst in white_states:
        w_by_pos[pos_id].append(mst)

    b_by_pos: Dict[int, List[MethodState]] = defaultdict(list)
    for pos_id, mst in black_edges:
        b_by_pos[pos_id].append(mst)

    def find_path_w_to_w(
        start_w: Tuple[int, MethodState], target_w: Tuple[int, MethodState]
    ) -> Optional[List[Tuple[str, str]]]:
        target_bit = mstate_to_bit[target_w[1]]
        target_plies = max_plies_w[target_w]
        if (
            use_dag_pruning
            and start_w not in cycle_w
            and target_w not in cycle_w
        ):
            if not (reach_mask_w[start_w] & target_bit):
                return None
            if max_plies_w[start_w] < target_plies + 2:
                return None

        vis_w: Set[Tuple[int, MethodState]] = set()
        vis_b: Set[Tuple[int, MethodState]] = set()
        pred: Dict[
            Tuple[str, Tuple[int, MethodState]],
            Tuple[Tuple[str, Tuple[int, MethodState]], Tuple[str, str]],
        ] = {}
        q: deque[Tuple[str, Tuple[int, MethodState]]] = deque([("W", start_w)])

        while q:
            kind, curr = q.popleft()
            if kind == "W":
                for we in white_edges.get(curr, []):
                    b_key = we.next_black_key
                    if b_key is None or b_key in vis_b:
                        continue
                    if (
                        use_dag_pruning
                        and b_key not in cycle_b
                        and target_w not in cycle_w
                    ):
                        if not (reach_mask_b[b_key] & target_bit):
                            continue
                        if max_plies_b[b_key] < target_plies + 1:
                            continue
                    vis_b.add(b_key)
                    pred[("B", b_key)] = (
                        ("W", curr),
                        ("W", f"{we.sm.move.uci()}:{we.sm.rule}"),
                    )
                    q.append(("B", b_key))
            else:
                for be in black_edges.get(curr, []):
                    nw_key = be.next_white_key
                    if nw_key is None:
                        continue
                    if nw_key == target_w:
                        steps: List[Tuple[str, str]] = [("B", be.move_uci)]
                        p_node = ("B", curr)
                        while p_node in pred:
                            prev_node, step_tok = pred[p_node]
                            steps.append(step_tok)
                            p_node = prev_node
                        steps.reverse()
                        return steps
                    if nw_key in vis_w:
                        continue
                    if (
                        use_dag_pruning
                        and nw_key not in cycle_w
                        and target_w not in cycle_w
                    ):
                        if not (reach_mask_w[nw_key] & target_bit):
                            continue
                        if max_plies_w[nw_key] < target_plies + 2:
                            continue
                    vis_w.add(nw_key)
                    pred[("W", nw_key)] = (("B", curr), ("B", be.move_uci))
                    q.append(("W", nw_key))
        return None

    def find_path_b_to_b(
        start_b: Tuple[int, MethodState], target_b: Tuple[int, MethodState]
    ) -> Optional[List[Tuple[str, str]]]:
        target_bit = mstate_to_bit[target_b[1]]
        target_plies = max_plies_b[target_b]
        if (
            use_dag_pruning
            and start_b not in cycle_b
            and target_b not in cycle_b
        ):
            if not (reach_mask_b[start_b] & target_bit):
                return None
            if max_plies_b[start_b] < target_plies + 2:
                return None

        vis_w: Set[Tuple[int, MethodState]] = set()
        vis_b: Set[Tuple[int, MethodState]] = set()
        pred: Dict[
            Tuple[str, Tuple[int, MethodState]],
            Tuple[Tuple[str, Tuple[int, MethodState]], Tuple[str, str]],
        ] = {}
        q: deque[Tuple[str, Tuple[int, MethodState]]] = deque([("B", start_b)])

        while q:
            kind, curr = q.popleft()
            if kind == "B":
                for be in black_edges.get(curr, []):
                    nw_key = be.next_white_key
                    if nw_key is None or nw_key in vis_w:
                        continue
                    if (
                        use_dag_pruning
                        and nw_key not in cycle_w
                        and target_b not in cycle_b
                    ):
                        if not (reach_mask_w[nw_key] & target_bit):
                            continue
                        if max_plies_w[nw_key] < target_plies + 1:
                            continue
                    vis_w.add(nw_key)
                    pred[("W", nw_key)] = (("B", curr), ("B", be.move_uci))
                    q.append(("W", nw_key))
            else:
                for we in white_edges.get(curr, []):
                    b_key = we.next_black_key
                    if b_key is None:
                        continue
                    step_w = ("W", f"{we.sm.move.uci()}:{we.sm.rule}")
                    if b_key == target_b:
                        steps: List[Tuple[str, str]] = [step_w]
                        p_node = ("W", curr)
                        while p_node in pred:
                            prev_node, step_tok = pred[p_node]
                            steps.append(step_tok)
                            p_node = prev_node
                        steps.reverse()
                        return steps
                    if b_key in vis_b:
                        continue
                    if (
                        use_dag_pruning
                        and b_key not in cycle_b
                        and target_b not in cycle_b
                    ):
                        if not (reach_mask_b[b_key] & target_bit):
                            continue
                        if max_plies_b[b_key] < target_plies + 2:
                            continue
                    vis_b.add(b_key)
                    pred[("B", b_key)] = (("W", curr), step_w)
                    q.append(("B", b_key))
        return None

    # Check White boards appearing in >= 2 states
    for pos_id, msts in w_by_pos.items():
        if len(msts) < 2:
            continue
        pair_paths: Dict[Tuple[MethodState, MethodState], List[Tuple[str, str]]] = {}
        for s1 in msts:
            for s2 in msts:
                if s1 == s2:
                    continue
                path = find_path_w_to_w((pos_id, s1), (pos_id, s2))
                if path is not None:
                    pair_paths[(s1, s2)] = path
                    twofold_w_seeds.add((pos_id, s1))
                    if twofold_witness is None:
                        _, _, mv_no = _reconstruct_prefix_to_w(
                            (pos_id, s1), parent_w
                        )
                        cont_toks = _format_path_between_states(
                            mv_no, "W", path
                        )
                        first_rule = path[0][1].split(":")[1]
                        twofold_witness = _build_white_node_witness(
                            category="twofold_repetition:white_turn",
                            rule=first_rule,
                            w_key=(pos_id, s1),
                            parent_w=parent_w,
                            continuation_tokens=cont_toks,
                            notes=f"White-to-move board repeats a second time from state ({s1.describe()}) to ({s2.describe()}).",
                        )

        if len(pair_paths) >= 2:
            for (a1, a2), p1 in pair_paths.items():
                for (b1, b2), p2 in pair_paths.items():
                    if a2 == b1:
                        threefold_w_seeds.add((pos_id, a1))
                        if threefold_witness is None:
                            _, _, mv_no = _reconstruct_prefix_to_w(
                                (pos_id, a1), parent_w
                            )
                            cont_toks = _format_path_between_states(
                                mv_no, "W", p1 + p2
                            )
                            first_rule = p1[0][1].split(":")[1]
                            threefold_witness = _build_white_node_witness(
                                category="threefold_repetition:white_turn",
                                rule=first_rule,
                                w_key=(pos_id, a1),
                                parent_w=parent_w,
                                continuation_tokens=cont_toks,
                                notes=f"White-to-move board repeats 3 times across states ({a1.describe()}) -> ({a2.describe()}) -> ({b2.describe()}).",
                            )

    # Check Black boards appearing in >= 2 states
    for pos_id, msts in b_by_pos.items():
        if len(msts) < 2:
            continue
        pair_paths_b: Dict[
            Tuple[MethodState, MethodState], List[Tuple[str, str]]
        ] = {}
        for s1 in msts:
            for s2 in msts:
                if s1 == s2:
                    continue
                path = find_path_b_to_b((pos_id, s1), (pos_id, s2))
                if path is not None:
                    pair_paths_b[(s1, s2)] = path
                    twofold_b_seeds.add((pos_id, s1))
                    if twofold_witness is None:
                        start_p, pref_toks, mv_no = _reconstruct_prefix_to_b(
                            (pos_id, s1), parent_b, parent_w
                        )
                        cont_toks = _format_path_between_states(
                            mv_no, "B", path
                        )
                        prev_w, sm = parent_b[(pos_id, s1)]
                        hm_clock = 2 * mv_no - 1
                        b_fen = pos_id_to_fen(pos_id, chess.BLACK, hm_clock, mv_no)
                        twofold_witness = WitnessRecord(
                            category="twofold_repetition:black_turn",
                            rule=sm.companion_rule,
                            quoted_instruction=get_rule_quote(sm.companion_rule),
                            start_fen=pos_id_to_fen(start_p, chess.WHITE, 0, 1),
                            prefix_tokens=pref_toks,
                            witness_move_number=mv_no,
                            witness_fen=b_fen,
                            witness_state_str=s1.describe(),
                            continuation_tokens=cont_toks,
                            full_line_str=" ".join(pref_toks + cont_toks),
                            notes=f"Black-to-move board repeats a second time from state ({s1.describe()}) to ({s2.describe()}).",
                        )

        if len(pair_paths_b) >= 2:
            for (a1, a2), p1 in pair_paths_b.items():
                for (b1, b2), p2 in pair_paths_b.items():
                    if a2 == b1:
                        threefold_b_seeds.add((pos_id, a1))
                        if threefold_witness is None:
                            start_p, pref_toks, mv_no = _reconstruct_prefix_to_b(
                                (pos_id, a1), parent_b, parent_w
                            )
                            cont_toks = _format_path_between_states(
                                mv_no, "B", p1 + p2
                            )
                            prev_w, sm = parent_b[(pos_id, a1)]
                            hm_clock = 2 * mv_no - 1
                            b_fen = pos_id_to_fen(
                                pos_id, chess.BLACK, hm_clock, mv_no
                            )
                            threefold_witness = WitnessRecord(
                                category="threefold_repetition:black_turn",
                                rule=sm.companion_rule,
                                quoted_instruction=get_rule_quote(
                                    sm.companion_rule
                                ),
                                start_fen=pos_id_to_fen(
                                    start_p, chess.WHITE, 0, 1
                                ),
                                prefix_tokens=pref_toks,
                                witness_move_number=mv_no,
                                witness_fen=b_fen,
                                witness_state_str=a1.describe(),
                                continuation_tokens=cont_toks,
                                full_line_str=" ".join(pref_toks + cont_toks),
                                notes=f"Black-to-move board repeats 3 times across states ({a1.describe()}) -> ({a2.describe()}) -> ({b2.describe()}).",
                            )

    return (
        twofold_w_seeds,
        twofold_b_seeds,
        twofold_witness,
        threefold_w_seeds,
        threefold_b_seeds,
        threefold_witness,
        cycle_witness,
    )


def _extract_cycle_witness(
    cycle_w: Set[Tuple[int, MethodState]],
    cycle_b: Set[Tuple[int, MethodState]],
    white_edges: Dict[Tuple[int, MethodState], List[WhiteEdge]],
    black_edges: Dict[Tuple[int, MethodState], List[BlackEdge]],
    parent_w: Dict[
        Tuple[int, MethodState],
        Optional[Tuple[Tuple[int, MethodState], SelectedMove, str]],
    ],
) -> WitnessRecord:
    """
    Find a concrete directed cycle inside (cycle_w, cycle_b) and construct a
    replayable witness that traverses the cycle twice (repeating the cycle
    entry board 3 times).
    """
    curr_w = sorted(cycle_w, key=lambda x: (x[0], x[1].pointer))[0]
    visited_order: List[Tuple[int, MethodState]] = []
    visited_idx: Dict[Tuple[int, MethodState], int] = {}
    edge_taken: List[Tuple[SelectedMove, str]] = []

    while curr_w not in visited_idx:
        visited_idx[curr_w] = len(visited_order)
        visited_order.append(curr_w)
        next_pair = None
        for we in white_edges.get(curr_w, []):
            if we.next_black_key is not None and we.next_black_key in cycle_b:
                b_key = we.next_black_key
                for be in black_edges.get(b_key, []):
                    if (
                        be.next_white_key is not None
                        and be.next_white_key in cycle_w
                    ):
                        next_pair = (we.sm, be.move_uci, be.next_white_key)
                        break
            if next_pair is not None:
                break
        if next_pair is None:
            break
        sm, b_uci, nw = next_pair
        edge_taken.append((sm, b_uci))
        curr_w = nw

    loop_start_idx = visited_idx.get(curr_w, 0)
    loop_w_node = visited_order[loop_start_idx]
    loop_edges = edge_taken[loop_start_idx:]

    _, _, mv_no = _reconstruct_prefix_to_w(loop_w_node, parent_w)
    step_list: List[Tuple[str, str]] = []
    # Traverse the cycle twice so loop_w_node's board occurs 3 times
    for _ in range(2):
        for sm, b_uci in loop_edges:
            step_list.append(("W", f"{sm.move.uci()}:{sm.rule}"))
            step_list.append(("B", b_uci))
    cont_toks = _format_path_between_states(mv_no, "W", step_list)
    first_rule = loop_edges[0][0].companion_rule if loop_edges else loop_w_node[1].pointer
    return _build_white_node_witness(
        category="non_terminating_cycle_and_threefold_repetition",
        rule=first_rule,
        w_key=loop_w_node,
        parent_w=parent_w,
        continuation_tokens=cont_toks,
        notes=f"Directed state cycle of length {len(loop_edges)} full moves; traversing twice repeats the board 3 times.",
    )


# ---------------------------------------------------------------------------
# Output Writers with Atomic Staging & Witness Formatting
# ---------------------------------------------------------------------------

def _atomic_write_text(final_path: str, content: str) -> None:
    tmp_path = final_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, final_path)


def _format_witness_block(title: str, w: WitnessRecord) -> List[str]:
    prefix_desc = (
        "`(none — witness occurs at starting position, move 1)`"
        if not w.prefix_tokens
        else f"`{' '.join(w.prefix_tokens)}`"
    )
    lines = [
        f"#### {title}",
        f"- **Starting FEN (move 1, `pointer=START`):** `{w.start_fen}`",
        f"- **Reachable prefix to witness state:** {prefix_desc}",
        f"- **Witness state FEN (move {w.witness_move_number}):** `{w.witness_fen}`",
        f"- **Remembered state at witness:** `{w.witness_state_str}`",
        f"- **Rule:** `{w.rule}`",
        f"- **Quoted instruction:** > {w.quoted_instruction}",
        f"- **Replayable line from start:** `{w.full_line_str}`",
    ]
    if w.notes:
        lines.append(f"- **Notes:** {w.notes}")
    lines.append("")
    return lines


def write_outputs(
    result: AnalysisResult,
    output_dir: str = WORK_DIR,
    repro_command: str = "python3 /work/run_enumeration_v2.py --full",
) -> None:
    """
    Write measurement.md, per-start.tsv, and reached.tsv into output_dir.
    If result.complete is False, writes partial files and marks measurement.md
    as incomplete with empty Maximum L(s) and Mean L(s).
    """
    os.makedirs(output_dir, exist_ok=True)
    suffix = "" if result.complete else ".partial"

    # 1. Write per-start.tsv (only finalized if complete)
    per_start_path = os.path.join(output_dir, f"per-start.tsv{suffix}")
    per_start_lines: List[str] = []
    for pos_id, fen in result.enum_stats.starts:
        l_val = result.start_l_values.get(pos_id)
        l_str = str(l_val) if (result.complete and l_val is not None) else "-"
        moves_uci = result.start_moves_uci.get(pos_id, [])
        per_start_lines.append(f"{fen}\t{l_str}\t{' '.join(moves_uci)}\n")
    _atomic_write_text(per_start_path, "".join(per_start_lines))

    # 2. Write reached.tsv (Concern 5: includes reached boards even with empty move sets)
    reached_path = os.path.join(output_dir, f"reached.tsv{suffix}")
    reached_fens_and_pos = sorted(
        (pos_id_to_fen(pid, chess.WHITE, 0, 1), pid)
        for pid in result.reached_white_boards
    )
    reached_lines: List[str] = []
    for fen, pid in reached_fens_and_pos:
        pairs = result.reached_board_moves.get(pid, set())
        tokens = sorted(f"{m_uci}:{rule}" for m_uci, rule in pairs)
        reached_lines.append(f"{fen}\t{' '.join(tokens)}\n")
    _atomic_write_text(reached_path, "".join(reached_lines))

    # 3. Format measurement.md
    meas_path = os.path.join(output_dir, "measurement.md")
    st = result.enum_stats

    if not result.complete:
        max_l_cell = ""
        mean_l_cell = ""
        complete_cell = f"No ({result.incomplete_reason})"
    elif result.all_starts_max_l is not None and result.all_starts_mean_l is not None:
        max_l_cell = str(result.all_starts_max_l)
        mean_l_cell = f"{result.all_starts_mean_l:.9f}"
        complete_cell = "Yes"
    else:
        failed_cnt = result.num_starts_examined - result.successful_starts
        cohort_str = (
            f" (successful cohort n={result.successful_starts}: max={result.cohort_max_l}, mean={result.cohort_mean_l:.9f})"
            if result.cohort_max_l is not None and result.cohort_mean_l is not None
            else " (0 successful starts)"
        )
        max_l_cell = f"Undefined across all starts ({failed_cnt} failed){cohort_str}"
        mean_l_cell = f"Undefined across all starts ({failed_cnt} failed){cohort_str}"
        complete_cell = "Yes"

    # Failure summary
    non_empty_fails = {
        k: v for k, v in result.failure_affected_starts.items() if v
    }
    if not non_empty_fails:
        fail_summary = "None (0 affected starts)"
    else:
        parts = [
            f"{k}: {len(v)} affected start(s)"
            for k, v in sorted(non_empty_fails.items())
        ]
        fail_summary = "; ".join(parts)

    # Gap summary
    if not result.gap_states_by_rule:
        gap_summary = "None (0 instruction-gap results, 0 affected starts)"
    else:
        g_parts = [
            f"Rule {r}: {len(items)} state(s), {len(result.gap_affected_starts_by_rule.get(r, set()))} affected start(s)"
            for r, items in sorted(result.gap_states_by_rule.items())
        ]
        gap_summary = "; ".join(g_parts)

    # One-move summary
    if not result.one_move_states_by_rule:
        one_move_summary = "None (0 rules marked with (*) gave 0 or >1 moves)"
    else:
        om_parts = [
            f"Rule {r}: {len(items)} state(s), {len(result.one_move_affected_starts_by_rule.get(r, set()))} affected start(s)"
            for r, items in sorted(result.one_move_states_by_rule.items())
        ]
        one_move_summary = "; ".join(om_parts)

    # Continuation endings summary (Concern 4: checkmate and stalemate kept distinct)
    cont_parts: List[str] = []
    total_cont_cm_states = sum(
        len(v) for v in result.cont_checkmates_by_rule.values()
    )
    total_cont_sm_states = sum(
        len(v) for v in result.cont_stalemates_by_rule.values()
    )
    for r, items in sorted(result.cont_checkmates_by_rule.items()):
        aff = len(result.cont_checkmates_affected_starts_by_rule.get(r, set()))
        cont_parts.append(
            f"Rule {r} (checkmate): {len(items)} state(s), {aff} affected start(s)"
        )
    for r, items in sorted(result.cont_stalemates_by_rule.items()):
        aff = len(result.cont_stalemates_affected_starts_by_rule.get(r, set()))
        cont_parts.append(
            f"Rule {r} (stalemate): {len(items)} state(s), {aff} affected start(s)"
        )
    if not cont_parts:
        cont_summary = "None (0 checkmates, 0 stalemates)"
    else:
        cont_summary = (
            f"{total_cont_cm_states} checkmate state(s), {total_cont_sm_states} stalemate state(s) ("
            + "; ".join(cont_parts)
            + ")"
        )

    threefold_str = (
        f"Yes ({len(result.threefold_affected_starts)} affected start(s); twofold repetition: {len(result.twofold_affected_starts)} start(s))"
        if result.has_threefold
        else f"No (0 starts with threefold repetition; {len(result.twofold_affected_starts)} start(s) with twofold repetition)"
    )

    strict_mean_str = (
        f"{result.strict_continuation_cohort_mean_l:.9f}"
        if result.strict_continuation_cohort_mean_l is not None
        else "Undefined"
    )

    md_lines: List[str] = [
        "# Exhaustive Measurement of the KRK Half-Board Method",
        "",
        "## Summary Table",
        "",
        "| Indicator | Result |",
        "| --- | --- |",
        f"| Legal starting positions examined | {result.num_starts_examined} |",
        f"| Starts that mate under every choice and reply | {result.successful_starts} |",
        f"| Maximum L(s) | {max_l_cell} |",
        f"| Mean L(s), each start weighted once, to nine decimals | {mean_l_cell} |",
        f"| States reached (board together with remembered state) | {result.num_white_states} White-to-move states ({result.num_white_states + result.num_black_states} including {result.num_black_states} Black-to-move states; {len(result.reached_white_boards)} distinct White boards) |",
        f"| Failure types and number of affected starts | {fail_summary} |",
        f"| Instruction-gap results, rules and affected starts | {gap_summary} |",
        f"| Rules marked as one-move rules that gave no move or several | {one_move_summary} |",
        f"| Moves that end the game under a rule whose text requires a Black reply and a continuation | {cont_summary} |",
        f"| Threefold repetition possible? | {threefold_str} |",
        f"| Exhaustive run complete? | {complete_cell} |",
        "",
        "### Cohort Breakdown: Chess Mating Success vs. Strict Continuation-Text Compliance",
        f"- **All-starts cohort (`n = {result.num_starts_examined}`):** `{result.successful_starts}` starts mate within 50 White moves under every choice and reply (`max L(s) = {result.all_starts_max_l if result.all_starts_max_l is not None else 'Undefined'}`, `mean L(s) = {f'{result.all_starts_mean_l:.9f}' if result.all_starts_mean_l is not None else 'Undefined'}`).",
        f"- **Successful-mating cohort (`n = {result.successful_starts}`):** `max L(s) = {result.cohort_max_l if result.cohort_max_l is not None else 'Undefined'}`, `mean L(s) = {f'{result.cohort_mean_l:.9f}' if result.cohort_mean_l is not None else 'Undefined'}`.",
        f"- **Strict continuation-text compliance cohort (`n = {result.strict_continuation_successful_starts}`, excluding starts that can reach a move ending the game under a rule whose text requires a Black reply and a continuation):** `max L(s) = {result.strict_continuation_cohort_max_l if result.strict_continuation_cohort_max_l is not None else 'Undefined'}`, `mean L(s) = {strict_mean_str}`.",
        "",
        "## Derivation of Starting Position Count (Derived Dynamically from Enumeration)",
        "",
        f"- Total ordered triples of distinct squares `(wk, wr, bk)` on a `{st.total_squares}`-square board: `{st.total_distinct_triples}`.",
        "- Subtract positions with adjacent kings (`chebyshev_distance(wk, bk) == 1`):",
        f"  - `{st.bk_corner_squares}` corner squares for `bk` yield `{st.adj_king_pairs_corner}` adjacent `(bk, wk)` pairs.",
        f"  - `{st.bk_edge_non_corner_squares}` non-corner edge squares for `bk` yield `{st.adj_king_pairs_edge}` adjacent `(bk, wk)` pairs.",
        f"  - `{st.bk_interior_squares}` interior squares for `bk` yield `{st.adj_king_pairs_interior}` adjacent `(bk, wk)` pairs.",
        f"  - Total adjacent king pairs = `{st.adj_king_pairs_corner} + {st.adj_king_pairs_edge} + {st.adj_king_pairs_interior} = {st.adj_king_pairs_total}`, removing `{st.excluded_adjacent_kings}` triples and leaving `{st.non_adjacent_triples}` non-adjacent triples.",
        f"- Subtract positions with non-adjacent kings where Black's king is already in check from White's rook: `{st.excluded_black_in_check}` triples.",
        f"- **Total legal KRK starting positions with White to move and half-move clock zero:** `{st.non_adjacent_triples} - {st.excluded_black_in_check} = {st.legal_starts_count}` (examined in this run: `{result.num_starts_examined}`).",
        "",
        "## Witnesses",
        "",
        "### 1. Failures, Instruction Gaps, One-Move Rule Violations, and Repetitions",
    ]

    if not result.failure_witnesses and not result.gap_witnesses_by_rule and not result.one_move_witnesses_by_rule and not result.twofold_witness:
        md_lines.extend(
            [
                "- **Failures:** None (0 affected starts).",
                "- **Instruction gaps:** None (0 states, 0 affected starts).",
                "- **One-move `(*)` rule violations:** None (0 states, 0 affected starts).",
                "- **Board repetitions (twofold or threefold on either turn):** None (0 states, 0 affected starts).",
                "",
            ]
        )
    else:
        for f_type, w_rec in sorted(result.failure_witnesses.items()):
            aff_cnt = len(result.failure_affected_starts.get(f_type, set()))
            md_lines.extend(
                _format_witness_block(
                    f"Failure Witness: `{f_type}` ({aff_cnt} affected start(s))",
                    w_rec,
                )
            )
        for r_name, w_rec in sorted(result.gap_witnesses_by_rule.items()):
            st_cnt = len(result.gap_states_by_rule[r_name])
            aff_cnt = len(result.gap_affected_starts_by_rule.get(r_name, set()))
            md_lines.extend(
                _format_witness_block(
                    f"Instruction-Gap Witness for Rule `{r_name}` ({st_cnt} state(s), {aff_cnt} affected start(s))",
                    w_rec,
                )
            )
        for crule, w_rec in sorted(result.one_move_witnesses_by_rule.items()):
            st_cnt = len(result.one_move_states_by_rule[crule])
            aff_cnt = len(
                result.one_move_affected_starts_by_rule.get(crule, set())
            )
            md_lines.extend(
                _format_witness_block(
                    f"One-Move `(*)` Violation Witness for Rule `{crule}` ({st_cnt} state(s), {aff_cnt} affected start(s))",
                    w_rec,
                )
            )
        if result.twofold_witness is not None:
            md_lines.extend(
                _format_witness_block(
                    f"Twofold Repetition Witness ({len(result.twofold_affected_starts)} affected start(s))",
                    result.twofold_witness,
                )
            )

    md_lines.append(
        "### 2. Moves Ending the Game Under a Rule Requiring a Black Reply and Continuation"
    )
    if (
        not result.cont_checkmate_witnesses_by_rule
        and not result.cont_stalemate_witnesses_by_rule
    ):
        md_lines.extend(["- None (0 occurrences).", ""])
    else:
        for r_name, w_rec in sorted(
            result.cont_checkmate_witnesses_by_rule.items()
        ):
            st_cnt = len(result.cont_checkmates_by_rule[r_name])
            aff_cnt = len(
                result.cont_checkmates_affected_starts_by_rule.get(
                    r_name, set()
                )
            )
            md_lines.extend(
                _format_witness_block(
                    f"Continuation-Rule Checkmate Witness for Rule `{r_name}` ({st_cnt} state(s), {aff_cnt} affected start(s))",
                    w_rec,
                )
            )
        for r_name, w_rec in sorted(
            result.cont_stalemate_witnesses_by_rule.items()
        ):
            st_cnt = len(result.cont_stalemates_by_rule[r_name])
            aff_cnt = len(
                result.cont_stalemates_affected_starts_by_rule.get(
                    r_name, set()
                )
            )
            md_lines.extend(
                _format_witness_block(
                    f"Continuation-Rule Stalemate Witness for Rule `{r_name}` ({st_cnt} state(s), {aff_cnt} affected start(s))",
                    w_rec,
                )
            )

    md_lines.append("### 3. Longest Permitted Mating Line Witness")
    if result.longest_witness is not None and result.complete:
        md_lines.extend(
            _format_witness_block(
                f"Longest Permitted Mating Line (`L(s) = {result.cohort_max_l}` White moves)",
                result.longest_witness,
            )
        )
    else:
        md_lines.extend(["- Not available (run incomplete or 0 successful starts).", ""])

    md_lines.extend(
        [
            "## Reproduction Commands",
            "",
            "```bash",
            repro_command,
            "python3 /work/test_verification_controls.py",
            "python3 /work/verify_examples_and_companion.py",
            "```",
            "",
        ]
    )

    _atomic_write_text(meas_path, "\n".join(md_lines))


# ---------------------------------------------------------------------------
# CLI Entrypoint with Progress Checkpointing & Signal Handling
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audited KRK half-board verification and enumeration runner (v2)."
    )
    parser.add_argument(
        "--smoke-limit",
        type=int,
        default=0,
        help="Run a bounded verification on N starting positions and exit.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run full exhaustive enumeration and write measurement.md, per-start.tsv, and reached.tsv.",
    )
    parser.add_argument(
        "--max-white-moves",
        type=int,
        default=50,
        help="Maximum White moves allowed from a zero-clock start (default: 50).",
    )
    parser.add_argument(
        "--max-states",
        type=int,
        default=None,
        help="Optional cap on explored White states (for testing incomplete-run handling).",
    )
    parser.add_argument(
        "--time-limit-sec",
        type=float,
        default=None,
        help="Optional wall-clock timeout in seconds.",
    )
    parser.add_argument(
        "--no-dag-pruning",
        action="store_true",
        help="Disable DAG-invariant pruning during repetition checks (unpruned BFS reference).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=WORK_DIR,
        help="Directory for output files (default: /work).",
    )
    parser.add_argument(
        "--write-outputs-on-smoke",
        action="store_true",
        help="Also write measurement.md, per-start.tsv, and reached.tsv into --output-dir on --smoke-limit.",
    )
    args = parser.parse_args()

    if args.smoke_limit <= 0 and not args.full:
        parser.print_help()
        return 0

    progress_path = os.path.join(args.output_dir, "enumeration-progress.json")

    def record_progress(phase: str, details: Dict) -> None:
        payload = {
            "phase": phase,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            **details,
        }
        print(f"[{payload['timestamp']}] {phase}: {details}", flush=True)
        try:
            os.makedirs(args.output_dir, exist_ok=True)
            _atomic_write_text(progress_path, json.dumps(payload, indent=2) + "\n")
        except OSError:
            pass

    limit = args.smoke_limit if args.smoke_limit > 0 else None
    res = run_analysis(
        smoke_limit=limit,
        max_white_moves=args.max_white_moves,
        max_states=args.max_states,
        time_limit_sec=args.time_limit_sec,
        use_dag_pruning=not args.no_dag_pruning,
        progress_callback=record_progress,
    )

    if args.full or args.write_outputs_on_smoke:
        record_progress(
            "WRITING_OUTPUTS",
            {
                "complete": res.complete,
                "num_starts": res.num_starts_examined,
                "successful_starts": res.successful_starts,
            },
        )
        write_outputs(res, output_dir=args.output_dir)
        record_progress(
            "COMPLETE" if res.complete else "INCOMPLETE_SAVED",
            {
                "complete": res.complete,
                "incomplete_reason": res.incomplete_reason,
                "num_starts": res.num_starts_examined,
                "successful_starts": res.successful_starts,
                "all_starts_max_l": res.all_starts_max_l,
                "all_starts_mean_l": res.all_starts_mean_l,
            },
        )
    else:
        print(
            f"Bounded v2 check completed on {res.num_starts_examined} starts: "
            f"successful={res.successful_starts}, "
            f"cohort_max_l={res.cohort_max_l}, "
            f"gaps={len(res.gap_states_by_rule)}, "
            f"one_move_violations={len(res.one_move_states_by_rule)}, "
            f"threefold={res.has_threefold}, twofold={res.has_twofold}."
        )

    return 0 if res.complete else 2


if __name__ == "__main__":
    sys.exit(main())
