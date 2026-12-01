#!/usr/bin/env python3
"""Independent literal move selector for the KRK half-board instructions.

Implements `/work/instructions.md` literally without engine, tablebase,
fallback move choices, or silent gap repairs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Optional, Sequence, Tuple
import chess


CORNERS = frozenset({chess.A1, chess.H1, chess.A8, chess.H8})


@dataclass(frozen=True)
class MethodMemory:
    """Remembered state required across White turns by `instructions.md`.

    Attributes:
        pointer: Execution continuation state:
            - "INITIAL": Start of play; check Phase zero entry condition.
            - "PHASE_1": Proceed to Phase one; check Phase one entry condition.
            - "PHASE_2": Proceed to Phase two; check Phase two entry & direction.
            - "RULE_1_1": Resume at rule 1.1 without rechecking Phase one entry.
            - "RULE_2_R1": Resume at rule 2.R1 (playing direction is rank).
            - "RULE_2_F1": Resume at rule 2.F1 (playing direction is file).
            - "POST_2_R5": After Black's reply to 2.R5 check; test rank cage.
            - "POST_2_F5": After Black's reply to 2.F5 check; test file cage.
            - "MANOEUVRE_0_1_2", "MANOEUVRE_0_1_3": Remaining steps of 0.1.
            - "MANOEUVRE_0_2_2", "MANOEUVRE_0_2_3": Remaining steps of 0.2.
            - "MANOEUVRE_2_R5_2": Step 2 of Trap mate in rank play (2.R5).
            - "MANOEUVRE_2_F5_2": Step 2 of Trap mate in file play (2.F5).
            - "TERMINAL_MATE_EXPECTED": Previous White move explicitly prescribed mate.
        direction: Chosen Phase two playing direction ("rank", "file", or None).
    """

    pointer: str = "INITIAL"
    direction: Optional[str] = None

    def short_label(self) -> str:
        if self.direction is None:
            return f"pointer={self.pointer}"
        return f"pointer={self.pointer}, direction={self.direction}"


@dataclass(frozen=True)
class InstructionGap:
    """Labelled instruction-gap or broken-guarantee failure."""

    rule: str
    reason: str
    fen: str
    memory: MethodMemory


class InstructionGapError(RuntimeError):
    """Exception raised when an instruction gap leaves candidates undetermined."""

    def __init__(self, gap: InstructionGap) -> None:
        self.gap = gap
        super().__init__(
            f"[INSTRUCTION_GAP rule={gap.rule}] {gap.reason} "
            f"(fen={gap.fen!r}, memory={gap.memory.short_label()})"
        )


@dataclass(frozen=True)
class Candidate:
    """A single candidate move permitted by the instructions, with successor state."""

    move: chess.Move
    uci: str
    san: str
    rule: str
    starred: bool
    next_memory: MethodMemory
    authorizes_termination: bool
    compliance_flags: Tuple[str, ...] = ()


@dataclass(frozen=True)
class SelectionResult:
    """Complete result of applying the written instructions to a position + memory."""

    fen: str
    memory_in: MethodMemory
    candidates: Tuple[Candidate, ...]
    gap: Optional[InstructionGap] = None
    multiplicity_violations: Tuple[str, ...] = ()


@dataclass(frozen=True)
class KRKPieces:
    wk: int
    wr: int
    bk: int


# ---------------------------------------------------------------------------
# Board validation and literal definitions from `instructions.md`
# ---------------------------------------------------------------------------


def extract_krk_pieces(board: chess.Board, memory: MethodMemory) -> KRKPieces:
    """Validate legal KRK position with White to move and no castling rights."""
    fen = board.fen()
    if board.turn != chess.WHITE:
        raise ValueError(f"Expected White to move, got FEN: {fen}")
    if board.castling_rights:
        raise ValueError(f"Position has castling rights, outside domain: {fen}")
    if not board.is_valid():
        raise ValueError(f"Illegal chess position: {fen}")

    piece_map = board.piece_map()
    wks = [sq for sq, p in piece_map.items() if p == chess.Piece(chess.KING, chess.WHITE)]
    wrs = [sq for sq, p in piece_map.items() if p == chess.Piece(chess.ROOK, chess.WHITE)]
    bks = [sq for sq, p in piece_map.items() if p == chess.Piece(chess.KING, chess.BLACK)]
    if len(piece_map) != 3 or len(wks) != 1 or len(wrs) != 1 or len(bks) != 1:
        raise ValueError(f"Expected exact KRK material (White K+R vs Black K): {fen}")

    if board.is_game_over(claim_draw=False):
        raise InstructionGapError(
            InstructionGap(
                rule=memory.pointer,
                reason="Position is already game-over on White's turn before move selection.",
                fen=fen,
                memory=memory,
            )
        )
    return KRKPieces(wk=wks[0], wr=wrs[0], bk=bks[0])


def in_opposition(wk: int, bk: int) -> bool:
    """Opposition: The kings share a rank or file with one square between them."""
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    return (fw == fb and abs(rw - rb) == 2) or (rw == rb and abs(fw - fb) == 2)


def guarded_by_our_king(sq: int, wk: int) -> bool:
    """Square guarded by our king: A square next to our king, including diagonally."""
    if sq == wk:
        return False
    return max(
        abs(chess.square_file(sq) - chess.square_file(wk)),
        abs(chess.square_rank(sq) - chess.square_rank(wk)),
    ) == 1


def attacked_by_black_king(sq: int, bk: int) -> bool:
    """Square attacked by Black's king: A square next to Black's king, including diagonally."""
    if sq == bk:
        return False
    return max(
        abs(chess.square_file(sq) - chess.square_file(bk)),
        abs(chess.square_rank(sq) - chess.square_rank(bk)),
    ) == 1


def is_edge_square(sq: int) -> bool:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return f in (0, 7) or r in (0, 7)


def is_corner_square(sq: int) -> bool:
    return sq in CORNERS


def has_rank_cage(wk: int, wr: int, bk: int) -> bool:
    """A rank cage exists when the kings are on opposite sides of the rook's rank."""
    rw, rr, rb = chess.square_rank(wk), chess.square_rank(wr), chess.square_rank(bk)
    return (rw - rr) * (rb - rr) < 0


def rank_cage_depth(wr_rank: int, bk_rank: int) -> int:
    """Number of ranks from the rook's rank to the edge rank on Black's king's side, inclusive."""
    if bk_rank < wr_rank:
        return wr_rank + 1
    if bk_rank > wr_rank:
        return 8 - wr_rank
    raise ValueError("Rank cage depth undefined when Black's king is on the rook's rank.")


def has_file_cage(wk: int, wr: int, bk: int) -> bool:
    """A file cage exists when the kings are on opposite sides of the rook's file."""
    fw, fr, fb = chess.square_file(wk), chess.square_file(wr), chess.square_file(bk)
    return (fw - fr) * (fb - fr) < 0


def file_cage_depth(wr_file: int, bk_file: int) -> int:
    """Number of files from the rook's file to the edge file on Black's king's side, inclusive."""
    if bk_file < wr_file:
        return wr_file + 1
    if bk_file > wr_file:
        return 8 - wr_file
    raise ValueError("File cage depth undefined when Black's king is on the rook's file.")


def has_half_cage(wk: int, wr: int, bk: int) -> bool:
    return has_rank_cage(wk, wr, bk) or has_file_cage(wk, wr, bk)


def legal_piece_moves(board: chess.Board, from_sq: int) -> List[chess.Move]:
    return [m for m in board.legal_moves if m.from_square == from_sq]


def build_candidate(
    board: chess.Board,
    move: chess.Move,
    rule: str,
    starred: bool,
    next_memory: MethodMemory,
    authorizes_termination: bool,
    requires_check_phrase: bool = False,
) -> Candidate:
    """Construct a Candidate and check continuation/outcome compliance."""
    san = board.san(move)
    after = board.copy(stack=False)
    after.push(move)

    flags: List[str] = []
    if requires_check_phrase and not after.is_check():
        flags.append("NON_CHECKING_CHECK_MOVE")

    if after.is_checkmate():
        if not authorizes_termination:
            flags.append("DEEP_RED_UNEXPECTED_CHECKMATE")
    elif after.is_stalemate() or after.is_insufficient_material():
        flags.append("DEEP_RED_STALEMATE_OR_DRAW")
    else:
        if authorizes_termination:
            flags.append("DEEP_RED_PRESCRIBED_MATE_FAILED")

    return Candidate(
        move=move,
        uci=move.uci(),
        san=san,
        rule=rule,
        starred=starred,
        next_memory=next_memory,
        authorizes_termination=authorizes_termination,
        compliance_flags=tuple(flags),
    )


def finalize_rule_candidates(
    board: chess.Board,
    memory: MethodMemory,
    rule: str,
    starred: bool,
    moves: Sequence[chess.Move],
    next_memory_fn: Callable[[chess.Move], Tuple[MethodMemory, bool]],
    requires_check_phrase: bool = False,
) -> SelectionResult:
    """Validate non-empty guarantee and (*)-uniqueness claim for a triggered rule."""
    fen = board.fen()
    if len(moves) == 0:
        gap = InstructionGap(
            rule=rule,
            reason=f"Rule {rule} applied, but supplied 0 legal moves.",
            fen=fen,
            memory=memory,
        )
        return SelectionResult(fen=fen, memory_in=memory, candidates=(), gap=gap)

    violations: List[str] = []
    if starred and len(moves) > 1:
        violations.append(f"STAR_RULE_MULTIPLE_MOVES:{rule}:{len(moves)}")

    cands: List[Candidate] = []
    for m in moves:
        next_mem, auth_term = next_memory_fn(m)
        cands.append(
            build_candidate(
                board=board,
                move=m,
                rule=rule,
                starred=starred,
                next_memory=next_mem,
                authorizes_termination=auth_term,
                requires_check_phrase=requires_check_phrase,
            )
        )
    return SelectionResult(
        fen=fen,
        memory_in=memory,
        candidates=tuple(cands),
        gap=None,
        multiplicity_violations=tuple(violations),
    )


# ---------------------------------------------------------------------------
# Phase zero: rare corner start (0.1 and 0.2)
# ---------------------------------------------------------------------------


def phase_zero_entry_holds(p: KRKPieces) -> bool:
    """Enter if: Black's king is in a corner, the kings are in opposition, and
    either the kings share a file and the rook stands on the neighbouring file,
    or the kings share a rank and the rook stands on the neighbouring rank.
    """
    if not is_corner_square(p.bk):
        return False
    if not in_opposition(p.wk, p.bk):
        return False
    fw, rw = chess.square_file(p.wk), chess.square_rank(p.wk)
    fb, rb = chess.square_file(p.bk), chess.square_rank(p.bk)
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    shares_file_cond = (fw == fb) and (abs(fr - fw) == 1)
    shares_rank_cond = (rw == rb) and (abs(rr - rw) == 1)
    return shares_file_cond or shares_rank_cond


def eval_phase_zero(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fw, rw = chess.square_file(p.wk), chess.square_rank(p.wk)
    fb, rb = chess.square_file(p.bk), chess.square_rank(p.bk)

    # 0.1 Kings sharing a file.
    if fw == fb:
        if fw == 0:
            target_file = 2  # file c
        elif fw == 7:
            target_file = 5  # file f
        else:
            return SelectionResult(
                fen=board.fen(),
                memory_in=memory,
                candidates=(),
                gap=InstructionGap(
                    rule="0.1.1",
                    reason="Kings share a file in 0.1, but are on neither file a nor file h.",
                    fen=board.fen(),
                    memory=memory,
                ),
            )
        moves = [
            m for m in legal_piece_moves(board, p.wr)
            if chess.square_file(m.to_square) == target_file
        ]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="0.1.1",
            starred=True,
            moves=moves,
            next_memory_fn=lambda _m: (
                MethodMemory(pointer="MANOEUVRE_0_1_2", direction=memory.direction),
                False,
            ),
        )

    # 0.2 Kings sharing a rank (unconditional fallback inside Phase zero).
    if rw == 0:
        target_rank = 2  # rank 3
    elif rw == 7:
        target_rank = 5  # rank 6
    else:
        return SelectionResult(
            fen=board.fen(),
            memory_in=memory,
            candidates=(),
            gap=InstructionGap(
                rule="0.2.1",
                reason="Reached 0.2, but kings are on neither rank 1 nor rank 8.",
                fen=board.fen(),
                memory=memory,
            ),
        )
    moves = [
        m for m in legal_piece_moves(board, p.wr)
        if chess.square_rank(m.to_square) == target_rank
    ]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="0.2.1",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="MANOEUVRE_0_2_2", direction=memory.direction),
            False,
        ),
    )


def eval_manoeuvre_0_1_2(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    rb = chess.square_rank(p.bk)
    if rr == rb:
        return SelectionResult(
            fen=board.fen(),
            memory_in=memory,
            candidates=(),
            gap=InstructionGap(
                rule="0.1.2",
                reason="Rook shares Black's king's rank; 'farther from Black's king's rank' is ambiguous.",
                fen=board.fen(),
                memory=memory,
            ),
        )
    dr = 1 if rr > rb else -1
    target_rank = rr + dr
    if not (0 <= target_rank <= 7):
        target_rank = rr - dr
    target_sq = chess.square(fr, target_rank)
    moves = [m for m in legal_piece_moves(board, p.wr) if m.to_square == target_sq]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="0.1.2",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="MANOEUVRE_0_1_3", direction=memory.direction),
            False,
        ),
    )


def eval_manoeuvre_0_1_3(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    rb = chess.square_rank(p.bk)
    moves = [
        m for m in legal_piece_moves(board, p.wr)
        if chess.square_rank(m.to_square) == rb
    ]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="0.1.3",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="TERMINAL_MATE_EXPECTED", direction=memory.direction),
            True,
        ),
    )


def eval_manoeuvre_0_2_2(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    fb = chess.square_file(p.bk)
    if fr == fb:
        return SelectionResult(
            fen=board.fen(),
            memory_in=memory,
            candidates=(),
            gap=InstructionGap(
                rule="0.2.2",
                reason="Rook shares Black's king's file; 'farther from Black's king's file' is ambiguous.",
                fen=board.fen(),
                memory=memory,
            ),
        )
    df = 1 if fr > fb else -1
    target_file = fr + df
    if not (0 <= target_file <= 7):
        target_file = fr - df
    target_sq = chess.square(target_file, rr)
    moves = [m for m in legal_piece_moves(board, p.wr) if m.to_square == target_sq]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="0.2.2",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="MANOEUVRE_0_2_3", direction=memory.direction),
            False,
        ),
    )


def eval_manoeuvre_0_2_3(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fb = chess.square_file(p.bk)
    moves = [
        m for m in legal_piece_moves(board, p.wr)
        if chess.square_file(m.to_square) == fb
    ]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="0.2.3",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="TERMINAL_MATE_EXPECTED", direction=memory.direction),
            True,
        ),
    )


# ---------------------------------------------------------------------------
# Phase one: build a half cage (1.1 - 1.4)
# ---------------------------------------------------------------------------


def phase_one_entry_holds(p: KRKPieces) -> bool:
    """Enter if: there is no half cage."""
    return not has_half_cage(p.wk, p.wr, p.bk)


def eval_phase_one_rules(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    rb = chess.square_rank(p.bk)
    fb = chess.square_file(p.bk)
    rook_moves = legal_piece_moves(board, p.wr)

    # 1.1 Half cage now.
    safe_rook_moves = [
        m for m in rook_moves
        if (not attacked_by_black_king(m.to_square, p.bk))
        or guarded_by_our_king(m.to_square, p.wk)
    ]
    rank_cage_moves = [
        m for m in safe_rook_moves
        if has_rank_cage(p.wk, m.to_square, p.bk)
    ]
    file_cage_moves = [
        m for m in safe_rook_moves
        if has_file_cage(p.wk, m.to_square, p.bk)
    ]

    chosen_1_1: List[chess.Move] = []
    if rank_cage_moves:
        min_r_depth = min(
            rank_cage_depth(chess.square_rank(m.to_square), rb)
            for m in rank_cage_moves
        )
        chosen_1_1.extend(
            m for m in rank_cage_moves
            if rank_cage_depth(chess.square_rank(m.to_square), rb) == min_r_depth
        )
    if file_cage_moves:
        min_f_depth = min(
            file_cage_depth(chess.square_file(m.to_square), fb)
            for m in file_cage_moves
        )
        for m in file_cage_moves:
            if file_cage_depth(chess.square_file(m.to_square), fb) == min_f_depth:
                if m not in chosen_1_1:
                    chosen_1_1.append(m)

    if chosen_1_1:
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="1.1",
            starred=False,
            moves=chosen_1_1,
            next_memory_fn=lambda _m: (
                MethodMemory(pointer="PHASE_2", direction=None),
                False,
            ),
        )

    # 1.2 Reach the edge.
    if not is_edge_square(p.wr):
        moves_1_2 = [
            m for m in rook_moves
            if is_edge_square(m.to_square)
            and not attacked_by_black_king(m.to_square, p.bk)
        ]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="1.2",
            starred=False,
            moves=moves_1_2,
            next_memory_fn=lambda _m: (
                MethodMemory(pointer="RULE_1_1", direction=None),
                False,
            ),
        )

    # 1.3 Go to a corner.
    if not is_corner_square(p.wr):
        moves_1_3 = [
            m for m in rook_moves
            if is_corner_square(m.to_square)
            and not attacked_by_black_king(m.to_square, p.bk)
        ]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="1.3",
            starred=False,
            moves=moves_1_3,
            next_memory_fn=lambda _m: (
                MethodMemory(pointer="RULE_1_1", direction=None),
                False,
            ),
        )

    # 1.4 Go to another corner.
    moves_1_4 = [
        m for m in rook_moves
        if is_corner_square(m.to_square)
        and m.to_square != p.wr
        and not attacked_by_black_king(m.to_square, p.bk)
    ]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="1.4",
        starred=False,
        moves=moves_1_4,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="RULE_1_1", direction=None),
            False,
        ),
    )


# ---------------------------------------------------------------------------
# Phase two: Rank Instructions (2.R1 - 2.R7) and Trap mate in rank play
# ---------------------------------------------------------------------------


def farthest_edge_file(bk_file: int) -> int:
    """Return 7 (h-file) if Black's king is on files a-d, else 0 (a-file)."""
    dist_a = abs(bk_file - 0)
    dist_h = abs(bk_file - 7)
    if dist_h > dist_a:
        return 7
    if dist_a > dist_h:
        return 0
    raise ValueError(f"Equidistant edge files for file index {bk_file}")


def king_approach_square_rank(p: KRKPieces, fen: str, memory: MethodMemory, rule: str) -> Tuple[Optional[int], Optional[InstructionGap]]:
    """Locate the king approach square for rank play, preserving its domain guard."""
    rr = chess.square_rank(p.wr)
    fb, rb = chess.square_file(p.bk), chess.square_rank(p.bk)
    if abs(rb - rr) != 1:
        return None, InstructionGap(
            rule=rule,
            reason=(
                "King approach square undefined for rank play: Black's king "
                f"(rank {rb + 1}) is not on a rank immediately next to the rook's rank ({rr + 1})."
            ),
            fen=fen,
            memory=memory,
        )
    # Step 1: opposite side of rook's rank from Black's king, on Black's king's file.
    step1_rank = rr - 1 if rb == rr + 1 else rr + 1
    if not (0 <= step1_rank <= 7):
        return None, InstructionGap(
            rule=rule,
            reason=(
                "King approach square step 1 leaves the board in rank play "
                f"(rook on rank {rr + 1}, Black's king on rank {rb + 1})."
            ),
            fen=fen,
            memory=memory,
        )
    # Step 2: one square towards file h if a-d, or towards file a if e-h.
    step2_file = fb + 1 if fb <= 3 else fb - 1
    return chess.square(step2_file, step1_rank), None


def step_king_towards(wk: int, target_sq: int) -> int:
    """Moving our king towards a square: shared rank/file step, else diagonal step."""
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    ft, rt = chess.square_file(target_sq), chess.square_rank(target_sq)
    df = 1 if ft > fw else (-1 if ft < fw else 0)
    dr = 1 if rt > rw else (-1 if rt < rw else 0)
    return chess.square(fw + df, rw + dr)


def eval_rank_rules(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fw, rw = chess.square_file(p.wk), chess.square_rank(p.wk)
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    fb, rb = chess.square_file(p.bk), chess.square_rank(p.bk)
    rook_moves = legal_piece_moves(board, p.wr)
    next_r1 = MethodMemory(pointer="RULE_2_R1", direction="rank")

    # 2.R1 Tighten the rank cage. *
    if has_rank_cage(p.wk, p.wr, p.bk):
        curr_depth = rank_cage_depth(rr, rb)
        tightening_moves = [
            m for m in rook_moves
            if (not attacked_by_black_king(m.to_square, p.bk))
            and has_rank_cage(p.wk, m.to_square, p.bk)
            and rank_cage_depth(chess.square_rank(m.to_square), rb) < curr_depth
        ]
        if tightening_moves:
            min_depth = min(
                rank_cage_depth(chess.square_rank(m.to_square), rb)
                for m in tightening_moves
            )
            best_moves = [
                m for m in tightening_moves
                if rank_cage_depth(chess.square_rank(m.to_square), rb) == min_depth
            ]
            return finalize_rule_candidates(
                board=board,
                memory=memory,
                rule="2.R1",
                starred=True,
                moves=best_moves,
                next_memory_fn=lambda _m: (next_r1, False),
            )

    # 2.R2 Tightening square attacked. *
    if abs(fb - fr) == 1 and abs(rb - rr) == 2:
        edge_f = farthest_edge_file(fb)
        moves_r2 = [m for m in rook_moves if chess.square_file(m.to_square) == edge_f]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.R2",
            starred=True,
            moves=moves_r2,
            next_memory_fn=lambda _m: (next_r1, False),
        )

    # 2.R3 Evade rook. *
    if attacked_by_black_king(p.wr, p.bk):
        edge_f = farthest_edge_file(fb)
        moves_r3 = [m for m in rook_moves if chess.square_file(m.to_square) == edge_f]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.R3",
            starred=True,
            moves=moves_r3,
            next_memory_fn=lambda _m: (next_r1, False),
        )

    # 2.R4 Check in king opposition. *
    if in_opposition(p.wk, p.bk):
        moves_r4 = [m for m in rook_moves if chess.square_rank(m.to_square) == rb]

        def r4_next(_m: chess.Move) -> Tuple[MethodMemory, bool]:
            if rb in (0, 7):
                return MethodMemory(pointer="TERMINAL_MATE_EXPECTED", direction="rank"), True
            return next_r1, False

        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.R4",
            starred=True,
            moves=moves_r4,
            next_memory_fn=r4_next,
            requires_check_phrase=True,
        )

    # 2.R5 Check with mate trap. *
    three_consec_ranks = (abs(rw - rb) == 2) and (rr * 2 == rw + rb)
    trap_files_hold = (fw == 2 and fb in (0, 1)) or (fw == 5 and fb in (6, 7))
    if three_consec_ranks and (rb not in (0, 7)) and trap_files_hold:
        moves_r5 = [m for m in rook_moves if chess.square_rank(m.to_square) == rb]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.R5",
            starred=True,
            moves=moves_r5,
            next_memory_fn=lambda _m: (
                MethodMemory(pointer="POST_2_R5", direction="rank"),
                False,
            ),
            requires_check_phrase=True,
        )

    # 2.R6 King approach. *
    approach_sq, gap = king_approach_square_rank(p, board.fen(), memory, "2.R6")
    if gap is not None:
        return SelectionResult(fen=board.fen(), memory_in=memory, candidates=(), gap=gap)
    assert approach_sq is not None
    if p.wk != approach_sq:
        target_king_sq = step_king_towards(p.wk, approach_sq)
        moves_r6 = [
            m for m in legal_piece_moves(board, p.wk)
            if m.to_square == target_king_sq
        ]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.R6",
            starred=True,
            moves=moves_r6,
            next_memory_fn=lambda _m: (next_r1, False),
        )

    # 2.R7 Rook waiting move. *
    edge_f = farthest_edge_file(fb)
    if fr != edge_f:
        moves_r7 = [m for m in rook_moves if chess.square_file(m.to_square) == edge_f]
    else:
        inward_f = 1 if edge_f == 0 else 6
        target_sq = chess.square(inward_f, rr)
        moves_r7 = [m for m in rook_moves if m.to_square == target_sq]

    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="2.R7",
        starred=True,
        moves=moves_r7,
        next_memory_fn=lambda _m: (next_r1, False),
    )


def eval_trap_mate_2_r5_1(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    fb = chess.square_file(p.bk)
    rook_moves = legal_piece_moves(board, p.wr)
    edge_f = farthest_edge_file(fb)
    if fr != edge_f:
        moves = [m for m in rook_moves if chess.square_file(m.to_square) == edge_f]
    else:
        inward_f = 1 if edge_f == 0 else 6
        target_sq = chess.square(inward_f, rr)
        moves = [m for m in rook_moves if m.to_square == target_sq]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="2.R5.1",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="MANOEUVRE_2_R5_2", direction="rank"),
            False,
        ),
    )


def eval_trap_mate_2_r5_2(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fb = chess.square_file(p.bk)
    moves = [
        m for m in legal_piece_moves(board, p.wr)
        if chess.square_file(m.to_square) == fb
    ]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="2.R5.2",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="TERMINAL_MATE_EXPECTED", direction="rank"),
            True,
        ),
    )


# ---------------------------------------------------------------------------
# Phase two: File Instructions (2.F1 - 2.F7) and Trap mate in file play
# ---------------------------------------------------------------------------


def farthest_edge_rank(bk_rank: int) -> int:
    """Return 7 (rank 8) if Black's king is on ranks 1-4, else 0 (rank 1)."""
    dist_1 = abs(bk_rank - 0)
    dist_8 = abs(bk_rank - 7)
    if dist_8 > dist_1:
        return 7
    if dist_1 > dist_8:
        return 0
    raise ValueError(f"Equidistant edge ranks for rank index {bk_rank}")


def king_approach_square_file(p: KRKPieces, fen: str, memory: MethodMemory, rule: str) -> Tuple[Optional[int], Optional[InstructionGap]]:
    """Locate the king approach square for file play, preserving its domain guard."""
    fr = chess.square_file(p.wr)
    fb, rb = chess.square_file(p.bk), chess.square_rank(p.bk)
    if abs(fb - fr) != 1:
        return None, InstructionGap(
            rule=rule,
            reason=(
                "King approach square undefined for file play: Black's king "
                f"(file {chess.FILE_NAMES[fb]}) is not on a file immediately next to "
                f"the rook's file ({chess.FILE_NAMES[fr]})."
            ),
            fen=fen,
            memory=memory,
        )
    # Step 1: opposite side of rook's file from Black's king, on Black's king's rank.
    step1_file = fr - 1 if fb == fr + 1 else fr + 1
    if not (0 <= step1_file <= 7):
        return None, InstructionGap(
            rule=rule,
            reason=(
                "King approach square step 1 leaves the board in file play "
                f"(rook on file {chess.FILE_NAMES[fr]}, Black's king on file {chess.FILE_NAMES[fb]})."
            ),
            fen=fen,
            memory=memory,
        )
    # Step 2: one square towards rank 8 if ranks 1-4, or towards rank 1 if ranks 5-8.
    step2_rank = rb + 1 if rb <= 3 else rb - 1
    return chess.square(step1_file, step2_rank), None


def eval_file_rules(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fw, rw = chess.square_file(p.wk), chess.square_rank(p.wk)
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    fb, rb = chess.square_file(p.bk), chess.square_rank(p.bk)
    rook_moves = legal_piece_moves(board, p.wr)
    next_f1 = MethodMemory(pointer="RULE_2_F1", direction="file")

    # 2.F1 Tighten the file cage. *
    if has_file_cage(p.wk, p.wr, p.bk):
        curr_depth = file_cage_depth(fr, fb)
        tightening_moves = [
            m for m in rook_moves
            if (not attacked_by_black_king(m.to_square, p.bk))
            and has_file_cage(p.wk, m.to_square, p.bk)
            and file_cage_depth(chess.square_file(m.to_square), fb) < curr_depth
        ]
        if tightening_moves:
            min_depth = min(
                file_cage_depth(chess.square_file(m.to_square), fb)
                for m in tightening_moves
            )
            best_moves = [
                m for m in tightening_moves
                if file_cage_depth(chess.square_file(m.to_square), fb) == min_depth
            ]
            return finalize_rule_candidates(
                board=board,
                memory=memory,
                rule="2.F1",
                starred=True,
                moves=best_moves,
                next_memory_fn=lambda _m: (next_f1, False),
            )

    # 2.F2 Tightening square attacked. *
    if abs(fb - fr) == 2 and abs(rb - rr) == 1:
        edge_r = farthest_edge_rank(rb)
        moves_f2 = [m for m in rook_moves if chess.square_rank(m.to_square) == edge_r]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.F2",
            starred=True,
            moves=moves_f2,
            next_memory_fn=lambda _m: (next_f1, False),
        )

    # 2.F3 Evade rook. *
    if attacked_by_black_king(p.wr, p.bk):
        edge_r = farthest_edge_rank(rb)
        moves_f3 = [m for m in rook_moves if chess.square_rank(m.to_square) == edge_r]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.F3",
            starred=True,
            moves=moves_f3,
            next_memory_fn=lambda _m: (next_f1, False),
        )

    # 2.F4 Check in king opposition. *
    if in_opposition(p.wk, p.bk):
        moves_f4 = [m for m in rook_moves if chess.square_file(m.to_square) == fb]

        def f4_next(_m: chess.Move) -> Tuple[MethodMemory, bool]:
            if fb in (0, 7):
                return MethodMemory(pointer="TERMINAL_MATE_EXPECTED", direction="file"), True
            return next_f1, False

        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.F4",
            starred=True,
            moves=moves_f4,
            next_memory_fn=f4_next,
            requires_check_phrase=True,
        )

    # 2.F5 Check with mate trap. *
    three_consec_files = (abs(fw - fb) == 2) and (fr * 2 == fw + fb)
    trap_ranks_hold = (rw == 2 and rb in (0, 1)) or (rw == 5 and rb in (6, 7))
    if three_consec_files and (fb not in (0, 7)) and trap_ranks_hold:
        moves_f5 = [m for m in rook_moves if chess.square_file(m.to_square) == fb]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.F5",
            starred=True,
            moves=moves_f5,
            next_memory_fn=lambda _m: (
                MethodMemory(pointer="POST_2_F5", direction="file"),
                False,
            ),
            requires_check_phrase=True,
        )

    # 2.F6 King approach. *
    approach_sq, gap = king_approach_square_file(p, board.fen(), memory, "2.F6")
    if gap is not None:
        return SelectionResult(fen=board.fen(), memory_in=memory, candidates=(), gap=gap)
    assert approach_sq is not None
    if p.wk != approach_sq:
        target_king_sq = step_king_towards(p.wk, approach_sq)
        moves_f6 = [
            m for m in legal_piece_moves(board, p.wk)
            if m.to_square == target_king_sq
        ]
        return finalize_rule_candidates(
            board=board,
            memory=memory,
            rule="2.F6",
            starred=True,
            moves=moves_f6,
            next_memory_fn=lambda _m: (next_f1, False),
        )

    # 2.F7 Rook waiting move. *
    edge_r = farthest_edge_rank(rb)
    if rr != edge_r:
        moves_f7 = [m for m in rook_moves if chess.square_rank(m.to_square) == edge_r]
    else:
        inward_r = 1 if edge_r == 0 else 6
        target_sq = chess.square(fr, inward_r)
        moves_f7 = [m for m in rook_moves if m.to_square == target_sq]

    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="2.F7",
        starred=True,
        moves=moves_f7,
        next_memory_fn=lambda _m: (next_f1, False),
    )


def eval_trap_mate_2_f5_1(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    fr, rr = chess.square_file(p.wr), chess.square_rank(p.wr)
    rb = chess.square_rank(p.bk)
    rook_moves = legal_piece_moves(board, p.wr)
    edge_r = farthest_edge_rank(rb)
    if rr != edge_r:
        moves = [m for m in rook_moves if chess.square_rank(m.to_square) == edge_r]
    else:
        inward_r = 1 if edge_r == 0 else 6
        target_sq = chess.square(fr, inward_r)
        moves = [m for m in rook_moves if m.to_square == target_sq]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="2.F5.1",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="MANOEUVRE_2_F5_2", direction="file"),
            False,
        ),
    )


def eval_trap_mate_2_f5_2(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    rb = chess.square_rank(p.bk)
    moves = [
        m for m in legal_piece_moves(board, p.wr)
        if chess.square_rank(m.to_square) == rb
    ]
    return finalize_rule_candidates(
        board=board,
        memory=memory,
        rule="2.F5.2",
        starred=True,
        moves=moves,
        next_memory_fn=lambda _m: (
            MethodMemory(pointer="TERMINAL_MATE_EXPECTED", direction="file"),
            True,
        ),
    )


# ---------------------------------------------------------------------------
# Phase two entry ("Select rank or file") and top-level selector dispatch
# ---------------------------------------------------------------------------


def eval_phase_two_entry(board: chess.Board, p: KRKPieces, memory: MethodMemory) -> SelectionResult:
    """Enter Phase two and apply 'Select rank or file' before the first Phase-two move."""
    rc = has_rank_cage(p.wk, p.wr, p.bk)
    fc = has_file_cage(p.wk, p.wr, p.bk)

    if rc and not fc:
        res = eval_rank_rules(board, p, MethodMemory(pointer="RULE_2_R1", direction="rank"))
        return SelectionResult(
            fen=res.fen,
            memory_in=memory,
            candidates=res.candidates,
            gap=res.gap,
            multiplicity_violations=res.multiplicity_violations,
        )

    if fc and not rc:
        res = eval_file_rules(board, p, MethodMemory(pointer="RULE_2_F1", direction="file"))
        return SelectionResult(
            fen=res.fen,
            memory_in=memory,
            candidates=res.candidates,
            gap=res.gap,
            multiplicity_violations=res.multiplicity_violations,
        )

    if rc and fc:
        res_r = eval_rank_rules(board, p, MethodMemory(pointer="RULE_2_R1", direction="rank"))
        if res_r.gap is not None:
            return SelectionResult(fen=board.fen(), memory_in=memory, candidates=(), gap=res_r.gap)
        res_f = eval_file_rules(board, p, MethodMemory(pointer="RULE_2_F1", direction="file"))
        if res_f.gap is not None:
            return SelectionResult(fen=board.fen(), memory_in=memory, candidates=(), gap=res_f.gap)
        return SelectionResult(
            fen=board.fen(),
            memory_in=memory,
            candidates=res_r.candidates + res_f.candidates,
            gap=None,
            multiplicity_violations=res_r.multiplicity_violations + res_f.multiplicity_violations,
        )

    return SelectionResult(
        fen=board.fen(),
        memory_in=memory,
        candidates=(),
        gap=InstructionGap(
            rule="PHASE_2_SELECT_DIRECTION",
            reason=(
                "Entered Phase two 'Select rank or file', which assumes at least one "
                "half cage exists ('Otherwise, both half cages exist'), but neither "
                "a rank cage nor a file cage exists."
            ),
            fen=board.fen(),
            memory=memory,
        ),
    )


def select_candidates(
    board_or_fen: chess.Board | str,
    memory: MethodMemory = MethodMemory(),
    raise_on_gap: bool = False,
) -> SelectionResult:
    """Return every candidate move the written instructions allow from `(board, memory)`.

    Args:
        board_or_fen: `chess.Board` or FEN string with White to move.
        memory: Current `MethodMemory` state (defaults to `MethodMemory("INITIAL", None)`).
        raise_on_gap: If True, raise `InstructionGapError` when `result.gap` is present.
    """
    board = chess.Board(board_or_fen) if isinstance(board_or_fen, str) else board_or_fen.copy(stack=False)
    try:
        p = extract_krk_pieces(board, memory)
    except InstructionGapError as exc:
        if raise_on_gap:
            raise
        return SelectionResult(fen=board.fen(), memory_in=memory, candidates=(), gap=exc.gap)

    ptr = memory.pointer

    if ptr == "INITIAL":
        if phase_zero_entry_holds(p):
            res = eval_phase_zero(board, p, memory)
        elif phase_one_entry_holds(p):
            res = eval_phase_one_rules(board, p, memory)
        else:
            res = eval_phase_two_entry(board, p, memory)

    elif ptr == "PHASE_1":
        if phase_one_entry_holds(p):
            res = eval_phase_one_rules(board, p, memory)
        else:
            res = eval_phase_two_entry(board, p, memory)

    elif ptr == "RULE_1_1":
        res = eval_phase_one_rules(board, p, memory)

    elif ptr == "PHASE_2":
        res = eval_phase_two_entry(board, p, memory)

    elif ptr == "RULE_2_R1":
        if memory.direction not in (None, "rank"):
            raise ValueError(f"Inconsistent memory: pointer={ptr} with direction={memory.direction}")
        res = eval_rank_rules(board, p, memory)

    elif ptr == "RULE_2_F1":
        if memory.direction not in (None, "file"):
            raise ValueError(f"Inconsistent memory: pointer={ptr} with direction={memory.direction}")
        res = eval_file_rules(board, p, memory)

    elif ptr == "POST_2_R5":
        if has_rank_cage(p.wk, p.wr, p.bk):
            sub = eval_rank_rules(board, p, MethodMemory(pointer="RULE_2_R1", direction="rank"))
            res = SelectionResult(
                fen=sub.fen,
                memory_in=memory,
                candidates=sub.candidates,
                gap=sub.gap,
                multiplicity_violations=sub.multiplicity_violations,
            )
        else:
            res = eval_trap_mate_2_r5_1(board, p, memory)

    elif ptr == "POST_2_F5":
        if has_file_cage(p.wk, p.wr, p.bk):
            sub = eval_file_rules(board, p, MethodMemory(pointer="RULE_2_F1", direction="file"))
            res = SelectionResult(
                fen=sub.fen,
                memory_in=memory,
                candidates=sub.candidates,
                gap=sub.gap,
                multiplicity_violations=sub.multiplicity_violations,
            )
        else:
            res = eval_trap_mate_2_f5_1(board, p, memory)

    elif ptr == "MANOEUVRE_0_1_2":
        res = eval_manoeuvre_0_1_2(board, p, memory)
    elif ptr == "MANOEUVRE_0_1_3":
        res = eval_manoeuvre_0_1_3(board, p, memory)
    elif ptr == "MANOEUVRE_0_2_2":
        res = eval_manoeuvre_0_2_2(board, p, memory)
    elif ptr == "MANOEUVRE_0_2_3":
        res = eval_manoeuvre_0_2_3(board, p, memory)
    elif ptr == "MANOEUVRE_2_R5_2":
        res = eval_trap_mate_2_r5_2(board, p, memory)
    elif ptr == "MANOEUVRE_2_F5_2":
        res = eval_trap_mate_2_f5_2(board, p, memory)
    elif ptr == "TERMINAL_MATE_EXPECTED":
        res = SelectionResult(
            fen=board.fen(),
            memory_in=memory,
            candidates=(),
            gap=InstructionGap(
                rule="TERMINAL_MATE_EXPECTED",
                reason="Previous rule prescribed checkmate with no further continuation, but play continued.",
                fen=board.fen(),
                memory=memory,
            ),
        )
    else:
        raise ValueError(f"Unknown MethodMemory pointer: {ptr!r}")

    if raise_on_gap and res.gap is not None:
        raise InstructionGapError(res.gap)
    return res


# ---------------------------------------------------------------------------
# Command-line interface for single-position inspection and local checks
# ---------------------------------------------------------------------------


def _format_result_text(res: SelectionResult) -> str:
    lines = [
        f"FEN:    {res.fen}",
        f"Memory: {res.memory_in.short_label()}",
    ]
    if res.gap is not None:
        lines.append(f"GAP:    [{res.gap.rule}] {res.gap.reason}")
        return "\n".join(lines)
    if res.multiplicity_violations:
        lines.append(f"MULTIPLICITY VIOLATIONS: {', '.join(res.multiplicity_violations)}")
    lines.append(f"Candidates ({len(res.candidates)}):")
    for idx, c in enumerate(res.candidates):
        star_txt = "*" if c.starred else "choice"
        flags_txt = f" FLAGS={list(c.compliance_flags)}" if c.compliance_flags else ""
        lines.append(
            f"  [{idx}] {c.san:<5} ({c.uci})  rule={c.rule:<6} ({star_txt})  "
            f"next=({c.next_memory.short_label()}){flags_txt}"
        )
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description="KRK half-board independent literal move selector."
    )
    parser.add_argument(
        "--fen",
        type=str,
        help="FEN string (White to move, KRK without castling rights).",
    )
    parser.add_argument(
        "--pointer",
        type=str,
        default="INITIAL",
        help="MethodMemory pointer (default: INITIAL).",
    )
    parser.add_argument(
        "--direction",
        type=str,
        choices=["rank", "file"],
        default=None,
        help="Remembered Phase two direction ('rank' or 'file').",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output.",
    )
    parser.add_argument(
        "--self-check",
        action="store_true",
        help="Run a small set of local single-position and short-line checks.",
    )
    parser.add_argument(
        "--moves",
        nargs="*",
        default=None,
        help=(
            "Optional alternating UCI move sequence from --fen (w1 b1 w2 b2 ...). "
            "Validates each White move against allowed candidates and prints the "
            "selecting rule and remembered state on every White turn. Append ':rank' "
            "or ':file' to a White UCI move if needed to disambiguate direction ties."
        ),
    )
    args = parser.parse_args(argv)

    if args.self_check:
        sample_cases = [
            ("Phase 0 (0.1 file opposition corner)", "k7/1R6/K7/8/8/8/8/8 w - - 0 1", MethodMemory()),
            ("Phase 0 (0.2 rank opposition corner)", "k1K5/3R4/8/8/8/8/8/8 w - - 0 1", MethodMemory()),
            ("Phase 1 (1.1 tied rank & file cage)", "8/8/8/4k3/8/2K5/8/7R w - - 0 1", MethodMemory()),
            ("Phase 1 (1.2 reach the edge)", "8/1k6/8/1K6/1R6/8/8/8 w - - 0 1", MethodMemory()),
            ("Phase 2 (both cages exist at start)", "8/4k3/8/3R4/2K5/8/8/8 w - - 0 1", MethodMemory()),
            ("Phase 2 (2.R5 check with mate trap)", "8/8/8/8/1k6/4R3/2K5/8 w - - 0 1", MethodMemory()),
        ]
        for label, fen, mem in sample_cases:
            print(f"=== {label} ===")
            res = select_candidates(fen, mem)
            print(_format_result_text(res))
            print()
        return 0

    if not args.fen:
        parser.error("Provide --fen '<FEN>' or --self-check.")

    mem = MethodMemory(pointer=args.pointer, direction=args.direction)

    if args.moves is not None:
        board = chess.Board(args.fen)
        move_no = 1
        idx = 0
        while idx < len(args.moves):
            raw_w = args.moves[idx]
            if ":" in raw_w:
                w_uci, req_dir = raw_w.split(":", 1)
            else:
                w_uci, req_dir = raw_w, None

            res = select_candidates(board, mem)
            if res.gap is not None:
                print(_format_result_text(res))
                return 2

            matches = [
                c for c in res.candidates
                if c.uci == w_uci and (req_dir is None or c.next_memory.direction == req_dir)
            ]
            if not matches:
                allowed = ", ".join(f"{c.uci}[{c.rule}]" for c in res.candidates)
                print(
                    f"Move {move_no}: White move {raw_w!r} not in allowed candidates "
                    f"({allowed}) at FEN {board.fen()}"
                )
                return 2
            if len(matches) > 1:
                print(
                    f"Move {move_no}: White move {w_uci!r} matches multiple direction branches; "
                    f"specify '{w_uci}:rank' or '{w_uci}:file'."
                )
                return 2

            chosen = matches[0]
            all_cands_str = ", ".join(f"{c.san}({c.uci}:{c.rule})" for c in res.candidates)
            flags_str = f" FLAGS={list(chosen.compliance_flags)}" if chosen.compliance_flags else ""
            print(
                f"{move_no}. {chosen.san:<5} ({chosen.uci}) | rule={chosen.rule:<6} | "
                f"state_in=({mem.short_label()}) -> state_out=({chosen.next_memory.short_label()}) | "
                f"allowed=[{all_cands_str}] | fen_before={board.fen()}{flags_str}"
            )
            board.push(chosen.move)
            mem = chosen.next_memory
            idx += 1

            if idx < len(args.moves):
                b_uci = args.moves[idx]
                b_move = chess.Move.from_uci(b_uci)
                if b_move not in board.legal_moves:
                    print(f"Move {move_no}...: Illegal Black move {b_uci!r} at FEN {board.fen()}")
                    return 2
                b_san = board.san(b_move)
                board.push(b_move)
                print(f"{move_no}... {b_san:<5} ({b_uci})")
                idx += 1
                move_no += 1

        if board.is_checkmate():
            print(f"Result: 1-0 (checkmate) | final_fen={board.fen()}")
        elif board.is_game_over(claim_draw=False):
            print(f"Result: {board.result()} (game over, non-mate) | final_fen={board.fen()}")
        else:
            print(f"Line ended (in progress) | next_state=({mem.short_label()}) | fen={board.fen()}")
        return 0
    res = select_candidates(args.fen, mem)
    if args.json:
        payload = {
            "fen": res.fen,
            "memory_in": {"pointer": res.memory_in.pointer, "direction": res.memory_in.direction},
            "gap": (
                {"rule": res.gap.rule, "reason": res.gap.reason}
                if res.gap is not None
                else None
            ),
            "multiplicity_violations": list(res.multiplicity_violations),
            "candidates": [
                {
                    "uci": c.uci,
                    "san": c.san,
                    "rule": c.rule,
                    "starred": c.starred,
                    "next_memory": {
                        "pointer": c.next_memory.pointer,
                        "direction": c.next_memory.direction,
                    },
                    "authorizes_termination": c.authorizes_termination,
                    "compliance_flags": list(c.compliance_flags),
                }
                for c in res.candidates
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_format_result_text(res))
    return 0 if res.gap is None else 2


if __name__ == "__main__":
    raise SystemExit(main())
