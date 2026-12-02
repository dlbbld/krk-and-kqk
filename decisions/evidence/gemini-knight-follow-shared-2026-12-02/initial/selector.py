"""Literal selector implementation for KQK knight follow."""

import chess

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)

CORNER_DIAG = {
    chess.A8: chess.B7,
    chess.H8: chess.G7,
    chess.A1: chess.B2,
    chess.H1: chess.G2,
}

LOCK_SQUARES = {
    chess.A8: (chess.D7, chess.B5),
    chess.H8: (chess.E7, chess.G5),
    chess.A1: (chess.D2, chess.B4),
    chess.H1: (chess.E2, chess.G4),
}

SUPPORT_MATING_SQUARE = {
    chess.A8: chess.C6,
    chess.H8: chess.F6,
    chess.A1: chess.C3,
    chess.H1: chess.F3,
}

MATING_SQUARE = {
    chess.A8: chess.B7,
    chess.H8: chess.G7,
    chess.A1: chess.B2,
    chess.H1: chess.G2,
}


def _pieces(board: chess.Board):
    """Return (wq, wk, bk) squares from a KQK board."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    queens = list(board.pieces(chess.QUEEN, chess.WHITE))
    if wk is None or bk is None or len(queens) != 1:
        return None
    return queens[0], wk, bk


def is_adjacent(sq1: int, sq2: int) -> bool:
    """True if sq1 is next to sq2, including diagonally."""
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return max(df, dr) == 1


def is_diagonally_adjacent(sq1: int, sq2: int) -> bool:
    """True if sq1 is diagonally next to sq2."""
    return (
        abs(chess.square_file(sq1) - chess.square_file(sq2)) == 1
        and abs(chess.square_rank(sq1) - chess.square_rank(sq2)) == 1
    )


def is_knight_move(sq1: int, sq2: int) -> bool:
    """True if a knight on sq1 would attack sq2."""
    df = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dr = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def is_edge_square(sq: int) -> bool:
    """True if sq lies on rank 1, rank 8, the a-file, or the h-file."""
    f = chess.square_file(sq)
    r = chess.square_rank(sq)
    return f in (0, 7) or r in (0, 7)


def in_block(sq: int, corner1: int, corner2: int) -> bool:
    """True if sq lies in the closed rectangle with opposite corners corner1 and corner2."""
    f, r = chess.square_file(sq), chess.square_rank(sq)
    f1, r1 = chess.square_file(corner1), chess.square_rank(corner1)
    f2, r2 = chess.square_file(corner2), chess.square_rank(corner2)
    return min(f1, f2) <= f <= max(f1, f2) and min(r1, r2) <= r <= max(r1, r2)


def is_quarter_cage(wq: int, wk: int, bk: int, corner: int) -> bool:
    """Quarter cage definition from instructions.md."""
    if not in_block(bk, wq, corner):
        return False
    if (
        chess.square_file(bk) == chess.square_file(wq)
        or chess.square_rank(bk) == chess.square_rank(wq)
    ):
        return False
    if in_block(wk, wq, corner):
        return False
    return True


def is_valid_quarter_cage(wq: int, wk: int, bk: int, corner: int) -> bool:
    """Valid quarter cage definition from instructions.md."""
    if not is_quarter_cage(wq, wk, bk, corner):
        return False
    if is_diagonally_adjacent(wq, corner):
        return False
    if is_knight_move(wq, corner):
        return False
    return True


def is_target_cage(wq: int, wk: int, bk: int, corner: int) -> bool:
    """Target cage definition from instructions.md."""
    return is_valid_quarter_cage(wq, wk, bk, corner) and wq in LOCK_SQUARES[corner]


def valid_quarter_cage_corners(wq: int, wk: int, bk: int) -> list[int]:
    """All board corners forming a valid quarter cage (at most one by geometry)."""
    return [c for c in CORNERS if is_valid_quarter_cage(wq, wk, bk, c)]


def target_cage_corners(wq: int, wk: int, bk: int) -> list[int]:
    """All board corners forming a target cage (at most one by geometry)."""
    return [c for c in CORNERS if is_target_cage(wq, wk, bk, c)]


def start_memory(board: chess.Board):
    """What you remember before White's first move."""
    return ("enter_phase", 0)


def after_reply(board: chess.Board, token):
    """What you remember once Black has replied. `board` is the position after the reply."""
    kind = token[0]
    if kind == "mate":
        return None
    if kind == "next":
        return token[1]
    pts = _pieces(board)
    if pts is None:
        return None
    wq, wk, bk = pts
    if kind == "after_1_2":
        if valid_quarter_cage_corners(wq, wk, bk):
            return ("enter_phase", 2)
        return ("resume_rule", "1.1")
    if kind == "after_2_2":
        if is_knight_move(wq, bk):
            return ("enter_phase", 3)
        return ("resume_rule", "2.1")
    raise ValueError(f"Unknown token: {token!r}")


def _make_entry(move_uci: str, rule: str, one_move: bool, expect: str, token) -> dict:
    return {
        "move": move_uci,
        "rule": rule,
        "step": None,
        "one_move": one_move,
        "expect": expect,
        "token": token,
    }


def _wrap_result(entries: list[dict], notes: list[str]):
    if notes:
        return {"options": entries, "notes": notes}
    return entries


def _phase_0_entry(board: chess.Board, wq: int, wk: int, bk: int) -> bool:
    if bk not in CORNERS:
        return False
    diag_sq = CORNER_DIAG[bk]
    if not is_adjacent(diag_sq, wk):
        return False
    return chess.Move(wq, diag_sq) in board.legal_moves


def _run_phase_0(board: chess.Board, wq: int, wk: int, bk: int, start_idx: int, notes: list[str]):
    if bk not in CORNERS:
        return {"gap": "0.1", "reason": "Rule 0.1 requires Black's king to be in a corner."}
    diag_sq = CORNER_DIAG[bk]
    if not is_adjacent(diag_sq, wk):
        return {"gap": "0.1", "reason": "Rule 0.1 requires our king to guard the corner-diagonal square."}
    entries = [
        _make_entry(mv.uci(), "0.1", True, "mate", ("mate",))
        for mv in board.legal_moves
        if mv.from_square == wq and mv.to_square == diag_sq
    ]
    if not entries:
        return {"gap": "0.1", "reason": "Rule 0.1 supplied no legal move to the guarded diagonal square."}
    return _wrap_result(entries, notes)


def _run_phase_1(board: chess.Board, wq: int, wk: int, bk: int, start_idx: int, notes: list[str]):
    rules = ("1.1", "1.2", "1.3", "1.4")
    for idx in range(start_idx, len(rules)):
        rule = rules[idx]
        if rule == "1.1":
            entries = []
            for mv in board.legal_moves:
                if mv.from_square != wq:
                    continue
                dest = mv.to_square
                if not (is_adjacent(dest, wk) or not is_adjacent(dest, bk)):
                    continue
                if valid_quarter_cage_corners(dest, wk, bk):
                    entries.append(
                        _make_entry(mv.uci(), "1.1", False, "reply", ("next", ("enter_phase", 2)))
                    )
            if entries:
                return _wrap_result(entries, notes)

        elif rule == "1.2":
            if not is_edge_square(wq):
                entries = [
                    _make_entry(mv.uci(), "1.2", False, "either", ("after_1_2",))
                    for mv in board.legal_moves
                    if mv.from_square == wq
                    and is_edge_square(mv.to_square)
                    and not is_adjacent(mv.to_square, bk)
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 1.2 condition held (queen off edge) but supplied no legal moves.")

        elif rule == "1.3":
            if wq not in CORNERS:
                entries = [
                    _make_entry(mv.uci(), "1.3", False, "reply", ("next", ("resume_rule", "1.1")))
                    for mv in board.legal_moves
                    if mv.from_square == wq
                    and mv.to_square in CORNERS
                    and board.piece_at(mv.to_square) is None
                    and not is_adjacent(mv.to_square, bk)
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 1.3 condition held (queen not in corner) but supplied no legal moves.")

        elif rule == "1.4":
            if wq not in CORNERS:
                return {
                    "gap": "1.4",
                    "reason": "Rule 1.4 refers to 'any other free corner', but White's queen is not in a corner.",
                }
            entries = [
                _make_entry(mv.uci(), "1.4", False, "reply", ("next", ("resume_rule", "1.1")))
                for mv in board.legal_moves
                if mv.from_square == wq
                and mv.to_square in CORNERS
                and mv.to_square != wq
                and board.piece_at(mv.to_square) is None
                and not is_adjacent(mv.to_square, bk)
            ]
            if entries:
                return _wrap_result(entries, notes)
            return {"gap": "1.4", "reason": "Rule 1.4 supplied no legal moves."}

    return {"gap": rules[-1], "reason": "Phase one supplied no legal moves."}


def _phase_2_entry(wq: int, wk: int, bk: int) -> bool:
    return (not target_cage_corners(wq, wk, bk)) and (not is_knight_move(wq, bk))


def _run_phase_2(board: chess.Board, wq: int, wk: int, bk: int, start_idx: int, notes: list[str]):
    rules = ("2.1", "2.2")
    pre_corners = valid_quarter_cage_corners(wq, wk, bk)
    if len(pre_corners) != 1:
        return {
            "gap": rules[start_idx],
            "reason": f"Rule {rules[start_idx]} requires an existing valid quarter cage to define 'the same quarter cage corner'.",
        }
    cur_corner = pre_corners[0]

    for idx in range(start_idx, len(rules)):
        rule = rules[idx]
        if rule == "2.1":
            entries = []
            for mv in board.legal_moves:
                if mv.from_square != wq:
                    continue
                dest = mv.to_square
                if is_knight_move(dest, bk) and is_valid_quarter_cage(dest, wk, bk, cur_corner):
                    entries.append(
                        _make_entry(mv.uci(), "2.1", False, "reply", ("next", ("enter_phase", 3)))
                    )
            if entries:
                return _wrap_result(entries, notes)

        elif rule == "2.2":
            entries = []
            bk_file = chess.square_file(bk)
            bk_rank = chess.square_rank(bk)
            for mv in board.legal_moves:
                if mv.from_square != wq:
                    continue
                dest = mv.to_square
                adj_rank = abs(chess.square_rank(dest) - bk_rank) == 1
                adj_file = abs(chess.square_file(dest) - bk_file) == 1
                if not (adj_rank or adj_file):
                    continue
                if not (is_adjacent(dest, wk) or not is_adjacent(dest, bk)):
                    continue
                if is_valid_quarter_cage(dest, wk, bk, cur_corner):
                    entries.append(
                        _make_entry(mv.uci(), "2.2", False, "reply", ("after_2_2",))
                    )
            if entries:
                return _wrap_result(entries, notes)
            return {"gap": "2.2", "reason": "Rule 2.2 supplied no legal moves."}

    return {"gap": rules[-1], "reason": "Phase two supplied no legal moves."}


def _phase_3_entry(wq: int, wk: int, bk: int) -> bool:
    return not target_cage_corners(wq, wk, bk)


def _run_phase_3(board: chess.Board, wq: int, wk: int, bk: int, start_idx: int, notes: list[str]):
    rules = ("3.1", "3.2", "3.3", "3.4", "3.5")
    for idx in range(start_idx, len(rules)):
        rule = rules[idx]
        if rule == "3.1":
            if bk in CORNERS:
                locks = LOCK_SQUARES[bk]
                entries = [
                    _make_entry(mv.uci(), "3.1", True, "reply", ("next", ("resume_rule", "4.1")))
                    for mv in board.legal_moves
                    if mv.from_square == wq and mv.to_square in locks
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append(
                    "Rule 3.1 (*) condition held (Black's king in corner) but supplied no legal moves."
                )

        elif rule == "3.2":
            if chess.square_rank(wq) in (0, 7) and is_knight_move(wq, bk):
                q_file = chess.square_file(wq)
                entries = [
                    _make_entry(mv.uci(), "3.2", True, "reply", ("next", ("resume_rule", "3.1")))
                    for mv in board.legal_moves
                    if mv.from_square == wq
                    and chess.square_file(mv.to_square) == q_file
                    and is_knight_move(mv.to_square, bk)
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 3.2 (*) condition held but supplied no legal moves.")

        elif rule == "3.3":
            if chess.square_file(wq) in (0, 7) and is_knight_move(wq, bk):
                q_rank = chess.square_rank(wq)
                entries = [
                    _make_entry(mv.uci(), "3.3", True, "reply", ("next", ("resume_rule", "3.1")))
                    for mv in board.legal_moves
                    if mv.from_square == wq
                    and chess.square_rank(mv.to_square) == q_rank
                    and is_knight_move(mv.to_square, bk)
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 3.3 (*) condition held but supplied no legal moves.")

        elif rule == "3.4":
            pre_corners = valid_quarter_cage_corners(wq, wk, bk)
            if len(pre_corners) != 1:
                return {
                    "gap": "3.4",
                    "reason": "Rule 3.4 requires an existing valid quarter cage to define 'the same quarter cage corner'.",
                }
            cur_corner = pre_corners[0]
            entries = []
            for mv in board.legal_moves:
                if mv.from_square != wq:
                    continue
                dest = mv.to_square
                if not is_knight_move(dest, bk):
                    continue
                if not is_valid_quarter_cage(dest, wk, bk, cur_corner):
                    continue
                next_mem = (
                    ("resume_rule", "4.1")
                    if target_cage_corners(dest, wk, bk)
                    else ("resume_rule", "3.1")
                )
                entries.append(
                    _make_entry(mv.uci(), "3.4", False, "reply", ("next", next_mem))
                )
            if entries:
                return _wrap_result(entries, notes)

        elif rule == "3.5":
            pre_corners = valid_quarter_cage_corners(wq, wk, bk)
            if len(pre_corners) != 1:
                return {
                    "gap": "3.5",
                    "reason": "Rule 3.5 refers to 'the valid quarter cage', but none exists.",
                }
            cur_corner = pre_corners[0]
            entries = [
                _make_entry(mv.uci(), "3.5", False, "reply", ("next", ("resume_rule", "3.1")))
                for mv in board.legal_moves
                if mv.from_square == wk and not in_block(mv.to_square, wq, cur_corner)
            ]
            if entries:
                return _wrap_result(entries, notes)
            return {
                "gap": "3.5",
                "reason": "Rule 3.5 supplied no legal king moves outside the valid quarter cage.",
            }

    return {"gap": rules[-1], "reason": "Phase three supplied no legal moves."}


def _run_phase_4(board: chess.Board, wq: int, wk: int, bk: int, start_idx: int, notes: list[str]):
    rules = ("4.1", "4.2", "4.3", "4.4")
    t_corners = target_cage_corners(wq, wk, bk)
    if len(t_corners) != 1:
        return {
            "gap": rules[start_idx],
            "reason": f"Rule {rules[start_idx]} requires an existing target cage, but none exists.",
        }
    t_corner = t_corners[0]
    support_sq = SUPPORT_MATING_SQUARE[t_corner]
    mate_sq = MATING_SQUARE[t_corner]
    s_file, s_rank = chess.square_file(support_sq), chess.square_rank(support_sq)
    k_file, k_rank = chess.square_file(wk), chess.square_rank(wk)

    for idx in range(start_idx, len(rules)):
        rule = rules[idx]
        if rule == "4.1":
            if wk == support_sq:
                entries = [
                    _make_entry(mv.uci(), "4.1", True, "mate", ("mate",))
                    for mv in board.legal_moves
                    if mv.from_square == wq and mv.to_square == mate_sq
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 4.1 (*) condition held but supplied no legal moves.")

        elif rule == "4.2":
            if wk != support_sq and (k_file == s_file or k_rank == s_rank):
                step_f = 0 if s_file == k_file else (1 if s_file > k_file else -1)
                step_r = 0 if s_rank == k_rank else (1 if s_rank > k_rank else -1)
                target_sq = chess.square(k_file + step_f, k_rank + step_r)
                entries = [
                    _make_entry(mv.uci(), "4.2", True, "reply", ("next", ("resume_rule", "4.1")))
                    for mv in board.legal_moves
                    if mv.from_square == wk and mv.to_square == target_sq
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 4.2 (*) condition held but supplied no legal moves.")

        elif rule == "4.3":
            if is_edge_square(wk) and is_diagonally_adjacent(wk, wq):
                inward_targets = []
                if k_file == 0:
                    inward_targets.append(chess.square(1, k_rank))
                if k_file == 7:
                    inward_targets.append(chess.square(6, k_rank))
                if k_rank == 0:
                    inward_targets.append(chess.square(k_file, 1))
                if k_rank == 7:
                    inward_targets.append(chess.square(k_file, 6))
                entries = [
                    _make_entry(mv.uci(), "4.3", True, "reply", ("next", ("resume_rule", "4.1")))
                    for mv in board.legal_moves
                    if mv.from_square == wk and mv.to_square in inward_targets
                ]
                if entries:
                    return _wrap_result(entries, notes)
                notes.append("Rule 4.3 (*) condition held but supplied no legal moves.")

        elif rule == "4.4":
            entries = []
            for mv in board.legal_moves:
                if mv.from_square != wk:
                    continue
                dest_f = chess.square_file(mv.to_square)
                dest_r = chess.square_rank(mv.to_square)
                if abs(dest_f - k_file) == 1 and abs(dest_r - k_rank) == 1:
                    if abs(dest_f - s_file) < abs(k_file - s_file) and abs(
                        dest_r - s_rank
                    ) < abs(k_rank - s_rank):
                        entries.append(
                            _make_entry(
                                mv.uci(), "4.4", True, "reply", ("next", ("resume_rule", "4.1"))
                            )
                        )
            if entries:
                return _wrap_result(entries, notes)
            return {
                "gap": "4.4",
                "reason": "Rule 4.4 (*) supplied no legal diagonal king move closer to both support mating square rank and file.",
            }

    return {"gap": rules[-1], "reason": "Phase four supplied no legal moves."}


_RULE_DISPATCH = {
    "0.1": (_run_phase_0, 0),
    "1.1": (_run_phase_1, 0),
    "1.2": (_run_phase_1, 1),
    "1.3": (_run_phase_1, 2),
    "1.4": (_run_phase_1, 3),
    "2.1": (_run_phase_2, 0),
    "2.2": (_run_phase_2, 1),
    "3.1": (_run_phase_3, 0),
    "3.2": (_run_phase_3, 1),
    "3.3": (_run_phase_3, 2),
    "3.4": (_run_phase_3, 3),
    "3.5": (_run_phase_3, 4),
    "4.1": (_run_phase_4, 0),
    "4.2": (_run_phase_4, 1),
    "4.3": (_run_phase_4, 2),
    "4.4": (_run_phase_4, 3),
}


def decide(board: chess.Board, memory):
    """Every White move the instructions permit in this position with this memory."""
    pts = _pieces(board)
    if pts is None:
        return {
            "gap": "0.1",
            "reason": "Board must contain White's king, one White queen, and Black's king.",
        }
    wq, wk, bk = pts

    if not isinstance(memory, tuple) or len(memory) != 2:
        return {"gap": "0.1", "reason": f"Invalid or terminal memory state: {memory!r}"}

    mode, target = memory
    notes: list[str] = []

    if mode == "enter_phase":
        if target not in (0, 1, 2, 3, 4):
            return {"gap": "0.1", "reason": f"Unknown phase number: {target!r}"}
        if target <= 0 and _phase_0_entry(board, wq, wk, bk):
            return _run_phase_0(board, wq, wk, bk, 0, notes)
        if target <= 1 and not valid_quarter_cage_corners(wq, wk, bk):
            return _run_phase_1(board, wq, wk, bk, 0, notes)
        if target <= 2 and _phase_2_entry(wq, wk, bk):
            return _run_phase_2(board, wq, wk, bk, 0, notes)
        if target <= 3 and _phase_3_entry(wq, wk, bk):
            return _run_phase_3(board, wq, wk, bk, 0, notes)
        return _run_phase_4(board, wq, wk, bk, 0, notes)

    if mode == "resume_rule":
        if target not in _RULE_DISPATCH:
            return {"gap": str(target), "reason": f"Unknown rule reference: {target!r}"}
        runner, start_idx = _RULE_DISPATCH[target]
        return runner(board, wq, wk, bk, start_idx, notes)

    return {"gap": "0.1", "reason": f"Unknown memory mode: {mode!r}"}


if __name__ == "__main__":
    import ast
    import pprint
    import sys

    fen = sys.argv[1] if len(sys.argv) > 1 else "8/8/8/4k3/8/8/1Q6/K7 w - - 0 1"
    board_arg = chess.Board(fen)
    mem_arg = ast.literal_eval(sys.argv[2]) if len(sys.argv) > 2 else start_memory(board_arg)
    print(f"FEN:    {fen}")
    print(f"Memory: {mem_arg!r}")
    pprint.pprint(decide(board_arg, mem_arg))
