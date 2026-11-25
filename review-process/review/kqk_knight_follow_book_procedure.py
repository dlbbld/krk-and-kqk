#!/usr/bin/env python3
"""The Knight Follow method as a reader takes it from the method book alone.

Written from the book's HTML at 22b86bd7 during the first reading, before the
formal instructions, the program, its output or earlier reviews were opened.
Every place where the book gave no answer is marked GUESS and counted, so the
later comparison can show whether a guess mattered.

The stage is the only thing carried from move to move:
    'build'   no valid cage yet
    'shrink'  a valid cage stands and the one shrink has not been considered
    'follow'  Knight Follow
    'finish'  the queen holds a lock; the king walks to its support square
"""
import chess

CORNERS = {'a1': chess.A1, 'a8': chess.A8, 'h1': chess.H1, 'h8': chess.H8}
# corner, queen lock, king support, mating square: the book's finishing table
TABLE = [('a8', 'd7', 'b6', 'b7'), ('a8', 'b5', 'c7', 'b7'), ('h8', 'e7', 'g6', 'g7'), ('h8', 'g5', 'f7', 'g7'),
         ('a1', 'd2', 'b3', 'b2'), ('a1', 'b4', 'c2', 'b2'), ('h1', 'e2', 'g3', 'g2'), ('h1', 'g4', 'f2', 'g2')]
LOCK = {chess.parse_square(l): (CORNERS[c], chess.parse_square(s), chess.parse_square(m)) for c, l, s, m in TABLE}
F, R = chess.square_file, chess.square_rank


def pieces(b):
    return b.king(chess.WHITE), next(iter(b.pieces(chess.QUEEN, chess.WHITE))), b.king(chess.BLACK)


def corner_of(q, bk):
    """The board corner seen from the queen towards Black's king, or None on her rank or file."""
    if F(bk) == F(q) or R(bk) == R(q):
        return None
    return chess.square(7 if F(bk) > F(q) else 0, 7 if R(bk) > R(q) else 0)


def rect(q, corner):
    fs = range(min(F(q), F(corner)), max(F(q), F(corner)) + 1)
    rs = range(min(R(q), R(corner)), max(R(q), R(corner)) + 1)
    return fs, rs


def inside(sq, q, corner):
    fs, rs = rect(q, corner)
    return F(sq) in fs and R(sq) in rs


def size(q, corner):
    fs, rs = rect(q, corner)
    return len(fs) * len(rs)


def valid(wk, q, bk):
    """Black inside and off the queen's lines, our king outside walls included, not the six-square shape."""
    c = corner_of(q, bk)
    if c is None or inside(wk, q, c):
        return False
    fs, rs = rect(q, c)
    return {len(fs), len(rs)} != {2, 3}


def knight(a, b):
    return {abs(F(a) - F(b)), abs(R(a) - R(b))} == {1, 2}


def safe(sq, wk, bk):
    return chess.square_distance(sq, wk) == 1 or chess.square_distance(sq, bk) > 1


def target(wk, q, bk):
    return valid(wk, q, bk) and q in LOCK and LOCK[q][0] == corner_of(q, bk)


def queen_moves(b):
    q = pieces(b)[1]
    return [m for m in b.legal_moves if m.from_square == q]


def after(b, m):
    c = b.copy(stack=False)
    c.push(m)
    return pieces(c)


def start_stage(b):
    return 'shrink' if valid(*pieces(b)) else 'build'


def book(b, stage, guess):
    """-> (set of uci moves the book permits, stage after the move and Black's reply as a function of the reply position).

    `guess` is a Counter; every place the book left open adds to it.
    The returned stage function takes the board after Black's reply.
    """
    wk, q, bk = pieces(b)
    if stage == 'build':
        if valid(wk, q, bk):                       # Black's reply completed the cage
            return book(b, 'shrink', guess)
        direct = [m for m in queen_moves(b) if safe(m.to_square, wk, bk) and valid(*after(b, m))]
        if direct:
            return {m.uci() for m in direct}, lambda nb: 'shrink'
        free = [l for l in ('f0', 'f7', 'r0', 'r7') if all((F(k) if l[0] == 'f' else R(k)) != int(l[1]) for k in (wk, bk))]
        on = lambda sq: any((F(sq) if l[0] == 'f' else R(sq)) == int(l[1]) for l in free)
        far = lambda sq: chess.square_distance(sq, bk) > 1
        if q not in CORNERS.values() and not on(q):
            moves = [m for m in queen_moves(b) if on(m.to_square) and far(m.to_square)]
            if not moves:
                guess['build: no unattacked square on a king-free edge line'] += 1
        else:
            moves = [m for m in queen_moves(b) if m.to_square in CORNERS.values() and far(m.to_square)]
            if not moves:
                guess['build: no free corner to go to'] += 1
        return {m.uci() for m in moves}, lambda nb: 'shrink' if valid(*pieces(nb)) else 'build'

    if stage == 'shrink':
        c, now = corner_of(q, bk), size(q, corner_of(q, bk))
        cuts = {}
        for m in queen_moves(b):
            nwk, nq, nbk = after(b, m)
            if safe(nq, wk, bk) and valid(nwk, nq, nbk) and corner_of(nq, nbk) == c and size(nq, c) < now:
                cuts[m.uci()] = size(nq, c)
        if cuts:
            best = min(cuts.values())
            return {u for u, s in cuts.items() if s == best}, lambda nb: 'finish' if target(*pieces(nb)) else 'follow'
        return book(b, 'finish' if target(wk, q, bk) else 'follow', guess)

    if stage == 'follow':
        if bk in CORNERS.values():
            locks = [m for m in queen_moves(b) if m.to_square in LOCK and LOCK[m.to_square][0] == bk]
            if len(locks) != 1:
                guess['corner entry: %d locks reachable' % len(locks)] += 1
            if locks:
                if any(not valid(*after(b, m)) for m in locks):
                    guess['corner entry: the lock does not leave a valid cage'] += 1
                return {m.uci() for m in locks}, lambda nb: 'finish'
        elif knight(q, bk) and (F(q) in (0, 7) or R(q) in (0, 7)):
            turns = []
            if F(q) in (0, 7):
                turns += [m for m in queen_moves(b) if R(m.to_square) == R(q) and knight(m.to_square, bk)]
            if R(q) in (0, 7):
                turns += [m for m in queen_moves(b) if F(m.to_square) == F(q) and knight(m.to_square, bk)]
            if q in CORNERS.values():
                guess['inversion: the queen stands in a corner, two edges'] += 1
            if turns:
                if any(not valid(*after(b, m)) for m in turns):
                    guess['inversion: the turned cage is not valid'] += 1
                return {m.uci() for m in turns}, lambda nb: 'follow'
            guess['inversion: no straight move to knight distance'] += 1
        c = corner_of(q, bk)
        if c is None:
            guess['follow: Black on the queen line, no cage corner'] += 1
            return set(), lambda nb: 'follow'
        keep = []
        for m in queen_moves(b):
            nwk, nq, nbk = after(b, m)
            if knight(nq, bk) and valid(nwk, nq, nbk) and corner_of(nq, nbk) == c:
                keep.append(m)
        if keep:
            def nxt(nb, _b=b):
                nwk, nq, nbk = pieces(nb)
                # the lock is judged on the queen's square after her move; Black's reply stays inside
                return 'finish' if nq in LOCK and LOCK[nq][0] == corner_of(nq, nbk) and valid(nwk, nq, nbk) else 'follow'
            return {m.uci() for m in keep}, nxt
        if not valid(wk, q, bk):
            guess['king wait: the cage on the board is not valid'] += 1
        waits = [m for m in b.legal_moves if m.from_square == wk and not inside(m.to_square, q, c)]
        if not waits:
            guess['king wait: no square outside the cage'] += 1
        return {m.uci() for m in waits}, lambda nb: 'follow'

    if stage == 'finish':
        if q not in LOCK:
            guess['finish: the queen is not on a lock'] += 1
            return set(), lambda nb: 'finish'
        c, support, mate = LOCK[q]
        if wk == support:
            return {chess.Move(q, mate).uci()}, lambda nb: 'finish'
        df = (F(support) > F(wk)) - (F(support) < F(wk))
        dr = (R(support) > R(wk)) - (R(support) < R(wk))
        step = lambda f, r: chess.square(F(wk) + f, R(wk) + r)
        if df == 0 or dr == 0:
            want = [step(df, dr)]
        elif not inside(step(df, dr), q, c):
            want = [step(df, dr)]
        else:
            want = [s for s in (step(df, 0), step(0, dr)) if not inside(s, q, c)]
            if len(want) != 1:
                guess['finish: %d straight steps around the wall' % len(want)] += 1
        legal = {m.to_square for m in b.legal_moves if m.from_square == wk}
        if any(s not in legal or inside(s, q, c) for s in want):
            guess['finish: the prescribed king step is illegal or enters the cage'] += 1
        return {chess.Move(wk, s).uci() for s in want if s in legal}, lambda nb: 'finish'
    raise ValueError(stage)


if __name__ == '__main__':
    # The book's own boards and the lines of the first reading, as a self-test of the reading.
    import collections
    g = collections.Counter()

    def pos(wk, q, bk):
        b = chess.Board(None)
        b.set_piece_at(chess.parse_square(wk), chess.Piece.from_symbol('K'))
        b.set_piece_at(chess.parse_square(q), chess.Piece.from_symbol('Q'))
        b.set_piece_at(chess.parse_square(bk), chess.Piece.from_symbol('k'))
        return b

    boards = [  # (pieces, stage, moves the book shows)
        ('e6 e2 f8', 'build', 'e2a2 e2a6 e2d1 e2e1 e2f1 e2h2 e2h5'), ('e6 e1 e8', 'build', 'e1a1 e1h1'),
        ('e6 a1 d8', 'build', 'a1a7 a1g7'), ('a1 b1 d4', 'shrink', 'b1b3 b1c2'), ('b6 d7 a8', 'shrink', 'd7b7'),
        ('d2 c4 a7', 'follow', 'c4b5 c4c6'), ('a1 b2 d1', 'follow', 'b2c3'), ('d2 a4 b6', 'follow', 'a4c4'),
        ('c4 d1 f2', 'follow', 'd1d3'), ('e5 c4 a1', 'follow', 'c4b4'), ('c2 b3 d4', 'follow', 'c2b1 c2b2 c2c1 c2d1 c2d2'),
        ('d2 b3 c5', 'follow', 'b3a4'), ('e8 d7 a8', 'finish', 'e8e7'), ('b6 d7 a8', 'finish', 'd7b7'),
        ('c2 b2 e3', 'build', 'b2a1 b2a2 b2a3 b2b1 b2b8 b2c1 b2h8'), ('c2 a2 d4', 'build', 'a2a3 a2b3'),
        ('c2 a3 c4', 'shrink', 'a3b3'), ('d2 c6 b8', 'follow', 'c6d7'), ('d2 d7 a8', 'finish', 'd2c3'),
        ('c3 d7 b8', 'finish', 'c3b4'), ('b4 d7 a8', 'finish', 'b4b5'), ('b5 d7 b8', 'finish', 'b5b6'),
        ('d1 f2 d3', 'follow', 'd1c1 d1e1'), ('a1 c4 a7', 'follow', 'c4b5 c4c6'), ('c2 b4 a2', 'finish', 'b4b2'),
        ('a1 h3 c2', 'build', 'h3h1 h3h8'),
        ('e1 d2 a1', 'finish', 'e1e2'),       # the review notes' third task, not a book board
    ]
    bad = 0
    for p, stage, shown in boards:
        got, _ = book(pos(*p.split()), stage, g)
        ok = got == set(shown.split())
        bad += not ok
        print(('ok    ' if ok else 'DIFF  ') + '%s %s: book shows %s; my reading gives %s' % (p, stage, shown, ' '.join(sorted(got))))

    def play(start, line):
        b = pos(*start.split())
        b.turn = chess.WHITE
        stage, out = start_stage(b), []
        san = line.split()
        for i in range(0, len(san), 2):
            allowed, nxt = book(b, stage, g)
            m = b.parse_san(san[i])
            out.append('%s[%s%s]' % (san[i], stage, '' if m.uci() in allowed else ' NOT PERMITTED'))
            b.push(m)
            if b.is_checkmate():
                out.append('mate')
                break
            b.push_san(san[i + 1])
            stage = nxt(b)
        return ' '.join(out)

    print(play('c7 b7 e6', 'Qb1 Kd5 Qb6 Ke4 Qd6 Kf5 Qe7 Kg4 Qf6 Kh3 Qf4 Kg2 Qe3 Kh1 Qe2 Kg1 Kd6 Kh1 Ke5 Kg1 Kf4 Kh1 Kg3 Kg1 Qg2'))
    print(play('c7 b7 e6', 'Qb1 Kd5 Qb6 Ke4 Qd6 Kf5 Qe7 Kg4 Qf6 Kh3 Qf4 Kg2 Qe3 Kf1 Qd2 Kg1 Qe2 Kh1 Kd6 Kg1 Ke5 Kh1 Kf4 Kg1 Kg3 Kh1 Qg2'))
    print(play('e1 d2 a1', 'Ke2 Kb1 Kd3 Ka1 Kc3 Kb1 Kb3 Ka1 Qb2') + '   (started in the finish by the task)')
    print(play('c2 b2 e3', 'Qa2 Kd4 Qa3 Kc4 Qb3 Kd4 Kd2 Kc5 Qa4 Kb6 Qc4 Ka7 Qc6 Kb8 Qd7 Ka8 Kc3 Kb8 Kb4 Ka8 Kb5 Kb8 Kb6 Ka8 Qb7'))
    print('differences on the book boards:', bad, '  guesses met:', dict(g))
