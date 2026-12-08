"""KRK quarter-board selector.

Literal reading of instructions.md. The chess library is used for legal
moves and for checkmate and stalemate detection. It does not choose moves.

Memory is a 6-tuple
    (mode, phase, rule, step, kind, locks)
    mode:  'enter' | 'rules' | 'man'
    phase: 1..5, the phase being entered or already in force
    rule:  rule id to resume at, or the manoeuvre's rule; None on entry
    step:  manoeuvre step about to be played; otherwise None
    kind:  'rareA', 'rareB', '3.2', '5.R2', '5.F2'; otherwise None
    locks: None, or (rook_lock, king_lock, 'R'|'F') with square names.
           Set when phase four is entered and kept for the rest of that phase.

A token is ('fixed', memory), ('after23',), or ('after_shrink', to_phase_four).

Command:
    python selector.py '<FEN>' ['<memory tuple>']
"""

import ast
import chess


# ---------------------------------------------------------------------------
# Squares
# ---------------------------------------------------------------------------

def _fr(square):
    return chess.square_file(square), chess.square_rank(square)


def _sq(file, rank):
    return chess.square(file, rank)


def _on(file, rank):
    return 0 <= file <= 7 and 0 <= rank <= 7


def _name(square):
    return chess.square_name(square)


def _king_white(board):
    return board.king(chess.WHITE)


def _king_black(board):
    return board.king(chess.BLACK)


def _rook(board):
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if len(rooks) != 1:
        return None
    return next(iter(rooks))


def _dist(a, b):
    return chess.square_distance(a, b)


def _opposition(a, b):
    """Share a rank or a file with exactly one square between them."""
    df = abs(chess.square_file(a) - chess.square_file(b))
    dr = abs(chess.square_rank(a) - chess.square_rank(b))
    return (df == 0 and dr == 2) or (dr == 0 and df == 2)


def _connected(board):
    rook = _rook(board)
    if rook is None:
        return False
    return _dist(_king_white(board), rook) == 1


def _legal(board, piece, dest=None):
    """Legal moves by White's king or rook. `piece` is 'king' or 'rook'."""
    origin = _king_white(board) if piece == "king" else _rook(board)
    if origin is None:
        return []
    found = []
    for move in board.legal_moves:
        if move.from_square != origin:
            continue
        if dest is not None and move.to_square != dest:
            continue
        found.append(move)
    return found


def _after(board, move):
    nxt = board.copy(stack=False)
    nxt.push(move)
    return nxt


# ---------------------------------------------------------------------------
# Quarter cage
# ---------------------------------------------------------------------------

class Cage:
    """One quarter cage. `corner` is (file, rank) of the board corner."""

    __slots__ = ("corner", "minf", "maxf", "minr", "maxr", "width", "height", "size")

    def __init__(self, corner, minf, maxf, minr, maxr):
        self.corner = corner
        self.minf = minf
        self.maxf = maxf
        self.minr = minr
        self.maxr = maxr
        self.width = maxf - minf + 1
        self.height = maxr - minr + 1
        self.size = self.width * self.height

    def contains(self, square):
        file, rank = _fr(square)
        return self.minf <= file <= self.maxf and self.minr <= rank <= self.maxr

    def one_rank(self):
        return self.height == 2 and self.width >= 3

    def one_file(self):
        return self.width == 2 and self.height >= 3

    def one_line(self):
        return self.one_rank() or self.one_file()


def quarter_cage(board, valid_only=True):
    """The unique quarter cage, or None.

    A block whose opposite corners are the rook and a board corner is a
    quarter cage when Black's king lies in the block off the rook's rank and
    file and White's king lies outside the block. A 2x2 block is not valid.
    """
    rook = _rook(board)
    if rook is None:
        return None
    white = _king_white(board)
    black = _king_black(board)
    rf, rr = _fr(rook)
    bf, br = _fr(black)
    wf, wr = _fr(white)
    if bf == rf or br == rr:
        return None
    cf = 0 if bf < rf else 7
    cr = 0 if br < rr else 7
    minf, maxf = min(rf, cf), max(rf, cf)
    minr, maxr = min(rr, cr), max(rr, cr)
    if minf <= wf <= maxf and minr <= wr <= maxr:
        return None
    cage = Cage((cf, cr), minf, maxf, minr, maxr)
    if valid_only and cage.width == 2 and cage.height == 2:
        return None
    return cage


def _locks_from_cage(cage):
    """(rook_lock_square, king_lock_square, 'R'|'F') for a one-line cage."""
    if cage is None or not cage.one_line():
        return None
    cf, cr = cage.corner
    in_f = 1 if cf == 0 else -1
    in_r = 1 if cr == 0 else -1
    if cage.one_rank():
        rook_lock = _sq(cf + 2 * in_f, cr + 1 * in_r)
        king_lock = _sq(cf + 1 * in_f, cr + 2 * in_r)
        orient = "R"
    else:
        rook_lock = _sq(cf + 1 * in_f, cr + 2 * in_r)
        king_lock = _sq(cf + 2 * in_f, cr + 1 * in_r)
        orient = "F"
    return (rook_lock, king_lock, orient)


def _lock_memory(locks):
    if locks is None:
        return None
    rook_lock, king_lock, orient = locks
    return (_name(rook_lock), _name(king_lock), orient)


def _lock_squares(locks):
    """Memory locks back to (rook_lock, king_lock, orient) squares."""
    if locks is None:
        return None
    rook_name, king_name, orient = locks
    return (chess.parse_square(rook_name), chess.parse_square(king_name), orient)


def _shrink_targets(cage, rook):
    """Squares next to the rook toward the cage corner, file-target then rank-target."""
    rf, rr = _fr(rook)
    cf, cr = cage.corner
    df = 1 if cf > rf else -1
    dr = 1 if cr > rr else -1
    on_file = _sq(rf, rr + dr)
    on_rank = _sq(rf + df, rr)
    return on_file, on_rank


def _is_oneline_position(board):
    cage = quarter_cage(board, valid_only=True)
    return cage is not None and cage.one_line()


# ---------------------------------------------------------------------------
# Memory and result records
# ---------------------------------------------------------------------------

def _enter(phase):
    return ("enter", phase, None, None, None, None)


def _rules(phase, rule, locks):
    return ("rules", phase, rule, None, None, locks)


def _man(phase, rule, step, kind, locks):
    return ("man", phase, rule, step, kind, locks)


def _fixed(memory):
    return ("fixed", memory)


def _gap(rule, reason):
    return {"gap": rule, "reason": reason}


def _opt(move, rule, step, one_move, expect, token):
    return {
        "move": move.uci(),
        "rule": rule,
        "step": step,
        "one_move": one_move,
        "expect": expect,
        "token": token,
    }


def _dedupe(options):
    seen = set()
    out = []
    for item in options:
        key = (item["move"], item["rule"], item["step"], item["expect"], repr(item["token"]))
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    out.sort(key=lambda item: item["move"])
    return out


def _package(board, result):
    if isinstance(result, dict) and "gap" in result:
        return result
    options = _dedupe(result)
    notes = []
    if options and options[0].get("one_move") and len(options) != 1:
        rule = options[0]["rule"]
        step = options[0]["step"]
        where = f"{rule}" if step is None else f"{rule} step {step}"
        notes.append(
            f"instruction {where} is marked as allowing exactly one move "
            f"but supplied {len(options)}: {', '.join(item['move'] for item in options)}"
        )
    for item in options:
        nxt = _after(board, chess.Move.from_uci(item["move"]))
        if item["expect"] == "reply" and nxt.is_checkmate():
            notes.append(
                f"DEEP RED: {item['rule']} move {item['move']} is checkmate, "
                f"but the instruction continues after a Black reply"
            )
        if item["expect"] == "reply" and nxt.is_stalemate():
            notes.append(
                f"DEEP RED: {item['rule']} move {item['move']} is stalemate, "
                f"but the instruction continues after a Black reply"
            )
        if item["expect"] == "mate" and not nxt.is_checkmate():
            kind = "stalemate" if nxt.is_stalemate() else "not mate"
            notes.append(
                f"stated mate is not mate: {item['rule']} move {item['move']} is {kind}"
            )
        if not nxt.is_game_over():
            rook = _rook(nxt)
            if rook is not None and any(mv.to_square == rook for mv in nxt.legal_moves):
                notes.append(
                    f"{item['rule']} move {item['move']} leaves the rook en prise"
                )
        if item["rule"] == "3.1":
            move = chess.Move.from_uci(item["move"])
            travelled = _dist(move.from_square, move.to_square)
            if travelled > 2:
                notes.append(
                    f"note on 3.1 claims the rook moves at most two squares; "
                    f"{item['move']} travels {travelled}"
                )
    if notes:
        return {"options": options, "notes": notes}
    return options


def _moves_or_gap(options, rule, reason):
    if not options:
        return _gap(rule, reason)
    return options


# ---------------------------------------------------------------------------
# Shared move builders
# ---------------------------------------------------------------------------

def _onto_black_rank(board):
    rank = chess.square_rank(_king_black(board))
    return [mv for mv in _legal(board, "rook") if chess.square_rank(mv.to_square) == rank]


def _onto_black_file(board):
    file = chess.square_file(_king_black(board))
    return [mv for mv in _legal(board, "rook") if chess.square_file(mv.to_square) == file]


def _mate_options(board, rule, step, along):
    moves = _onto_black_rank(board) if along == "rank" else _onto_black_file(board)
    word = "rank" if along == "rank" else "file"
    if not moves:
        return _gap(
            rule,
            f"no legal rook move onto Black's king's {word}",
        )
    # A terminal mate has no later memory. The token is unused if the game ends.
    token = _fixed(_enter(5))
    return [_opt(mv, rule, step, True, "mate", token) for mv in moves]


def _farther_squares(origin_file, origin_rank, black_coord, along):
    """Destinations one step along a file or rank, per the rare-corner waiting move.

    Move farther from Black's coordinate. If that step would leave the board,
    move one square the other way instead. If both directions are farther and
    both stay on the board, both are returned.
    """
    if along == "file":
        old = abs(origin_rank - black_coord)
        deltas = []
        increasing = []
        for delta in (1, -1):
            rank = origin_rank + delta
            if _on(origin_file, rank):
                deltas.append(delta)
                if abs(rank - black_coord) > old:
                    increasing.append(delta)
        use = increasing if increasing else deltas
        return [_sq(origin_file, origin_rank + delta) for delta in use]
    old = abs(origin_file - black_coord)
    deltas = []
    increasing = []
    for delta in (1, -1):
        file = origin_file + delta
        if _on(file, origin_rank):
            deltas.append(delta)
            if abs(file - black_coord) > old:
                increasing.append(delta)
    use = increasing if increasing else deltas
    return [_sq(origin_file + delta, origin_rank) for delta in use]


def _shrink_smallest(board, rule, continue_rule, locks, require_off_lock):
    """Smallest king-guarded rook move to a smaller valid cage with the same corner.

    Returns None when the rule's "if" condition is false.
    `continue_rule` None means the 3.1 one-line check; otherwise resume there.
    """
    rook = _rook(board)
    if rook is None:
        return _gap(rule, "White's rook is not on the board")
    cage = quarter_cage(board, valid_only=True)
    if cage is None:
        return None
    if require_off_lock:
        parsed = _lock_squares(locks)
        if parsed is None:
            return _gap(rule, "phase-four lock squares are not in memory")
        if rook == parsed[0]:
            return None
    white = _king_white(board)
    best_size = None
    best = []
    for move in _legal(board, "rook"):
        if _dist(move.to_square, white) != 1:
            continue
        nxt = _after(board, move)
        nxt_cage = quarter_cage(nxt, valid_only=True)
        if nxt_cage is None or nxt_cage.corner != cage.corner or nxt_cage.size >= cage.size:
            continue
        if best_size is None or nxt_cage.size < best_size:
            best_size = nxt_cage.size
            best = [(move, nxt_cage)]
        elif nxt_cage.size == best_size:
            best.append((move, nxt_cage))
    if not best:
        return None
    options = []
    for move, nxt_cage in best:
        if continue_rule is None:
            # 3.1: the one-line check is immediate, before Black replies.
            token = ("after_shrink", nxt_cage.one_line())
        else:
            token = _fixed(_rules(4, continue_rule, locks))
        options.append(_opt(move, rule, None, True, "reply", token))
    return options


# ---------------------------------------------------------------------------
# Rare corner start mate (rules 1.1 and 2.1)
# ---------------------------------------------------------------------------

def _rare_prepare(board, rule, phase, locks, axis):
    """First step of the rare corner start, or the immediate mate."""
    white = _king_white(board)
    black = _king_black(board)
    rook = _rook(board)
    if rook is None:
        return _gap(rule, "White's rook is not on the board")
    if axis == "file":
        shared = chess.square_file(black)
        rook_coord = chess.square_file(rook)
        # Kings in a corner and in file opposition are on the a- or h-file.
        if shared == 0:
            target = 2  # file c
        elif shared == 7:
            target = 5  # file f
        else:
            return _gap(
                rule,
                "kings share a file other than a or h, and the prepare-rook "
                "instruction only names files c and f",
            )
        near = rook_coord == shared or abs(rook_coord - shared) == 1
        if not near:
            return _mate_options(board, rule, 1, "rank")
        dest = _sq(target, chess.square_rank(rook))
        kind = "rareA"
    else:
        shared = chess.square_rank(black)
        rook_coord = chess.square_rank(rook)
        if shared == 0:
            target = 2  # rank 3
        elif shared == 7:
            target = 5  # rank 6
        else:
            return _gap(
                rule,
                "kings share a rank other than 1 or 8, and the prepare-rook "
                "instruction only names ranks 3 and 6",
            )
        near = rook_coord == shared or abs(rook_coord - shared) == 1
        if not near:
            return _mate_options(board, rule, 1, "file")
        dest = _sq(chess.square_file(rook), target)
        kind = "rareB"
    moves = [mv for mv in _legal(board, "rook") if mv.to_square == dest]
    if not moves:
        return _gap(rule, f"rook cannot move to {_name(dest)} for the prepare-rook step")
    token = _fixed(_man(phase, rule, 2, kind, locks))
    return [_opt(moves[0], rule, 1, True, "reply", token)]


def _rule_rare(board, locks, rule, phase):
    black = _king_black(board)
    white = _king_white(board)
    bf, br = _fr(black)
    if bf not in (0, 7) or br not in (0, 7):
        return None
    if not _opposition(white, black):
        return None
    if chess.square_file(white) == chess.square_file(black):
        return _rare_prepare(board, rule, phase, locks, "file")
    if chess.square_rank(white) == chess.square_rank(black):
        return _rare_prepare(board, rule, phase, locks, "rank")
    return _gap(rule, "kings are in opposition but share neither rank nor file")


def _rare_wait(board, memory, along):
    mode, phase, rule, step, kind, locks = memory
    rook = _rook(board)
    black = _king_black(board)
    if rook is None:
        return _gap(rule, "White's rook is not on the board")
    rf, rr = _fr(rook)
    if along == "file":
        dests = _farther_squares(rf, rr, chess.square_rank(black), "file")
    else:
        dests = _farther_squares(rf, rr, chess.square_file(black), "rank")
    moves = [mv for mv in _legal(board, "rook") if mv.to_square in dests]
    if not moves:
        return _gap(rule, "rook-waiting step has no legal square one step along the line")
    token = _fixed(_man(phase, rule, 3, kind, locks))
    return [_opt(mv, rule, 2, True, "reply", token) for mv in moves]


# ---------------------------------------------------------------------------
# Phase one
# ---------------------------------------------------------------------------

def _rule_1_2(board, locks):
    white = _king_white(board)
    moves = []
    for move in _legal(board, "rook"):
        if _dist(move.to_square, white) != 1:
            continue
        if quarter_cage(_after(board, move), valid_only=True) is not None:
            moves.append(move)
    if not moves:
        return None
    token = _fixed(_enter(3))
    return [_opt(mv, "1.2", None, False, "reply", token) for mv in moves]


def _rule_1_3(board, locks):
    white = _king_white(board)
    moves = [mv for mv in _legal(board, "rook") if _dist(mv.to_square, white) == 1]
    if not moves:
        return None
    token = _fixed(_enter(2))
    return [_opt(mv, "1.3", None, False, "reply", token) for mv in moves]


def _rule_1_4(board, locks):
    white = _king_white(board)
    black = _king_black(board)
    kf, kr = _fr(white)
    moves = []
    for move in _legal(board, "rook"):
        df, dr = _fr(move.to_square)
        on_band = abs(df - kf) <= 1 or abs(dr - kr) <= 1
        if on_band and _dist(move.to_square, black) != 1:
            moves.append(move)
    return _moves_or_gap(
        [_opt(mv, "1.4", None, False, "reply", _fixed(_rules(1, "1.1", None))) for mv in moves],
        "1.4",
        "no legal rook move onto the king's file or rank, or an adjacent file or rank, "
        "on a square not attacked by Black's king",
    )


# ---------------------------------------------------------------------------
# Phase two
# ---------------------------------------------------------------------------

def _rule_2_2(board, locks):
    white = _king_white(board)
    moves = []
    for move in _legal(board, "rook"):
        if _dist(move.to_square, white) != 1:
            continue
        if quarter_cage(_after(board, move), valid_only=True) is not None:
            moves.append(move)
    if not moves:
        return None
    token = _fixed(_enter(3))
    return [_opt(mv, "2.2", None, False, "reply", token) for mv in moves]


def _rule_2_3(board, locks):
    kf, kr = _fr(_king_white(board))
    moves = []
    for move in _legal(board, "rook"):
        df, dr = _fr(move.to_square)
        if abs(df - kf) == 1 and abs(dr - kr) == 1:
            moves.append(move)
    return _moves_or_gap(
        [_opt(mv, "2.3", None, False, "reply", ("after23",)) for mv in moves],
        "2.3",
        "no legal rook move to a square diagonally next to our king",
    )


# ---------------------------------------------------------------------------
# Phase three
# ---------------------------------------------------------------------------

def _rule_3_1(board, locks):
    return _shrink_smallest(board, "3.1", None, locks, require_off_lock=False)


def _rule_3_2(board, locks):
    rook = _rook(board)
    cage = quarter_cage(board, valid_only=True)
    if rook is None or cage is None:
        return None
    targets = _shrink_targets(cage, rook)
    moves = []
    for target in targets:
        moves.extend(_legal(board, "king", target))
    if not moves:
        return None
    token = _fixed(_man(3, "3.2", 2, "3.2", locks))
    return [_opt(mv, "3.2", 1, True, "reply", token) for mv in moves]


def _rule_3_2_step2(board, locks):
    rook = _rook(board)
    if rook is None:
        return _gap("3.2", "White's rook is not on the board")
    white = _king_white(board)
    black = _king_black(board)
    rf, rr = _fr(rook)
    wf, wr = _fr(white)
    bf, br = _fr(black)
    if wr == rr:
        if br == rr:
            return _gap(
                "3.2",
                "our king is on the rook's rank and Black's king shares that rank, "
                "so the rook has no direction towards Black's king's rank",
            )
        dest_rank = rr + (1 if br > rr else -1)
        if not _on(rf, dest_rank):
            return _gap("3.2", "the one-square rook step along its file would leave the board")
        dest = _sq(rf, dest_rank)
    else:
        if bf == rf:
            return _gap(
                "3.2",
                "our king is not on the rook's rank and Black's king shares the rook's file, "
                "so the rook has no direction towards Black's king's file",
            )
        dest_file = rf + (1 if bf > rf else -1)
        if not _on(dest_file, rr):
            return _gap("3.2", "the one-square rook step along its rank would leave the board")
        dest = _sq(dest_file, rr)
    moves = [mv for mv in _legal(board, "rook") if mv.to_square == dest]
    if not moves:
        return _gap("3.2", f"rook cannot move one square to {_name(dest)}")
    nxt_cage = quarter_cage(_after(board, moves[0]), valid_only=True)
    to_phase_four = nxt_cage is not None and nxt_cage.one_line()
    return [_opt(moves[0], "3.2", 2, True, "reply", ("after_shrink", to_phase_four))]


def _rule_3_3(board, locks):
    rook = _rook(board)
    cage = quarter_cage(board, valid_only=True)
    if rook is None or cage is None:
        return None
    on_file, on_rank = _shrink_targets(cage, rook)
    white = _king_white(board)
    if _dist(white, on_file) != 2 or _dist(white, on_rank) != 2:
        return None
    kf, kr = _fr(white)
    rf, rr = _fr(rook)
    dests = []
    # "onto" the rook's file or rank: the king move must land there.
    if abs(kf - rf) == 1:
        dests.append(_sq(rf, kr))
    if abs(kr - rr) == 1:
        dests.append(_sq(kf, rr))
    moves = []
    for dest in dests:
        moves.extend(_legal(board, "king", dest))
    return _moves_or_gap(
        [_opt(mv, "3.3", None, False, "reply", _fixed(_rules(3, "3.1", None))) for mv in moves],
        "3.3",
        "our king is at king distance two from both king shrink targets, but neither "
        "described move (along the rank onto the rook's file, or along the file onto "
        "the rook's rank) is a legal king move",
    )


def _rule_3_4(board, locks):
    white = _king_white(board)
    black = _king_black(board)
    rook = _rook(board)
    if rook is None:
        return _gap("3.4", "White's rook is not on the board")
    token = _fixed(_rules(3, "3.1", None))
    if _opposition(white, black):
        moves = []
        for move in _legal(board, "king"):
            guards = _dist(move.to_square, rook) == 1
            if guards and not _opposition(move.to_square, black):
                moves.append(move)
        return _moves_or_gap(
            [_opt(mv, "3.4", None, True, "reply", token) for mv in moves],
            "3.4",
            "the kings are in opposition, but no legal king move breaks opposition "
            "and keeps the rook guarded",
        )
    moves = [mv for mv in _legal(board, "king") if _opposition(mv.to_square, black)]
    return _moves_or_gap(
        [_opt(mv, "3.4", None, True, "reply", token) for mv in moves],
        "3.4",
        "no legal king move puts our king in opposition",
    )


# ---------------------------------------------------------------------------
# Phase four
# ---------------------------------------------------------------------------

def _approach_lock(board, locks, rule, resume, axis):
    """4.R4 or 4.F4. axis 'rank' is the one-rank (R) text; 'file' is the F text."""
    parsed = _lock_squares(locks)
    if parsed is None:
        return _gap(rule, "phase-four lock squares are not in memory")
    _rook_lock, king_lock, _orient = parsed
    rook = _rook(board)
    if rook is None:
        return _gap(rule, "White's rook is not on the board")
    white = _king_white(board)
    kf, kr = _fr(white)
    lf, lr = _fr(king_lock)
    rf, rr = _fr(rook)
    token = _fixed(_rules(4, resume, locks))

    if axis == "rank":
        on_lock_line = kr == lr
        on_rook_line = kr == rr
        toward_delta = (1 if lf > kf else -1) if kf != lf else 0
        one_toward = _sq(kf + toward_delta, kr) if toward_delta else None
        onto_dest = _sq(kf, rr) if abs(kr - rr) == 1 else None
        already = kf == lf
        far_reason = (
            "our king is not one rank away from the rook, so it cannot move "
            "one square along its file onto the rook's rank"
        )
        toward_reason = (
            "our king is on the king cage lock square's rank but cannot move "
            "one square along that rank towards the king cage lock square"
        )
        already_reason = (
            "our king is already on the king cage lock square, so there is no "
            "square along its rank towards that square"
        )
    else:
        on_lock_line = kf == lf
        on_rook_line = kf == rf
        toward_delta = (1 if lr > kr else -1) if kr != lr else 0
        one_toward = _sq(kf, kr + toward_delta) if toward_delta else None
        onto_dest = _sq(rf, kr) if abs(kf - rf) == 1 else None
        already = kr == lr
        far_reason = (
            "our king is not one file away from the rook, so it cannot move "
            "one square along its rank onto the rook's file"
        )
        toward_reason = (
            "our king is on the king cage lock square's file but cannot move "
            "one square along that file towards the king cage lock square"
        )
        already_reason = (
            "our king is already on the king cage lock square, so there is no "
            "square along its file towards that square"
        )

    if on_lock_line:
        if already:
            return _gap(rule, already_reason)
        moves = _legal(board, "king", one_toward)
        return _moves_or_gap(
            [_opt(mv, rule, None, True, "reply", token) for mv in moves],
            rule,
            toward_reason,
        )

    if on_rook_line:
        # Diagonal king moves to a square that guards the rook and is outside the cage.
        cage = quarter_cage(board, valid_only=True)
        if cage is None:
            return _gap(
                rule,
                "our king is on the rook's line, but there is no valid quarter cage, "
                "so a square outside the valid quarter cage is not defined",
            )
        moves = []
        for move in _legal(board, "king"):
            df = abs(chess.square_file(move.to_square) - kf)
            dr = abs(chess.square_rank(move.to_square) - kr)
            diagonal = df == 1 and dr == 1
            guards = _dist(move.to_square, rook) == 1
            if diagonal and guards and not cage.contains(move.to_square):
                moves.append(move)
        return _moves_or_gap(
            [_opt(mv, rule, None, True, "reply", token) for mv in moves],
            rule,
            "no legal diagonal king move reaches a square that guards the rook "
            "and is outside the valid quarter cage",
        )

    if onto_dest is None:
        return _gap(rule, far_reason)
    moves = _legal(board, "king", onto_dest)
    return _moves_or_gap(
        [_opt(mv, rule, None, True, "reply", token) for mv in moves],
        rule,
        "the king move one square onto the rook's line is not legal",
    )


def _rule_guard_step(board, locks, rule, resume, shared_axis):
    """4.R3 (shared file) or 4.F3 (shared rank)."""
    white = _king_white(board)
    black = _king_black(board)
    rook = _rook(board)
    if rook is None:
        return _gap(rule, "White's rook is not on the board")
    wf, wr = _fr(white)
    bf, br = _fr(black)
    if shared_axis == "file":
        if not (wf == bf and abs(wr - br) == 2):
            return None
    else:
        if not (wr == br and abs(wf - bf) == 2):
            return None
    rf, rr = _fr(rook)
    moves = []
    for move in _legal(board, "king"):
        df, dr = _fr(move.to_square)
        on_line = df == rf if shared_axis == "file" else dr == rr
        if on_line and _dist(move.to_square, rook) == 1:
            moves.append(move)
    line_word = "file" if shared_axis == "file" else "rank"
    return _moves_or_gap(
        [_opt(mv, rule, None, True, "reply", _fixed(_rules(4, resume, locks))) for mv in moves],
        rule,
        f"the kings have one square between them on a {line_word}, but no legal king "
        f"move lands on the rook's {line_word} and guards the rook",
    )


def _rule_build_target(board, locks, rule, next_rule):
    parsed = _lock_squares(locks)
    if parsed is None:
        return _gap(rule, "phase-four lock squares are not in memory")
    rook_lock, king_lock, _orient = parsed
    rook = _rook(board)
    if rook != rook_lock:
        return None
    moves = _legal(board, "king", king_lock)
    if not moves:
        return None
    token = _fixed(_rules(5, next_rule, locks))
    return [_opt(mv, rule, None, True, "reply", token) for mv in moves]


# ---------------------------------------------------------------------------
# Phase five
# ---------------------------------------------------------------------------

def _rule_5_mate_if_corner(board, locks, rule, along):
    cage = quarter_cage(board, valid_only=True)
    if cage is None:
        return None
    corner = _sq(*cage.corner)
    if _king_black(board) != corner:
        return None
    return _mate_options(board, rule, None, along)


def _rule_5_wait(board, locks, rule, along):
    """First step of 5.R2 or 5.F2."""
    white = _king_white(board)
    rook = _rook(board)
    if rook is None:
        return _gap(rule, "White's rook is not on the board")
    rf, rr = _fr(rook)
    dests = []
    if along == "file":
        for delta in (1, -1):
            if _on(rf, rr + delta):
                dests.append(_sq(rf, rr + delta))
    else:
        for delta in (1, -1):
            if _on(rf + delta, rr):
                dests.append(_sq(rf + delta, rr))
    moves = [
        mv
        for mv in _legal(board, "rook")
        if mv.to_square in dests and _dist(mv.to_square, white) == 1
    ]
    line = "file" if along == "file" else "rank"
    if not moves:
        return _gap(
            rule,
            f"no rook move one square along its {line} to a square guarded by our king",
        )
    token = _fixed(_man(5, rule, 2, rule, locks))
    return [_opt(mv, rule, 1, True, "reply", token) for mv in moves]


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

def _handlers():
    return {
        "1.1": lambda b, locks: _rule_rare(b, locks, "1.1", 1),
        "1.2": _rule_1_2,
        "1.3": _rule_1_3,
        "1.4": _rule_1_4,
        "2.1": lambda b, locks: _rule_rare(b, locks, "2.1", 2),
        "2.2": _rule_2_2,
        "2.3": _rule_2_3,
        "3.1": _rule_3_1,
        "3.2": _rule_3_2,
        "3.3": _rule_3_3,
        "3.4": _rule_3_4,
        "4.R1": lambda b, locks: _shrink_smallest(b, "4.R1", "4.R1", locks, True),
        "4.R2": lambda b, locks: _rule_build_target(b, locks, "4.R2", "5.R1"),
        "4.R3": lambda b, locks: _rule_guard_step(b, locks, "4.R3", "4.R1", "file"),
        "4.R4": lambda b, locks: _approach_lock(b, locks, "4.R4", "4.R1", "rank"),
        "4.F1": lambda b, locks: _shrink_smallest(b, "4.F1", "4.F1", locks, True),
        "4.F2": lambda b, locks: _rule_build_target(b, locks, "4.F2", "5.F1"),
        "4.F3": lambda b, locks: _rule_guard_step(b, locks, "4.F3", "4.F1", "rank"),
        "4.F4": lambda b, locks: _approach_lock(b, locks, "4.F4", "4.F1", "file"),
        "5.R1": lambda b, locks: _rule_5_mate_if_corner(b, locks, "5.R1", "rank"),
        "5.R2": lambda b, locks: _rule_5_wait(b, locks, "5.R2", "file"),
        "5.F1": lambda b, locks: _rule_5_mate_if_corner(b, locks, "5.F1", "file"),
        "5.F2": lambda b, locks: _rule_5_wait(b, locks, "5.F2", "rank"),
    }


_ORDER = {
    "1": ["1.1", "1.2", "1.3", "1.4"],
    "2": ["2.1", "2.2", "2.3"],
    "3": ["3.1", "3.2", "3.3", "3.4"],
    "4.R": ["4.R1", "4.R2", "4.R3", "4.R4"],
    "4.F": ["4.F1", "4.F2", "4.F3", "4.F4"],
    "5.R": ["5.R1", "5.R2"],
    "5.F": ["5.F1", "5.F2"],
}


def _list_from(rule):
    if rule.startswith("4.R") or rule.startswith("4.F") or rule.startswith("5.R") or rule.startswith("5.F"):
        key = rule[:3]
    else:
        key = rule.split(".")[0]
    full = _ORDER[key]
    return full[full.index(rule):]


def _apply_from(board, rule, locks):
    handlers = _handlers()
    for current in _list_from(rule):
        result = handlers[current](board, locks)
        if result is None:
            continue
        return result
    return _gap(rule, f"no rule from {rule} onward supplied a move")


def _enter_phase_four(board):
    cage = quarter_cage(board, valid_only=True)
    locks = _locks_from_cage(cage) if cage is not None else None
    if locks is None:
        # Entry is "there is no target cage". Without a one-line cage there is
        # no target cage, so the entry condition holds, but the lock squares
        # the phase requires cannot be identified.
        return _gap(
            "4",
            "phase four requires the rook cage lock square and the king cage lock "
            "square of the current one-line quarter cage, and there is no one-line "
            "quarter cage",
        )
    rook = _rook(board)
    white = _king_white(board)
    if rook == locks[0] and white == locks[1]:
        return _enter_phase_five(board)
    memory_locks = _lock_memory(locks)
    start = "4.R1" if locks[2] == "R" else "4.F1"
    return _apply_from(board, start, memory_locks)


def _enter_phase_five(board):
    """Phase five has no failing entry. The track follows the current cage."""
    cage = quarter_cage(board, valid_only=True)
    if cage is not None and cage.one_rank():
        locks = _lock_memory(_locks_from_cage(cage))
        return _apply_from(board, "5.R1", locks)
    if cage is not None and cage.one_file():
        locks = _lock_memory(_locks_from_cage(cage))
        return _apply_from(board, "5.F1", locks)
    return _gap(
        "5",
        "phase five is reached without a one-rank or one-file quarter cage, "
        "so neither 5.R1–5.R2 nor 5.F1–5.F2 applies",
    )


def _walk(board, phase):
    while phase <= 5:
        if phase == 1:
            if not _connected(board):
                return _apply_from(board, "1.1", None)
        elif phase == 2:
            if quarter_cage(board, valid_only=True) is None:
                return _apply_from(board, "2.1", None)
        elif phase == 3:
            cage = quarter_cage(board, valid_only=True)
            if cage is None or not cage.one_line():
                return _apply_from(board, "3.1", None)
        elif phase == 4:
            return _enter_phase_four(board)
        else:
            return _enter_phase_five(board)
        phase += 1
    return _gap("5", "walked past phase five without a move")


def _play_manoeuvre(board, memory):
    _mode, phase, rule, step, kind, locks = memory
    if kind == "3.2" and step == 2:
        return _rule_3_2_step2(board, locks)
    if kind == "5.R2" and step == 2:
        return _mate_options(board, "5.R2", 2, "rank")
    if kind == "5.F2" and step == 2:
        return _mate_options(board, "5.F2", 2, "file")
    if kind == "rareA" and step == 2:
        return _rare_wait(board, memory, "file")
    if kind == "rareA" and step == 3:
        return _mate_options(board, rule, 3, "rank")
    if kind == "rareB" and step == 2:
        return _rare_wait(board, memory, "rank")
    if kind == "rareB" and step == 3:
        return _mate_options(board, rule, 3, "file")
    return _gap(rule or "man", f"no manoeuvre step for kind {kind} step {step}")


def start_memory(board):
    """Nothing has been played. Checking starts at phase one."""
    return _enter(1)


def decide(board, memory):
    """Every White move the instructions permit in this position with this memory."""
    if memory is None:
        memory = start_memory(board)
    mode = memory[0]
    if mode == "man":
        return _package(board, _play_manoeuvre(board, memory))
    if mode == "enter":
        return _package(board, _walk(board, memory[1]))
    if mode == "rules":
        return _package(board, _apply_from(board, memory[2], memory[5]))
    return _gap("memory", f"unrecognised memory mode {mode}")


def after_reply(board, token):
    """Memory once Black has replied. `board` is the position after the reply."""
    tag = token[0]
    if tag == "fixed":
        return token[1]
    if tag == "after23":
        if quarter_cage(board, valid_only=True) is not None:
            return _enter(3)
        return _rules(2, "2.1", None)
    if tag == "after_shrink":
        if token[1]:
            return _enter(4)
        return _rules(3, "3.1", None)
    raise ValueError(f"unrecognised token {token!r}")


def _main():
    import sys

    if len(sys.argv) < 2:
        print("usage: python selector.py '<FEN>' ['<memory tuple>']")
        sys.exit(2)
    board = chess.Board(sys.argv[1])
    memory = start_memory(board) if len(sys.argv) < 3 else ast.literal_eval(sys.argv[2])
    result = decide(board, memory)
    print(f"memory: {memory}")
    if isinstance(result, dict) and "gap" in result:
        print(f"gap {result['gap']}: {result['reason']}")
        return
    notes = []
    options = result
    if isinstance(result, dict):
        options = result.get("options", [])
        notes = result.get("notes", [])
    for item in options:
        step = "" if item["step"] is None else f" step {item['step']}"
        print(
            f"{item['move']}  rule {item['rule']}{step}  "
            f"one_move={item['one_move']}  expect={item['expect']}  token={item['token']}"
        )
    for note in notes:
        print(f"note: {note}")


if __name__ == "__main__":
    _main()
