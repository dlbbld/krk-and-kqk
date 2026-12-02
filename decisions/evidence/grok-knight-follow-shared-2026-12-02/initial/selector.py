"""KQK knight follow: White's permitted moves from the playing instructions.

The chess library supplies legal moves only. It does not choose among them
and it does not add a safety filter the instructions do not state.

Memory is a tuple ('phase', n) or ('rule', 'X.Y'):
  ('phase', n)  enter phase n and walk forward, checking each entry condition
  ('rule', r)   resume at rule r and do not recheck the phase entry condition

A rule that names a square or a cage which cannot be identified returns
{'gap': rule, 'reason': ...}. A rule that simply yields no legal candidate
does not supply a move; the next rule is checked, as the instructions say.
If a starred rule's own condition holds and it supplies none or several,
that fact is returned in 'notes' with the moves later rules actually supply.
"""

import ast
import chess

# Table in "Finishing squares and cages". Mating square is the square
# diagonally next to the corner; support mating square is two diagonal steps.
CORNER_TABLE = {
    chess.A8: {'locks': (chess.D7, chess.B5), 'support': chess.C6, 'mating': chess.B7},
    chess.H8: {'locks': (chess.E7, chess.G5), 'support': chess.F6, 'mating': chess.G7},
    chess.A1: {'locks': (chess.D2, chess.B4), 'support': chess.C3, 'mating': chess.B2},
    chess.H1: {'locks': (chess.E2, chess.G4), 'support': chess.F3, 'mating': chess.G2},
}

CORNERS = tuple(CORNER_TABLE)
PHASE_RULES = {
    0: ('0.1',),
    1: ('1.1', '1.2', '1.3', '1.4'),
    2: ('2.1', '2.2'),
    3: ('3.1', '3.2', '3.3', '3.4', '3.5'),
    4: ('4.1', '4.2', '4.3', '4.4'),
}
STARRED = {'0.1', '3.1', '3.2', '3.3', '4.1', '4.2', '4.3', '4.4'}


def start_memory(board):
    """What you remember before White's first move.

    The instructions say to start with phase zero. The board is not stored;
    every later check reads the position it is given.
    """
    return ('phase', 0)


def decide(board, memory):
    """Every White move the instructions permit in this position with this memory."""
    if not (isinstance(memory, tuple) and len(memory) == 2):
        return {'gap': '0.1', 'reason': 'Memory is not a phase or a rule: %r.' % (memory,)}
    kind, arg = memory
    if kind == 'phase':
        if not isinstance(arg, int) or arg not in PHASE_RULES:
            return {'gap': '0.1', 'reason': 'Unknown phase %r.' % (arg,)}
        return _from_phase(board, arg)
    if kind == 'rule':
        if arg not in STARRED and arg not in {r for rs in PHASE_RULES.values() for r in rs}:
            return {'gap': '0.1', 'reason': 'Unknown rule %r.' % (arg,)}
        return _from_rule(board, arg)
    return {'gap': '0.1', 'reason': 'Memory kind %r is neither phase nor rule.' % (kind,)}


def after_reply(board, token):
    """What you remember once Black has replied.

    `board` is the position after the reply. Continuations that depend on
    that position are resolved here; continuations fixed by White's move
    are already stored in the token.
    """
    if token == ('after', '1.2'):
        # "proceed to phase two if there is a valid quarter cage.
        # Otherwise, continue with 1.1."
        if quarter_cage_corner(board) is not None:
            return ('phase', 2)
        return ('rule', '1.1')
    if token == ('after', '2.2'):
        # "if the queen is at knight distance, proceed to phase three.
        # Otherwise, continue with 2.1."
        if queen_at_knight_distance(board):
            return ('phase', 3)
        return ('rule', '2.1')
    # Phase and rule tokens are already the next memory. A mate token has no
    # continuation; it is left unchanged. Do not start phase zero again.
    return token


def quarter_cage_corner(board):
    """Corner of the valid quarter cage, or None.

    Off the queen's rank and file the four rectangles are disjoint, so at
    most one corner can qualify. An invalid geometry (queen diagonally next
    to the corner, or a knight's move from it) is not returned.
    """
    queen = _queen_square(board)
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    if queen is None or wk is None or bk is None:
        return None
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    if bf == qf or br == qr:
        return None
    cf = 0 if bf < qf else 7
    cr = 0 if br < qr else 7
    wf, wr = chess.square_file(wk), chess.square_rank(wk)
    if min(qf, cf) <= wf <= max(qf, cf) and min(qr, cr) <= wr <= max(qr, cr):
        return None
    df, dr = abs(qf - cf), abs(qr - cr)
    if df == 0 or dr == 0:
        return None
    if (df, dr) == (1, 1) or (df, dr) in ((1, 2), (2, 1)):
        return None
    return chess.square(cf, cr)


def target_cage_corner(board):
    """Corner of the target cage, or None.

    A target cage is a valid quarter cage whose queen stands on a queen
    cage lock square of that corner.
    """
    corner = quarter_cage_corner(board)
    if corner is None:
        return None
    queen = _queen_square(board)
    if queen in CORNER_TABLE[corner]['locks']:
        return corner
    return None


def queen_at_knight_distance(board):
    """True when a knight on the queen's square would attack Black's king."""
    queen = _queen_square(board)
    bk = board.king(chess.BLACK)
    if queen is None or bk is None:
        return False
    return _knight_leap(queen, bk)


def _from_phase(board, phase):
    for current in range(phase, 5):
        if _phase_entry(board, current):
            return _from_rule(board, PHASE_RULES[current][0])
    return {
        'gap': '4.1',
        'reason': 'No phase from %s onward met its entry condition.' % phase,
    }


def _from_rule(board, rule):
    """First rule at or after `rule`, in that phase, which supplies a move."""
    phase = int(rule.split('.')[0])
    rules = PHASE_RULES[phase]
    pos = _Pos(board)
    notes = []
    last_empty = None
    for current in rules[rules.index(rule):]:
        outcome = _RULES[current](pos)
        tag = outcome[0]
        if tag == 'skip':
            continue
        if tag == 'undefined':
            reason = outcome[1]
            if notes:
                reason = reason + ' Also: ' + ' '.join(notes)
            return {'gap': current, 'reason': reason}
        if tag == 'empty':
            last_empty = (current, outcome[1])
            if current in STARRED:
                notes.append(outcome[1])
            continue
        moves = outcome[1]
        if current in STARRED and len(moves) != 1:
            notes.append(
                'Rule %s is marked as allowing exactly one move, but it supplied %d moves.'
                % (current, len(moves))
            )
        if notes:
            return {'options': moves, 'notes': notes}
        return moves
    if last_empty is not None:
        reason = last_empty[1]
        if notes:
            reason = reason + ' Also: ' + ' '.join(notes)
        return {'gap': last_empty[0], 'reason': reason}
    return {
        'gap': rule,
        'reason': 'No rule from %s onward supplied a candidate.' % rule,
    }


def _phase_entry(board, phase):
    if phase == 0:
        return _corner_mate_move(board) is not None
    if phase == 1:
        return quarter_cage_corner(board) is None
    if phase == 2:
        # "there is no target cage and the queen is not at knight distance."
        return target_cage_corner(board) is None and not queen_at_knight_distance(board)
    if phase == 3:
        return target_cage_corner(board) is None
    if phase == 4:
        # "Enter this phase whenever you reach it."
        return True
    return False


class _Pos:
    def __init__(self, board):
        self.board = board
        self.wk = board.king(chess.WHITE)
        self.bk = board.king(chess.BLACK)
        self.queen = _queen_square(board)
        legal = list(board.legal_moves)
        self.queen_moves = [m for m in legal if self.queen is not None and m.from_square == self.queen]
        self.king_moves = [m for m in legal if self.wk is not None and m.from_square == self.wk]
        self.king_by_dest = {m.to_square: m for m in self.king_moves}
        self.cage = quarter_cage_corner(board)
        self.target = target_cage_corner(board)


def _entry(move, rule, one_move, expect, token):
    return {
        'move': move.uci(),
        'rule': rule,
        'step': None,
        'one_move': one_move,
        'expect': expect,
        'token': token,
    }


def _queen_square(board):
    queens = board.pieces(chess.QUEEN, chess.WHITE)
    if len(queens) != 1:
        return None
    return next(iter(queens))


def _knight_leap(a, b):
    df = abs(chess.square_file(a) - chess.square_file(b))
    dr = abs(chess.square_rank(a) - chess.square_rank(b))
    return (df, dr) in ((1, 2), (2, 1))


def _on_edge(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return f in (0, 7) or r in (0, 7)


def _in_corner(sq):
    return sq in CORNERS


def _king_guards(pos, sq):
    return chess.square_distance(pos.wk, sq) == 1


def _black_attacks(pos, sq):
    return chess.square_distance(pos.bk, sq) == 1


def _safe_square(pos, sq):
    """Guarded by our king, or not attacked by Black's king."""
    return _king_guards(pos, sq) or not _black_attacks(pos, sq)


def _after(pos, move):
    board = pos.board.copy(stack=False)
    board.push(move)
    return board


def _corner_mate_move(board):
    """The phase-zero queen move, or None if the entry condition fails."""
    bk = board.king(chess.BLACK)
    wk = board.king(chess.WHITE)
    queen = _queen_square(board)
    if bk not in CORNERS or wk is None or queen is None:
        return None
    sq = CORNER_TABLE[bk]['mating']
    if chess.square_distance(wk, sq) != 1:
        return None
    move = chess.Move(queen, sq)
    if move not in board.legal_moves:
        return None
    return move


def _rule_0_1(pos):
    move = _corner_mate_move(pos.board)
    if move is None:
        return ('skip',)
    return ('moves', [_entry(move, '0.1', True, 'mate', ('mate',))])


def _rule_1_1(pos):
    # Existence condition: "If a queen move ... can build a valid quarter cage".
    moves = []
    for move in pos.queen_moves:
        if not _safe_square(pos, move.to_square):
            continue
        if quarter_cage_corner(_after(pos, move)) is None:
            continue
        moves.append(_entry(move, '1.1', False, 'reply', ('phase', 2)))
    if not moves:
        return ('skip',)
    return ('moves', _sorted(moves))


def _rule_1_2(pos):
    if pos.queen is None or _on_edge(pos.queen):
        return ('skip',)
    moves = []
    for move in pos.queen_moves:
        if _on_edge(move.to_square) and not _black_attacks(pos, move.to_square):
            moves.append(_entry(move, '1.2', False, 'either', ('after', '1.2')))
    if not moves:
        return ('empty', (
            'Rule 1.2: the queen is off the edge, but no legal queen move reaches '
            'an edge square that Black\'s king does not attack.'
        ))
    return ('moves', _sorted(moves))


def _corner_moves(pos, origins_excluded):
    moves = []
    for corner in CORNERS:
        if corner in origins_excluded:
            continue
        if pos.board.piece_at(corner) is not None:
            continue
        if _black_attacks(pos, corner):
            continue
        move = chess.Move(pos.queen, corner)
        if move not in pos.board.legal_moves:
            continue
        moves.append(move)
    return moves


def _rule_1_3(pos):
    if pos.queen is None or _in_corner(pos.queen):
        return ('skip',)
    found = _corner_moves(pos, ())
    if not found:
        return ('empty', (
            'Rule 1.3: the queen is not in a corner, but no free corner that '
            'Black\'s king does not attack is a legal queen move.'
        ))
    return ('moves', _sorted([
        _entry(m, '1.3', False, 'reply', ('rule', '1.1')) for m in found
    ]))


def _rule_1_4(pos):
    # No "if". "Any other free corner" excludes the square the queen is on.
    if pos.queen is None:
        return ('undefined', 'Rule 1.4: there is no queen to move to another corner.')
    found = _corner_moves(pos, (pos.queen,))
    if not found:
        return ('empty', (
            'Rule 1.4: no other free corner that Black\'s king does not attack '
            'is a legal queen move.'
        ))
    return ('moves', _sorted([
        _entry(m, '1.4', False, 'reply', ('rule', '1.1')) for m in found
    ]))


def _keeping_corner(pos, move, corner):
    return quarter_cage_corner(_after(pos, move)) == corner


def _rule_2_1(pos):
    # Existence condition. No cage means the move cannot be made, so the
    # "if you can" is false rather than an undefined corner.
    if pos.cage is None or pos.queen is None:
        return ('skip',)
    moves = []
    for move in pos.queen_moves:
        if not _knight_leap(move.to_square, pos.bk):
            continue
        if not _keeping_corner(pos, move, pos.cage):
            continue
        moves.append(_entry(move, '2.1', False, 'reply', ('phase', 3)))
    if not moves:
        return ('skip',)
    return ('moves', _sorted(moves))


def _rule_2_2(pos):
    if pos.queen is None:
        return ('undefined', 'Rule 2.2: there is no queen to move.')
    if pos.cage is None:
        return ('undefined', (
            'Rule 2.2: there is no valid quarter cage, so "the same quarter '
            'cage corner" does not name a corner.'
        ))
    moves = []
    kf, kr = chess.square_file(pos.bk), chess.square_rank(pos.bk)
    for move in pos.queen_moves:
        tf, tr = chess.square_file(move.to_square), chess.square_rank(move.to_square)
        if abs(tr - kr) != 1 and abs(tf - kf) != 1:
            continue
        if not _safe_square(pos, move.to_square):
            continue
        if not _keeping_corner(pos, move, pos.cage):
            continue
        moves.append(_entry(move, '2.2', False, 'reply', ('after', '2.2')))
    if not moves:
        return ('empty', (
            'Rule 2.2: no legal queen move reaches a square on a rank next to '
            'Black\'s king\'s rank or a file next to Black\'s king\'s file, guarded '
            'by our king or not attacked by Black\'s king, while keeping a valid '
            'quarter cage with the same corner.'
        ))
    return ('moves', _sorted(moves))


def _rule_3_1(pos):
    if pos.bk not in CORNERS or pos.queen is None:
        return ('skip',)
    moves = []
    for lock in CORNER_TABLE[pos.bk]['locks']:
        move = chess.Move(pos.queen, lock)
        if move in pos.board.legal_moves:
            moves.append(_entry(move, '3.1', True, 'reply', ('rule', '4.1')))
    if not moves:
        return ('empty', (
            'Rule 3.1 is marked as allowing exactly one move, but it supplied '
            'none: Black\'s king is in a corner and no queen cage lock square of '
            'that corner is a legal queen move.'
        ))
    return ('moves', _sorted(moves))


def _invert_targets(queen, king, along_file):
    """Other squares on the queen's file (or rank) at knight distance from the king."""
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    kf, kr = chess.square_file(king), chess.square_rank(king)
    df, dr = abs(qf - kf), abs(qr - kr)
    if (df, dr) not in ((1, 2), (2, 1)):
        return None
    targets = []
    if along_file:
        need = 2 if df == 1 else 1
        for rank in (kr - need, kr + need):
            if 0 <= rank <= 7 and rank != qr:
                targets.append(chess.square(qf, rank))
    else:
        need = 2 if dr == 1 else 1
        for file in (kf - need, kf + need):
            if 0 <= file <= 7 and file != qf:
                targets.append(chess.square(file, qr))
    return targets


def _invert_rule(pos, rule, along_file, on_edge_now):
    if pos.queen is None or not on_edge_now(pos.queen) or not _knight_leap(pos.queen, pos.bk):
        return ('skip',)
    targets = _invert_targets(pos.queen, pos.bk, along_file)
    moves = []
    for sq in targets or ():
        move = chess.Move(pos.queen, sq)
        if move in pos.board.legal_moves:
            moves.append(_entry(move, rule, True, 'reply', ('rule', '3.1')))
    if len(moves) == 1:
        return ('moves', moves)
    if not moves:
        return ('empty', (
            'Rule %s is marked as allowing exactly one move, but it supplied '
            'none: the queen is at knight distance on the stated edge, and the '
            'square along its %s at knight distance is not a legal queen move.'
            % (rule, 'file' if along_file else 'rank')
        ))
    return ('moves', _sorted(moves))


def _rule_3_2(pos):
    return _invert_rule(
        pos, '3.2', True,
        lambda sq: chess.square_rank(sq) in (0, 7),
    )


def _rule_3_3(pos):
    return _invert_rule(
        pos, '3.3', False,
        lambda sq: chess.square_file(sq) in (0, 7),
    )


def _rule_3_4(pos):
    if pos.cage is None or pos.queen is None:
        return ('skip',)
    moves = []
    for move in pos.queen_moves:
        if not _knight_leap(move.to_square, pos.bk):
            continue
        board = _after(pos, move)
        if quarter_cage_corner(board) != pos.cage:
            continue
        # "Immediately after moving the queen, check whether there is a target cage."
        if target_cage_corner(board) is not None:
            token = ('rule', '4.1')
        else:
            token = ('rule', '3.1')
        moves.append(_entry(move, '3.4', False, 'reply', token))
    if not moves:
        return ('skip',)
    return ('moves', _sorted(moves))


def _inside_rectangle(sq, queen, corner):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    return min(qf, cf) <= f <= max(qf, cf) and min(qr, cr) <= r <= max(qr, cr)


def _rule_3_5(pos):
    if pos.queen is None:
        return ('undefined', 'Rule 3.5: there is no queen, so there is no valid quarter cage.')
    if pos.cage is None:
        return ('undefined', (
            'Rule 3.5: there is no valid quarter cage, so "outside the valid '
            'quarter cage" does not name a set of squares.'
        ))
    moves = []
    for move in pos.king_moves:
        if not _inside_rectangle(move.to_square, pos.queen, pos.cage):
            moves.append(_entry(move, '3.5', False, 'reply', ('rule', '3.1')))
    if not moves:
        return ('empty', (
            'Rule 3.5: no legal king move ends outside the valid quarter cage.'
        ))
    return ('moves', _sorted(moves))


def _require_target(pos, rule):
    if pos.target is None:
        return ('undefined', (
            'Rule %s: phase four uses the support mating square and mating square '
            'of the target cage, and there is no target cage.' % rule
        ))
    return None


def _rule_4_1(pos):
    missing = _require_target(pos, '4.1')
    if missing:
        return missing
    support = CORNER_TABLE[pos.target]['support']
    if pos.wk != support:
        return ('skip',)
    mating = CORNER_TABLE[pos.target]['mating']
    move = chess.Move(pos.queen, mating)
    if move not in pos.board.legal_moves:
        return ('empty', (
            'Rule 4.1 is marked as allowing exactly one move, but it supplied '
            'none: our king is on the support mating square and the queen has '
            'no legal move to the mating square.'
        ))
    return ('moves', [_entry(move, '4.1', True, 'mate', ('mate',))])


def _rule_4_2(pos):
    missing = _require_target(pos, '4.2')
    if missing:
        return missing
    support = CORNER_TABLE[pos.target]['support']
    if pos.wk == support:
        return ('undefined', (
            'Rule 4.2: our king is already on the support mating square, so '
            '"one square along that line towards" it does not name a square. '
            'Rule 4.1 did not supply the mating move.'
        ))
    kf, kr = chess.square_file(pos.wk), chess.square_rank(pos.wk)
    sf, sr = chess.square_file(support), chess.square_rank(support)
    if kr != sr and kf != sf:
        return ('skip',)
    if kr == sr:
        dest = chess.square(kf + (1 if sf > kf else -1), kr)
    else:
        dest = chess.square(kf, kr + (1 if sr > kr else -1))
    move = pos.king_by_dest.get(dest)
    if move is None:
        return ('empty', (
            'Rule 4.2 is marked as allowing exactly one move, but it supplied '
            'none: our king shares the support mating square\'s rank or file, '
            'and one square along that line towards it is not a legal king move.'
        ))
    return ('moves', [_entry(move, '4.2', True, 'reply', ('rule', '4.1'))])


def _rule_4_3(pos):
    missing = _require_target(pos, '4.3')
    if missing:
        return missing
    if pos.queen is None or not _on_edge(pos.wk):
        return ('skip',)
    if abs(chess.square_file(pos.wk) - chess.square_file(pos.queen)) != 1:
        return ('skip',)
    if abs(chess.square_rank(pos.wk) - chess.square_rank(pos.queen)) != 1:
        return ('skip',)
    moves = []
    f, r = chess.square_file(pos.wk), chess.square_rank(pos.wk)
    dests = []
    if f == 0:
        dests.append(chess.square(1, r))
    elif f == 7:
        dests.append(chess.square(6, r))
    if r == 0:
        dests.append(chess.square(f, 1))
    elif r == 7:
        dests.append(chess.square(f, 6))
    for dest in dests:
        move = pos.king_by_dest.get(dest)
        if move is not None:
            moves.append(_entry(move, '4.3', True, 'reply', ('rule', '4.1')))
    if not moves:
        return ('empty', (
            'Rule 4.3 is marked as allowing exactly one move, but it supplied '
            'none: our king is on the edge and diagonally next to our queen, '
            'and one square orthogonally off that edge is not a legal king move.'
        ))
    return ('moves', _sorted(moves))


def _rule_4_4(pos):
    missing = _require_target(pos, '4.4')
    if missing:
        return missing
    support = CORNER_TABLE[pos.target]['support']
    kf, kr = chess.square_file(pos.wk), chess.square_rank(pos.wk)
    sf, sr = chess.square_file(support), chess.square_rank(support)
    if kf == sf or kr == sr:
        return ('empty', (
            'Rule 4.4: no king step is diagonally closer to both the support '
            'mating square\'s rank and its file.'
        ))
    dest = chess.square(kf + (1 if sf > kf else -1), kr + (1 if sr > kr else -1))
    move = pos.king_by_dest.get(dest)
    if move is None:
        return ('empty', (
            'Rule 4.4 is marked as allowing exactly one move, but it supplied '
            'none: one square diagonally, closer to both the support mating '
            'square\'s rank and its file, is not a legal king move.'
        ))
    return ('moves', [_entry(move, '4.4', True, 'reply', ('rule', '4.1'))])


def _sorted(moves):
    return sorted(moves, key=lambda item: item['move'])


_RULES = {
    '0.1': _rule_0_1,
    '1.1': _rule_1_1,
    '1.2': _rule_1_2,
    '1.3': _rule_1_3,
    '1.4': _rule_1_4,
    '2.1': _rule_2_1,
    '2.2': _rule_2_2,
    '3.1': _rule_3_1,
    '3.2': _rule_3_2,
    '3.3': _rule_3_3,
    '3.4': _rule_3_4,
    '3.5': _rule_3_5,
    '4.1': _rule_4_1,
    '4.2': _rule_4_2,
    '4.3': _rule_4_3,
    '4.4': _rule_4_4,
}


def _normalise(result):
    """Return (entries, notes, gap) for the command-line printer."""
    if isinstance(result, dict) and 'gap' in result:
        return [], [], result
    if isinstance(result, dict) and 'options' in result:
        return result['options'], list(result.get('notes') or []), None
    return list(result), [], None


def main(argv):
    if len(argv) < 2 or len(argv) > 3:
        print('Usage: python3 selector.py FEN [MEMORY]')
        print('MEMORY is start (default), or a tuple such as "(\'rule\', \'4.1\')".')
        return 2
    board = chess.Board(argv[1])
    if len(argv) == 2 or argv[2] == 'start':
        memory = start_memory(board)
    else:
        memory = ast.literal_eval(argv[2])
    result = decide(board, memory)
    entries, notes, gap = _normalise(result)
    print('memory:', memory)
    if gap is not None:
        print('gap:', gap['gap'])
        print('reason:', gap['reason'])
        return 0
    for note in notes:
        print('note:', note)
    if not entries:
        print('no moves')
        return 0
    for item in entries:
        print(
            '%s  rule %s  step %s  one_move %s  expect %s  token %s'
            % (item['move'], item['rule'], item['step'], item['one_move'], item['expect'], item['token'])
        )
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main(sys.argv))
