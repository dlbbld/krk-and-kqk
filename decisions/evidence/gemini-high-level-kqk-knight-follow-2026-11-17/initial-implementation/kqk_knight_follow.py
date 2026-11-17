"""
kqk_knight_follow.py - Independent implementation of the KQK Knight Follow method.

This module implements the playing instructions and definitions from /work/method.md
using only python-chess 1.11.2 for legal move generation and board representation.
No engine or endgame tablebase is used.
"""

from typing import Dict, List, Optional, Set, Tuple
import chess

# Corner definitions
CORNERS: List[chess.Square] = [chess.A1, chess.A8, chess.H1, chess.H8]

# Finishing squares and cages table (method.md section "Finishing squares and cages")
LOCK_SQUARES: Dict[chess.Square, Tuple[chess.Square, chess.Square]] = {
    chess.A8: (chess.D7, chess.B5),
    chess.H8: (chess.E7, chess.G5),
    chess.A1: (chess.D2, chess.B4),
    chess.H1: (chess.E2, chess.G4),
}

FINISHING_TABLE: Dict[Tuple[chess.Square, chess.Square], Tuple[chess.Square, chess.Square]] = {
    (chess.A8, chess.D7): (chess.B6, chess.B7),
    (chess.A8, chess.B5): (chess.C7, chess.B7),
    (chess.H8, chess.E7): (chess.G6, chess.G7),
    (chess.H8, chess.G5): (chess.F7, chess.G7),
    (chess.A1, chess.D2): (chess.B3, chess.B2),
    (chess.A1, chess.B4): (chess.C2, chess.B2),
    (chess.H1, chess.E2): (chess.G3, chess.G2),
    (chess.H1, chess.G4): (chess.F2, chess.G2),
}

# Rules marked with (*) as one-move rules in method.md
ONE_MOVE_RULES: Set[str] = {'3.1', '3.2', '3.3', '3.5', '4.1', '4.2'}

# Rules whose text requires a Black reply and a continuation
RULES_REQUIRING_REPLY: Set[str] = {'1.2', '1.3', '3.1', '3.2', '3.3', '3.4', '3.5', '3.6', '4.1'}


def chebyshev_dist(sq1: chess.Square, sq2: chess.Square) -> int:
    """Chebyshev distance (king step distance) between two board squares."""
    return max(abs(chess.square_file(sq1) - chess.square_file(sq2)),
               abs(chess.square_rank(sq1) - chess.square_rank(sq2)))


def is_knight_dist(sq1: chess.Square, sq2: chess.Square) -> bool:
    """True iff sq1 and sq2 are at knight distance (|dx|*|dy| == 2)."""
    dx = abs(chess.square_file(sq1) - chess.square_file(sq2))
    dy = abs(chess.square_rank(sq1) - chess.square_rank(sq2))
    return (dx == 1 and dy == 2) or (dx == 2 and dy == 1)


def get_quarter_cage(board: chess.Board) -> Tuple[Optional[str], Optional[chess.Square], int]:
    """
    Evaluates quarter cage geometry on the given board.
    
    Returns:
        (status, corner, size)
        status: 'VALID', 'INVALID', or None
        corner: chess.Square of the corner, or None
        size: number of squares in the block, or 0
    """
    kw = board.king(chess.WHITE)
    kb = board.king(chess.BLACK)
    qw_set = board.pieces(chess.QUEEN, chess.WHITE)
    if not qw_set or kw is None or kb is None:
        return None, None, 0
    qw = list(qw_set)[0]

    q_file, q_rank = chess.square_file(qw), chess.square_rank(qw)
    b_file, b_rank = chess.square_file(kb), chess.square_rank(kb)
    w_file, w_rank = chess.square_file(kw), chess.square_rank(kw)

    # Black's king must occupy a square not on the queen's rank or file
    if b_file == q_file or b_rank == q_rank:
        return None, None, 0

    c_file = 0 if b_file < q_file else 7
    c_rank = 0 if b_rank < q_rank else 7
    corner = chess.square(c_file, c_rank)

    min_f, max_f = min(q_file, c_file), max(q_file, c_file)
    min_r, max_r = min(q_rank, c_rank), max(q_rank, c_rank)

    # Our king must be outside the whole block (including its walls)
    if min_f <= w_file <= max_f and min_r <= w_rank <= max_r:
        return None, None, 0

    size = (abs(q_file - c_file) + 1) * (abs(q_rank - c_rank) + 1)

    if is_knight_dist(qw, corner):
        return 'INVALID', corner, size
    else:
        return 'VALID', corner, size


def is_target_cage(board: chess.Board) -> Tuple[bool, Optional[chess.Square]]:
    """
    Returns (True, corner) iff the board contains a target cage.
    A target cage is a valid quarter cage with queen on a queen cage lock square of its corner.
    """
    status, corner, _ = get_quarter_cage(board)
    if status != 'VALID' or corner is None:
        return False, None
    qw = list(board.pieces(chess.QUEEN, chess.WHITE))[0]
    if qw in LOCK_SQUARES.get(corner, ()):
        return True, corner
    return False, None


def get_king_free_edge_lines(board: chess.Board) -> List[Tuple[str, int]]:
    """
    Returns a list of king-free edge lines: ('rank', 0), ('rank', 7), ('file', 0), ('file', 7).
    An edge line is king-free iff neither king stands on it.
    """
    kw = board.king(chess.WHITE)
    kb = board.king(chess.BLACK)
    if kw is None or kb is None:
        return []
    w_file, w_rank = chess.square_file(kw), chess.square_rank(kw)
    b_file, b_rank = chess.square_file(kb), chess.square_rank(kb)

    free_lines = []
    if w_rank != 0 and b_rank != 0:
        free_lines.append(('rank', 0))
    if w_rank != 7 and b_rank != 7:
        free_lines.append(('rank', 7))
    if w_file != 0 and b_file != 0:
        free_lines.append(('file', 0))
    if w_file != 7 and b_file != 7:
        free_lines.append(('file', 7))
    return free_lines


def is_on_king_free_edge_line(board: chess.Board, sq: chess.Square) -> bool:
    """True iff square sq lies on any king-free edge line."""
    f, r = chess.square_file(sq), chess.square_rank(sq)
    for ltype, idx in get_king_free_edge_lines(board):
        if ltype == 'rank' and r == idx:
            return True
        if ltype == 'file' and f == idx:
            return True
    return False


def get_permitted_moves(
    board: chess.Board,
    remembered_state: str
) -> Tuple[str, List[Tuple[chess.Move, str]]]:
    """
    Returns (rule_label, candidate_moves_with_continuations)
    for White to move from the given board and remembered_state.

    Each candidate is a pair (move, next_remembered_state_after_black).
    """
    if board.turn != chess.WHITE:
        raise ValueError("Method evaluates White turns only")

    kw = board.king(chess.WHITE)
    kb = board.king(chess.BLACK)
    qw_set = board.pieces(chess.QUEEN, chess.WHITE)
    if not qw_set or kw is None or kb is None:
        return 'GAP_NO_PIECES', []
    qw = list(qw_set)[0]

    legal_moves = list(board.legal_moves)
    state = remembered_state

    # Forward-only phase progression loop
    while True:
        if state == 'START' or state == 'PROCEED_PHASE_1':
            status, corner, size = get_quarter_cage(board)
            if status != 'VALID':
                state = 'PHASE_1'
                continue
            else:
                state = 'PROCEED_PHASE_2'
                continue

        elif state == 'PROCEED_PHASE_2':
            status, corner, size = get_quarter_cage(board)
            if status == 'VALID' and corner is not None:
                candidates = []
                for m in legal_moves:
                    if m.from_square == qw:
                        to_sq = m.to_square
                        guarded = (chebyshev_dist(to_sq, kw) <= 1)
                        safe = (chebyshev_dist(to_sq, kb) > 1)
                        if guarded or safe:
                            board.push(m)
                            st, c, sz = get_quarter_cage(board)
                            board.pop()
                            if st == 'VALID' and c == corner and sz < size:
                                candidates.append((m, sz))
                if candidates:
                    state = 'PHASE_2'
                    continue
            state = 'PROCEED_PHASE_3'
            continue

        elif state == 'PROCEED_PHASE_3':
            is_target, _ = is_target_cage(board)
            if not is_target:
                state = 'CONTINUE_3_1'
                continue
            else:
                state = 'CONTINUE_4_1'
                continue

        elif state == 'PHASE_1' or state == 'CONTINUE_1_1':
            # 1.1 Build a quarter cage
            res_1_1 = []
            for m in legal_moves:
                if m.from_square == qw:
                    to_sq = m.to_square
                    guarded = (chebyshev_dist(to_sq, kw) <= 1)
                    safe = (chebyshev_dist(to_sq, kb) > 1)
                    if guarded or safe:
                        board.push(m)
                        st, c, sz = get_quarter_cage(board)
                        is_mate = board.is_checkmate()
                        board.pop()
                        if st == 'VALID':
                            next_st = 'FINISHED' if is_mate else 'PROCEED_PHASE_2'
                            res_1_1.append((m, next_st))
            if res_1_1:
                return '1.1', res_1_1

            # 1.2 Reach a king-free edge line
            if qw not in CORNERS and not is_on_king_free_edge_line(board, qw):
                free_lines = get_king_free_edge_lines(board)
                res_1_2 = []
                for m in legal_moves:
                    if m.from_square == qw:
                        to_sq = m.to_square
                        if chebyshev_dist(to_sq, kb) > 1:
                            to_f, to_r = chess.square_file(to_sq), chess.square_rank(to_sq)
                            on_line = False
                            for ltype, idx in free_lines:
                                if ltype == 'rank' and to_r == idx:
                                    on_line = True
                                    break
                                if ltype == 'file' and to_f == idx:
                                    on_line = True
                                    break
                            if on_line:
                                board.push(m)
                                is_mate = board.is_checkmate()
                                board.pop()
                                next_st = 'FINISHED' if is_mate else 'AFTER_1_2'
                                res_1_2.append((m, next_st))
                if res_1_2:
                    return '1.2', res_1_2

            # 1.3 Reach a corner
            res_1_3 = []
            for m in legal_moves:
                if m.from_square == qw:
                    to_sq = m.to_square
                    if to_sq in CORNERS and chebyshev_dist(to_sq, kb) > 1:
                        board.push(m)
                        is_mate = board.is_checkmate()
                        board.pop()
                        next_st = 'FINISHED' if is_mate else 'CONTINUE_1_1'
                        res_1_3.append((m, next_st))
            if res_1_3:
                return '1.3', res_1_3

            return 'GAP_PHASE_1', []

        elif state == 'PHASE_2':
            # 2.1 Shrink as much as possible
            status, corner, size = get_quarter_cage(board)
            if status != 'VALID' or corner is None:
                return 'GAP_PHASE_2_NO_CAGE', []
            candidates = []
            for m in legal_moves:
                if m.from_square == qw:
                    to_sq = m.to_square
                    guarded = (chebyshev_dist(to_sq, kw) <= 1)
                    safe = (chebyshev_dist(to_sq, kb) > 1)
                    if guarded or safe:
                        board.push(m)
                        st, c, sz = get_quarter_cage(board)
                        is_mate = board.is_checkmate()
                        board.pop()
                        if st == 'VALID' and c == corner and sz < size:
                            candidates.append((m, sz, is_mate))
            if not candidates:
                return 'GAP_PHASE_2_NO_SHRINK', []
            min_sz = min(item[1] for item in candidates)
            res_2_1 = []
            for m, sz, is_mate in candidates:
                if sz == min_sz:
                    next_st = 'FINISHED' if is_mate else 'PROCEED_PHASE_3'
                    res_2_1.append((m, next_st))
            return '2.1', res_2_1

        elif state == 'CONTINUE_3_1':
            # 3.1 Corner finish (*)
            if kb in CORNERS:
                lock_sqs = LOCK_SQUARES.get(kb, ())
                res_3_1 = []
                for m in legal_moves:
                    if m.from_square == qw and m.to_square in lock_sqs:
                        board.push(m)
                        is_mate = board.is_checkmate()
                        board.pop()
                        next_st = 'FINISHED' if is_mate else 'CONTINUE_4_1'
                        res_3_1.append((m, next_st))
                if res_3_1:
                    return '3.1', res_3_1

            # 3.2 Invert from edge rank (*)
            q_rank = chess.square_rank(qw)
            if (q_rank == 0 or q_rank == 7) and is_knight_dist(qw, kb):
                res_3_2 = []
                for m in legal_moves:
                    if m.from_square == qw and chess.square_file(m.to_square) == chess.square_file(qw):
                        if is_knight_dist(m.to_square, kb):
                            board.push(m)
                            is_mate = board.is_checkmate()
                            board.pop()
                            next_st = 'FINISHED' if is_mate else 'CONTINUE_3_1'
                            res_3_2.append((m, next_st))
                if res_3_2:
                    return '3.2', res_3_2

            # 3.3 Invert from edge file (*)
            q_file = chess.square_file(qw)
            if (q_file == 0 or q_file == 7) and is_knight_dist(qw, kb):
                res_3_3 = []
                for m in legal_moves:
                    if m.from_square == qw and chess.square_rank(m.to_square) == chess.square_rank(qw):
                        if is_knight_dist(m.to_square, kb):
                            board.push(m)
                            is_mate = board.is_checkmate()
                            board.pop()
                            next_st = 'FINISHED' if is_mate else 'CONTINUE_3_1'
                            res_3_3.append((m, next_st))
                if res_3_3:
                    return '3.3', res_3_3

            # 3.4 Restore knight distance
            status, corner, size = get_quarter_cage(board)
            if status == 'VALID' and corner is not None and not is_knight_dist(qw, kb):
                res_3_4 = []
                for m in legal_moves:
                    if m.from_square == qw and is_knight_dist(m.to_square, kb):
                        board.push(m)
                        st, c, sz = get_quarter_cage(board)
                        is_target, _ = is_target_cage(board)
                        is_mate = board.is_checkmate()
                        board.pop()
                        if st == 'VALID' and c == corner:
                            if is_mate:
                                next_st = 'FINISHED'
                            elif is_target:
                                next_st = 'CONTINUE_4_1'
                            else:
                                next_st = 'CONTINUE_3_1'
                            res_3_4.append((m, next_st))
                if res_3_4:
                    return '3.4', res_3_4

            # 3.5 Follow (*)
            if status == 'VALID' and corner is not None and is_knight_dist(qw, kb):
                res_3_5 = []
                for m in legal_moves:
                    if m.from_square == qw and is_knight_dist(m.to_square, kb):
                        board.push(m)
                        st, c, sz = get_quarter_cage(board)
                        is_target, _ = is_target_cage(board)
                        is_mate = board.is_checkmate()
                        board.pop()
                        if st == 'VALID' and c == corner:
                            if is_mate:
                                next_st = 'FINISHED'
                            elif is_target:
                                next_st = 'CONTINUE_4_1'
                            else:
                                next_st = 'CONTINUE_3_1'
                            res_3_5.append((m, next_st))
                if res_3_5:
                    return '3.5', res_3_5

            # 3.6 King waiting move
            if status == 'VALID' and corner is not None:
                c_file, c_rank = chess.square_file(corner), chess.square_rank(corner)
                min_f, max_f = min(chess.square_file(qw), c_file), max(chess.square_file(qw), c_file)
                min_r, max_r = min(chess.square_rank(qw), c_rank), max(chess.square_rank(qw), c_rank)
                res_3_6 = []
                for m in legal_moves:
                    if m.from_square == kw:
                        to_sq = m.to_square
                        to_f, to_r = chess.square_file(to_sq), chess.square_rank(to_sq)
                        if not (min_f <= to_f <= max_f and min_r <= to_r <= max_r):
                            board.push(m)
                            is_mate = board.is_checkmate()
                            board.pop()
                            next_st = 'FINISHED' if is_mate else 'CONTINUE_3_1'
                            res_3_6.append((m, next_st))
                if res_3_6:
                    return '3.6', res_3_6

            return 'GAP_PHASE_3', []

        elif state == 'CONTINUE_4_1':
            is_target, corner = is_target_cage(board)
            if not is_target or corner is None:
                return 'GAP_PHASE_4_NO_TARGET', []
            supp_sq, mate_sq = FINISHING_TABLE[(corner, qw)]
            if kw != supp_sq:
                # 4.1 Reach the support mating square (*)
                w_f, w_r = chess.square_file(kw), chess.square_rank(kw)
                s_f, s_r = chess.square_file(supp_sq), chess.square_rank(supp_sq)
                c_f, c_r = chess.square_file(corner), chess.square_rank(corner)
                min_f, max_f = min(chess.square_file(qw), c_f), max(chess.square_file(qw), c_f)
                min_r, max_r = min(chess.square_rank(qw), c_r), max(chess.square_rank(qw), c_r)

                def in_cage(f: int, r: int) -> bool:
                    return min_f <= f <= max_f and min_r <= r <= max_r

                target_dest = None
                if w_r == s_r:
                    dx = 1 if s_f > w_f else -1
                    target_dest = chess.square(w_f + dx, w_r)
                elif w_f == s_f:
                    dy = 1 if s_r > w_r else -1
                    target_dest = chess.square(w_f, w_r + dy)
                else:
                    dx = 1 if s_f > w_f else -1
                    dy = 1 if s_r > w_r else -1
                    diag_f, diag_r = w_f + dx, w_r + dy
                    if not in_cage(diag_f, diag_r):
                        target_dest = chess.square(diag_f, diag_r)
                    else:
                        f1, r1 = w_f, w_r + dy
                        f2, r2 = w_f + dx, w_r
                        out1 = not in_cage(f1, r1)
                        out2 = not in_cage(f2, r2)
                        if out1 and not out2:
                            target_dest = chess.square(f1, r1)
                        elif out2 and not out1:
                            target_dest = chess.square(f2, r2)
                        else:
                            straight_candidates = []
                            if out1: straight_candidates.append(chess.square(f1, r1))
                            if out2: straight_candidates.append(chess.square(f2, r2))
                            target_dest = straight_candidates[0] if len(straight_candidates) == 1 else None

                res_4_1 = []
                for m in legal_moves:
                    if m.from_square == kw and m.to_square == target_dest:
                        board.push(m)
                        is_mate = board.is_checkmate()
                        board.pop()
                        next_st = 'FINISHED' if is_mate else 'CONTINUE_4_1'
                        res_4_1.append((m, next_st))
                if res_4_1:
                    return '4.1', res_4_1
                else:
                    return 'GAP_4_1_NO_LEGAL_MOVE', []

            # 4.2 Mate (*)
            res_4_2 = []
            for m in legal_moves:
                if m.from_square == qw and m.to_square == mate_sq:
                    board.push(m)
                    is_mate = board.is_checkmate()
                    board.pop()
                    res_4_2.append((m, 'FINISHED'))
            if res_4_2:
                return '4.2', res_4_2
            return 'GAP_4_2_NO_MATE_MOVE', []

        else:
            return f'GAP_UNKNOWN_STATE_{state}', []


def resolve_black_transition(state_after_white: str, board_after_black: chess.Board) -> str:
    """
    Given the state determined after White's move, and the board after Black's reply,
    resolves the active remembered state for White's next turn.
    """
    if state_after_white == 'AFTER_1_2':
        status, _, _ = get_quarter_cage(board_after_black)
        return 'PROCEED_PHASE_2' if status == 'VALID' else 'CONTINUE_1_1'
    return state_after_white
