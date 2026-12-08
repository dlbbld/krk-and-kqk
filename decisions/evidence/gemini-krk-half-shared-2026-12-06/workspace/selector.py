"""Literal move selector for the KRK half-board method."""

from __future__ import annotations

import ast
import pprint
import sys
from typing import Any

import chess

CORNERS = frozenset({chess.A1, chess.H1, chess.A8, chess.H8})


def _pieces(board: chess.Board) -> tuple[int, int, int] | None:
    """Return (white_king_sq, white_rook_sq, black_king_sq), or None if malformed."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        return None
    return wk, rooks[0], bk


def _in_opposition(wk: int, bk: int) -> bool:
    """Opposition: The kings share a rank or file with one square between them."""
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    return (fw == fb and abs(rw - rb) == 2) or (rw == rb and abs(fw - fb) == 2)


def _guarded_by_wk(sq: int, wk: int) -> bool:
    """Square guarded by our king: A square next to our king, including diagonally."""
    return sq != wk and max(
        abs(chess.square_file(sq) - chess.square_file(wk)),
        abs(chess.square_rank(sq) - chess.square_rank(wk)),
    ) == 1


def _attacked_by_bk(sq: int, bk: int) -> bool:
    """Square attacked by Black's king: A square next to Black's king, including diagonally."""
    return sq != bk and max(
        abs(chess.square_file(sq) - chess.square_file(bk)),
        abs(chess.square_rank(sq) - chess.square_rank(bk)),
    ) == 1


def _is_edge(sq: int) -> bool:
    return chess.square_file(sq) in (0, 7) or chess.square_rank(sq) in (0, 7)


def _rank_cage_depth(wk: int, wr: int, bk: int) -> int | None:
    """Depth of the rank cage if one exists, otherwise None."""
    rw, rr, rb = chess.square_rank(wk), chess.square_rank(wr), chess.square_rank(bk)
    if rw < rr < rb:
        return 8 - rr
    if rb < rr < rw:
        return rr + 1
    return None


def _file_cage_depth(wk: int, wr: int, bk: int) -> int | None:
    """Depth of the file cage if one exists, otherwise None."""
    fw, fr, fb = chess.square_file(wk), chess.square_file(wr), chess.square_file(bk)
    if fw < fr < fb:
        return 8 - fr
    if fb < fr < fw:
        return fr + 1
    return None


def _has_half_cage(wk: int, wr: int, bk: int) -> bool:
    return (
        _rank_cage_depth(wk, wr, bk) is not None
        or _file_cage_depth(wk, wr, bk) is not None
    )


def _king_approach_square_rank(wr: int, bk: int) -> int | None:
    """King approach square for rank play, or None if undefined."""
    rr = chess.square_rank(wr)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    if abs(rb - rr) != 1:
        return None
    step1_rank = rr - 1 if rb > rr else rr + 1
    if not (0 <= step1_rank <= 7):
        return None
    step2_file = fb + 1 if fb <= 3 else fb - 1
    if not (0 <= step2_file <= 7):
        return None
    return chess.square(step2_file, step1_rank)


def _king_approach_square_file(wr: int, bk: int) -> int | None:
    """King approach square for file play, or None if undefined."""
    fr = chess.square_file(wr)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    if abs(fb - fr) != 1:
        return None
    step1_file = fr - 1 if fb > fr else fr + 1
    if not (0 <= step1_file <= 7):
        return None
    step2_rank = rb + 1 if rb <= 3 else rb - 1
    if not (0 <= step2_rank <= 7):
        return None
    return chess.square(step1_file, step2_rank)


def _king_step_towards(wk: int, target: int) -> int:
    """Moving our king towards a square."""
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    ft, rt = chess.square_file(target), chess.square_rank(target)
    df = 1 if ft > fw else (-1 if ft < fw else 0)
    dr = 1 if rt > rw else (-1 if rt < rw else 0)
    return chess.square(fw + df, rw + dr)


def _farthest_edge_file(fb: int) -> int:
    return 7 if fb <= 3 else 0


def _farthest_edge_rank(rb: int) -> int:
    return 7 if rb <= 3 else 0


def _entry(
    move: chess.Move,
    rule: str,
    step: int | None,
    one_move: bool,
    expect: str,
    token: Any,
) -> dict[str, Any]:
    return {
        "move": move.uci(),
        "rule": rule,
        "step": step,
        "one_move": one_move,
        "expect": expect,
        "token": token,
    }


def _phase_zero_holds(wk: int, wr: int, bk: int) -> bool:
    if bk not in CORNERS or not _in_opposition(wk, bk):
        return False
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    fr, rr = chess.square_file(wr), chess.square_rank(wr)
    return (fw == fb and abs(fr - fw) == 1) or (rw == rb and abs(rr - rw) == 1)


def _run_manoeuvre_step(
    board: chess.Board,
    wk: int,
    wr: int,
    bk: int,
    rule: str,
    step: int,
) -> dict[str, Any] | list[dict[str, Any]]:
    rook_moves = [m for m in board.legal_moves if m.from_square == wr]
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    fr, rr = chess.square_file(wr), chess.square_rank(wr)

    if rule == "0.1":
        if step == 1:
            if fw == fb == 0:
                target_file = 2
            elif fw == fb == 7:
                target_file = 5
            else:
                return {
                    "gap": "0.1",
                    "reason": "0.1 step 1 requires the kings to be on file a or file h.",
                }
            moves = [m for m in rook_moves if chess.square_file(m.to_square) == target_file]
            return [
                _entry(m, "0.1", 1, True, "reply", ("manoeuvre", "0.1", 2))
                for m in moves
            ]
        if step == 2:
            if rr < rb:
                cand = rr - 1
                target_ranks = {cand} if cand >= 0 else {rr + 1}
            elif rr > rb:
                cand = rr + 1
                target_ranks = {cand} if cand <= 7 else {rr - 1}
            else:
                target_ranks = {r for r in (rr - 1, rr + 1) if 0 <= r <= 7}
            moves = [
                m
                for m in rook_moves
                if chess.square_file(m.to_square) == fr
                and chess.square_rank(m.to_square) in target_ranks
            ]
            return [
                _entry(m, "0.1", 2, True, "reply", ("manoeuvre", "0.1", 3))
                for m in moves
            ]
        if step == 3:
            moves = [
                m
                for m in rook_moves
                if rr != rb and chess.square_rank(m.to_square) == rb
            ]
            return [
                _entry(m, "0.1", 3, True, "mate", ("ended", "0.1", 3))
                for m in moves
            ]

    if rule == "0.2":
        if step == 1:
            if rw == rb == 0:
                target_rank = 2
            elif rw == rb == 7:
                target_rank = 5
            else:
                return {
                    "gap": "0.2",
                    "reason": "0.2 step 1 requires the kings to be on rank 1 or rank 8.",
                }
            moves = [m for m in rook_moves if chess.square_rank(m.to_square) == target_rank]
            return [
                _entry(m, "0.2", 1, True, "reply", ("manoeuvre", "0.2", 2))
                for m in moves
            ]
        if step == 2:
            if fr < fb:
                cand = fr - 1
                target_files = {cand} if cand >= 0 else {fr + 1}
            elif fr > fb:
                cand = fr + 1
                target_files = {cand} if cand <= 7 else {fr - 1}
            else:
                target_files = {f for f in (fr - 1, fr + 1) if 0 <= f <= 7}
            moves = [
                m
                for m in rook_moves
                if chess.square_rank(m.to_square) == rr
                and chess.square_file(m.to_square) in target_files
            ]
            return [
                _entry(m, "0.2", 2, True, "reply", ("manoeuvre", "0.2", 3))
                for m in moves
            ]
        if step == 3:
            moves = [
                m
                for m in rook_moves
                if fr != fb and chess.square_file(m.to_square) == fb
            ]
            return [
                _entry(m, "0.2", 3, True, "mate", ("ended", "0.2", 3))
                for m in moves
            ]

    if rule == "2.R5":
        if step == 1:
            far_file = _farthest_edge_file(fb)
            if fr != far_file:
                moves = [m for m in rook_moves if chess.square_file(m.to_square) == far_file]
            else:
                inward_file = 6 if far_file == 7 else 1
                target_sq = chess.square(inward_file, rr)
                moves = [m for m in rook_moves if m.to_square == target_sq]
            return [
                _entry(m, "2.R5", 1, True, "reply", ("manoeuvre", "2.R5", 2))
                for m in moves
            ]
        if step == 2:
            moves = [
                m
                for m in rook_moves
                if fr != fb and chess.square_file(m.to_square) == fb
            ]
            return [
                _entry(m, "2.R5", 2, True, "mate", ("ended", "2.R5", 2))
                for m in moves
            ]

    if rule == "2.F5":
        if step == 1:
            far_rank = _farthest_edge_rank(rb)
            if rr != far_rank:
                moves = [m for m in rook_moves if chess.square_rank(m.to_square) == far_rank]
            else:
                inward_rank = 6 if far_rank == 7 else 1
                target_sq = chess.square(fr, inward_rank)
                moves = [m for m in rook_moves if m.to_square == target_sq]
            return [
                _entry(m, "2.F5", 1, True, "reply", ("manoeuvre", "2.F5", 2))
                for m in moves
            ]
        if step == 2:
            moves = [
                m
                for m in rook_moves
                if rr != rb and chess.square_rank(m.to_square) == rb
            ]
            return [
                _entry(m, "2.F5", 2, True, "mate", ("ended", "2.F5", 2))
                for m in moves
            ]

    return {"gap": rule, "reason": f"Unknown manoeuvre step ({rule}, {step})."}


def _run_phase_zero(
    board: chess.Board, wk: int, wr: int, bk: int
) -> dict[str, Any] | list[dict[str, Any]]:
    notes: list[str] = []
    if chess.square_file(wk) == chess.square_file(bk):
        res = _run_manoeuvre_step(board, wk, wr, bk, "0.1", 1)
        if isinstance(res, dict):
            return res
        if res:
            return {"options": res, "notes": notes} if notes else res
        notes.append("Rule 0.1 (*) condition held but supplied no move.")

    res = _run_manoeuvre_step(board, wk, wr, bk, "0.2", 1)
    if isinstance(res, dict):
        return res
    if res and notes:
        return {"options": res, "notes": notes}
    return res


def _run_phase_one_from_1_1(
    board: chess.Board, wk: int, wr: int, bk: int
) -> dict[str, Any] | list[dict[str, Any]]:
    rook_moves = [m for m in board.legal_moves if m.from_square == wr]

    # 1.1 Half cage now.
    safe_moves = [
        m
        for m in rook_moves
        if (not _attacked_by_bk(m.to_square, bk)) or _guarded_by_wk(m.to_square, wk)
    ]
    rank_cages = [
        (m, d)
        for m in safe_moves
        if (d := _rank_cage_depth(wk, m.to_square, bk)) is not None
    ]
    file_cages = [
        (m, d)
        for m in safe_moves
        if (d := _file_cage_depth(wk, m.to_square, bk)) is not None
    ]
    if rank_cages or file_cages:
        chosen: list[chess.Move] = []
        seen: set[chess.Move] = set()
        if rank_cages:
            min_rc = min(d for _, d in rank_cages)
            for m, d in rank_cages:
                if d == min_rc and m not in seen:
                    chosen.append(m)
                    seen.add(m)
        if file_cages:
            min_fc = min(d for _, d in file_cages)
            for m, d in file_cages:
                if d == min_fc and m not in seen:
                    chosen.append(m)
                    seen.add(m)
        return [_entry(m, "1.1", None, False, "reply", ("phase", 2)) for m in chosen]

    # 1.2 Reach the edge.
    if not _is_edge(wr):
        moves = [
            m
            for m in rook_moves
            if _is_edge(m.to_square) and not _attacked_by_bk(m.to_square, bk)
        ]
        if moves:
            return [
                _entry(m, "1.2", None, False, "reply", ("rule", "1.1")) for m in moves
            ]

    # 1.3 Go to a corner.
    if wr not in CORNERS:
        moves = [
            m
            for m in rook_moves
            if m.to_square in CORNERS and not _attacked_by_bk(m.to_square, bk)
        ]
        if moves:
            return [
                _entry(m, "1.3", None, False, "reply", ("rule", "1.1")) for m in moves
            ]

    # 1.4 Go to another corner.
    moves = [
        m
        for m in rook_moves
        if m.to_square in CORNERS
        and m.to_square != wr
        and not _attacked_by_bk(m.to_square, bk)
    ]
    return [_entry(m, "1.4", None, False, "reply", ("rule", "1.1")) for m in moves]


def _run_phase_two_rank(
    board: chess.Board, wk: int, wr: int, bk: int
) -> tuple[dict[str, Any] | None, list[dict[str, Any]], list[str]]:
    """Return (gap_dict_or_None, options, notes) for 2.R1..2.R7."""
    notes: list[str] = []
    rook_moves = [m for m in board.legal_moves if m.from_square == wr]
    king_moves = [m for m in board.legal_moves if m.from_square == wk]
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    fr, rr = chess.square_file(wr), chess.square_rank(wr)

    # 2.R1 Tighten the rank cage. *
    cur_d = _rank_cage_depth(wk, wr, bk)
    if cur_d is not None:
        tightening = [
            (m, d)
            for m in rook_moves
            if not _attacked_by_bk(m.to_square, bk)
            and (d := _rank_cage_depth(wk, m.to_square, bk)) is not None
            and d < cur_d
        ]
        if tightening:
            min_d = min(d for _, d in tightening)
            opts = [
                _entry(m, "2.R1", None, True, "reply", ("rule", "2.R1"))
                for m, d in tightening
                if d == min_d
            ]
            return None, opts, notes

    # 2.R2 Tightening square attacked. *
    if abs(fb - fr) == 1 and abs(rb - rr) == 2:
        far_file = _farthest_edge_file(fb)
        moves = [m for m in rook_moves if chess.square_file(m.to_square) == far_file]
        if moves:
            return (
                None,
                [_entry(m, "2.R2", None, True, "reply", ("rule", "2.R1")) for m in moves],
                notes,
            )
        notes.append("Rule 2.R2 (*) condition held but supplied no move.")

    # 2.R3 Evade rook. *
    if _attacked_by_bk(wr, bk):
        far_file = _farthest_edge_file(fb)
        moves = [m for m in rook_moves if chess.square_file(m.to_square) == far_file]
        if moves:
            return (
                None,
                [_entry(m, "2.R3", None, True, "reply", ("rule", "2.R1")) for m in moves],
                notes,
            )
        notes.append("Rule 2.R3 (*) condition held but supplied no move.")

    # 2.R4 Check in king opposition. *
    if _in_opposition(wk, bk):
        moves = [
            m
            for m in rook_moves
            if rr != rb and chess.square_rank(m.to_square) == rb
        ]
        if moves:
            opts = []
            for m in moves:
                if chess.square_rank(m.to_square) in (0, 7):
                    opts.append(
                        _entry(m, "2.R4", None, True, "mate", ("ended", "2.R4", None))
                    )
                else:
                    opts.append(
                        _entry(m, "2.R4", None, True, "reply", ("rule", "2.R1"))
                    )
            return None, opts, notes
        notes.append("Rule 2.R4 (*) condition held but supplied no move.")

    # 2.R5 Check with mate trap. *
    if (
        abs(rw - rr) == 1
        and abs(rb - rr) == 1
        and rw != rb
        and rb not in (0, 7)
        and ((fw == 2 and fb in (0, 1)) or (fw == 5 and fb in (6, 7)))
    ):
        moves = [
            m
            for m in rook_moves
            if rr != rb and chess.square_rank(m.to_square) == rb
        ]
        if moves:
            return (
                None,
                [_entry(m, "2.R5", None, True, "reply", ("after_2.R5",)) for m in moves],
                notes,
            )
        notes.append("Rule 2.R5 (*) condition held but supplied no move.")

    # 2.R6 King approach. *
    kas = _king_approach_square_rank(wr, bk)
    if kas is None:
        return (
            {
                "gap": "2.R6",
                "reason": (
                    "King approach square is undefined in rank play "
                    "(Black's king is not on a rank immediately next to the rook's rank, "
                    "or the opposite adjacent rank is off the board)."
                ),
            },
            [],
            notes,
        )
    if wk != kas:
        dest = _king_step_towards(wk, kas)
        moves = [m for m in king_moves if m.to_square == dest]
        if moves:
            return (
                None,
                [_entry(m, "2.R6", None, True, "reply", ("rule", "2.R1")) for m in moves],
                notes,
            )
        notes.append("Rule 2.R6 (*) condition held but supplied no move.")

    # 2.R7 Rook waiting move. *
    far_file = _farthest_edge_file(fb)
    if fr != far_file:
        moves = [m for m in rook_moves if chess.square_file(m.to_square) == far_file]
    else:
        inward_file = 6 if far_file == 7 else 1
        target_sq = chess.square(inward_file, rr)
        moves = [m for m in rook_moves if m.to_square == target_sq]
    if not moves:
        notes.append("Rule 2.R7 (*) applied but supplied no move.")
    opts = [_entry(m, "2.R7", None, True, "reply", ("rule", "2.R1")) for m in moves]
    return None, opts, notes


def _run_phase_two_file(
    board: chess.Board, wk: int, wr: int, bk: int
) -> tuple[dict[str, Any] | None, list[dict[str, Any]], list[str]]:
    """Return (gap_dict_or_None, options, notes) for 2.F1..2.F7."""
    notes: list[str] = []
    rook_moves = [m for m in board.legal_moves if m.from_square == wr]
    king_moves = [m for m in board.legal_moves if m.from_square == wk]
    fw, rw = chess.square_file(wk), chess.square_rank(wk)
    fb, rb = chess.square_file(bk), chess.square_rank(bk)
    fr, rr = chess.square_file(wr), chess.square_rank(wr)

    # 2.F1 Tighten the file cage. *
    cur_d = _file_cage_depth(wk, wr, bk)
    if cur_d is not None:
        tightening = [
            (m, d)
            for m in rook_moves
            if not _attacked_by_bk(m.to_square, bk)
            and (d := _file_cage_depth(wk, m.to_square, bk)) is not None
            and d < cur_d
        ]
        if tightening:
            min_d = min(d for _, d in tightening)
            opts = [
                _entry(m, "2.F1", None, True, "reply", ("rule", "2.F1"))
                for m, d in tightening
                if d == min_d
            ]
            return None, opts, notes

    # 2.F2 Tightening square attacked. *
    if abs(rb - rr) == 1 and abs(fb - fr) == 2:
        far_rank = _farthest_edge_rank(rb)
        moves = [m for m in rook_moves if chess.square_rank(m.to_square) == far_rank]
        if moves:
            return (
                None,
                [_entry(m, "2.F2", None, True, "reply", ("rule", "2.F1")) for m in moves],
                notes,
            )
        notes.append("Rule 2.F2 (*) condition held but supplied no move.")

    # 2.F3 Evade rook. *
    if _attacked_by_bk(wr, bk):
        far_rank = _farthest_edge_rank(rb)
        moves = [m for m in rook_moves if chess.square_rank(m.to_square) == far_rank]
        if moves:
            return (
                None,
                [_entry(m, "2.F3", None, True, "reply", ("rule", "2.F1")) for m in moves],
                notes,
            )
        notes.append("Rule 2.F3 (*) condition held but supplied no move.")

    # 2.F4 Check in king opposition. *
    if _in_opposition(wk, bk):
        moves = [
            m
            for m in rook_moves
            if fr != fb and chess.square_file(m.to_square) == fb
        ]
        if moves:
            opts = []
            for m in moves:
                if chess.square_file(m.to_square) in (0, 7):
                    opts.append(
                        _entry(m, "2.F4", None, True, "mate", ("ended", "2.F4", None))
                    )
                else:
                    opts.append(
                        _entry(m, "2.F4", None, True, "reply", ("rule", "2.F1"))
                    )
            return None, opts, notes
        notes.append("Rule 2.F4 (*) condition held but supplied no move.")

    # 2.F5 Check with mate trap. *
    if (
        abs(fw - fr) == 1
        and abs(fb - fr) == 1
        and fw != fb
        and fb not in (0, 7)
        and ((rw == 2 and rb in (0, 1)) or (rw == 5 and rb in (6, 7)))
    ):
        moves = [
            m
            for m in rook_moves
            if fr != fb and chess.square_file(m.to_square) == fb
        ]
        if moves:
            return (
                None,
                [_entry(m, "2.F5", None, True, "reply", ("after_2.F5",)) for m in moves],
                notes,
            )
        notes.append("Rule 2.F5 (*) condition held but supplied no move.")

    # 2.F6 King approach. *
    kas = _king_approach_square_file(wr, bk)
    if kas is None:
        return (
            {
                "gap": "2.F6",
                "reason": (
                    "King approach square is undefined in file play "
                    "(Black's king is not on a file immediately next to the rook's file, "
                    "or the opposite adjacent file is off the board)."
                ),
            },
            [],
            notes,
        )
    if wk != kas:
        dest = _king_step_towards(wk, kas)
        moves = [m for m in king_moves if m.to_square == dest]
        if moves:
            return (
                None,
                [_entry(m, "2.F6", None, True, "reply", ("rule", "2.F1")) for m in moves],
                notes,
            )
        notes.append("Rule 2.F6 (*) condition held but supplied no move.")

    # 2.F7 Rook waiting move. *
    far_rank = _farthest_edge_rank(rb)
    if rr != far_rank:
        moves = [m for m in rook_moves if chess.square_rank(m.to_square) == far_rank]
    else:
        inward_rank = 6 if far_rank == 7 else 1
        target_sq = chess.square(fr, inward_rank)
        moves = [m for m in rook_moves if m.to_square == target_sq]
    if not moves:
        notes.append("Rule 2.F7 (*) applied but supplied no move.")
    opts = [_entry(m, "2.F7", None, True, "reply", ("rule", "2.F1")) for m in moves]
    return None, opts, notes


def _enter_phase_two(
    board: chess.Board, wk: int, wr: int, bk: int
) -> dict[str, Any] | list[dict[str, Any]]:
    has_rc = _rank_cage_depth(wk, wr, bk) is not None
    has_fc = _file_cage_depth(wk, wr, bk) is not None
    if has_rc and not has_fc:
        directions = ["rank"]
    elif has_fc and not has_rc:
        directions = ["file"]
    elif has_rc and has_fc:
        directions = ["rank", "file"]
    else:
        return {
            "gap": "Phase two",
            "reason": (
                "Phase two direction selection reached with neither a rank cage "
                "nor a file cage."
            ),
        }

    all_opts: list[dict[str, Any]] = []
    all_notes: list[str] = []
    for direction in directions:
        if direction == "rank":
            gap, opts, notes = _run_phase_two_rank(board, wk, wr, bk)
        else:
            gap, opts, notes = _run_phase_two_file(board, wk, wr, bk)
        if gap is not None:
            return gap
        all_opts.extend(opts)
        all_notes.extend(notes)

    if all_notes:
        return {"options": all_opts, "notes": all_notes}
    return all_opts


def start_memory(board: chess.Board) -> None:
    """What you remember before White's first move. Any hashable value; None if nothing."""
    return None


def decide(board: chess.Board, memory: Any) -> dict[str, Any] | list[dict[str, Any]]:
    """Every White move the instructions permit in this position with this memory."""
    pieces = _pieces(board)
    if pieces is None:
        return {"gap": " KRK", "reason": "Position does not have White K+R vs Black K."}
    wk, wr, bk = pieces

    # Start of the game: check phase entry conditions in order (Phase 0 -> Phase 1 -> Phase 2).
    if memory is None:
        if _phase_zero_holds(wk, wr, bk):
            return _run_phase_zero(board, wk, wr, bk)
        if not _has_half_cage(wk, wr, bk):
            return _run_phase_one_from_1_1(board, wk, wr, bk)
        return _enter_phase_two(board, wk, wr, bk)

    if isinstance(memory, tuple) and len(memory) >= 2:
        kind = memory[0]
        if kind == "manoeuvre" and len(memory) == 3:
            _, rule, step = memory
            return _run_manoeuvre_step(board, wk, wr, bk, rule, step)
        if kind == "rule" and len(memory) == 2:
            _, rule = memory
            if rule == "1.1":
                return _run_phase_one_from_1_1(board, wk, wr, bk)
            if rule == "2.R1":
                gap, opts, notes = _run_phase_two_rank(board, wk, wr, bk)
                if gap is not None:
                    return gap
                return {"options": opts, "notes": notes} if notes else opts
            if rule == "2.F1":
                gap, opts, notes = _run_phase_two_file(board, wk, wr, bk)
                if gap is not None:
                    return gap
                return {"options": opts, "notes": notes} if notes else opts
        if kind == "phase" and memory == ("phase", 2):
            return _enter_phase_two(board, wk, wr, bk)
        if kind == "ended":
            _, rule, _ = memory
            return {
                "gap": rule,
                "reason": (
                    f"Rule {rule} stated that its move was mate and defines no "
                    "continuation after a Black reply."
                ),
            }

    return {"gap": "memory", "reason": f"Unrecognized memory state: {memory!r}"}


def after_reply(board: chess.Board, token: Any) -> Any:
    """What you remember once Black has replied. `board` is the position after the reply."""
    if token == ("after_2.R5",):
        pieces = _pieces(board)
        if pieces is not None and _rank_cage_depth(*pieces) is not None:
            return ("rule", "2.R1")
        return ("manoeuvre", "2.R5", 1)

    if token == ("after_2.F5",):
        pieces = _pieces(board)
        if pieces is not None and _file_cage_depth(*pieces) is not None:
            return ("rule", "2.F1")
        return ("manoeuvre", "2.F5", 1)

    return token


def _cli() -> None:
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print(
            "Usage: python3 selector.py <FEN> [Python-literal-memory]",
            file=sys.stderr,
        )
        sys.exit(2)
    board = chess.Board(sys.argv[1])
    memory = ast.literal_eval(sys.argv[2]) if len(sys.argv) == 3 else start_memory(board)
    result = decide(board, memory)
    pprint.pprint(result, sort_dicts=False)


if __name__ == "__main__":
    _cli()
