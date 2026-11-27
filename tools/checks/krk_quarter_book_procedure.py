#!/usr/bin/env python3
"""The KRK quarter-board method as I read it from the method book alone.

Written from the standalone HTML at d4305108 (first added in dedd5821) before
the formal instructions, the program or its graph were opened. Where the book
gave me no instruction, or where I had to assume something, the case is
counted in `guess` under a short name.

book(board, state, guess) returns (set of permitted White moves in UCI,
function giving the reader's next state from the board after Black's reply).
The state is what the reader has to remember between moves; None means
"read everything from the board".
"""
import chess

F, R = chess.square_file, chess.square_rank


def sq(f, r):
    return chess.square(f, r) if 0 <= f < 8 and 0 <= r < 8 else None


def pieces(b):
    return b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE))), b.king(chess.BLACK)


def adjacent(a, c):
    return a != c and chess.square_distance(a, c) == 1


def cage(wk, rk, bk):
    """The rectangle from the rook to the board corner towards Black, or None if it is not a valid cage."""
    dx, dy = F(bk) - F(rk), R(bk) - R(rk)
    if dx == 0 or dy == 0:
        return None
    sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
    cx, cy = (7 if sx > 0 else 0), (7 if sy > 0 else 0)
    w, h = abs(cx - F(rk)) + 1, abs(cy - R(rk)) + 1
    inside = lambda s: min(F(rk), cx) <= F(s) <= max(F(rk), cx) and min(R(rk), cy) <= R(s) <= max(R(rk), cy)
    if inside(wk) or (w == 2 and h == 2):
        return None
    return dict(sx=sx, sy=sy, cx=cx, cy=cy, w=w, h=h, area=w * h, corner=(cx, cy))


def rook_moves(b, rk):
    return [m for m in b.legal_moves if m.from_square == rk]


def king_step(b, wk, to):
    m = chess.Move(wk, to) if to is not None else None
    return m if m is not None and m in b.legal_moves else None


def corner_start(b, wk, rk, bk, guess):
    """Rare corner start: Black in a corner, the kings on one line with one square between."""
    if (F(bk), R(bk)) not in ((0, 0), (0, 7), (7, 0), (7, 7)):
        return None
    if F(wk) == F(bk) and abs(R(wk) - R(bk)) == 2:
        along_file = True
    elif R(wk) == R(bk) and abs(F(wk) - F(bk)) == 2:
        along_file = False
    else:
        return None
    line = F(bk) if along_file else R(bk)
    away = abs((F(rk) if along_file else R(rk)) - line)
    inward = 1 if line == 0 else -1

    def mate_move(board):
        r = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        k = board.king(chess.BLACK)
        to = sq(F(r), R(k)) if along_file else sq(F(k), R(r))
        return {chess.Move(r, to).uci()} if chess.Move(r, to) in board.legal_moves else set()

    if away >= 2:
        mv = mate_move(b)
        if not mv:
            guess['corner start: the mating move is not legal'] += 1
        return mv, lambda nb: None
    to = sq(line + 2 * inward, R(rk)) if along_file else sq(F(rk), line + 2 * inward)
    if chess.Move(rk, to) not in b.legal_moves:
        guess['corner start: the rook cannot go two lines away'] += 1
        return set(), lambda nb: None

    def second(nb):
        return ('corner wait', along_file)
    return {chess.Move(rk, to).uci()}, second


def corner_wait(b, along_file, guess):
    wk, rk, bk = pieces(b)
    # one square farther from Black along the new line, one inward if the edge prevents it
    if along_file:
        step = 1 if R(rk) > R(bk) else -1
        to = sq(F(rk), R(rk) + step) or sq(F(rk), R(rk) - step)
    else:
        step = 1 if F(rk) > F(bk) else -1
        to = sq(F(rk) + step, R(rk)) or sq(F(rk) - step, R(rk))
    if chess.Move(rk, to) not in b.legal_moves:
        guess['corner start: the waiting move is not legal'] += 1
        return set(), lambda nb: None
    return {chess.Move(rk, to).uci()}, lambda nb: ('corner mate', along_file)


def corner_mate(b, along_file, guess):
    wk, rk, bk = pieces(b)
    to = sq(F(rk), R(bk)) if along_file else sq(F(bk), R(rk))
    if chess.Move(rk, to) not in b.legal_moves:
        guess['corner start: the final check is not legal'] += 1
        return set(), lambda nb: None
    return {chess.Move(rk, to).uci()}, lambda nb: None


def shrinks(b, wk, rk, bk, c):
    """Guarded rook moves to a smaller valid cage with the same corner; only the smallest."""
    best, out = None, set()
    for m in rook_moves(b, rk):
        if not adjacent(m.to_square, wk):
            continue
        n = cage(wk, m.to_square, bk)
        if n is None or n['corner'] != c['corner'] or n['area'] >= c['area']:
            continue
        if best is None or n['area'] < best:
            best, out = n['area'], set()
        if n['area'] == best:
            out.add(m.uci())
    return out


def book(b, state, guess):
    wk, rk, bk = pieces(b)
    again = lambda nb: None
    if state is not None:
        kind = state[0]
        if kind == 'corner wait':
            return corner_wait(b, state[1], guess)
        if kind == 'corner mate':
            return corner_mate(b, state[1], guess)
        if kind == 'owed rook':
            # king and rook share a rank: one square along the file towards Black's rank; share a file: along the rank
            if R(wk) == R(rk):
                to = sq(F(rk), R(rk) + (1 if R(bk) > R(rk) else -1))
            else:
                to = sq(F(rk) + (1 if F(bk) > F(rk) else -1), R(rk))
            if chess.Move(rk, to) not in b.legal_moves:
                guess['two-move shrink: the owed rook step is not legal'] += 1
                return set(), again
            return {chess.Move(rk, to).uci()}, again
        if kind == 'edge mate':
            to = state[1]
            if chess.Move(rk, to) not in b.legal_moves:
                guess['finish: the mating move after the rook wait is not legal'] += 1
                return set(), again
            return {chess.Move(rk, to).uci()}, again

    guarded = adjacent(wk, rk)
    c = cage(wk, rk, bk)

    # Connect and build, job 1: the rook is unguarded
    if not guarded:
        cs = corner_start(b, wk, rk, bk, guess)
        if cs:
            return cs
        beside = [m for m in rook_moves(b, rk) if adjacent(m.to_square, wk)]
        both = {m.uci() for m in beside if cage(wk, m.to_square, bk)}
        if both:
            return both, again
        if beside:
            return {m.uci() for m in beside}, again
        prep = {m.uci() for m in rook_moves(b, rk)
                if not adjacent(m.to_square, bk)
                and (abs(F(m.to_square) - F(wk)) <= 1 or abs(R(m.to_square) - R(wk)) <= 1)}
        if not prep:
            guess['connect: no preparation square'] += 1
        return prep, again

    # job 2: connected, no valid cage
    if c is None:
        cs = corner_start(b, wk, rk, bk, guess)
        if cs:
            return cs
        build = {m.uci() for m in rook_moves(b, rk) if adjacent(m.to_square, wk) and cage(wk, m.to_square, bk)}
        if build:
            return build, again
        if F(wk) == F(rk):
            steps = [sq(F(rk) - 1, R(rk)), sq(F(rk) + 1, R(rk))]
        elif R(wk) == R(rk):
            steps = [sq(F(rk), R(rk) - 1), sq(F(rk), R(rk) + 1)]
        else:
            guess['build: king and rook are diagonal neighbours and no guarded build exists'] += 1
            return set(), again
        out = {chess.Move(rk, t).uci() for t in steps if t is not None and chess.Move(rk, t) in b.legal_moves}
        if not out:
            guess['build: no step off the shared line'] += 1
        return out, again

    sx, sy, cx, cy = c['sx'], c['sy'], c['cx'], c['cy']

    # One line left: build the target cage, then mate
    if c['w'] == 2 or c['h'] == 2:
        rank_cage = c['h'] == 2          # Black walks along an edge rank
        a_sq, b_sq = sq(cx - 2 * sx, cy - sy), sq(cx - sx, cy - 2 * sy)
        rook_lock, king_lock = (a_sq, b_sq) if rank_cage else (b_sq, a_sq)
        if rk == rook_lock and wk == king_lock:
            edge = sq(F(rk), cy) if rank_cage else sq(cx, R(rk))
            if bk == sq(cx, cy):
                return {chess.Move(rk, edge).uci()}, again
            wait = sq(F(rk), R(rk) - sy) if rank_cage else sq(F(rk) - sx, R(rk))
            if wait is None or not adjacent(wait, wk) or chess.Move(rk, wait) not in b.legal_moves:
                guess['finish: no guarded rook wait'] += 1
                return set(), again
            mate_to = sq(F(wait), cy) if rank_cage else sq(cx, R(wait))
            return {chess.Move(rk, wait).uci()}, lambda nb: ('edge mate', mate_to)
        if rk != rook_lock:
            s = shrinks(b, wk, rk, bk, c)
            if s:
                return s, again
        if rk == rook_lock and king_step(b, wk, king_lock):
            return {chess.Move(wk, king_lock).uci()}, again
        # distances from the edge Black walks on
        d_w = abs(R(wk) - cy) if rank_cage else abs(F(wk) - cx)
        facing = (F(wk) == F(bk) and abs(R(wk) - R(bk)) == 2 and R(bk) == cy) if rank_cage else \
                 (R(wk) == R(bk) and abs(F(wk) - F(bk)) == 2 and F(bk) == cx)
        if facing:
            to = sq(F(rk), R(wk)) if rank_cage else sq(F(wk), R(rk))
            m = king_step(b, wk, to)
            if m is None or not adjacent(to, rk):
                guess['target cage: the step back in opposition is not one guarded step'] += 1
                return set(), again
            return {m.uci()}, again
        if d_w == 2:
            if rank_cage:
                to = sq(F(wk) + (1 if F(king_lock) > F(wk) else -1), R(wk)) if F(king_lock) != F(wk) else None
            else:
                to = sq(F(wk), R(wk) + (1 if R(king_lock) > R(wk) else -1)) if R(king_lock) != R(wk) else None
        elif d_w == 1:
            cand = [t for t in ((sq(F(wk) + 1, R(wk) - sy), sq(F(wk) - 1, R(wk) - sy)) if rank_cage
                                else (sq(F(wk) - sx, R(wk) + 1), sq(F(wk) - sx, R(wk) - 1)))
                    if t is not None and adjacent(t, rk)]
            if len(cand) != 1:
                guess['target cage: the diagonal step is not unique'] += 1
                return set(), again
            to = cand[0]
        elif d_w == 0:
            to = sq(F(wk), R(wk) - sy) if rank_cage else sq(F(wk) - sx, R(wk))
        else:
            to = None
        m = king_step(b, wk, to)
        if m is None:
            guess['target cage: no approach step'] += 1
            return set(), again
        if not adjacent(to, rk):
            guess['target cage: the approach step leaves the rook unguarded'] += 1
        return {m.uci()}, again

    # Reduce a valid cage
    s = shrinks(b, wk, rk, bk, c)
    if s:
        return s, again
    targets = [sq(F(rk) + sx, R(rk)), sq(F(rk), R(rk) + sy)]
    onto = [t for t in targets if king_step(b, wk, t)]
    if onto:
        if len(onto) > 1:
            guess['two-move shrink: both targets can be entered'] += 1
        return {chess.Move(wk, t).uci() for t in onto}, lambda nb: ('owed rook',)
    near = [t for t in targets if adjacent(wk, t)]
    if near:
        if not all(adjacent(bk, t) for t in near):
            guess['wait: the target one step away is neither free nor attacked'] += 1
        if F(wk) == F(rk):
            to = sq(F(bk), R(wk))
        elif F(wk) == F(bk):
            to = sq(F(rk), R(wk))
        elif R(wk) == R(rk):
            to = sq(F(wk), R(bk))
        else:
            to = sq(F(wk), R(rk))
        m = king_step(b, wk, to)
        if m is None or not adjacent(to, rk):
            guess['wait: the waiting step is not one legal, guarding king step'] += 1
            return set(), again
        return {m.uci()}, again
    out = set()
    for to in (sq(F(rk), R(wk)), sq(F(wk), R(rk))):
        m = king_step(b, wk, to)
        if m is not None and adjacent(to, rk):
            out.add(m.uci())
    if len(out) != 2:
        guess['approach: not exactly two straight steps'] += 1
    return out, again


if __name__ == '__main__':
    import collections
    g = collections.Counter()

    def play(fen_pos, line):
        wk_, rk_, bk_ = fen_pos.split()
        b = chess.Board(None)
        b.set_piece_at(chess.parse_square(wk_), chess.Piece.from_symbol('K'))
        b.set_piece_at(chess.parse_square(rk_), chess.Piece.from_symbol('R'))
        b.set_piece_at(chess.parse_square(bk_), chess.Piece.from_symbol('k'))
        b.turn = chess.WHITE
        state, bad = None, 0
        toks = line.split()
        for i in range(0, len(toks), 2):
            mine, nxt = book(b, state, g)
            mv = b.parse_san(toks[i])
            if mv.uci() not in mine:
                print('DIFF', b.fen(), toks[i], sorted(mine)); bad += 1
            b.push(mv)
            if i + 1 < len(toks):
                b.push_san(toks[i + 1]); state = nxt(b)
        print('ok' if not bad and b.is_checkmate() else 'DIFF', fen_pos, line[:40], '... mate' if b.is_checkmate() else '')

    # the two lines and the finish I played at the board in the first reading
    play('d4 f3 e6', 'Rd3 Kf5 Re3 Kf4 Kd3 Kg4 Ke4 Kg5 Rf3 Kg4 Ke3 Kg5 Rf4 Kg6 Ke4 Kg5 Ke5 Kg6 Rf5 Kg7 Rf6 Kh7 Ke6 Kg7 Ke7 Kg8 Rf7 Kh8 Kf6 Kg8 Kg6 Kh8 Rf8#')
    play('d4 f3 e6', 'Rd3 Kf5 Re3 Kf4 Kd3 Kf5 Re4 Kg5 Kd4 Kf5 Kd5 Kf6 Re5 Kf7 Re6 Kg7 Kd6 Kf7 Kd7 Kg7 Ke7 Kh7 Rf6 Kg7 Ke6 Kh7 Kf7 Kh8 Rg6 Kh7 Rf6 Kh8 Rh6#')
    play('f3 g4 h3', 'Kf4 Kh2 Rg3 Kh1 Kf3 Kh2 Kf2 Kh1 Rh3#')
    play('c3 b4 a3', 'Kc4 Ka2 Rb3 Ka1 Kc3 Ka2 Kc2 Ka1 Ra3#')
    # the book's teaching game
    play('d5 f6 e3', 'Rd6 Kd2 Rc6 Ke2 Rc4 Kd3 Kc5 Kd2 Kd4 Kd1 Rc3 Kd2 Kc4 Ke2 Rd3 Kf1 Kd4 Ke2 Ke4 Ke1 Ke3 Kf1 Rd2 Ke1 Kd3 Kf1 Re2 Kg1 Ke3 Kh1 Rf2 Kg1 Kf3 Kh1 Kg3 Kg1 Rf3 Kh1 Rf1#')
    print('open cases met:', dict(g) or 'none')
