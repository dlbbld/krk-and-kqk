"""Literal selector implementation for KRK quarter-board (instructions.md)."""

from __future__ import annotations

import sys
import chess

CORNERS = (chess.A1, chess.A8, chess.H1, chess.H8)


def king_distance(sq1: int, sq2: int) -> int:
    """Chebyshev distance between two squares."""
    f1, r1 = chess.square_file(sq1), chess.square_rank(sq1)
    f2, r2 = chess.square_file(sq2), chess.square_rank(sq2)
    df, dr = abs(f1 - f2), abs(r1 - r2)
    return df if df >= dr else dr


def in_opposition(wk: int, bk: int) -> bool:
    """True iff the kings share a rank or file with one square between them."""
    f1, r1 = chess.square_file(wk), chess.square_rank(wk)
    f2, r2 = chess.square_file(bk), chess.square_rank(bk)
    return (f1 == f2 and abs(r1 - r2) == 2) or (r1 == r2 and abs(f1 - f2) == 2)


def guarded_by_our_king(sq: int, wk: int) -> bool:
    """A square next to our king, including diagonally."""
    return king_distance(sq, wk) == 1


def attacked_by_black_king(sq: int, bk: int) -> bool:
    """A square next to Black's king, including diagonally."""
    return king_distance(sq, bk) == 1


def is_connected(wk: int, wr: int) -> bool:
    """Our rook is on a square guarded by our king."""
    return guarded_by_our_king(wr, wk)


def in_block(sq: int, wr: int, corner: int) -> bool:
    """True iff sq lies in the closed rectangle with opposite corners wr and corner."""
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return min(rf, cf) <= f <= max(rf, cf) and min(rr, cr) <= r <= max(rr, cr)


def get_pieces(board: chess.Board) -> tuple[int, int, int] | None:
    """Return (wk, wr, bk) or None if pieces do not match KRK."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        return None
    return wk, rooks[0], bk


def find_quarter_cages(wk: int, wr: int, bk: int) -> list[dict]:
    """Return all quarter cages on the board (at most one in KRK)."""
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)
    cages = []
    for corner in CORNERS:
        if not in_block(bk, wr, corner):
            continue
        if bkf == rf or bkr == rr:
            continue
        if in_block(wk, wr, corner):
            continue
        cf, cr = chess.square_file(corner), chess.square_rank(corner)
        width = abs(rf - cf) + 1
        height = abs(rr - cr) + 1
        valid = not (width == 2 and height == 2)
        one_rank = valid and height == 2
        one_file = valid and width == 2
        cages.append({
            "corner": corner,
            "width": width,
            "height": height,
            "size": width * height,
            "valid": valid,
            "one_rank": one_rank,
            "one_file": one_file,
            "one_line": one_rank or one_file,
        })
    return cages


def find_valid_quarter_cages(wk: int, wr: int, bk: int) -> list[dict]:
    return [c for c in find_quarter_cages(wk, wr, bk) if c["valid"]]


def king_shrink_targets(wr: int, corner: int) -> tuple[int, int]:
    """Two squares next to the rook towards the valid quarter cage's corner."""
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    df = 1 if cf > rf else -1
    dr = 1 if cr > rr else -1
    on_file = chess.square(rf, rr + dr)
    on_rank = chess.square(rf + df, rr)
    return on_file, on_rank


def lock_squares(wr: int, corner: int) -> tuple[int, int] | None:
    """Return (rook_lock, king_lock) for a one-line quarter cage, or None if ill-defined."""
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    inside = []
    outside = []
    for sq in chess.SQUARES:
        f, r = chess.square_file(sq), chess.square_rank(sq)
        if {abs(f - cf), abs(r - cr)} == {1, 2}:
            if in_block(sq, wr, corner):
                inside.append(sq)
            else:
                outside.append(sq)
    if len(inside) != 1 or len(outside) != 1:
        return None
    return inside[0], outside[0]


def make_entry(
    move: chess.Move,
    rule: str,
    step: int | None,
    one_move: bool,
    expect: str,
    token: object,
) -> dict:
    return {
        "move": move.uci(),
        "rule": rule,
        "step": step,
        "one_move": one_move,
        "expect": expect,
        "token": token,
    }




def rook_moves(board: chess.Board, wr: int) -> list[chess.Move]:
    return [m for m in board.legal_moves if m.from_square == wr]


def king_moves(board: chess.Board, wk: int) -> list[chess.Move]:
    return [m for m in board.legal_moves if m.from_square == wk]


def finish_result(options: list[dict], notes: list[str]):
    if notes:
        return {"options": options, "notes": notes}
    return options


def eval_rare_corner_start(
    board: chess.Board,
    wk: int,
    wr: int,
    bk: int,
    rule_id: str,
    branch: str | None = None,
    step_num: int | None = None,
):
    """Evaluate initial or mid-manoeuvre step of Rare corner start mate."""
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)

    if step_num is None:
        if wkf == bkf and wkr != bkr:
            if abs(rf - wkf) <= 1:
                if wkf == 0:
                    target_file = 2
                elif wkf == 7:
                    target_file = 5
                else:
                    return {
                        "gap": rule_id,
                        "reason": "Kings share a file other than a or h in Rare corner start mate A step 1.",
                    }
                moves = [m for m in rook_moves(board, wr) if chess.square_file(m.to_square) == target_file]
                opts = [
                    make_entry(m, rule_id, 1, True, "reply", ("next", ("manoeuvre", rule_id, "A", 2)))
                    for m in moves
                ]
                notes = [] if opts else [f"Rule {rule_id} step 1 (*) supplied no legal move."]
                return finish_result(opts, notes)
            moves = [m for m in rook_moves(board, wr) if chess.square_rank(m.to_square) == bkr]
            opts = [make_entry(m, rule_id, 1, True, "mate", None) for m in moves]
            notes = [] if opts else [f"Rule {rule_id} Otherwise step 1 (*) supplied no legal move."]
            return finish_result(opts, notes)

        if wkr == bkr and wkf != bkf:
            if abs(rr - wkr) <= 1:
                if wkr == 0:
                    target_rank = 2
                elif wkr == 7:
                    target_rank = 5
                else:
                    return {
                        "gap": rule_id,
                        "reason": "Kings share a rank other than 1 or 8 in Rare corner start mate B step 1.",
                    }
                moves = [m for m in rook_moves(board, wr) if chess.square_rank(m.to_square) == target_rank]
                opts = [
                    make_entry(m, rule_id, 1, True, "reply", ("next", ("manoeuvre", rule_id, "B", 2)))
                    for m in moves
                ]
                notes = [] if opts else [f"Rule {rule_id} step 1 (*) supplied no legal move."]
                return finish_result(opts, notes)
            moves = [m for m in rook_moves(board, wr) if chess.square_file(m.to_square) == bkf]
            opts = [make_entry(m, rule_id, 1, True, "mate", None) for m in moves]
            notes = [] if opts else [f"Rule {rule_id} Otherwise step 1 (*) supplied no legal move."]
            return finish_result(opts, notes)

        return {
            "gap": rule_id,
            "reason": "Kings share neither a file nor a rank in Rare corner start mate.",
        }

    if branch == "A":
        if step_num == 2:
            if rr == bkr:
                return {
                    "gap": rule_id,
                    "reason": "Rook is on Black's king's rank in Rare corner start mate A step 2; 'farther from' is undefined.",
                }
            dr = 1 if rr > bkr else -1
            nr = rr + dr
            if not (0 <= nr <= 7):
                nr = rr - dr
            target_sq = chess.square(rf, nr)
            moves = [m for m in rook_moves(board, wr) if m.to_square == target_sq]
            opts = [
                make_entry(m, rule_id, 2, True, "reply", ("next", ("manoeuvre", rule_id, "A", 3)))
                for m in moves
            ]
            notes = [] if opts else [f"Rule {rule_id} step 2 (*) supplied no legal move."]
            return finish_result(opts, notes)
        if step_num == 3:
            moves = [m for m in rook_moves(board, wr) if chess.square_rank(m.to_square) == bkr]
            opts = [make_entry(m, rule_id, 3, True, "mate", None) for m in moves]
            notes = [] if opts else [f"Rule {rule_id} step 3 (*) supplied no legal move."]
            return finish_result(opts, notes)

    if branch == "B":
        if step_num == 2:
            if rf == bkf:
                return {
                    "gap": rule_id,
                    "reason": "Rook is on Black's king's file in Rare corner start mate B step 2; 'farther from' is undefined.",
                }
            df = 1 if rf > bkf else -1
            nf = rf + df
            if not (0 <= nf <= 7):
                nf = rf - df
            target_sq = chess.square(nf, rr)
            moves = [m for m in rook_moves(board, wr) if m.to_square == target_sq]
            opts = [
                make_entry(m, rule_id, 2, True, "reply", ("next", ("manoeuvre", rule_id, "B", 3)))
                for m in moves
            ]
            notes = [] if opts else [f"Rule {rule_id} step 2 (*) supplied no legal move."]
            return finish_result(opts, notes)
        if step_num == 3:
            moves = [m for m in rook_moves(board, wr) if chess.square_file(m.to_square) == bkf]
            opts = [make_entry(m, rule_id, 3, True, "mate", None) for m in moves]
            notes = [] if opts else [f"Rule {rule_id} step 3 (*) supplied no legal move."]
            return finish_result(opts, notes)

    return {"gap": rule_id, "reason": f"Invalid manoeuvre state ({branch!r}, {step_num!r})."}


def eval_phase1(board: chess.Board, wk: int, wr: int, bk: int):
    # 1.1 Rare corner start
    if bk in CORNERS and in_opposition(wk, bk):
        return eval_rare_corner_start(board, wk, wr, bk, "1.1")

    # 1.2 Connect with a valid quarter cage
    opts_12 = []
    for m in rook_moves(board, wr):
        if guarded_by_our_king(m.to_square, wk) and find_valid_quarter_cages(wk, m.to_square, bk):
            opts_12.append(make_entry(m, "1.2", None, False, "reply", ("next", ("phase", 3))))
    if opts_12:
        return opts_12

    # 1.3 Connect
    opts_13 = []
    for m in rook_moves(board, wr):
        if guarded_by_our_king(m.to_square, wk):
            opts_13.append(make_entry(m, "1.3", None, False, "reply", ("next", ("phase", 2))))
    if opts_13:
        return opts_13

    # 1.4 Prepare the connection
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    opts_14 = []
    for m in rook_moves(board, wr):
        tf, tr = chess.square_file(m.to_square), chess.square_rank(m.to_square)
        if (abs(tf - wkf) <= 1 or abs(tr - wkr) <= 1) and not attacked_by_black_king(m.to_square, bk):
            opts_14.append(make_entry(m, "1.4", None, False, "reply", ("next", ("rule", "1.1"))))
    return opts_14


def eval_phase2(board: chess.Board, wk: int, wr: int, bk: int):
    # 2.1 Rare corner start
    if bk in CORNERS and in_opposition(wk, bk):
        return eval_rare_corner_start(board, wk, wr, bk, "2.1")

    # 2.2 Build a valid quarter cage
    opts_22 = []
    for m in rook_moves(board, wr):
        if guarded_by_our_king(m.to_square, wk) and find_valid_quarter_cages(wk, m.to_square, bk):
            opts_22.append(make_entry(m, "2.2", None, False, "reply", ("next", ("phase", 3))))
    if opts_22:
        return opts_22

    # 2.3 Step the rook off the shared line
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    opts_23 = []
    for m in rook_moves(board, wr):
        tf, tr = chess.square_file(m.to_square), chess.square_rank(m.to_square)
        if abs(tf - wkf) == 1 and abs(tr - wkr) == 1:
            opts_23.append(make_entry(m, "2.3", None, False, "reply", ("after_2_3",)))
    return opts_23


def eval_phase3(board: chess.Board, wk: int, wr: int, bk: int):
    cages = find_valid_quarter_cages(wk, wr, bk)
    if len(cages) != 1:
        return {
            "gap": "3.1",
            "reason": f"Phase 3 requires a unique valid quarter cage to define corner and king shrink targets; found {len(cages)}.",
        }
    cur_cage = cages[0]
    corner = cur_cage["corner"]
    cur_size = cur_cage["size"]
    notes: list[str] = []

    # 3.1 Shrink (*)
    shrinking: list[tuple[chess.Move, dict]] = []
    for m in rook_moves(board, wr):
        if not guarded_by_our_king(m.to_square, wk):
            continue
        new_cages = find_valid_quarter_cages(wk, m.to_square, bk)
        for nc in new_cages:
            if nc["corner"] == corner and nc["size"] < cur_size:
                shrinking.append((m, nc))
    if shrinking:
        min_size = min(nc["size"] for _, nc in shrinking)
        opts_31 = []
        for m, nc in shrinking:
            if nc["size"] == min_size:
                next_mem = ("phase", 4) if nc["one_line"] else ("rule", "3.1")
                opts_31.append(make_entry(m, "3.1", None, True, "reply", ("next", next_mem)))
        return finish_result(opts_31, notes)

    # Determine king shrink targets from the rook's current square before 3.2 and 3.3
    targets = king_shrink_targets(wr, corner)

    # 3.2 Shrink with king and rook (Step 1 *)
    moves_32 = [m for m in king_moves(board, wk) if m.to_square in targets]
    if moves_32:
        opts_32 = [
            make_entry(m, "3.2", 1, True, "reply", ("next", ("manoeuvre", "3.2", None, 2)))
            for m in moves_32
        ]
        return finish_result(opts_32, notes)

    # 3.3 Approach
    if king_distance(wk, targets[0]) == 2 and king_distance(wk, targets[1]) == 2:
        wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
        rf, rr = chess.square_file(wr), chess.square_rank(wr)
        moves_33 = [
            m
            for m in king_moves(board, wk)
            if (chess.square_rank(m.to_square) == wkr and chess.square_file(m.to_square) == rf)
            or (chess.square_file(m.to_square) == wkf and chess.square_rank(m.to_square) == rr)
        ]
        if moves_33:
            opts_33 = [
                make_entry(m, "3.3", None, False, "reply", ("next", ("rule", "3.1")))
                for m in moves_33
            ]
            return finish_result(opts_33, notes)
        notes.append("Rule 3.3 condition held, but supplied no legal move.")

    # 3.4 King waiting move (*)
    if in_opposition(wk, bk):
        moves_34 = [
            m
            for m in king_moves(board, wk)
            if not in_opposition(m.to_square, bk) and guarded_by_our_king(wr, m.to_square)
        ]
    else:
        moves_34 = [m for m in king_moves(board, wk) if in_opposition(m.to_square, bk)]

    opts_34 = [
        make_entry(m, "3.4", None, True, "reply", ("next", ("rule", "3.1")))
        for m in moves_34
    ]
    if not opts_34:
        notes.append("Rule 3.4 (*) supplied no legal move.")
    return finish_result(opts_34, notes)


def eval_3_2_step2(board: chess.Board, wk: int, wr: int, bk: int):
    wkr = chess.square_rank(wk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)

    if wkr == rr:
        if rr == bkr:
            return {
                "gap": "3.2",
                "reason": "Rook and Black's king share a rank in 3.2 step 2; 'towards Black's king's rank' is undefined.",
            }
        dr = 1 if bkr > rr else -1
        target_sq = chess.square(rf, rr + dr)
    else:
        if rf == bkf:
            return {
                "gap": "3.2",
                "reason": "Rook and Black's king share a file in 3.2 step 2; 'towards Black's king's file' is undefined.",
            }
        df = 1 if bkf > rf else -1
        target_sq = chess.square(rf + df, rr)

    moves = [m for m in rook_moves(board, wr) if m.to_square == target_sq]
    if not moves:
        return {"options": [], "notes": ["Rule 3.2 step 2 (*) supplied no legal move."]}

    opts = []
    for m in moves:
        new_cages = find_valid_quarter_cages(wk, m.to_square, bk)
        has_one_line = any(nc["one_line"] for nc in new_cages)
        next_mem = ("phase", 4) if has_one_line else ("rule", "3.1")
        opts.append(make_entry(m, "3.2", 2, True, "reply", ("next", next_mem)))
    return opts




def eval_phase4_R(
    board: chess.Board,
    wk: int,
    wr: int,
    bk: int,
    rook_lock: int,
    king_lock: int,
):
    cages = find_valid_quarter_cages(wk, wr, bk)
    notes: list[str] = []
    cont_mem = ("phase4_rule", "4.R1", rook_lock, king_lock)

    # 4.R1 Approach or reach the rook cage lock square (*)
    if wr != rook_lock:
        if len(cages) != 1:
            return {
                "gap": "4.R1",
                "reason": f"Rule 4.R1 requires a unique current valid quarter cage; found {len(cages)}.",
            }
        corner = cages[0]["corner"]
        cur_size = cages[0]["size"]
        shrinking: list[tuple[chess.Move, dict]] = []
        for m in rook_moves(board, wr):
            if not guarded_by_our_king(m.to_square, wk):
                continue
            for nc in find_valid_quarter_cages(wk, m.to_square, bk):
                if nc["corner"] == corner and nc["size"] < cur_size:
                    shrinking.append((m, nc))
        if shrinking:
            min_size = min(nc["size"] for _, nc in shrinking)
            opts_4r1 = [
                make_entry(m, "4.R1", None, True, "reply", ("next", cont_mem))
                for m, nc in shrinking
                if nc["size"] == min_size
            ]
            return finish_result(opts_4r1, notes)

    # 4.R2 Build the target cage (*)
    if wr == rook_lock:
        moves_4r2 = [m for m in king_moves(board, wk) if m.to_square == king_lock]
        if moves_4r2:
            opts_4r2 = [
                make_entry(m, "4.R2", None, True, "reply", ("next", ("rule", "5.R1")))
                for m in moves_4r2
            ]
            return finish_result(opts_4r2, notes)

    # 4.R3 King backward step to force shrinking (*)
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    if wkf == bkf and abs(wkr - bkr) == 2:
        moves_4r3 = [
            m
            for m in king_moves(board, wk)
            if chess.square_file(m.to_square) == rf and guarded_by_our_king(wr, m.to_square)
        ]
        if moves_4r3:
            opts_4r3 = [
                make_entry(m, "4.R3", None, True, "reply", ("next", cont_mem))
                for m in moves_4r3
            ]
            return finish_result(opts_4r3, notes)
        notes.append("Rule 4.R3 condition held (*), but supplied no legal move.")

    # 4.R4 Approach the king cage lock square (*)
    klf, klr = chess.square_file(king_lock), chess.square_rank(king_lock)
    if wkr == klr:
        if wkf == klf:
            return {
                "gap": "4.R4",
                "reason": "Our king already occupies the king cage lock square in 4.R4 bullet 1; 'towards' is undefined.",
            }
        df = 1 if klf > wkf else -1
        target_sq = chess.square(wkf + df, wkr)
        moves_4r4 = [m for m in king_moves(board, wk) if m.to_square == target_sq]
    elif wkr == rr:
        if len(cages) != 1:
            return {
                "gap": "4.R4",
                "reason": f"Rule 4.R4 bullet 2 requires a unique valid quarter cage; found {len(cages)}.",
            }
        corner = cages[0]["corner"]
        moves_4r4 = [
            m
            for m in king_moves(board, wk)
            if abs(chess.square_file(m.to_square) - wkf) == 1
            and abs(chess.square_rank(m.to_square) - wkr) == 1
            and guarded_by_our_king(wr, m.to_square)
            and not in_block(m.to_square, wr, corner)
        ]
    else:
        moves_4r4 = [
            m
            for m in king_moves(board, wk)
            if chess.square_file(m.to_square) == wkf and chess.square_rank(m.to_square) == rr
        ]

    opts_4r4 = [make_entry(m, "4.R4", None, True, "reply", ("next", cont_mem)) for m in moves_4r4]
    if not opts_4r4:
        notes.append("Rule 4.R4 (*) supplied no legal move.")
    return finish_result(opts_4r4, notes)


def eval_phase4_F(
    board: chess.Board,
    wk: int,
    wr: int,
    bk: int,
    rook_lock: int,
    king_lock: int,
):
    cages = find_valid_quarter_cages(wk, wr, bk)
    notes: list[str] = []
    cont_mem = ("phase4_rule", "4.F1", rook_lock, king_lock)

    # 4.F1 Approach or reach the rook cage lock square (*)
    if wr != rook_lock:
        if len(cages) != 1:
            return {
                "gap": "4.F1",
                "reason": f"Rule 4.F1 requires a unique current valid quarter cage; found {len(cages)}.",
            }
        corner = cages[0]["corner"]
        cur_size = cages[0]["size"]
        shrinking: list[tuple[chess.Move, dict]] = []
        for m in rook_moves(board, wr):
            if not guarded_by_our_king(m.to_square, wk):
                continue
            for nc in find_valid_quarter_cages(wk, m.to_square, bk):
                if nc["corner"] == corner and nc["size"] < cur_size:
                    shrinking.append((m, nc))
        if shrinking:
            min_size = min(nc["size"] for _, nc in shrinking)
            opts_4f1 = [
                make_entry(m, "4.F1", None, True, "reply", ("next", cont_mem))
                for m, nc in shrinking
                if nc["size"] == min_size
            ]
            return finish_result(opts_4f1, notes)

    # 4.F2 Build the target cage (*)
    if wr == rook_lock:
        moves_4f2 = [m for m in king_moves(board, wk) if m.to_square == king_lock]
        if moves_4f2:
            opts_4f2 = [
                make_entry(m, "4.F2", None, True, "reply", ("next", ("rule", "5.F1")))
                for m in moves_4f2
            ]
            return finish_result(opts_4f2, notes)

    # 4.F3 King backward step to force shrinking (*)
    wkf, wkr = chess.square_file(wk), chess.square_rank(wk)
    bkf, bkr = chess.square_file(bk), chess.square_rank(bk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    if wkr == bkr and abs(wkf - bkf) == 2:
        moves_4f3 = [
            m
            for m in king_moves(board, wk)
            if chess.square_rank(m.to_square) == rr and guarded_by_our_king(wr, m.to_square)
        ]
        if moves_4f3:
            opts_4f3 = [
                make_entry(m, "4.F3", None, True, "reply", ("next", cont_mem))
                for m in moves_4f3
            ]
            return finish_result(opts_4f3, notes)
        notes.append("Rule 4.F3 condition held (*), but supplied no legal move.")

    # 4.F4 Approach the king cage lock square (*)
    klf, klr = chess.square_file(king_lock), chess.square_rank(king_lock)
    if wkf == klf:
        if wkr == klr:
            return {
                "gap": "4.F4",
                "reason": "Our king already occupies the king cage lock square in 4.F4 bullet 1; 'towards' is undefined.",
            }
        dr = 1 if klr > wkr else -1
        target_sq = chess.square(wkf, wkr + dr)
        moves_4f4 = [m for m in king_moves(board, wk) if m.to_square == target_sq]
    elif wkf == rf:
        if len(cages) != 1:
            return {
                "gap": "4.F4",
                "reason": f"Rule 4.F4 bullet 2 requires a unique valid quarter cage; found {len(cages)}.",
            }
        corner = cages[0]["corner"]
        moves_4f4 = [
            m
            for m in king_moves(board, wk)
            if abs(chess.square_file(m.to_square) - wkf) == 1
            and abs(chess.square_rank(m.to_square) - wkr) == 1
            and guarded_by_our_king(wr, m.to_square)
            and not in_block(m.to_square, wr, corner)
        ]
    else:
        moves_4f4 = [
            m
            for m in king_moves(board, wk)
            if chess.square_rank(m.to_square) == wkr and chess.square_file(m.to_square) == rf
        ]

    opts_4f4 = [make_entry(m, "4.F4", None, True, "reply", ("next", cont_mem)) for m in moves_4f4]
    if not opts_4f4:
        notes.append("Rule 4.F4 (*) supplied no legal move.")
    return finish_result(opts_4f4, notes)


def eval_phase5_R(board: chess.Board, wk: int, wr: int, bk: int):
    qcages = find_quarter_cages(wk, wr, bk)
    if len(qcages) != 1:
        return {
            "gap": "5.R1",
            "reason": f"Rule 5.R1 requires a unique quarter cage to determine its corner; found {len(qcages)}.",
        }
    corner = qcages[0]["corner"]
    notes: list[str] = []

    # 5.R1 Mate (*)
    if bk == corner:
        moves_5r1 = [
            m for m in rook_moves(board, wr) if chess.square_rank(m.to_square) == chess.square_rank(bk)
        ]
        if moves_5r1:
            opts_5r1 = [make_entry(m, "5.R1", None, True, "mate", None) for m in moves_5r1]
            return finish_result(opts_5r1, notes)
        notes.append("Rule 5.R1 condition held (*), but supplied no legal move.")

    # 5.R2 Wait and mate (Step 1 *)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    moves_5r2 = [
        m
        for m in rook_moves(board, wr)
        if chess.square_file(m.to_square) == rf
        and abs(chess.square_rank(m.to_square) - rr) == 1
        and guarded_by_our_king(m.to_square, wk)
    ]
    opts_5r2 = [
        make_entry(m, "5.R2", 1, True, "reply", ("next", ("manoeuvre", "5.R2", None, 2)))
        for m in moves_5r2
    ]
    if not opts_5r2:
        notes.append("Rule 5.R2 step 1 (*) supplied no legal move.")
    return finish_result(opts_5r2, notes)


def eval_phase5_F(board: chess.Board, wk: int, wr: int, bk: int):
    qcages = find_quarter_cages(wk, wr, bk)
    if len(qcages) != 1:
        return {
            "gap": "5.F1",
            "reason": f"Rule 5.F1 requires a unique quarter cage to determine its corner; found {len(qcages)}.",
        }
    corner = qcages[0]["corner"]
    notes: list[str] = []

    # 5.F1 Mate (*)
    if bk == corner:
        moves_5f1 = [
            m for m in rook_moves(board, wr) if chess.square_file(m.to_square) == chess.square_file(bk)
        ]
        if moves_5f1:
            opts_5f1 = [make_entry(m, "5.F1", None, True, "mate", None) for m in moves_5f1]
            return finish_result(opts_5f1, notes)
        notes.append("Rule 5.F1 condition held (*), but supplied no legal move.")

    # 5.F2 Wait and mate (Step 1 *)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    moves_5f2 = [
        m
        for m in rook_moves(board, wr)
        if chess.square_rank(m.to_square) == rr
        and abs(chess.square_file(m.to_square) - rf) == 1
        and guarded_by_our_king(m.to_square, wk)
    ]
    opts_5f2 = [
        make_entry(m, "5.F2", 1, True, "reply", ("next", ("manoeuvre", "5.F2", None, 2)))
        for m in moves_5f2
    ]
    if not opts_5f2:
        notes.append("Rule 5.F2 step 1 (*) supplied no legal move.")
    return finish_result(opts_5f2, notes)


def eval_5_R2_step2(board: chess.Board, wk: int, wr: int, bk: int):
    moves = [m for m in rook_moves(board, wr) if chess.square_rank(m.to_square) == chess.square_rank(bk)]
    opts = [make_entry(m, "5.R2", 2, True, "mate", None) for m in moves]
    notes = [] if opts else ["Rule 5.R2 step 2 (*) supplied no legal move."]
    return finish_result(opts, notes)


def eval_5_F2_step2(board: chess.Board, wk: int, wr: int, bk: int):
    moves = [m for m in rook_moves(board, wr) if chess.square_file(m.to_square) == chess.square_file(bk)]
    opts = [make_entry(m, "5.F2", 2, True, "mate", None) for m in moves]
    notes = [] if opts else ["Rule 5.F2 step 2 (*) supplied no legal move."]
    return finish_result(opts, notes)


def eval_phase5_entry(board: chess.Board, wk: int, wr: int, bk: int):
    cages = find_valid_quarter_cages(wk, wr, bk)
    if len(cages) == 1 and cages[0]["one_rank"]:
        return eval_phase5_R(board, wk, wr, bk)
    if len(cages) == 1 and cages[0]["one_file"]:
        return eval_phase5_F(board, wk, wr, bk)
    return {
        "gap": "Phase 5",
        "reason": "Phase 5 reached without a one-rank or one-file quarter cage.",
    }


def start_memory(board: chess.Board):
    """What you remember before White's first move."""
    return ("phase", 1)


def decide(board: chess.Board, memory):
    """Every White move the instructions permit in this position with this memory."""
    pieces = get_pieces(board)
    if pieces is None:
        return {"gap": "board", "reason": "Position does not have White king, one White rook, and Black king."}
    wk, wr, bk = pieces

    if not isinstance(memory, tuple) or not memory:
        return {"gap": "memory", "reason": f"Unrecognized memory value: {memory!r}"}

    kind = memory[0]

    if kind == "phase":
        start_phase = memory[1]
        for p_num in range(start_phase, 6):
            if p_num == 1:
                if not is_connected(wk, wr):
                    return eval_phase1(board, wk, wr, bk)
            elif p_num == 2:
                if not find_valid_quarter_cages(wk, wr, bk):
                    return eval_phase2(board, wk, wr, bk)
            elif p_num == 3:
                cages = find_valid_quarter_cages(wk, wr, bk)
                if not any(c["one_line"] for c in cages):
                    return eval_phase3(board, wk, wr, bk)
            elif p_num == 4:
                one_line_cages = [c for c in find_valid_quarter_cages(wk, wr, bk) if c["one_line"]]
                if len(one_line_cages) != 1:
                    return {
                        "gap": "Phase 4",
                        "reason": f"Expected a unique current one-line quarter cage before Phase 4; found {len(one_line_cages)}.",
                    }
                cage = one_line_cages[0]
                locks = lock_squares(wr, cage["corner"])
                if locks is None:
                    return {
                        "gap": "Phase 4",
                        "reason": "Could not uniquely determine rook and king cage lock squares.",
                    }
                rook_lock, king_lock = locks
                if not (wr == rook_lock and wk == king_lock):
                    if cage["one_rank"]:
                        return eval_phase4_R(board, wk, wr, bk, rook_lock, king_lock)
                    return eval_phase4_F(board, wk, wr, bk, rook_lock, king_lock)
            elif p_num == 5:
                return eval_phase5_entry(board, wk, wr, bk)
        return {"gap": "Phase 5", "reason": "Fell past Phase 5 without selecting a phase."}

    if kind == "rule":
        rule_id = memory[1]
        if rule_id == "1.1":
            return eval_phase1(board, wk, wr, bk)
        if rule_id == "2.1":
            return eval_phase2(board, wk, wr, bk)
        if rule_id == "3.1":
            return eval_phase3(board, wk, wr, bk)
        if rule_id == "5.R1":
            return eval_phase5_R(board, wk, wr, bk)
        if rule_id == "5.F1":
            return eval_phase5_F(board, wk, wr, bk)
        return {"gap": str(rule_id), "reason": f"Unknown rule continuation: {rule_id!r}"}

    if kind == "phase4_rule":
        _, rule_id, rook_lock, king_lock = memory
        if rule_id == "4.R1":
            return eval_phase4_R(board, wk, wr, bk, rook_lock, king_lock)
        if rule_id == "4.F1":
            return eval_phase4_F(board, wk, wr, bk, rook_lock, king_lock)
        return {"gap": str(rule_id), "reason": f"Unknown Phase 4 rule continuation: {rule_id!r}"}

    if kind == "manoeuvre":
        _, rule_id, branch, step_num = memory
        if rule_id in ("1.1", "2.1"):
            return eval_rare_corner_start(board, wk, wr, bk, rule_id, branch=branch, step_num=step_num)
        if rule_id == "3.2" and step_num == 2:
            return eval_3_2_step2(board, wk, wr, bk)
        if rule_id == "5.R2" and step_num == 2:
            return eval_5_R2_step2(board, wk, wr, bk)
        if rule_id == "5.F2" and step_num == 2:
            return eval_5_F2_step2(board, wk, wr, bk)
        return {"gap": str(rule_id), "reason": f"Unknown manoeuvre continuation: {memory!r}"}

    return {"gap": "memory", "reason": f"Unhandled memory kind: {memory!r}"}



def after_reply(board: chess.Board, token):
    """What you remember once Black has replied. `board` is the position after the reply."""
    if token is None:
        return ("terminated",)
    kind = token[0]
    if kind == "next":
        return token[1]
    if kind == "after_2_3":
        pieces = get_pieces(board)
        if pieces is None:
            return ("missing_pieces",)
        wk, wr, bk = pieces
        if find_valid_quarter_cages(wk, wr, bk):
            return ("phase", 3)
        return ("rule", "2.1")
    raise ValueError(f"Unknown token: {token!r}")


if __name__ == "__main__":
    import ast
    import pprint

    fen = sys.argv[1] if len(sys.argv) > 1 else "4k3/8/8/8/8/8/8/R3K3 w - - 0 1"
    b = chess.Board(fen)
    mem = ast.literal_eval(sys.argv[2]) if len(sys.argv) > 2 else start_memory(b)
    print("FEN:", b.fen())
    print("Memory:", mem)
    pprint.pprint(decide(b, mem))
