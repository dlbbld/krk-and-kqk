"""KRK half-board selector -- main reading (first stage, independent implementation).

Interface: start_memory(board), decide(board, memory), after_reply(board, token)
as described in selector-interface.md. python-chess supplies only legality,
check detection and square geometry; it never chooses moves.

Usage (prints the permitted moves for one position and memory):
    python selector.py "<FEN>"                  # memory = start_memory(board)
    python selector.py "<FEN>" "('P2', 'R')"    # explicit memory (Python literal)

Memory values (all hashable tuples):
    ('start',)            before White's first move: phases are checked from phase zero
    ('P0', rule, step)    inside the phase-zero manoeuvre of rule 0.1 / 0.2, next step
    ('P1',)               in phase one, resume checking at 1.1 (entry not rechecked)
    ('P2', None)          phase two reached, playing direction not yet selected
    ('P2', 'R'|'F')       phase two, direction kept; resume checking at 2.R1 / 2.F1
    ('TRAP', 'R'|'F', n)  inside the trap-mate manoeuvre of 2.R5 / 2.F5, next step n
    ('END', rule, step)   the text said the previous White move was mate, but Black
                          replied; the instructions give no continuation (gap)

Reading choices that are NOT forced by the text (see reading.md):
  * "Start with the first phase" is read as phase zero (the first phase listed).
  * A rule "supplies a candidate" only with legal moves.  When a rule's condition
    holds but its wording yields no legal move, the text's selection procedure
    ("use the first one that supplies a candidate") passes to the next rule; this
    file then adds a NOTE that the stated guarantee was broken.  With
    STRICT_GUARANTEE = True the selector instead stops with no move and a note.
  * 2.R6 / 2.F6 when the king approach square is undefined (Black's king not on
    the line next to the rook's line): main reading = the rule supplies no
    candidate, checking continues at 2.R7 / 2.F7, and a NOTE is attached.
    With APPROACH_UNDEFINED_IS_GAP = True it returns an instruction-gap result.
  * 2.R4 / 2.F4 / 2.R5 / 2.F5 "move the rook onto Black's king's rank/file to
    check": moves onto that line that do not give check are not returned (a note
    is added if any exist).
  * Trap-mate steps are labelled rule '2.R5' / '2.F5' with step 1 / 2; the
    checking move of 2.R5 / 2.F5 itself has step None.
"""

import ast
import sys
from pprint import pprint

import chess

STRICT_GUARANTEE = False
APPROACH_UNDEFINED_IS_GAP = False


# ----------------------------------------------------------------- geometry

def _fr(sq):
    return chess.square_file(sq), chess.square_rank(sq)


def _adj(a, b):
    """Next to each other, including diagonally (Chebyshev distance 1)."""
    return a != b and chess.square_distance(a, b) == 1


def _line(sq, d):
    """Coordinate of the rook's line: rank in rank play, file in file play."""
    return chess.square_rank(sq) if d == 'R' else chess.square_file(sq)


def _cross(sq, d):
    """The other coordinate: file in rank play, rank in file play."""
    return chess.square_file(sq) if d == 'R' else chess.square_rank(sq)


def _mk(line, cross, d):
    if not (0 <= line <= 7 and 0 <= cross <= 7):
        return None
    return chess.square(cross, line) if d == 'R' else chess.square(line, cross)


def _sign(x):
    return (x > 0) - (x < 0)


def _on_edge(sq):
    f, r = _fr(sq)
    return f in (0, 7) or r in (0, 7)


def _corner(sq):
    f, r = _fr(sq)
    return f in (0, 7) and r in (0, 7)


def _opposition(a, b):
    """The kings share a rank or file with one square between them."""
    fa, ra = _fr(a)
    fb, rb = _fr(b)
    return (fa == fb and abs(ra - rb) == 2) or (ra == rb and abs(fa - fb) == 2)


def _depth(d, wk, bk, rook_sq):
    """Depth of the rank cage (d='R') or file cage (d='F') with the rook on
    rook_sq, or None if that half cage does not exist."""
    lr, lb, lw = _line(rook_sq, d), _line(bk, d), _line(wk, d)
    if (lb - lr) * (lw - lr) < 0:          # kings on opposite sides of the rook's line
        return 8 - lr if lb > lr else lr + 1
    return None


def _toward(frm, target):
    """'Moving our king towards a square': along a shared rank or file,
    otherwise diagonally reducing both coordinate differences."""
    f, r = _fr(frm)
    tf, tr = _fr(target)
    if f == tf:
        return chess.square(f, r + _sign(tr - r))
    if r == tr:
        return chess.square(f + _sign(tf - f), r)
    return chess.square(f + _sign(tf - f), r + _sign(tr - r))


def _pieces(board):
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    return wk, bk, (rooks[0] if len(rooks) == 1 else None)


def _moves_from(board, sq):
    return [m for m in board.legal_moves if m.from_square == sq]


def _entries(moves, rule, step, one_move, expect, token, notes):
    """Build interface entries; expect may be a function of the move."""
    out = []
    for m in moves:
        e = expect(m) if callable(expect) else expect
        t = token(m) if callable(token) else token
        out.append({'move': m.uci(), 'rule': rule, 'step': step,
                    'one_move': one_move, 'expect': e, 'token': t})
    if one_move and len(out) > 1:
        notes.append('%s%s is marked (*) but its wording allows %d moves: %s'
                     % (rule, '' if step is None else ' step %d' % step,
                        len(out), ', '.join(x['move'] for x in out)))
    return out


def _no_move(rule, why, notes):
    """A rule whose condition holds supplied no legal move.  Returns a result to
    stop with (strict) or None to continue with the next rule (main reading)."""
    msg = ('%s: condition holds but the wording supplies no legal move (%s); '
           'the stated guarantee "a rule whose condition holds supplies at least '
           'one move" is not met' % (rule, why))
    if STRICT_GUARANTEE:
        notes.append(msg)
        return {'options': [], 'notes': list(notes)}
    notes.append(msg + '; checking continues with the next rule')
    return None


# ------------------------------------------------------------- phase zero

def _phase_zero_rule(board):
    """Entry condition of phase zero; returns '0.1', '0.2' or None."""
    wk, bk, rk = _pieces(board)
    if rk is None or not _corner(bk) or not _opposition(wk, bk):
        return None
    fb, rb = _fr(bk)
    fw, rw = _fr(wk)
    frk, rrk = _fr(rk)
    if fw == fb and abs(frk - fb) == 1:
        return '0.1'
    if rw == rb and abs(rrk - rb) == 1:
        return '0.2'
    return None


def _phase_zero_step(board, rule, step, notes):
    # 0.1: kings share a file -> the shared coordinate ("line") is the file (d='F').
    # 0.2: kings share a rank -> the shared coordinate is the rank (d='R').
    d = 'F' if rule == '0.1' else 'R'
    wk, bk, rk = _pieces(board)
    rms = _moves_from(board, rk)
    token = ('P0', rule, step)
    if step == 1:
        kl = _line(bk, d)
        target = 2 if kl == 0 else 5 if kl == 7 else None
        if target is None:
            return {'gap': rule, 'reason': 'step 1: kings are not on the named '
                    'edge line, so no target file/rank is given'}
        moves = [m for m in rms if _line(m.to_square, d) == target
                 and _line(rk, d) != target]
        expect = 'reply'
    elif step == 2:
        rc, bc = _cross(rk, d), _cross(bk, d)
        if rc == bc:
            return {'gap': rule, 'reason': 'step 2: rook is on Black king\'s '
                    'rank/file, so "farther from Black\'s king\'s rank/file" is undefined'}
        s = 1 if rc > bc else -1
        dest = rc + s
        if not 0 <= dest <= 7:
            dest = rc - s
        sq = _mk(_line(rk, d), dest, d)
        moves = [m for m in rms if m.to_square == sq]
        expect = 'reply'
    else:
        moves = [m for m in rms if _cross(m.to_square, d) == _cross(bk, d)]
        expect = 'mate'
    if not moves:
        notes.append('%s step %d (marked *) supplies no legal move' % (rule, step))
        return {'options': [], 'notes': list(notes)}
    return _entries(moves, rule, step, True, expect, token, notes)


# -------------------------------------------------------------- phase one

def _phase_one(board, notes):
    wk, bk, rk = _pieces(board)
    rms = _moves_from(board, rk)

    # 1.1 Half cage now
    rank_c, file_c = [], []
    for m in rms:
        t = m.to_square
        if _adj(bk, t) and not _adj(wk, t):
            continue                    # attacked by Black's king and not guarded
        rd = _depth('R', wk, bk, t)
        fd = _depth('F', wk, bk, t)
        if rd is not None:
            rank_c.append((rd, m))
        if fd is not None:
            file_c.append((fd, m))
    chosen = []
    for group in (rank_c, file_c):
        if group:
            mn = min(x for x, _ in group)
            for x, m in group:
                if x == mn and m not in chosen:
                    chosen.append(m)
    if chosen:
        return _entries(chosen, '1.1', None, False, 'reply', ('P1', '1.1'), notes)

    # 1.2 Reach the edge
    if not _on_edge(rk):
        moves = [m for m in rms if _on_edge(m.to_square) and not _adj(bk, m.to_square)]
        if moves:
            return _entries(moves, '1.2', None, False, 'reply', ('P1', '1.2'), notes)
        r = _no_move('1.2', 'no reachable edge square free of Black king attack', notes)
        if r is not None:
            return r

    # 1.3 Go to a corner
    if not _corner(rk):
        moves = [m for m in rms if _corner(m.to_square) and not _adj(bk, m.to_square)]
        if moves:
            return _entries(moves, '1.3', None, False, 'reply', ('P1', '1.3'), notes)
        r = _no_move('1.3', 'no reachable corner free of Black king attack', notes)
        if r is not None:
            return r

    # 1.4 Go to another corner (unconditional)
    moves = [m for m in rms if _corner(m.to_square) and m.to_square != rk
             and not _adj(bk, m.to_square)]
    if moves:
        return _entries(moves, '1.4', None, False, 'reply', ('P1', '1.4'), notes)
    notes.append('1.4 (last rule of phase one) supplies no legal move; '
                 'no rule of phase one supplied a candidate')
    return {'options': [], 'notes': list(notes)}


# -------------------------------------------------------------- phase two

def _phase_two_dir(board, d, notes):
    wk, bk, rk = _pieces(board)
    name = 'rank' if d == 'R' else 'file'

    def R(n):
        return '2.%s%d' % (d, n)

    def tok(n, expect='reply'):
        return ('P2', d, R(n), expect)

    cur = _depth(d, wk, bk, rk)
    if cur is None:
        return {'gap': R(1), 'reason': '%s play is selected but no %s cage exists; '
                '"the %s cage" in %s has no referent and no rule covers this'
                % (name, name, name, R(1))}
    rms = _moves_from(board, rk)
    lw, lr, lb = _line(wk, d), _line(rk, d), _line(bk, d)
    cb = _cross(bk, d)
    far = 7 if cb <= 3 else 0          # edge file (rank play) / edge rank (file play)
                                       # farthest from Black king's file / rank

    # 1 Tighten the cage
    c = []
    for m in rms:
        t = m.to_square
        if _adj(bk, t):
            continue
        nd = _depth(d, wk, bk, t)
        if nd is not None and nd < cur:
            c.append((nd, m))
    if c:
        mn = min(x for x, _ in c)
        return _entries([m for x, m in c if x == mn], R(1), None, True, 'reply', tok(1), notes)

    def to_far_edge():
        return [m for m in rms if _cross(m.to_square, d) == far and _cross(rk, d) != far]

    # 2 Tightening square attacked
    if abs(lb - lr) == 2 and abs(cb - _cross(rk, d)) == 1:
        moves = to_far_edge()
        if moves:
            return _entries(moves, R(2), None, True, 'reply', tok(2), notes)
        r = _no_move(R(2), 'rook cannot move to the farthest edge %s'
                     % ('file' if d == 'R' else 'rank'), notes)
        if r is not None:
            return r

    # 3 Evade rook
    if _adj(bk, rk):
        moves = to_far_edge()
        if moves:
            return _entries(moves, R(3), None, True, 'reply', tok(3), notes)
        r = _no_move(R(3), 'rook cannot move to the farthest edge %s'
                     % ('file' if d == 'R' else 'rank'), notes)
        if r is not None:
            return r

    def checks_on_bk_line(rule):
        on = [m for m in rms if _line(m.to_square, d) == lb]
        chk = [m for m in on if board.gives_check(m)]
        if len(chk) < len(on):
            notes.append('%s: rook moves onto Black king\'s %s that do not check '
                         'were not returned: %s' % (rule, name, ', '.join(
                             m.uci() for m in on if m not in chk)))
        return chk

    # 4 Check in king opposition
    if _opposition(wk, bk):
        moves = checks_on_bk_line(R(4))
        if moves:
            return _entries(moves, R(4), None, True,
                            lambda m: 'mate' if _line(m.to_square, d) in (0, 7) else 'reply',
                            lambda m: tok(4, 'mate' if _line(m.to_square, d) in (0, 7) else 'reply'),
                            notes)
        r = _no_move(R(4), 'no checking rook move onto Black king\'s %s' % name, notes)
        if r is not None:
            return r

    # 5 Check with mate trap
    cw = _cross(wk, d)
    if (abs(lw - lr) == 1 and abs(lb - lr) == 1 and lw != lb and lb not in (0, 7)
            and ((cw == 2 and cb in (0, 1)) or (cw == 5 and cb in (6, 7)))):
        moves = checks_on_bk_line(R(5))
        if moves:
            return _entries(moves, R(5), None, True, 'reply', tok(5), notes)
        r = _no_move(R(5), 'no checking rook move onto Black king\'s %s' % name, notes)
        if r is not None:
            return r

    # 6 King approach
    if abs(lb - lr) == 1:
        target = _mk(2 * lr - lb, cb + 1 if cb <= 3 else cb - 1, d)
        if target is None:
            return {'gap': R(6), 'reason': 'king approach square falls off the board'}
        if wk != target:
            step_sq = _toward(wk, target)
            moves = [m for m in _moves_from(board, wk) if m.to_square == step_sq]
            if moves:
                return _entries(moves, R(6), None, True, 'reply', tok(6), notes)
            r = _no_move(R(6), 'king step %s towards approach square %s is illegal'
                         % (chess.square_name(step_sq), chess.square_name(target)), notes)
            if r is not None:
                return r
    else:
        why = ('king approach square undefined: Black\'s king is not on a %s '
               'immediately next to the rook\'s %s' % (name, name))
        if APPROACH_UNDEFINED_IS_GAP:
            return {'gap': R(6), 'reason': why}
        notes.append('%s: %s; read as supplying no candidate (checking continues at %s)'
                     % (R(6), why, R(7)))

    # 7 Rook waiting move (unconditional)
    if _cross(rk, d) != far:
        moves = to_far_edge()
    else:
        inward = _mk(lr, 1 if far == 0 else 6, d)
        moves = [m for m in rms if m.to_square == inward]
    if moves:
        return _entries(moves, R(7), None, True, 'reply', tok(7), notes)
    notes.append('%s (last rule, marked *) supplies no legal move; no rule of phase '
                 'two supplied a candidate' % R(7))
    return {'options': [], 'notes': list(notes)}


def _phase_two(board, direction, notes):
    if direction is not None:
        return _phase_two_dir(board, direction, notes)
    wk, bk, rk = _pieces(board)
    rd = _depth('R', wk, bk, rk)
    fd = _depth('F', wk, bk, rk)
    if rd is not None and fd is None:
        dirs = ['R']
    elif fd is not None and rd is None:
        dirs = ['F']
    elif rd is not None and fd is not None:
        dirs = ['R', 'F']              # "choose either direction": both are permitted
    else:
        return {'gap': '2 (Select rank or file)', 'reason': 'no half cage exists, '
                'but the selection text assumes that one or both exist'}
    out = []
    for d in dirs:
        res = _phase_two_dir(board, d, notes)
        if isinstance(res, dict):
            if 'gap' in res:
                return res
            out.extend(res.get('options', []))
        else:
            out.extend(res)
    return out


def _trap_step(board, d, step, notes):
    wk, bk, rk = _pieces(board)
    rule = '2.%s5' % d
    rms = _moves_from(board, rk)
    if step == 1:
        far = 7 if _cross(bk, d) <= 3 else 0
        if _cross(rk, d) != far:
            moves = [m for m in rms if _cross(m.to_square, d) == far]
        else:
            inward = _mk(_line(rk, d), 1 if far == 0 else 6, d)
            moves = [m for m in rms if m.to_square == inward]
        expect = 'reply'
    else:
        moves = [m for m in rms if _cross(m.to_square, d) == _cross(bk, d)]
        expect = 'mate'
    if not moves:
        notes.append('trap mate (%s) step %d (marked *) supplies no legal move' % (rule, step))
        return {'options': [], 'notes': list(notes)}
    return _entries(moves, rule, step, True, expect, ('TRAP', d, step), notes)


# -------------------------------------------------------------- interface

def start_memory(board):
    return ('start',)


def _decide(board, memory, notes):
    wk, bk, rk = _pieces(board)
    if rk is None:
        return {'gap': '-', 'reason': 'no single White rook on the board'}
    kind = memory[0]
    if kind == 'start':
        rule = _phase_zero_rule(board)
        if rule is not None:
            return _phase_zero_step(board, rule, 1, notes)
        if _depth('R', wk, bk, rk) is None and _depth('F', wk, bk, rk) is None:
            return _phase_one(board, notes)
        return _phase_two(board, None, notes)
    if kind == 'P0':
        return _phase_zero_step(board, memory[1], memory[2], notes)
    if kind == 'P1':
        return _phase_one(board, notes)
    if kind == 'P2':
        return _phase_two(board, memory[1], notes)
    if kind == 'TRAP':
        return _trap_step(board, memory[1], memory[2], notes)
    if kind == 'END':
        return {'gap': memory[1], 'reason': 'the instructions state that the previous '
                'White move (%s%s) is mate, but Black replied; no continuation is given'
                % (memory[1], '' if memory[2] is None else ' step %s' % memory[2])}
    return {'gap': '-', 'reason': 'unknown memory %r' % (memory,)}


def decide(board, memory):
    notes = []
    res = _decide(board, memory, notes)
    if isinstance(res, dict):
        if 'gap' in res and notes:
            res = dict(res)
            res['reason'] = res['reason'] + ' | notes: ' + ' ; '.join(notes)
        return res
    if notes:
        return {'options': res, 'notes': notes}
    return res


def after_reply(board, token):
    kind = token[0]
    if kind == 'P0':
        _, rule, step = token
        return ('P0', rule, step + 1) if step < 3 else ('END', rule, step)
    if kind == 'P1':
        # 1.1: "Then after any Black move, proceed to phase two."
        # 1.2-1.4: "continue with 1.1" (phase one, no entry recheck).
        return ('P2', None) if token[1] == '1.1' else ('P1',)
    if kind == 'P2':
        _, d, rule, expect = token
        if rule.endswith('5'):
            wk, bk, rk = _pieces(board)
            if rk is not None and _depth(d, wk, bk, rk) is not None:
                return ('P2', d)            # "if we still have a rank/file cage, continue with 2.x1"
            return ('TRAP', d, 1)           # "Otherwise perform the trap mate"
        if expect == 'mate':
            return ('END', rule, None)      # stated mate, yet Black replied
        return ('P2', d)
    if kind == 'TRAP':
        _, d, step = token
        return ('TRAP', d, 2) if step == 1 else ('END', '2.%s5' % d, 2)
    return ('END', '-', None)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    b = chess.Board(sys.argv[1])
    mem = ast.literal_eval(sys.argv[2]) if len(sys.argv) > 2 else start_memory(b)
    print('memory:', mem)
    pprint(decide(b, mem))
