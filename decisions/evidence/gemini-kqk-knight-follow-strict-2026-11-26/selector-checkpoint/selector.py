"""Literal implementation of the KQK Knight Follow method from instructions.md."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple
import chess

CORNERS: Tuple[int, ...] = (chess.A8, chess.H8, chess.A1, chess.H1)

CORNER_NAMES: Dict[int, str] = {
    chess.A8: "a8",
    chess.H8: "h8",
    chess.A1: "a1",
    chess.H1: "h1",
}

LOCK_SQUARES: Dict[int, Tuple[int, int]] = {
    chess.A8: (chess.D7, chess.B5),
    chess.H8: (chess.E7, chess.G5),
    chess.A1: (chess.D2, chess.B4),
    chess.H1: (chess.E2, chess.G4),
}

SUPPORT_MATING_SQUARE: Dict[int, int] = {
    chess.A8: chess.C6,
    chess.H8: chess.F6,
    chess.A1: chess.C3,
    chess.H1: chess.F3,
}

MATING_SQUARE: Dict[int, int] = {
    chess.A8: chess.B7,
    chess.H8: chess.G7,
    chess.A1: chess.B2,
    chess.H1: chess.G2,
}

SINGLE_MOVE_RULES = {"0.1", "3.1", "3.2", "3.3", "4.1", "4.2"}

RULE_ORDER_BY_PHASE: Dict[int, Tuple[str, ...]] = {
    0: ("0.1",),
    1: ("1.1", "1.2", "1.3"),
    2: ("2.1", "2.2"),
    3: ("3.1", "3.2", "3.3", "3.4", "3.5"),
    4: ("4.1", "4.2"),
}


class InstructionGapError(Exception):
    """Raised when a genuine gap in the instructions leaves candidates undetermined."""

    def __init__(self, rule: str, fen: str, message: str):
        super().__init__(f"[INSTRUCTION GAP in {rule} at {fen}] {message}")
        self.rule = rule
        self.fen = fen
        self.message = message


@dataclass(frozen=True)
class MethodState:
    """Remembered state between White moves.

    mode:
      - 'phase': enter starting from `phase` (checking entry conditions forward).
      - 'rule': resume directly at `rule` without rechecking the phase entry condition.
      - 'post_1_2': after 1.2 and Black's reply, check if valid quarter cage -> phase 2 else rule 1.1.
      - 'post_2_2': after 2.2 and Black's reply, check if queen at knight distance -> phase 3 else rule 2.1.
      - 'terminal': game ended by explicit mate rule (0.1 or 4.2).
    """

    mode: str = "phase"
    target: str = "0"
    last_rule: Optional[str] = None

    def describe(self) -> str:
        if self.mode == "phase":
            return f"proceed_to_phase({self.target})"
        if self.mode == "rule":
            return f"continue_with({self.target})"
        if self.mode == "post_1_2":
            return "after_1.2(if valid_quarter_cage -> phase 2 else 1.1)"
        if self.mode == "post_2_2":
            return "after_2.2(if knight_distance -> phase 3 else 2.1)"
        if self.mode == "terminal":
            return f"terminal_after({self.target})"
        return f"{self.mode}:{self.target}"


@dataclass
class CandidateChoice:
    move: chess.Move
    rule: str
    phase: int
    next_state: MethodState
    creates_target_cage: bool = False


@dataclass
class SelectionResult:
    fen: str
    state_before: MethodState
    resolved_entry: str
    phase: int
    rule: str
    candidates: List[CandidateChoice]
    single_move_claimed: bool
    single_move_violation: Optional[str] = None
    continuation_mismatches: List[str] = field(default_factory=list)


def get_queen_square(board: chess.Board) -> int:
    queens = list(board.pieces(chess.QUEEN, chess.WHITE))
    if len(queens) != 1:
        raise ValueError(f"Expected exactly 1 White queen, found {len(queens)} in {board.fen()}")
    return queens[0]


def is_guarded_by_our_king(board: chess.Board, sq: int) -> bool:
    wk = board.king(chess.WHITE)
    return chess.square_distance(wk, sq) == 1


def is_attacked_by_black_king(board: chess.Board, sq: int) -> bool:
    bk = board.king(chess.BLACK)
    return chess.square_distance(bk, sq) == 1


def is_free_corner(board: chess.Board, sq: int) -> bool:
    return sq in CORNERS and board.piece_at(sq) is None


def is_knight_distance_sq(sq1: int, sq2: int) -> bool:
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (df, dr) in ((1, 2), (2, 1))


def is_queen_at_knight_distance(board: chess.Board) -> bool:
    q_sq = get_queen_square(board)
    bk_sq = board.king(chess.BLACK)
    return is_knight_distance_sq(q_sq, bk_sq)


def in_rect(sq: int, c1: int, c2: int) -> bool:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    f1, r1 = chess.square_file(c1), chess.square_rank(c1)
    f2, r2 = chess.square_file(c2), chess.square_rank(c2)
    return min(f1, f2) <= f <= max(f1, f2) and min(r1, r2) <= r <= max(r1, r2)


def is_quarter_cage(board: chess.Board, corner: int) -> bool:
    q_sq = get_queen_square(board)
    wk_sq = board.king(chess.WHITE)
    bk_sq = board.king(chess.BLACK)
    if not in_rect(bk_sq, q_sq, corner):
        return False
    if chess.square_file(bk_sq) == chess.square_file(q_sq):
        return False
    if chess.square_rank(bk_sq) == chess.square_rank(q_sq):
        return False
    if in_rect(wk_sq, q_sq, corner):
        return False
    return True


def is_valid_quarter_cage(board: chess.Board, corner: int) -> bool:
    if not is_quarter_cage(board, corner):
        return False
    q_sq = get_queen_square(board)
    df = abs(chess.square_file(q_sq) - chess.square_file(corner))
    dr = abs(chess.square_rank(q_sq) - chess.square_rank(corner))
    if (df, dr) == (1, 1):
        return False
    if (df, dr) in ((1, 2), (2, 1)):
        return False
    return True


def get_valid_quarter_cage_corners(board: chess.Board) -> List[int]:
    return [c for c in CORNERS if is_valid_quarter_cage(board, c)]


def is_target_cage(board: chess.Board, corner: int) -> bool:
    if not is_valid_quarter_cage(board, corner):
        return False
    q_sq = get_queen_square(board)
    return q_sq in LOCK_SQUARES[corner]


def get_target_cage_corners(board: chess.Board) -> List[int]:
    return [c for c in CORNERS if is_target_cage(board, c)]


def get_king_free_edge_lines(board: chess.Board) -> List[Tuple[str, int]]:
    """Returns list of ('rank'|'file', index) for king-free outer lines."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)
    lines: List[Tuple[str, int]] = []
    if wk_r != 0 and bk_r != 0:
        lines.append(("rank", 0))  # rank 1
    if wk_r != 7 and bk_r != 7:
        lines.append(("rank", 7))  # rank 8
    if wk_f != 0 and bk_f != 0:
        lines.append(("file", 0))  # a-file
    if wk_f != 7 and bk_f != 7:
        lines.append(("file", 7))  # h-file
    return lines


def square_on_edge_line(sq: int, line: Tuple[str, int]) -> bool:
    kind, idx = line
    if kind == "rank":
        return chess.square_rank(sq) == idx
    return chess.square_file(sq) == idx


def phase_entry_holds(board: chess.Board, phase: int) -> bool:
    if phase == 0:
        bk = board.king(chess.BLACK)
        if bk not in CORNERS:
            return False
        diag_sq = MATING_SQUARE[bk]
        if not is_guarded_by_our_king(board, diag_sq):
            return False
        q_sq = get_queen_square(board)
        return chess.Move(q_sq, diag_sq) in board.legal_moves
    if phase == 1:
        return len(get_valid_quarter_cage_corners(board)) == 0
    if phase == 2:
        return (
            len(get_valid_quarter_cage_corners(board)) > 0
            and len(get_target_cage_corners(board)) == 0
            and not is_queen_at_knight_distance(board)
        )
    if phase == 3:
        return len(get_target_cage_corners(board)) == 0
    if phase == 4:
        return len(get_target_cage_corners(board)) > 0
    raise ValueError(f"Unknown phase {phase}")


def resolve_entry(board: chess.Board, state: MethodState) -> Tuple[int, str, str]:
    """Resolves which (phase, start_rule, description) to start checking from."""
    if state.mode == "terminal":
        raise InstructionGapError(
            state.target, board.fen(), "Method already reached a terminal state."
        )

    if state.mode == "post_1_2":
        if len(get_valid_quarter_cage_corners(board)) > 0:
            return resolve_entry(board, MethodState("phase", "2", state.last_rule))
        return (1, "1.1", "continue_with(1.1) [after 1.2: no valid quarter cage]")

    if state.mode == "post_2_2":
        if is_queen_at_knight_distance(board):
            return resolve_entry(board, MethodState("phase", "3", state.last_rule))
        return (2, "2.1", "continue_with(2.1) [after 2.2: queen not at knight distance]")

    if state.mode == "rule":
        rule = state.target
        phase = int(rule.split(".")[0])
        return (phase, rule, f"continue_with({rule}) [no phase entry recheck]")

    if state.mode == "phase":
        start_phase = int(state.target)
        for p in range(start_phase, 5):
            if phase_entry_holds(board, p):
                first_rule = RULE_ORDER_BY_PHASE[p][0]
                return (p, first_rule, f"enter_phase({p}) -> {first_rule}")
        raise InstructionGapError(
            f"phase>={start_phase}",
            board.fen(),
            f"No phase from {start_phase} to 4 had its entry condition satisfied.",
        )

    raise ValueError(f"Unknown MethodState mode: {state.mode}")


def candidates_for_rule(board: chess.Board, rule: str) -> List[CandidateChoice]:
    q_sq = get_queen_square(board)
    wk_sq = board.king(chess.WHITE)
    bk_sq = board.king(chess.BLACK)
    queen_moves = [m for m in board.legal_moves if m.from_square == q_sq]
    king_moves = [m for m in board.legal_moves if m.from_square == wk_sq]

    if rule == "0.1":
        if bk_sq not in CORNERS:
            return []
        target_sq = MATING_SQUARE[bk_sq]
        out: List[CandidateChoice] = []
        for m in queen_moves:
            if m.to_square == target_sq:
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="0.1",
                        phase=0,
                        next_state=MethodState("terminal", "0.1", "0.1"),
                    )
                )
        return out

    if rule == "1.1":
        out = []
        for m in queen_moves:
            dest = m.to_square
            if not (
                is_guarded_by_our_king(board, dest)
                or not is_attacked_by_black_king(board, dest)
            ):
                continue
            b2 = board.copy(stack=False)
            b2.push(m)
            if len(get_valid_quarter_cage_corners(b2)) > 0:
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="1.1",
                        phase=1,
                        next_state=MethodState("phase", "2", "1.1"),
                    )
                )
        return out

    if rule == "1.2":
        kf_lines = get_king_free_edge_lines(board)
        if q_sq in CORNERS or any(square_on_edge_line(q_sq, ln) for ln in kf_lines):
            return []
        out = []
        for m in queen_moves:
            dest = m.to_square
            if is_attacked_by_black_king(board, dest):
                continue
            if any(square_on_edge_line(dest, ln) for ln in kf_lines):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="1.2",
                        phase=1,
                        next_state=MethodState("post_1_2", "1.2", "1.2"),
                    )
                )
        return out

    if rule == "1.3":
        out = []
        for m in queen_moves:
            dest = m.to_square
            if is_free_corner(board, dest) and not is_attacked_by_black_king(board, dest):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="1.3",
                        phase=1,
                        next_state=MethodState("rule", "1.1", "1.3"),
                    )
                )
        return out

    if rule == "2.1":
        current_corners = get_valid_quarter_cage_corners(board)
        if not current_corners:
            raise InstructionGapError(
                "2.1",
                board.fen(),
                "Rule 2.1 requires keeping a valid quarter cage with the same corner, "
                "but no valid quarter cage is present.",
            )
        out = []
        for m in queen_moves:
            dest = m.to_square
            if not is_knight_distance_sq(dest, bk_sq):
                continue
            b2 = board.copy(stack=False)
            b2.push(m)
            if any(is_valid_quarter_cage(b2, c) for c in current_corners):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="2.1",
                        phase=2,
                        next_state=MethodState("phase", "3", "2.1"),
                    )
                )
        return out

    if rule == "2.2":
        current_corners = get_valid_quarter_cage_corners(board)
        if not current_corners:
            raise InstructionGapError(
                "2.2",
                board.fen(),
                "Rule 2.2 requires keeping a valid quarter cage with the same corner, "
                "but no valid quarter cage is present.",
            )
        bk_f, bk_r = chess.square_file(bk_sq), chess.square_rank(bk_sq)
        out = []
        for m in queen_moves:
            dest = m.to_square
            df = abs(chess.square_file(dest) - bk_f)
            dr = abs(chess.square_rank(dest) - bk_r)
            if df != 1 and dr != 1:
                continue
            if not (
                is_guarded_by_our_king(board, dest)
                or not is_attacked_by_black_king(board, dest)
            ):
                continue
            b2 = board.copy(stack=False)
            b2.push(m)
            if any(is_valid_quarter_cage(b2, c) for c in current_corners):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="2.2",
                        phase=2,
                        next_state=MethodState("post_2_2", "2.2", "2.2"),
                    )
                )
        return out

    if rule == "3.1":
        if bk_sq not in CORNERS:
            return []
        lock_sqs = LOCK_SQUARES[bk_sq]
        out = []
        for m in queen_moves:
            if m.to_square in lock_sqs:
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="3.1",
                        phase=3,
                        next_state=MethodState("rule", "4.1", "3.1"),
                    )
                )
        return out

    if rule == "3.2":
        q_r = chess.square_rank(q_sq)
        q_f = chess.square_file(q_sq)
        if q_r not in (0, 7) or not is_queen_at_knight_distance(board):
            return []
        out = []
        for m in queen_moves:
            dest = m.to_square
            if chess.square_file(dest) == q_f and is_knight_distance_sq(dest, bk_sq):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="3.2",
                        phase=3,
                        next_state=MethodState("rule", "3.1", "3.2"),
                    )
                )
        return out

    if rule == "3.3":
        q_r = chess.square_rank(q_sq)
        q_f = chess.square_file(q_sq)
        if q_f not in (0, 7) or not is_queen_at_knight_distance(board):
            return []
        out = []
        for m in queen_moves:
            dest = m.to_square
            if chess.square_rank(dest) == q_r and is_knight_distance_sq(dest, bk_sq):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="3.3",
                        phase=3,
                        next_state=MethodState("rule", "3.1", "3.3"),
                    )
                )
        return out

    if rule == "3.4":
        current_corners = get_valid_quarter_cage_corners(board)
        if not current_corners:
            raise InstructionGapError(
                "3.4",
                board.fen(),
                "Rule 3.4 requires keeping a valid quarter cage with the same corner, "
                "but no valid quarter cage is present.",
            )
        out = []
        for m in queen_moves:
            dest = m.to_square
            if not is_knight_distance_sq(dest, bk_sq):
                continue
            b2 = board.copy(stack=False)
            b2.push(m)
            if any(is_valid_quarter_cage(b2, c) for c in current_corners):
                has_target = len(get_target_cage_corners(b2)) > 0
                next_rule = "4.1" if has_target else "3.1"
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="3.4",
                        phase=3,
                        next_state=MethodState("rule", next_rule, "3.4"),
                        creates_target_cage=has_target,
                    )
                )
        return out

    if rule == "3.5":
        current_corners = get_valid_quarter_cage_corners(board)
        if len(current_corners) != 1:
            raise InstructionGapError(
                "3.5",
                board.fen(),
                f"Rule 3.5 refers to 'the valid quarter cage', found {len(current_corners)}.",
            )
        c = current_corners[0]
        out = []
        for m in king_moves:
            if not in_rect(m.to_square, q_sq, c):
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="3.5",
                        phase=3,
                        next_state=MethodState("rule", "3.1", "3.5"),
                    )
                )
        return out

    if rule == "4.1":
        target_corners = get_target_cage_corners(board)
        if len(target_corners) != 1:
            raise InstructionGapError(
                "4.1",
                board.fen(),
                f"Phase 4 requires 'the target cage', found {len(target_corners)} target cages.",
            )
        c = target_corners[0]
        supp_sq = SUPPORT_MATING_SQUARE[c]
        if wk_sq == supp_sq:
            return []
        wk_f, wk_r = chess.square_file(wk_sq), chess.square_rank(wk_sq)
        s_f, s_r = chess.square_file(supp_sq), chess.square_rank(supp_sq)
        df = 0 if s_f == wk_f else (1 if s_f > wk_f else -1)
        dr = 0 if s_r == wk_r else (1 if s_r > wk_r else -1)

        desired_squares: List[int] = []
        if wk_f == s_f or wk_r == s_r:
            desired_squares.append(chess.square(wk_f + df, wk_r + dr))
        else:
            diag_sq = chess.square(wk_f + df, wk_r + dr)
            if not in_rect(diag_sq, q_sq, c):
                desired_squares.append(diag_sq)
            else:
                for cand_sq in (chess.square(wk_f + df, wk_r), chess.square(wk_f, wk_r + dr)):
                    if not in_rect(cand_sq, q_sq, c):
                        desired_squares.append(cand_sq)

        out = []
        for m in king_moves:
            if m.to_square in desired_squares:
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="4.1",
                        phase=4,
                        next_state=MethodState("rule", "4.1", "4.1"),
                    )
                )
        return out

    if rule == "4.2":
        target_corners = get_target_cage_corners(board)
        if len(target_corners) != 1:
            raise InstructionGapError(
                "4.2",
                board.fen(),
                f"Phase 4 requires 'the target cage', found {len(target_corners)} target cages.",
            )
        c = target_corners[0]
        mate_sq = MATING_SQUARE[c]
        out = []
        for m in queen_moves:
            if m.to_square == mate_sq:
                out.append(
                    CandidateChoice(
                        move=m,
                        rule="4.2",
                        phase=4,
                        next_state=MethodState("terminal", "4.2", "4.2"),
                    )
                )
        return out

    raise ValueError(f"Unknown rule {rule}")


def select_moves(board: chess.Board, state: Optional[MethodState] = None) -> SelectionResult:
    """Selects White's candidate moves literally according to instructions.md."""
    if state is None:
        state = MethodState("phase", "0", None)

    phase, start_rule, resolved_desc = resolve_entry(board, state)
    phase_rules = RULE_ORDER_BY_PHASE[phase]
    start_idx = phase_rules.index(start_rule)

    for rule in phase_rules[start_idx:]:
        cands = candidates_for_rule(board, rule)
        if cands:
            single_claimed = rule in SINGLE_MOVE_RULES
            single_violation = None
            if single_claimed and len(cands) != 1:
                single_violation = (
                    f"Rule {rule} is marked (*) claiming exactly 1 move, "
                    f"but supplied {len(cands)} moves: {[c.move.uci() for c in cands]}"
                )
            mismatches: List[str] = []
            for c in cands:
                b2 = board.copy(stack=False)
                b2.push(c.move)
                if c.next_state.mode == "terminal":
                    if not b2.is_checkmate():
                        mismatches.append(
                            f"Rule {rule} move {c.move.uci()} claims 'This is mate' "
                            f"but resulting position is not checkmate."
                        )
                else:
                    if b2.is_game_over():
                        outcome = "checkmate" if b2.is_checkmate() else "stalemate/draw"
                        mismatches.append(
                            f"DEEP RED CONTINUATION MISMATCH: Rule {rule} move {c.move.uci()} "
                            f"prescribes continuation '{c.next_state.describe()}' after Black's move, "
                            f"but White's move ends the game immediately by {outcome}."
                        )
            return SelectionResult(
                fen=board.fen(),
                state_before=state,
                resolved_entry=resolved_desc,
                phase=phase,
                rule=rule,
                candidates=cands,
                single_move_claimed=single_claimed,
                single_move_violation=single_violation,
                continuation_mismatches=mismatches,
            )

    raise InstructionGapError(
        f"phase_{phase}_from_{start_rule}",
        board.fen(),
        f"One pass through applicable rules in phase {phase} starting at {start_rule} supplied no move.",
    )


if __name__ == "__main__":
    import sys

    fen = sys.argv[1] if len(sys.argv) > 1 else "k7/8/2K5/8/8/8/8/7Q w - - 0 1"
    mode = sys.argv[2] if len(sys.argv) > 2 else "phase"
    target = sys.argv[3] if len(sys.argv) > 3 else "0"
    b = chess.Board(fen)
    res = select_moves(b, MethodState(mode, target))
    print(f"FEN: {res.fen}")
    print(f"Entry: {res.resolved_entry} -> Rule {res.rule} (Phase {res.phase})")
    print(f"Candidates ({len(res.candidates)}): {[c.move.uci() for c in res.candidates]}")
    if res.single_move_violation:
        print(f"SINGLE-MOVE VIOLATION: {res.single_move_violation}")
    for mm in res.continuation_mismatches:
        print(mm)
