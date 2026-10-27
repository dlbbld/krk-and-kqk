#!/usr/bin/env python3
"""
Independent literal implementation of the KQK half-board method from instructions.md.

Uses standard python-chess (/work/chess, version 1.11.2) strictly for board representation,
legal move generation, check detection, and terminal position detection.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

# Ensure local read-only python-chess 1.11.2 in /work/chess is importable.
_WORK_DIR = Path(__file__).resolve().parent
if str(_WORK_DIR) not in sys.path:
    sys.path.insert(0, str(_WORK_DIR))

import chess  # type: ignore


# ---------------------------------------------------------------------------
# Constants and Finishing Squares Table ("The words" -> "Finishing squares")
# ---------------------------------------------------------------------------

CORNERS: Tuple[int, ...] = (chess.A8, chess.H8, chess.A1, chess.H1)

CORNER_NAMES: Dict[int, str] = {
    chess.A8: "a8",
    chess.H8: "h8",
    chess.A1: "a1",
    chess.H1: "h1",
}
NAME_TO_CORNER: Dict[str, int] = {v: k for k, v in CORNER_NAMES.items()}

# Table from instructions.md lines 83-92:
# | Corner | Cage lock square | Support mating square | Mating square |
FINISHING_TABLE: List[Dict[str, int]] = [
    {"corner": chess.A8, "lock": chess.D7, "support": chess.B6, "mate": chess.B7},
    {"corner": chess.A8, "lock": chess.B5, "support": chess.C7, "mate": chess.B7},
    {"corner": chess.H8, "lock": chess.E7, "support": chess.G6, "mate": chess.G7},
    {"corner": chess.H8, "lock": chess.G5, "support": chess.F7, "mate": chess.G7},
    {"corner": chess.A1, "lock": chess.D2, "support": chess.B3, "mate": chess.B2},
    {"corner": chess.A1, "lock": chess.B4, "support": chess.C2, "mate": chess.B2},
    {"corner": chess.H1, "lock": chess.E2, "support": chess.G3, "mate": chess.G2},
    {"corner": chess.H1, "lock": chess.G4, "support": chess.F2, "mate": chess.G2},
]

LOCK_ROW_BY_SQUARE: Dict[int, Dict[str, int]] = {
    row["lock"]: row for row in FINISHING_TABLE
}

CAGE_LOCKS_BY_CORNER: Dict[int, Tuple[int, int]] = {
    chess.A8: (chess.D7, chess.B5),
    chess.H8: (chess.E7, chess.G5),
    chess.A1: (chess.D2, chess.B4),
    chess.H1: (chess.E2, chess.G4),
}

TWO_DIAGONAL_INWARD_BY_CORNER: Dict[int, int] = {
    chess.A8: chess.C6,
    chess.H8: chess.F6,
    chess.A1: chess.C3,
    chess.H1: chess.F3,
}

SINGLE_MOVE_CLAIMED_RULES = frozenset({
    "ZB1", "ZB2", "ZB3", "ZB4", "ZB6",
    "FR2", "FR3", "FR4", "FR5", "FR6",
    "FF2", "FF3", "FF4", "FF5", "FF6",
})

TERMINATION_AUTHORIZED_RULES = frozenset({
    "ZA1", "ZB6", "B1", "FR4", "FF4",
})


# ---------------------------------------------------------------------------
# Method Memory and Result Data Structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MethodMemory:
    """
    Explicit method state preserved across turns as required by instructions.md.

    - phase:
        None when starting the method (before checking Phase Zero A),
        or one of "ZA", "ZB", "Phase1", "Phase2".
    - transition:
        * "start": initial turn; check phases from ZA forward.
        * "proceed_phase2": told to "proceed to phase two" (check Phase 2 entry condition).
        * "after_B2": told "if there is a half cage, proceed to phase two. Otherwise, continue with B1."
        * "continue_rule": told to "continue with <next_rule>" without rechecking phase entry.
        * "terminal": game ended on White's move.
    - next_rule:
        Rule name when transition == "continue_rule" (e.g., "ZB3", "ZB5", "B1", "FR1", "FF1"),
        else None.
    - starting_corner:
        Square name ("a8", "h8", "a1", "h1") remembered throughout Phase Zero B, else None.
    - play_direction:
        "rank" or "file" remembered throughout Phase Two once selected, else None.
    """
    phase: Optional[str] = None
    transition: str = "start"
    next_rule: Optional[str] = None
    starting_corner: Optional[str] = None
    play_direction: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(data: Optional[Dict[str, Any]]) -> "MethodMemory":
        if not data:
            return MethodMemory()
        return MethodMemory(
            phase=data.get("phase"),
            transition=data.get("transition", "start"),
            next_rule=data.get("next_rule"),
            starting_corner=data.get("starting_corner"),
            play_direction=data.get("play_direction"),
        )


@dataclass
class RuleTrace:
    """
    Diagnostic record for a single rule checked in order.
    Distinguishes:
      - condition_holds=False ("false_condition": rule precondition does not hold)
      - condition_holds=True, legal_candidates=[] ("true_condition_no_legal_move":
        rule precondition holds or rule is unconditional, but its specified target
        move is not a legal chess move or no legal move satisfies it)
      - condition_holds=True, legal_candidates=[...] ("supplied_candidates")
    """
    rule: str
    phase: str
    play_direction: Optional[str]
    condition_holds: bool
    status: str  # "false_condition" | "true_condition_no_legal_move" | "supplied_candidates"
    specified_targets: List[str] = field(default_factory=list)
    legal_candidates: List[str] = field(default_factory=list)
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CandidateMove:
    """
    A single permitted candidate move returned by the method selector, together
    with the rule that selected it, the memory state that holds immediately after
    White plays the move (and how it resolves after any Black reply), and any
    compliance flags (e.g. continuation mismatch or (*) multi-move violation).
    """
    uci: str
    san: str
    from_square: str
    to_square: str
    phase: str
    selecting_rule: str
    claimed_single_move: bool
    memory_before: MethodMemory
    memory_after_white_move: MethodMemory
    continuation_text: str
    ends_game_immediately: bool
    is_checkmate: bool
    is_stalemate: bool
    continuation_mismatch: bool
    mismatch_reason: Optional[str] = None

    def memory_after_black_reply(self, board_after_black: chess.Board) -> MethodMemory:
        """
        Compute the resolved MethodMemory on White's next turn after Black plays
        a reply leading to `board_after_black`.
        For B2 ("Then after Black's move, if there is a half cage, proceed to phase two.
        Otherwise, continue with B1"), this resolves the conditional branch at the exact
        moment specified by the text ("after Black's move").
        """
        mem = self.memory_after_white_move
        if mem.transition == "after_B2":
            if has_half_cage(board_after_black):
                return MethodMemory(
                    phase="Phase1",
                    transition="proceed_phase2",
                    next_rule=None,
                    starting_corner=None,
                    play_direction=None,
                )
            return MethodMemory(
                phase="Phase1",
                transition="continue_rule",
                next_rule="B1",
                starting_corner=None,
                play_direction=None,
            )
        return mem

    def to_dict(self, board_after_white: Optional[chess.Board] = None) -> Dict[str, Any]:
        d = {
            "uci": self.uci,
            "san": self.san,
            "from_square": self.from_square,
            "to_square": self.to_square,
            "phase": self.phase,
            "selecting_rule": self.selecting_rule,
            "claimed_single_move": self.claimed_single_move,
            "memory_before": self.memory_before.to_dict(),
            "memory_after_white_move": self.memory_after_white_move.to_dict(),
            "continuation_text": self.continuation_text,
            "ends_game_immediately": self.ends_game_immediately,
            "is_checkmate": self.is_checkmate,
            "is_stalemate": self.is_stalemate,
            "continuation_mismatch": self.continuation_mismatch,
            "mismatch_reason": self.mismatch_reason,
        }
        if board_after_white is not None and not self.ends_game_immediately:
            replies: Dict[str, Any] = {}
            for bmv in board_after_white.legal_moves:
                b2 = board_after_white.copy()
                b2.push(bmv)
                replies[bmv.uci()] = {
                    "fen_after_black": b2.fen(),
                    "memory_for_next_white_turn": self.memory_after_black_reply(b2).to_dict(),
                }
            d["black_reply_continuations"] = replies
        return d


@dataclass
class SelectionResult:
    """
    Complete output of the selector for a position and input MethodMemory.
    """
    fen: str
    input_memory: MethodMemory
    resolved_phase: Optional[str]
    candidates: List[CandidateMove]
    rule_traces: List[RuleTrace]
    instruction_gap: bool
    gap_label: Optional[str]
    gap_details: Optional[str]
    single_move_violation: bool
    continuation_mismatch_detected: bool
    findings: List[str] = field(default_factory=list)

    def to_dict(self, include_black_replies: bool = False, board: Optional[chess.Board] = None) -> Dict[str, Any]:
        cand_dicts = []
        for c in self.candidates:
            b_after = None
            if include_black_replies and board is not None:
                b_after = board.copy()
                b_after.push(chess.Move.from_uci(c.uci))
            cand_dicts.append(c.to_dict(board_after_white=b_after))
        return {
            "fen": self.fen,
            "input_memory": self.input_memory.to_dict(),
            "resolved_phase": self.resolved_phase,
            "candidates": cand_dicts,
            "rule_traces": [rt.to_dict() for rt in self.rule_traces],
            "instruction_gap": self.instruction_gap,
            "gap_label": self.gap_label,
            "gap_details": self.gap_details,
            "single_move_violation": self.single_move_violation,
            "continuation_mismatch_detected": self.continuation_mismatch_detected,
            "findings": list(self.findings),
        }


# ---------------------------------------------------------------------------
# Definitions from "The words" (instructions.md lines 8-115)
# ---------------------------------------------------------------------------

def get_pieces(board: chess.Board) -> Tuple[int, int, int]:
    """Return (black_king_sq, white_king_sq, white_queen_sq)."""
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    qs = list(board.pieces(chess.QUEEN, chess.WHITE))
    if bk is None or wk is None or len(qs) != 1:
        raise ValueError(f"Position is not a valid KQK position: {board.fen()}")
    return bk, wk, qs[0]


def king_distance(sq1: int, sq2: int) -> int:
    """
    "King distance (Chebyshev distance). Compare the file and rank differences.
    Use the greater number; if they are equal, use that value."
    """
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return max(df, dr)


def are_in_opposition(wk: int, bk: int, play_direction: Optional[str] = None) -> bool:
    """
    "Opposition. The kings share a rank or file with one square between them.
    In rank play the kings share a file; in file play they share a rank."
    """
    df = abs(chess.square_file(wk) - chess.square_file(bk))
    dr = abs(chess.square_rank(wk) - chess.square_rank(bk))
    if play_direction == "rank":
        return df == 0 and dr == 2
    if play_direction == "file":
        return dr == 0 and df == 2
    return (df == 0 and dr == 2) or (dr == 0 and df == 2)


def is_guarded_by_our_king(sq: int, wk: int) -> bool:
    """
    "Square guarded by our king. A square next to our king, including diagonally."
    """
    return king_distance(sq, wk) == 1


def is_attacked_by_black_king(sq: int, bk: int) -> bool:
    """Square next to Black's king (including diagonally)."""
    return king_distance(sq, bk) == 1


def is_knight_move(sq1: int, sq2: int) -> bool:
    """
    "Queen knight distance. Our queen is two squares along a rank and one along
    a file from the black king, or two along a file and one along a rank. We also
    say the queen is at knight distance from Black."
    """
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def is_rank_cage(bk: int, wk: int, q: int) -> bool:
    """
    "Rank cage. When the black king is on one side of the queen's rank and our
    king is on the other, the ranks on the black king's side form a rank cage."
    """
    rb, rw, rq = chess.square_rank(bk), chess.square_rank(wk), chess.square_rank(q)
    return (rb > rq > rw) or (rw > rq > rb)


def is_file_cage(bk: int, wk: int, q: int) -> bool:
    """
    "File cage. When the black king is on one side of the queen's file and our
    king is on the other, the files on the black king's side form a file cage."
    """
    fb, fw, fq = chess.square_file(bk), chess.square_file(wk), chess.square_file(q)
    return (fb > fq > fw) or (fw > fq > fb)


def has_rank_cage(board: chess.Board) -> bool:
    bk, wk, q = get_pieces(board)
    return is_rank_cage(bk, wk, q)


def has_file_cage(board: chess.Board) -> bool:
    bk, wk, q = get_pieces(board)
    return is_file_cage(bk, wk, q)


def has_half_cage(board: chess.Board) -> bool:
    """
    "Half cage. A rank cage or a file cage."
    """
    bk, wk, q = get_pieces(board)
    return is_rank_cage(bk, wk, q) or is_file_cage(bk, wk, q)


def rank_cage_depth(bk: int, q: int) -> int:
    """
    "Depth. For a rank cage, the number of ranks on the black king's side, not
    counting the queen's rank."
    """
    rb, rq = chess.square_rank(bk), chess.square_rank(q)
    if rb > rq:
        return 7 - rq
    if rb < rq:
        return rq
    raise ValueError("Black king is on the queen's rank; rank cage depth undefined.")


def file_cage_depth(bk: int, q: int) -> int:
    """
    "For a file cage, the number of files on the black king's side, not counting
    the queen's file."
    """
    fb, fq = chess.square_file(bk), chess.square_file(q)
    if fb > fq:
        return 7 - fq
    if fb < fq:
        return fq
    raise ValueError("Black king is on the queen's file; file cage depth undefined.")


def is_in_rectangle(sq: int, corner1: int, corner2: int) -> bool:
    """
    Return True iff `sq` lies in the rectangular block whose opposite corners
    are `corner1` and `corner2`, including both boundaries.
    """
    f1, r1 = chess.square_file(corner1), chess.square_rank(corner1)
    f2, r2 = chess.square_file(corner2), chess.square_rank(corner2)
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return min(f1, f2) <= f <= max(f1, f2) and min(r1, r2) <= r <= max(r1, r2)


def is_queen_quarter_cage(bk: int, wk: int, q: int, corner: int) -> bool:
    """
    "Queen quarter cage. Consider the rectangular blocks of board squares whose
    opposite corners are the queen's square and a board corner, including both. We
    call such a block a queen quarter cage when Black's king occupies a square of
    the block that is not on the queen's rank or file, our king is outside the whole
    block, and the queen is not a knight's move from the block's corner. The block's
    board corner is the queen quarter cage's corner."
    """
    if corner not in CORNERS:
        return False
    if not is_in_rectangle(bk, q, corner):
        return False
    if chess.square_file(bk) == chess.square_file(q) or chess.square_rank(bk) == chess.square_rank(q):
        return False
    if is_in_rectangle(wk, q, corner):
        return False
    if is_knight_move(q, corner):
        return False
    return True


def is_final_cage(bk: int, wk: int, q: int, corner: int) -> bool:
    """
    "Final cage. A queen quarter cage with our queen on a cage lock square of
    its corner."
    """
    if corner not in CORNERS:
        return False
    if q not in CAGE_LOCKS_BY_CORNER[corner]:
        return False
    return is_queen_quarter_cage(bk, wk, q, corner)


def get_empty_edge_lines(bk: int, wk: int) -> List[Tuple[str, int]]:
    """
    "Empty edge line. One of the four outer lines - rank 1, rank 8, the a-file
    or the h-file - with neither king standing on it."
    Returns list of ("rank"|"file", index 0 or 7).
    """
    lines: List[Tuple[str, int]] = []
    for r in (0, 7):
        if chess.square_rank(bk) != r and chess.square_rank(wk) != r:
            lines.append(("rank", r))
    for f in (0, 7):
        if chess.square_file(bk) != f and chess.square_file(wk) != f:
            lines.append(("file", f))
    return lines


def is_square_on_empty_edge_line(sq: int, bk: int, wk: int) -> bool:
    """
    Return True iff `sq` lies on at least one empty edge line.
    """
    for kind, idx in get_empty_edge_lines(bk, wk):
        if kind == "rank" and chess.square_rank(sq) == idx:
            return True
        if kind == "file" and chess.square_file(sq) == idx:
            return True
    return False


def get_king_approach_square(bk: int, wk: int, q: int, play_direction: str) -> Optional[int]:
    """
    "King approach square. For rank play: defined only when Black is on the
    rank immediately next to the queen's rank. It lies on the rank
    immediately next to the queen's rank on our king's side, a knight's move from
    the black king, towards file h if Black is on files a-d, or towards file a if
    Black is on files e-h.

    For file play: defined only when Black is on the file immediately next to the
    queen's file. It lies on the file immediately next to the queen's file
    on our king's side, a knight's move from the black king, towards rank 8 if
    Black is on ranks 1-4, or towards rank 1 if Black is on ranks 5-8."
    """
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fq, rq = chess.square_file(q), chess.square_rank(q)

    if play_direction == "rank":
        if abs(rb - rq) != 1:
            return None
        # Rank immediately next to the queen's rank on our king's side:
        # Since it is a knight's move from the black king (which is at |rb - rq| == 1),
        # the rank difference from Black's king to the king approach square is 2,
        # placing it at rq - (rb - rq). We also check that our king is on that side of rq.
        if rw == rq:
            return None
        wk_side_step = 1 if rw > rq else -1
        target_rank = rq + wk_side_step
        if abs(target_rank - rb) != 2 or not (0 <= target_rank <= 7):
            return None
        target_file = (fb + 1) if fb <= 3 else (fb - 1)
        return chess.square(target_file, target_rank)

    if play_direction == "file":
        if abs(fb - fq) != 1:
            return None
        if fw == fq:
            return None
        wk_side_step = 1 if fw > fq else -1
        target_file = fq + wk_side_step
        if abs(target_file - fb) != 2 or not (0 <= target_file <= 7):
            return None
        target_rank = (rb + 1) if rb <= 3 else (rb - 1)
        return chess.square(target_file, target_rank)

    raise ValueError(f"Unknown play_direction: {play_direction}")


def step_king_towards_square(wk: int, target: int) -> Optional[int]:
    """
    "Moving our king towards a square. Step towards it along the shared rank or
    file. If neither is shared, step diagonally, reducing both coordinate
    differences."
    """
    if wk == target:
        return None
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    ft, rt = chess.square_file(target), chess.square_rank(target)
    df = 0 if fw == ft else (1 if ft > fw else -1)
    dr = 0 if rw == rt else (1 if rt > rw else -1)
    return chess.square(fw + df, rw + dr)


# ---------------------------------------------------------------------------
# Helper to Build CandidateMove and Check Continuation Compliance
# ---------------------------------------------------------------------------

def build_candidate_move(
    board: chess.Board,
    move: chess.Move,
    phase: str,
    selecting_rule: str,
    memory_before: MethodMemory,
    memory_after_If_continuing: MethodMemory,
    continuation_text: str,
    explicitly_authorizes_mate_here: bool,
) -> CandidateMove:
    """
    Construct a CandidateMove and check whether the move ends the game immediately
    (checkmate or stalemate) vs. what the rule's continuation authorizes.
    """
    san = board.san(move)
    b_after = board.copy()
    b_after.push(move)
    is_mate = b_after.is_checkmate()
    is_stale = b_after.is_stalemate()
    is_other_over = b_after.is_game_over() and not (is_mate or is_stale)
    ends_now = is_mate or is_stale or is_other_over

    mismatch = False
    mismatch_reason: Optional[str] = None
    if ends_now:
        if is_mate and explicitly_authorizes_mate_here:
            mismatch = False
        else:
            mismatch = True
            outcome_str = "checkmate" if is_mate else ("stalemate" if is_stale else "game over")
            mismatch_reason = (
                f"Rule {selecting_rule} specifies continuation '{continuation_text}', "
                f"but White's move {move.uci()} ({san}) immediately ends the game by {outcome_str} "
                f"without explicit termination authorization at this point."
            )

    final_mem = (
        MethodMemory(
            phase=phase,
            transition="terminal",
            next_rule=None,
            starting_corner=memory_after_If_continuing.starting_corner,
            play_direction=memory_after_If_continuing.play_direction,
        )
        if ends_now and not mismatch
        else memory_after_If_continuing
    )

    return CandidateMove(
        uci=move.uci(),
        san=san,
        from_square=chess.square_name(move.from_square),
        to_square=chess.square_name(move.to_square),
        phase=phase,
        selecting_rule=selecting_rule,
        claimed_single_move=(selecting_rule in SINGLE_MOVE_CLAIMED_RULES),
        memory_before=memory_before,
        memory_after_white_move=final_mem,
        continuation_text=continuation_text,
        ends_game_immediately=ends_now,
        is_checkmate=is_mate,
        is_stalemate=is_stale,
        continuation_mismatch=mismatch,
        mismatch_reason=mismatch_reason,
    )


# ---------------------------------------------------------------------------
# Phase Zero A: Corner Opposition (ZA1)
# ---------------------------------------------------------------------------

def check_enter_phase_za(board: chess.Board) -> bool:
    """
    "Enter if: Black's king is in a corner and the kings are in opposition."
    """
    bk, wk, _ = get_pieces(board)
    return (bk in CORNERS) and are_in_opposition(wk, bk, play_direction=None)


def evaluate_phase_za(
    board: chess.Board,
    memory_before: MethodMemory,
    start_rule: str = "ZA1",
) -> Tuple[List[CandidateMove], List[RuleTrace]]:
    traces: List[RuleTrace] = []
    candidates: List[CandidateMove] = []

    if start_rule != "ZA1":
        return candidates, traces

    # ZA1 Corner opposition mate: "Play any mate in one."
    mate_moves: List[chess.Move] = []
    for mv in board.legal_moves:
        b2 = board.copy()
        b2.push(mv)
        if b2.is_checkmate():
            mate_moves.append(mv)

    if mate_moves:
        traces.append(
            RuleTrace(
                rule="ZA1",
                phase="ZA",
                play_direction=None,
                condition_holds=True,
                status="supplied_candidates",
                specified_targets=[chess.square_name(m.to_square) for m in mate_moves],
                legal_candidates=[m.uci() for m in mate_moves],
                notes="Play any mate in one.",
            )
        )
        mem_after = MethodMemory(phase="ZA", transition="terminal")
        for mv in mate_moves:
            candidates.append(
                build_candidate_move(
                    board=board,
                    move=mv,
                    phase="ZA",
                    selecting_rule="ZA1",
                    memory_before=memory_before,
                    memory_after_If_continuing=mem_after,
                    continuation_text="Play any mate in one. (Exit state: mate.)",
                    explicitly_authorizes_mate_here=True,
                )
            )
    else:
        traces.append(
            RuleTrace(
                rule="ZA1",
                phase="ZA",
                play_direction=None,
                condition_holds=True,
                status="true_condition_no_legal_move",
                specified_targets=[],
                legal_candidates=[],
                notes="ZA1 requires playing any mate in one, but no legal mate in one exists.",
            )
        )

    return candidates, traces


# ---------------------------------------------------------------------------
# Phase Zero B: Corner Finish (ZB1 - ZB6)
# ---------------------------------------------------------------------------

def check_enter_phase_zb(board: chess.Board) -> bool:
    """
    "Enter if: Black's king is in a corner and our queen is at knight
    distance from Black."
    """
    bk, _, q = get_pieces(board)
    return (bk in CORNERS) and is_knight_move(q, bk)


def evaluate_phase_zb(
    board: chess.Board,
    memory_before: MethodMemory,
    start_rule: str = "ZB1",
) -> Tuple[List[CandidateMove], List[RuleTrace]]:
    traces: List[RuleTrace] = []
    candidates: List[CandidateMove] = []
    bk, wk, q = get_pieces(board)

    if not memory_before.starting_corner or memory_before.starting_corner not in NAME_TO_CORNER:
        traces.append(
            RuleTrace(
                rule=start_rule,
                phase="ZB",
                play_direction=None,
                condition_holds=True,
                status="true_condition_no_legal_move",
                notes="Phase Zero B requires remembered Black's starting corner, which is missing.",
            )
        )
        return candidates, traces

    corner_sq = NAME_TO_CORNER[memory_before.starting_corner]
    corner_name = memory_before.starting_corner
    order = ["ZB1", "ZB2", "ZB3", "ZB4", "ZB5", "ZB6"]
    if start_rule not in order:
        return candidates, traces

    for rule in order[order.index(start_rule):]:
        if rule in ("ZB1", "ZB3"):
            # "If the queen can move to a cage lock square for Black's starting corner,
            # creating the final cage, do so - Then after any Black move, continue with ZB5."
            lock_squares = CAGE_LOCKS_BY_CORNER[corner_sq]
            spec_targets = [chess.square_name(sq) for sq in lock_squares]
            valid_moves: List[chess.Move] = []
            for lock_sq in lock_squares:
                mv = chess.Move(q, lock_sq)
                if mv in board.legal_moves and is_final_cage(bk, wk, lock_sq, corner_sq):
                    valid_moves.append(mv)
            if valid_moves:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=spec_targets,
                        legal_candidates=[m.uci() for m in valid_moves],
                        notes=f"Queen moves to cage lock square for {corner_name} creating final cage.",
                    )
                )
                mem_after = MethodMemory(
                    phase="ZB",
                    transition="continue_rule",
                    next_rule="ZB5",
                    starting_corner=corner_name,
                    play_direction=None,
                )
                for mv in valid_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="ZB",
                            selecting_rule=rule,
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text="Then after any Black move, continue with ZB5.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="ZB",
                        play_direction=None,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=spec_targets,
                        legal_candidates=[],
                        notes=f"Queen cannot move to a cage lock square for {corner_name} creating the final cage.",
                    )
                )

        elif rule == "ZB2":
            # "* Move the queen to the square two diagonal steps inward from Black's starting corner -
            # Then after any Black move, continue with ZB3."
            target_sq = TWO_DIAGONAL_INWARD_BY_CORNER[corner_sq]
            mv = chess.Move(q, target_sq)
            if mv in board.legal_moves:
                traces.append(
                    RuleTrace(
                        rule="ZB2",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(target_sq)],
                        legal_candidates=[mv.uci()],
                        notes=f"Move queen two diagonal steps inward from {corner_name}.",
                    )
                )
                mem_after = MethodMemory(
                    phase="ZB",
                    transition="continue_rule",
                    next_rule="ZB3",
                    starting_corner=corner_name,
                    play_direction=None,
                )
                candidates.append(
                    build_candidate_move(
                        board=board,
                        move=mv,
                        phase="ZB",
                        selecting_rule="ZB2",
                        memory_before=memory_before,
                        memory_after_If_continuing=mem_after,
                        continuation_text="Then after any Black move, continue with ZB3.",
                        explicitly_authorizes_mate_here=False,
                    )
                )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="ZB2",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(target_sq)],
                        legal_candidates=[],
                        notes=f"Unconditional rule ZB2 target {chess.square_name(target_sq)} is not a legal queen move.",
                    )
                )

        elif rule == "ZB4":
            # "* Move our king one square along its file towards the queen's rank,
            # or along its rank towards the queen's file - Then after any Black move, continue with ZB3."
            fw, rw = chess.square_file(wk), chess.square_rank(wk)
            fq, rq = chess.square_file(q), chess.square_rank(q)
            spec_targets: List[str] = []
            valid_moves: List[chess.Move] = []
            if rw != rq:
                t_sq = chess.square(fw, rw + (1 if rq > rw else -1))
                spec_targets.append(chess.square_name(t_sq))
                mv = chess.Move(wk, t_sq)
                if mv in board.legal_moves:
                    valid_moves.append(mv)
            if fw != fq:
                t_sq = chess.square(fw + (1 if fq > fw else -1), rw)
                spec_targets.append(chess.square_name(t_sq))
                mv = chess.Move(wk, t_sq)
                if mv in board.legal_moves:
                    valid_moves.append(mv)

            if valid_moves:
                traces.append(
                    RuleTrace(
                        rule="ZB4",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=spec_targets,
                        legal_candidates=[m.uci() for m in valid_moves],
                        notes="Move king one square along its file towards queen's rank or along its rank towards queen's file.",
                    )
                )
                mem_after = MethodMemory(
                    phase="ZB",
                    transition="continue_rule",
                    next_rule="ZB3",
                    starting_corner=corner_name,
                    play_direction=None,
                )
                for mv in valid_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="ZB",
                            selecting_rule="ZB4",
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text="Then after any Black move, continue with ZB3.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="ZB4",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=spec_targets,
                        legal_candidates=[],
                        notes="Unconditional rule ZB4 has no legal king move among specified targets.",
                    )
                )

        elif rule == "ZB5":
            # "The queen quarter cage here is the final cage.
            # Use the support mating square and mating square from the table row matching
            # the cage lock square our queen stands on.
            # ZB5 Reach the support mating square. If our king is not on the support
            # mating square, move it to an available square outside the queen quarter cage with the
            # smallest king distance to the support mating square - Then after any
            # Black move, continue with ZB5."
            row = LOCK_ROW_BY_SQUARE.get(q)
            if row is None or not is_final_cage(bk, wk, q, row["corner"]):
                traces.append(
                    RuleTrace(
                        rule="ZB5",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[],
                        legal_candidates=[],
                        notes="ZB5 reached, but queen does not stand on a cage lock square of a valid final cage.",
                    )
                )
                continue

            supp_sq = row["support"]
            cage_corner = row["corner"]
            if wk == supp_sq:
                traces.append(
                    RuleTrace(
                        rule="ZB5",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[chess.square_name(supp_sq)],
                        legal_candidates=[],
                        notes=f"Our king is already on the support mating square {chess.square_name(supp_sq)}.",
                    )
                )
                continue

            avail: List[Tuple[int, chess.Move]] = []
            for mv in board.legal_moves:
                if mv.from_square != wk:
                    continue
                if not is_in_rectangle(mv.to_square, q, cage_corner):
                    avail.append((king_distance(mv.to_square, supp_sq), mv))

            if avail:
                min_dist = min(d for d, _ in avail)
                best_moves = [m for d, m in avail if d == min_dist]
                traces.append(
                    RuleTrace(
                        rule="ZB5",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(m.to_square) for m in best_moves],
                        legal_candidates=[m.uci() for m in best_moves],
                        notes=f"Move king outside final cage minimizing distance ({min_dist}) to {chess.square_name(supp_sq)}.",
                    )
                )
                mem_after = MethodMemory(
                    phase="ZB",
                    transition="continue_rule",
                    next_rule="ZB5",
                    starting_corner=corner_name,
                    play_direction=None,
                )
                for mv in best_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="ZB",
                            selecting_rule="ZB5",
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text="Then after any Black move, continue with ZB5.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="ZB5",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(supp_sq)],
                        legal_candidates=[],
                        notes="Our king is not on the support mating square, but no available square outside the final cage exists.",
                    )
                )

        elif rule == "ZB6":
            # "ZB6 Mate. * Move the queen to the mating square. This is mate."
            row = LOCK_ROW_BY_SQUARE.get(q)
            if row is None:
                traces.append(
                    RuleTrace(
                        rule="ZB6",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[],
                        legal_candidates=[],
                        notes="ZB6 reached, but queen is not on a table cage lock square.",
                    )
                )
                continue
            mate_sq = row["mate"]
            mv = chess.Move(q, mate_sq)
            if mv in board.legal_moves:
                traces.append(
                    RuleTrace(
                        rule="ZB6",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(mate_sq)],
                        legal_candidates=[mv.uci()],
                        notes=f"Move queen to mating square {chess.square_name(mate_sq)}.",
                    )
                )
                mem_after = MethodMemory(
                    phase="ZB",
                    transition="terminal",
                    next_rule=None,
                    starting_corner=corner_name,
                    play_direction=None,
                )
                candidates.append(
                    build_candidate_move(
                        board=board,
                        move=mv,
                        phase="ZB",
                        selecting_rule="ZB6",
                        memory_before=memory_before,
                        memory_after_If_continuing=mem_after,
                        continuation_text="Move the queen to the mating square. This is mate.",
                        explicitly_authorizes_mate_here=True,
                    )
                )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="ZB6",
                        phase="ZB",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(mate_sq)],
                        legal_candidates=[],
                        notes=f"Unconditional rule ZB6 target {chess.square_name(mate_sq)} is not a legal queen move.",
                    )
                )

    return candidates, traces


# ---------------------------------------------------------------------------
# Phase One: Build a Half Cage (B1 - B4)
# ---------------------------------------------------------------------------

def check_enter_phase_one(board: chess.Board) -> bool:
    """
    "Enter if: there is no half cage."
    """
    return not has_half_cage(board)


def evaluate_phase_one(
    board: chess.Board,
    memory_before: MethodMemory,
    start_rule: str = "B1",
) -> Tuple[List[CandidateMove], List[RuleTrace]]:
    traces: List[RuleTrace] = []
    candidates: List[CandidateMove] = []
    bk, wk, q = get_pieces(board)

    order = ["B1", "B2", "B3", "B4"]
    if start_rule not in order:
        return candidates, traces

    for rule in order[order.index(start_rule):]:
        if rule == "B1":
            # "B1 Half cage now. First exclude queen destinations a knight's move from a
            # corner if Black's king is in that corner or at king distance one from it.
            # If the queen can make a half cage by moving to a remaining square that Black's
            # king does not attack or that our king guards, then:
            # - If only rank cages can be made, make the smallest rank cage.
            # - If only file cages can be made, make the smallest file cage.
            # - If both rank and file cages can be made, make either the smallest
            #   rank cage or the smallest file cage.
            # Then if this move produces mate, we are finished. Otherwise, after any
            # Black move, proceed to phase two."
            excluded_squares = set()
            for c in CORNERS:
                if king_distance(bk, c) <= 1:
                    for sq in chess.SQUARES:
                        if is_knight_move(sq, c):
                            excluded_squares.add(sq)

            rank_cages: List[Tuple[int, chess.Move]] = []
            file_cages: List[Tuple[int, chess.Move]] = []

            for mv in board.legal_moves:
                if mv.from_square != q:
                    continue
                to_sq = mv.to_square
                if to_sq in excluded_squares:
                    continue
                if is_attacked_by_black_king(to_sq, bk) and not is_guarded_by_our_king(to_sq, wk):
                    continue
                if is_rank_cage(bk, wk, to_sq):
                    rank_cages.append((rank_cage_depth(bk, to_sq), mv))
                if is_file_cage(bk, wk, to_sq):
                    file_cages.append((file_cage_depth(bk, to_sq), mv))

            chosen_moves: List[chess.Move] = []
            seen_uci = set()
            if rank_cages:
                min_r = min(d for d, _ in rank_cages)
                for d, mv in rank_cages:
                    if d == min_r and mv.uci() not in seen_uci:
                        seen_uci.add(mv.uci())
                        chosen_moves.append(mv)
            if file_cages:
                min_f = min(d for d, _ in file_cages)
                for d, mv in file_cages:
                    if d == min_f and mv.uci() not in seen_uci:
                        seen_uci.add(mv.uci())
                        chosen_moves.append(mv)

            if chosen_moves:
                traces.append(
                    RuleTrace(
                        rule="B1",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(m.to_square) for m in chosen_moves],
                        legal_candidates=[m.uci() for m in chosen_moves],
                        notes="Queen makes smallest rank cage and/or smallest file cage.",
                    )
                )
                mem_after = MethodMemory(
                    phase="Phase1",
                    transition="proceed_phase2",
                    next_rule=None,
                    starting_corner=None,
                    play_direction=None,
                )
                for mv in chosen_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="Phase1",
                            selecting_rule="B1",
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text=(
                                "Then if this move produces mate, we are finished. "
                                "Otherwise, after any Black move, proceed to phase two."
                            ),
                            explicitly_authorizes_mate_here=True,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="B1",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes="Queen cannot make a half cage on an unexcluded safe square.",
                    )
                )

        elif rule == "B2":
            # "B2 Enter an empty edge line. If the queen is not on an empty edge line
            # and can move to an empty edge line where the black king does not attack
            # it, move it to any such square - Then after Black's move, if there is
            # a half cage, proceed to phase two. Otherwise, continue with B1."
            if is_square_on_empty_edge_line(q, bk, wk):
                traces.append(
                    RuleTrace(
                        rule="B2",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes=f"Queen at {chess.square_name(q)} is already on an empty edge line.",
                    )
                )
                continue

            b2_moves: List[chess.Move] = []
            for mv in board.legal_moves:
                if mv.from_square != q:
                    continue
                to_sq = mv.to_square
                if is_square_on_empty_edge_line(to_sq, bk, wk) and not is_attacked_by_black_king(to_sq, bk):
                    b2_moves.append(mv)

            if b2_moves:
                traces.append(
                    RuleTrace(
                        rule="B2",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(m.to_square) for m in b2_moves],
                        legal_candidates=[m.uci() for m in b2_moves],
                        notes="Queen moves to an empty edge line unattacked by Black's king.",
                    )
                )
                mem_after = MethodMemory(
                    phase="Phase1",
                    transition="after_B2",
                    next_rule=None,
                    starting_corner=None,
                    play_direction=None,
                )
                for mv in b2_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="Phase1",
                            selecting_rule="B2",
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text=(
                                "Then after Black's move, if there is a half cage, "
                                "proceed to phase two. Otherwise, continue with B1."
                            ),
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="B2",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes="Queen is not on an empty edge line, but cannot legally move to an unattacked square on an empty edge line.",
                    )
                )

        elif rule == "B3":
            # "B3 Go to a corner. The queen is not in a corner: move it to a corner
            # where the black king does not attack it - Then after any Black move,
            # continue with B1."
            if q in CORNERS:
                traces.append(
                    RuleTrace(
                        rule="B3",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes=f"Queen at {chess.square_name(q)} is already in a corner.",
                    )
                )
                continue

            unattacked_corners = [c for c in CORNERS if not is_attacked_by_black_king(c, bk)]
            b3_moves = [
                mv for mv in board.legal_moves
                if mv.from_square == q and mv.to_square in unattacked_corners
            ]
            if b3_moves:
                traces.append(
                    RuleTrace(
                        rule="B3",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(c) for c in unattacked_corners],
                        legal_candidates=[m.uci() for m in b3_moves],
                        notes="Queen is not in a corner; move to an unattacked corner.",
                    )
                )
                mem_after = MethodMemory(
                    phase="Phase1",
                    transition="continue_rule",
                    next_rule="B1",
                    starting_corner=None,
                    play_direction=None,
                )
                for mv in b3_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="Phase1",
                            selecting_rule="B3",
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text="Then after any Black move, continue with B1.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="B3",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(c) for c in unattacked_corners],
                        legal_candidates=[],
                        notes="Queen is not in a corner (condition holds), but no legal queen move to an unattacked corner exists.",
                    )
                )

        elif rule == "B4":
            # "B4 Go to another corner. Move the queen to another corner where the black
            # king does not attack it - Then after any Black move, continue with B1."
            other_unattacked_corners = [
                c for c in CORNERS if c != q and not is_attacked_by_black_king(c, bk)
            ]
            b4_moves = [
                mv for mv in board.legal_moves
                if mv.from_square == q and mv.to_square in other_unattacked_corners
            ]
            if b4_moves:
                traces.append(
                    RuleTrace(
                        rule="B4",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(c) for c in other_unattacked_corners],
                        legal_candidates=[m.uci() for m in b4_moves],
                        notes="Move queen to another unattacked corner.",
                    )
                )
                mem_after = MethodMemory(
                    phase="Phase1",
                    transition="continue_rule",
                    next_rule="B1",
                    starting_corner=None,
                    play_direction=None,
                )
                for mv in b4_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="Phase1",
                            selecting_rule="B4",
                            memory_before=memory_before,
                            memory_after_If_continuing=mem_after,
                            continuation_text="Then after any Black move, continue with B1.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule="B4",
                        phase="Phase1",
                        play_direction=None,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(c) for c in other_unattacked_corners],
                        legal_candidates=[],
                        notes="Unconditional rule B4 has no legal queen move to another unattacked corner.",
                    )
                )

    return candidates, traces


# ---------------------------------------------------------------------------
# Phase Two: Shrink the Half Cage and Mate (FR1 - FR6, FF1 - FF6)
# ---------------------------------------------------------------------------

def check_enter_phase_two(board: chess.Board) -> bool:
    """
    "Enter if: there is a half cage."
    """
    return has_half_cage(board)


def get_permitted_phase_two_directions(board: chess.Board) -> List[str]:
    """
    "Before your first move in this phase, select the playing direction:
    - If only a rank cage exists, choose rank play.
    - If only a file cage exists, choose file play.
    - If both half cages exist, choose either direction."
    """
    bk, wk, q = get_pieces(board)
    r_exists = is_rank_cage(bk, wk, q)
    f_exists = is_file_cage(bk, wk, q)
    dirs: List[str] = []
    if r_exists:
        dirs.append("rank")
    if f_exists:
        dirs.append("file")
    return dirs


def evaluate_phase_two_direction(
    board: chess.Board,
    memory_before: MethodMemory,
    play_direction: str,
    start_rule: Optional[str] = None,
) -> Tuple[List[CandidateMove], List[RuleTrace]]:
    """
    Evaluate either Rank instructions (FR1-FR6) or File instructions (FF1-FF6)
    for a fixed `play_direction` ("rank" or "file").
    """
    traces: List[RuleTrace] = []
    candidates: List[CandidateMove] = []
    bk, wk, q = get_pieces(board)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fq, rq = chess.square_file(q), chess.square_rank(q)

    if play_direction == "rank":
        order = ["FR1", "FR2", "FR3", "FR4", "FR5", "FR6"]
        default_start = "FR1"
    elif play_direction == "file":
        order = ["FF1", "FF2", "FF3", "FF4", "FF5", "FF6"]
        default_start = "FF1"
    else:
        raise ValueError(f"Invalid play_direction: {play_direction}")

    s_rule = start_rule if start_rule is not None else default_start
    if s_rule not in order:
        return candidates, traces

    mem_with_dir = MethodMemory(
        phase="Phase2",
        transition=memory_before.transition,
        next_rule=memory_before.next_rule,
        starting_corner=None,
        play_direction=play_direction,
    )
    next_mem_loop = MethodMemory(
        phase="Phase2",
        transition="continue_rule",
        next_rule=default_start,
        starting_corner=None,
        play_direction=play_direction,
    )

    for rule in order[order.index(s_rule):]:
        # -------------------------------------------------------------------
        # FR1 / FF1: Tighten the half cage
        # -------------------------------------------------------------------
        if rule in ("FR1", "FF1"):
            is_rank = (rule == "FR1")
            currently_caged = is_rank_cage(bk, wk, q) if is_rank else is_file_cage(bk, wk, q)
            cur_depth = (
                (rank_cage_depth(bk, q) if is_rank else file_cage_depth(bk, q))
                if currently_caged
                else None
            )

            valid_tightening: List[Tuple[int, chess.Move]] = []
            if cur_depth is not None:
                for mv in board.legal_moves:
                    if mv.from_square != q:
                        continue
                    to_sq = mv.to_square
                    if is_attacked_by_black_king(to_sq, bk):
                        continue
                    if (bk in CORNERS) and is_knight_move(to_sq, bk):
                        continue
                    if is_rank:
                        if is_rank_cage(bk, wk, to_sq):
                            new_d = rank_cage_depth(bk, to_sq)
                            if new_d < cur_depth:
                                valid_tightening.append((new_d, mv))
                    else:
                        if is_file_cage(bk, wk, to_sq):
                            new_d = file_cage_depth(bk, to_sq)
                            if new_d < cur_depth:
                                valid_tightening.append((new_d, mv))

            if valid_tightening:
                min_d = min(d for d, _ in valid_tightening)
                best_moves = [mv for d, mv in valid_tightening if d == min_d]
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(m.to_square) for m in best_moves],
                        legal_candidates=[m.uci() for m in best_moves],
                        notes=f"Tighten {play_direction} cage from depth {cur_depth} to {min_d}.",
                    )
                )
                for mv in best_moves:
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="Phase2",
                            selecting_rule=rule,
                            memory_before=mem_with_dir,
                            memory_after_If_continuing=next_mem_loop,
                            continuation_text=f"Then after any Black move, continue with {default_start}.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes=f"Queen cannot tighten the {play_direction} cage on an unattacked allowed square.",
                    )
                )

        # -------------------------------------------------------------------
        # FR2 / FF2: Half-cage tightening square attacked
        # -------------------------------------------------------------------
        elif rule in ("FR2", "FF2"):
            is_rank = (rule == "FR2")
            currently_caged = is_rank_cage(bk, wk, q) if is_rank else is_file_cage(bk, wk, q)
            cond_holds = False
            if currently_caged:
                if is_rank and rb != rq:
                    step_r = rq + (1 if rb > rq else -1)
                    step_sq = chess.square(fq, step_r)
                    cur_d = rank_cage_depth(bk, q)
                    if is_rank_cage(bk, wk, step_sq) and rank_cage_depth(bk, step_sq) < cur_d:
                        if is_attacked_by_black_king(step_sq, bk):
                            cond_holds = True
                elif (not is_rank) and fb != fq:
                    step_f = fq + (1 if fb > fq else -1)
                    step_sq = chess.square(step_f, rq)
                    cur_d = file_cage_depth(bk, q)
                    if is_file_cage(bk, wk, step_sq) and file_cage_depth(bk, step_sq) < cur_d:
                        if is_attacked_by_black_king(step_sq, bk):
                            cond_holds = True

            if not cond_holds:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes="One-square tightening step is either not a tightening half cage or not attacked.",
                    )
                )
                continue

            if is_rank:
                far_file = 7 if fb <= 3 else 0
                target_sq = chess.square(far_file, rq)
            else:
                far_rank = 7 if rb <= 3 else 0
                target_sq = chess.square(fq, far_rank)

            mv = chess.Move(q, target_sq)
            if mv in board.legal_moves:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(target_sq)],
                        legal_candidates=[mv.uci()],
                        notes=f"Tightening square attacked; move queen to farthest edge ({chess.square_name(target_sq)}).",
                    )
                )
                candidates.append(
                    build_candidate_move(
                        board=board,
                        move=mv,
                        phase="Phase2",
                        selecting_rule=rule,
                        memory_before=mem_with_dir,
                        memory_after_If_continuing=next_mem_loop,
                        continuation_text=f"Then after any Black move, continue with {default_start}.",
                        explicitly_authorizes_mate_here=False,
                    )
                )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(target_sq)],
                        legal_candidates=[],
                        notes=f"Condition for {rule} holds, but target {chess.square_name(target_sq)} is not a legal queen move.",
                    )
                )

        # -------------------------------------------------------------------
        # FR3 / FF3: Diagonal check
        # -------------------------------------------------------------------
        elif rule in ("FR3", "FF3"):
            is_rank = (rule == "FR3")
            cond_holds = False
            target_sq_opt: Optional[int] = None

            if is_rank:
                # "If the kings stand in opposition on an edge file, Black's king is one square
                # from a corner, and the queen is two squares diagonally inward from that corner,
                # move the queen one square diagonally onto Black's rank, away from Black's file"
                if fb in (0, 7) and fw == fb and abs(rb - rw) == 2:
                    near_corners = [c for c in CORNERS if king_distance(bk, c) == 1]
                    for c in near_corners:
                        if q == TWO_DIAGONAL_INWARD_BY_CORNER[c]:
                            cond_holds = True
                            away_df = 1 if fq > fb else -1
                            target_f = fq + away_df
                            if 0 <= target_f <= 7 and abs(rb - rq) == 1:
                                target_sq_opt = chess.square(target_f, rb)
                            break
            else:
                # "If the kings stand in opposition on an edge rank, Black's king is one square
                # from a corner, and the queen is two squares diagonally inward from that corner,
                # move the queen one square diagonally onto Black's file, away from Black's rank"
                if rb in (0, 7) and rw == rb and abs(fb - fw) == 2:
                    near_corners = [c for c in CORNERS if king_distance(bk, c) == 1]
                    for c in near_corners:
                        if q == TWO_DIAGONAL_INWARD_BY_CORNER[c]:
                            cond_holds = True
                            away_dr = 1 if rq > rb else -1
                            target_r = rq + away_dr
                            if 0 <= target_r <= 7 and abs(fb - fq) == 1:
                                target_sq_opt = chess.square(fb, target_r)
                            break

            if not cond_holds:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes=f"Preconditions for {rule} (edge opposition near corner with queen two diagonal steps inward) do not hold.",
                    )
                )
                continue

            if target_sq_opt is not None:
                mv = chess.Move(q, target_sq_opt)
                if mv in board.legal_moves:
                    traces.append(
                        RuleTrace(
                            rule=rule,
                            phase="Phase2",
                            play_direction=play_direction,
                            condition_holds=True,
                            status="supplied_candidates",
                            specified_targets=[chess.square_name(target_sq_opt)],
                            legal_candidates=[mv.uci()],
                            notes=f"Diagonal check onto Black's {'rank' if is_rank else 'file'} away from Black's {'file' if is_rank else 'rank'}.",
                        )
                    )
                    candidates.append(
                        build_candidate_move(
                            board=board,
                            move=mv,
                            phase="Phase2",
                            selecting_rule=rule,
                            memory_before=mem_with_dir,
                            memory_after_If_continuing=next_mem_loop,
                            continuation_text=f"Then after any Black move, continue with {default_start}.",
                            explicitly_authorizes_mate_here=False,
                        )
                    )
                    break

            traces.append(
                RuleTrace(
                    rule=rule,
                    phase="Phase2",
                    play_direction=play_direction,
                    condition_holds=True,
                    status="true_condition_no_legal_move",
                    specified_targets=[chess.square_name(target_sq_opt)] if target_sq_opt is not None else [],
                    legal_candidates=[],
                    notes=f"Condition for {rule} holds, but specified diagonal move is not legal.",
                )
            )

        # -------------------------------------------------------------------
        # FR4 / FF4: Straight check
        # -------------------------------------------------------------------
        elif rule in ("FR4", "FF4"):
            is_rank = (rule == "FR4")
            in_opp = are_in_opposition(wk, bk, play_direction=play_direction)
            if not in_opp:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes=f"Kings do not stand in {play_direction}-play opposition.",
                    )
                )
                continue

            if is_rank:
                # "If the kings stand in opposition, move the queen one square along its file
                # onto Black's rank to check. A check on rank 1 or rank 8 is mate.
                # If the check is on another rank, then after any Black move, continue with FR1."
                target_sq_opt = chess.square(fq, rb) if abs(rb - rq) == 1 else None
                authorizes_mate = (rb in (0, 7))
                cont_text = (
                    "A check on rank 1 or rank 8 is mate."
                    if authorizes_mate
                    else "If the check is on another rank, then after any Black move, continue with FR1."
                )
            else:
                # "If the kings stand in opposition, move the queen one square along its rank
                # onto Black's file to check. A check on the a-file or h-file is mate.
                # If the check is on another file, then after any Black move, continue with FF1."
                target_sq_opt = chess.square(fb, rq) if abs(fb - fq) == 1 else None
                authorizes_mate = (fb in (0, 7))
                cont_text = (
                    "A check on the a-file or h-file is mate."
                    if authorizes_mate
                    else "If the check is on another file, then after any Black move, continue with FF1."
                )

            if target_sq_opt is not None:
                mv = chess.Move(q, target_sq_opt)
                if mv in board.legal_moves and board.gives_check(mv):
                    traces.append(
                        RuleTrace(
                            rule=rule,
                            phase="Phase2",
                            play_direction=play_direction,
                            condition_holds=True,
                            status="supplied_candidates",
                            specified_targets=[chess.square_name(target_sq_opt)],
                            legal_candidates=[mv.uci()],
                            notes=f"Straight check at {chess.square_name(target_sq_opt)}.",
                        )
                    )
                    cand = build_candidate_move(
                        board=board,
                        move=mv,
                        phase="Phase2",
                        selecting_rule=rule,
                        memory_before=mem_with_dir,
                        memory_after_If_continuing=next_mem_loop,
                        continuation_text=cont_text,
                        explicitly_authorizes_mate_here=authorizes_mate,
                    )
                    # Also check the reverse mismatch: if FR4/FF4 states "A check on rank 1 or rank 8
                    # [the a-file or h-file] is mate", but the move is NOT checkmate!
                    if authorizes_mate and not cand.is_checkmate:
                        cand.continuation_mismatch = True
                        cand.mismatch_reason = (
                            f"Rule {rule} states '{cont_text}', but move {mv.uci()} ({cand.san}) "
                            f"does not deliver checkmate."
                        )
                    candidates.append(cand)
                    break

            traces.append(
                RuleTrace(
                    rule=rule,
                    phase="Phase2",
                    play_direction=play_direction,
                    condition_holds=True,
                    status="true_condition_no_legal_move",
                    specified_targets=[chess.square_name(target_sq_opt)] if target_sq_opt is not None else [],
                    legal_candidates=[],
                    notes=(
                        f"Kings stand in opposition (condition holds), but queen at {chess.square_name(q)} "
                        f"cannot legally move one square along its {'file' if is_rank else 'rank'} "
                        f"onto Black's {'rank' if is_rank else 'file'} to check."
                    ),
                )
            )

        # -------------------------------------------------------------------
        # FR5 / FF5: King approach
        # -------------------------------------------------------------------
        elif rule in ("FR5", "FF5"):
            kas = get_king_approach_square(bk, wk, q, play_direction=play_direction)
            if kas is None:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[],
                        legal_candidates=[],
                        notes="King approach square is undefined (Black is not on the line immediately next to the queen).",
                    )
                )
                continue

            if wk == kas:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=False,
                        status="false_condition",
                        specified_targets=[chess.square_name(kas)],
                        legal_candidates=[],
                        notes=f"Our king is already on the king approach square {chess.square_name(kas)}.",
                    )
                )
                continue

            step_sq = step_king_towards_square(wk, kas)
            assert step_sq is not None
            mv = chess.Move(wk, step_sq)
            if mv in board.legal_moves:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(step_sq)],
                        legal_candidates=[mv.uci()],
                        notes=f"Move king towards king approach square {chess.square_name(kas)} via {chess.square_name(step_sq)}.",
                    )
                )
                candidates.append(
                    build_candidate_move(
                        board=board,
                        move=mv,
                        phase="Phase2",
                        selecting_rule=rule,
                        memory_before=mem_with_dir,
                        memory_after_If_continuing=next_mem_loop,
                        continuation_text=f"Then after any Black move, continue with {default_start}.",
                        explicitly_authorizes_mate_here=False,
                    )
                )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(step_sq)],
                        legal_candidates=[],
                        notes=(
                            f"Our king is not on king approach square {chess.square_name(kas)}, "
                            f"but step {chess.square_name(step_sq)} is not a legal king move."
                        ),
                    )
                )

        # -------------------------------------------------------------------
        # FR6 / FF6: Wait
        # -------------------------------------------------------------------
        elif rule in ("FR6", "FF6"):
            is_rank = (rule == "FR6")
            if is_rank:
                # "Move the queen along its rank to the edge file farthest
                # from the black king's file. If already there, move it one square inward instead"
                far_file = 7 if fb <= 3 else 0
                if fq != far_file:
                    target_f = far_file
                else:
                    target_f = 6 if far_file == 7 else 1
                target_sq = chess.square(target_f, rq)
            else:
                # "Move the queen along its file to the edge rank farthest
                # from the black king's rank. If already there, move it one square inward instead"
                far_rank = 7 if rb <= 3 else 0
                if rq != far_rank:
                    target_r = far_rank
                else:
                    target_r = 6 if far_rank == 7 else 1
                target_sq = chess.square(fq, target_r)

            mv = chess.Move(q, target_sq)
            if mv in board.legal_moves:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="supplied_candidates",
                        specified_targets=[chess.square_name(target_sq)],
                        legal_candidates=[mv.uci()],
                        notes=f"Wait move to {chess.square_name(target_sq)}.",
                    )
                )
                candidates.append(
                    build_candidate_move(
                        board=board,
                        move=mv,
                        phase="Phase2",
                        selecting_rule=rule,
                        memory_before=mem_with_dir,
                        memory_after_If_continuing=next_mem_loop,
                        continuation_text=f"Then after any Black move, continue with {default_start}.",
                        explicitly_authorizes_mate_here=False,
                    )
                )
                break
            else:
                traces.append(
                    RuleTrace(
                        rule=rule,
                        phase="Phase2",
                        play_direction=play_direction,
                        condition_holds=True,
                        status="true_condition_no_legal_move",
                        specified_targets=[chess.square_name(target_sq)],
                        legal_candidates=[],
                        notes=f"Unconditional wait rule {rule} target {chess.square_name(target_sq)} is not a legal queen move.",
                    )
                )

    return candidates, traces


# ---------------------------------------------------------------------------
# Top-Level Candidate Selector ("How to perform the instructions")
# ---------------------------------------------------------------------------

RULE_TO_PHASE: Dict[str, str] = {
    "ZA1": "ZA",
    "ZB1": "ZB", "ZB2": "ZB", "ZB3": "ZB", "ZB4": "ZB", "ZB5": "ZB", "ZB6": "ZB",
    "B1": "Phase1", "B2": "Phase1", "B3": "Phase1", "B4": "Phase1",
    "FR1": "Phase2", "FR2": "Phase2", "FR3": "Phase2", "FR4": "Phase2", "FR5": "Phase2", "FR6": "Phase2",
    "FF1": "Phase2", "FF2": "Phase2", "FF3": "Phase2", "FF4": "Phase2", "FF5": "Phase2", "FF6": "Phase2",
}


def select_candidates(
    board: chess.Board,
    memory: Optional[MethodMemory] = None,
) -> SelectionResult:
    """
    Return all permitted candidate moves for White in `board` given `memory`,
    following "How to perform the instructions" in instructions.md literally.
    """
    if board.turn != chess.WHITE:
        raise ValueError(f"Expected White to move, got FEN: {board.fen()}")

    mem_in = memory if memory is not None else MethodMemory()
    eff_mem = mem_in

    # If the caller passed the un-resolved post-B2 memory directly after Black's reply,
    # resolve "after_B2" here: "Then after Black's move, if there is a half cage,
    # proceed to phase two. Otherwise, continue with B1."
    if eff_mem.transition == "after_B2":
        if has_half_cage(board):
            eff_mem = MethodMemory(phase="Phase1", transition="proceed_phase2")
        else:
            eff_mem = MethodMemory(phase="Phase1", transition="continue_rule", next_rule="B1")

    bk, _, _ = get_pieces(board)
    all_candidates: List[CandidateMove] = []
    all_traces: List[RuleTrace] = []
    findings: List[str] = []
    resolved_phase: Optional[str] = None
    instruction_gap = False
    gap_label: Optional[str] = None
    gap_details: Optional[str] = None

    # 1. Starting the method: check phases in forward order (ZA -> ZB -> Phase1 -> Phase2).
    if eff_mem.transition == "start":
        if check_enter_phase_za(board):
            resolved_phase = "ZA"
            entry_mem = MethodMemory(phase="ZA", transition="start")
            all_candidates, all_traces = evaluate_phase_za(board, entry_mem, start_rule="ZA1")
        elif check_enter_phase_zb(board):
            resolved_phase = "ZB"
            c_name = CORNER_NAMES[bk]
            entry_mem = MethodMemory(
                phase="ZB",
                transition="start",
                starting_corner=c_name,
            )
            all_candidates, all_traces = evaluate_phase_zb(board, entry_mem, start_rule="ZB1")
        elif check_enter_phase_one(board):
            resolved_phase = "Phase1"
            entry_mem = MethodMemory(phase="Phase1", transition="start")
            all_candidates, all_traces = evaluate_phase_one(board, entry_mem, start_rule="B1")
        elif check_enter_phase_two(board):
            resolved_phase = "Phase2"
            dirs = get_permitted_phase_two_directions(board)
            for d in dirs:
                entry_mem = MethodMemory(
                    phase="Phase2",
                    transition="start",
                    play_direction=d,
                )
                cands, trs = evaluate_phase_two_direction(board, entry_mem, play_direction=d)
                all_candidates.extend(cands)
                all_traces.extend(trs)
        else:
            instruction_gap = True
            gap_label = "INSTRUCTION_GAP:NO_PHASE_ENTERED_AT_START"
            gap_details = "No phase entry condition held when starting the method."

    # 2. Told to "proceed to phase two": check Phase Two's entry condition.
    elif eff_mem.transition == "proceed_phase2":
        if check_enter_phase_two(board):
            resolved_phase = "Phase2"
            dirs = (
                [eff_mem.play_direction]
                if eff_mem.play_direction in ("rank", "file")
                else get_permitted_phase_two_directions(board)
            )
            for d in dirs:
                entry_mem = MethodMemory(
                    phase="Phase2",
                    transition="proceed_phase2",
                    play_direction=d,
                )
                cands, trs = evaluate_phase_two_direction(board, entry_mem, play_direction=d)
                all_candidates.extend(cands)
                all_traces.extend(trs)
        else:
            instruction_gap = True
            gap_label = "INSTRUCTION_GAP:PROCEED_PHASE2_ENTRY_FALSE"
            gap_details = (
                "Instruction directed to proceed to phase two, but Phase Two entry condition "
                "('there is a half cage') does not hold and no later phase exists."
            )

    # 3. Told to "continue with <rule>": continue at that rule without rechecking phase entry.
    elif eff_mem.transition == "continue_rule":
        n_rule = eff_mem.next_rule
        if not n_rule or n_rule not in RULE_TO_PHASE:
            instruction_gap = True
            gap_label = f"INSTRUCTION_GAP:UNKNOWN_NEXT_RULE:{n_rule}"
            gap_details = f"Continuation specified unknown or missing rule '{n_rule}'."
        else:
            resolved_phase = RULE_TO_PHASE[n_rule]
            if resolved_phase == "ZA":
                all_candidates, all_traces = evaluate_phase_za(board, eff_mem, start_rule=n_rule)
            elif resolved_phase == "ZB":
                all_candidates, all_traces = evaluate_phase_zb(board, eff_mem, start_rule=n_rule)
            elif resolved_phase == "Phase1":
                all_candidates, all_traces = evaluate_phase_one(board, eff_mem, start_rule=n_rule)
            elif resolved_phase == "Phase2":
                expected_dir = "rank" if n_rule.startswith("FR") else "file"
                dir_to_use = eff_mem.play_direction or expected_dir
                if dir_to_use != expected_dir:
                    findings.append(
                        f"DIRECTION_MISMATCH: Memory play_direction='{dir_to_use}' "
                        f"conflicts with rule '{n_rule}'."
                    )
                all_candidates, all_traces = evaluate_phase_two_direction(
                    board,
                    eff_mem,
                    play_direction=expected_dir,
                    start_rule=n_rule,
                )

    else:
        instruction_gap = True
        gap_label = f"INSTRUCTION_GAP:INVALID_TRANSITION:{eff_mem.transition}"
        gap_details = f"Cannot select moves from transition state '{eff_mem.transition}'."

    # Check if a pass through the rules failed to supply any candidate.
    if not instruction_gap and not all_candidates:
        instruction_gap = True
        true_no_legal = [t.rule for t in all_traces if t.status == "true_condition_no_legal_move"]
        if true_no_legal:
            gap_label = f"INSTRUCTION_GAP:NO_LEGAL_MOVE_IN_APPLICABLE_RULE:{','.join(true_no_legal)}"
            gap_details = (
                f"In phase {resolved_phase}, rule(s) {true_no_legal} had true preconditions "
                f"(or were unconditional) but supplied no legal move, and no later rule supplied a move."
            )
        else:
            gap_label = f"INSTRUCTION_GAP:NO_RULE_APPLIED_IN_PHASE:{resolved_phase}"
            gap_details = f"In phase {resolved_phase}, one pass through the rules supplied no candidate move."
        findings.append(f"{gap_label}: {gap_details}")

    # Check if any rule where condition_holds=True failed to supply a legal move even if a later rule fired.
    for t in all_traces:
        if t.status == "true_condition_no_legal_move":
            findings.append(
                f"TRUE_CONDITION_NO_LEGAL_MOVE:{t.rule}: {t.notes} (targets={t.specified_targets})"
            )

    # Check (*) single-move claims per (rule, play_direction) branch.
    single_move_violation = False
    by_rule_dir: Dict[Tuple[str, Optional[str]], List[CandidateMove]] = {}
    for c in all_candidates:
        key = (c.selecting_rule, c.memory_before.play_direction)
        by_rule_dir.setdefault(key, []).append(c)

    for (r_name, p_dir), c_list in by_rule_dir.items():
        if r_name in SINGLE_MOVE_CLAIMED_RULES and len(c_list) > 1:
            single_move_violation = True
            findings.append(
                f"SINGLE_MOVE_VIOLATION:{r_name}: Rule marked (*) allowed {len(c_list)} moves: "
                f"{[c.uci for c in c_list]} (play_direction={p_dir})."
            )

    # Check continuation mismatches (e.g., premature checkmate/stalemate on a continuing rule).
    continuation_mismatch_detected = any(c.continuation_mismatch for c in all_candidates)
    for c in all_candidates:
        if c.continuation_mismatch and c.mismatch_reason:
            findings.append(f"CONTINUATION_MISMATCH:{c.selecting_rule}:{c.uci}: {c.mismatch_reason}")

    return SelectionResult(
        fen=board.fen(),
        input_memory=mem_in,
        resolved_phase=resolved_phase,
        candidates=all_candidates,
        rule_traces=all_traces,
        instruction_gap=instruction_gap,
        gap_label=gap_label,
        gap_details=gap_details,
        single_move_violation=single_move_violation,
        continuation_mismatch_detected=continuation_mismatch_detected,
        findings=findings,
    )


# ---------------------------------------------------------------------------
# Small Inspection and Single-Game / Step Driver CLI
# ---------------------------------------------------------------------------

def play_sample_game(
    start_fen: str,
    candidate_index: int = 0,
    black_policy: str = "first",
    max_white_moves: int = 50,
) -> Dict[str, Any]:
    """
    Play a single game from `start_fen` using `select_candidates` on each White turn.
    Does not filter or repair candidates; stops immediately if an instruction gap or
    continuation mismatch occurs or when the game terminates.
    """
    board = chess.Board(start_fen)
    memory = MethodMemory()
    plies: List[Dict[str, Any]] = []
    white_moves = 0

    while not board.is_game_over() and white_moves < max_white_moves:
        res = select_candidates(board, memory)
        step_info: Dict[str, Any] = {
            "move_number": white_moves + 1,
            "fen_before_white": board.fen(),
            "memory_before_white": memory.to_dict(),
            "resolved_phase": res.resolved_phase,
            "instruction_gap": res.instruction_gap,
            "gap_label": res.gap_label,
            "candidates": [
                {
                    "uci": c.uci,
                    "san": c.san,
                    "selecting_rule": c.selecting_rule,
                    "play_direction": c.memory_after_white_move.play_direction,
                    "continuation_mismatch": c.continuation_mismatch,
                }
                for c in res.candidates
            ],
            "findings": res.findings,
        }
        if res.instruction_gap or not res.candidates:
            plies.append(step_info)
            return {
                "start_fen": start_fen,
                "status": "instruction_gap",
                "gap_label": res.gap_label,
                "white_moves_played": white_moves,
                "plies": plies,
            }

        chosen = res.candidates[min(candidate_index, len(res.candidates) - 1)]
        w_move = chess.Move.from_uci(chosen.uci)
        step_info["chosen_white_move"] = {
            "uci": chosen.uci,
            "san": chosen.san,
            "selecting_rule": chosen.selecting_rule,
            "memory_after_white_move": chosen.memory_after_white_move.to_dict(),
        }
        board.push(w_move)
        white_moves += 1

        if board.is_game_over():
            step_info["fen_after_white"] = board.fen()
            step_info["outcome"] = str(board.outcome())
            plies.append(step_info)
            break

        b_moves = list(board.legal_moves)
        if black_policy == "last":
            b_move = b_moves[-1]
        else:
            b_move = b_moves[0]
        b_san = board.san(b_move)
        board.push(b_move)
        memory = chosen.memory_after_black_reply(board)
        step_info["black_reply"] = {"uci": b_move.uci(), "san": b_san}
        step_info["memory_after_black_reply"] = memory.to_dict()
        plies.append(step_info)

    return {
        "start_fen": start_fen,
        "final_fen": board.fen(),
        "is_checkmate": board.is_checkmate(),
        "is_stalemate": board.is_stalemate(),
        "white_moves_played": white_moves,
        "plies": plies,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="KQK half-board literal candidate selector and single-position/game inspector."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_inspect = sub.add_parser("inspect", help="Inspect all permitted candidates for a single FEN and memory state.")
    p_inspect.add_argument("--fen", required=True, help="FEN string with White to move.")
    p_inspect.add_argument("--phase", default=None, help="Memory phase (ZA, ZB, Phase1, Phase2).")
    p_inspect.add_argument(
        "--transition",
        default="start",
        choices=["start", "proceed_phase2", "after_B2", "continue_rule"],
        help="Memory transition type.",
    )
    p_inspect.add_argument("--next-rule", default=None, help="Rule name when --transition=continue_rule.")
    p_inspect.add_argument("--starting-corner", default=None, help="Remembered corner in Phase Zero B (a8, h8, a1, h1).")
    p_inspect.add_argument("--play-direction", default=None, choices=["rank", "file"], help="Remembered direction in Phase Two.")
    p_inspect.add_argument("--include-black-replies", action="store_true", help="Include next-turn memory for every legal Black reply.")

    p_game = sub.add_parser("game", help="Play a single game trace from a starting FEN.")
    p_game.add_argument("--fen", required=True, help="Starting FEN with White to move.")
    p_game.add_argument("--candidate-index", type=int, default=0, help="Index among tied White candidates (default 0).")
    p_game.add_argument("--black-policy", choices=["first", "last"], default="first", help="How to pick Black replies.")
    p_game.add_argument("--max-moves", type=int, default=50, help="Max White moves to simulate.")

    args = parser.parse_args(argv)

    if args.cmd == "inspect":
        board = chess.Board(args.fen)
        mem = MethodMemory(
            phase=args.phase,
            transition=args.transition,
            next_rule=args.next_rule,
            starting_corner=args.starting_corner,
            play_direction=args.play_direction,
        )
        res = select_candidates(board, mem)
        print(json.dumps(res.to_dict(include_black_replies=args.include_black_replies, board=board), indent=2))
        return 0

    if args.cmd == "game":
        out = play_sample_game(
            start_fen=args.fen,
            candidate_index=args.candidate_index,
            black_policy=args.black_policy,
            max_white_moves=args.max_moves,
        )
        print(json.dumps(out, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
