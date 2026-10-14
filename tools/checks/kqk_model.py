"""The KQK instruction model the current checkers compare against.

These seventeen functions are the model of the written KQK instructions. They
were previously reached by parsing `review07_check.py` and `exec`-ing its
function definitions, so the current checkers depended at run time on the
internals of a frozen historical script -- including two functions defined
*inside* another script's `main()`. They are now ordinary module-level
functions.

The function bodies and their three memoization decorators are copied from
those scripts. The frozen originals are left byte for byte unchanged so that
their recorded SHA-256 identities stay valid. Three functions
there -- `phase_two_duration`, `phase_three_duration` and `check_line` -- are
not part of the model: they read that script's own driver state, and no current
checker uses them.

`instruction_model()` returns the same mapping the old loader returned, so its
callers are unchanged apart from where they import it from.

The base `expected` model is the historical F4-adoption reading, source
296768064c0f1e99. `proposal_model` supplies today's K1/K2/K3 preparation order;
use that wrapper for current full-method alignment, not `expected` alone.
"""
from functools import lru_cache

import chess



def board_at(k,q,b,turn=True):
    board=chess.Board(None)
    for square,piece in [(k,chess.Piece(chess.KING,True)),(q,chess.Piece(chess.QUEEN,True)),(b,chess.Piece(chess.KING,False))]:board.set_piece_at(square,piece)
    board.turn=turn
    return board


def xy(s):return s%8,s//8


def kingdist(a,b):return chess.square_distance(a,b)


def taxidist(a,b):return abs(a%8-b%8)+abs(a//8-b//8)


def knight(a,b):return sorted((abs(a%8-b%8),abs(a//8-b//8)))==[1,2]


def edge(s):return s%8 in (0,7) or s//8 in (0,7)


def corner(s):return s%8 in (0,7) and s//8 in (0,7)


def rectangle(q,b):
    x,y=xy(q);bx,by=xy(b)
    if x==bx or y==by:return None
    return (0,x) if bx<x else (x,7), (0,y) if by<y else (y,7)


def inside(s,rect):return rect[0][0]<=s%8<=rect[0][1] and rect[1][0]<=s//8<=rect[1][1]


@lru_cache(None)
def black_options(k,q,b):
    board=board_at(k,q,b,False)
    return tuple((m.to_square,board.is_capture(m)) for m in board.legal_moves),board.is_check()


@lru_cache(None)
def cage(k,q,b):
    rect=rectangle(q,b)
    if rect is None or inside(k,rect):return None
    if kingdist(q,b)==1 and kingdist(q,k)!=1:return None
    size=(rect[0][1]-rect[0][0])*(rect[1][1]-rect[1][0])
    return size if size>2 else None


@lru_cache(None)
def band(k,q,b):
    if cage(k,q,b) is None:return None
    replies,_=black_options(k,q,b)
    if len(replies)!=1 or replies[0][1]:return None
    other=replies[0][0]
    if taxidist(b,other)!=1 or black_options(k,q,other)[0]!=((b,False),):return None
    c=b if corner(b) else other if corner(other) else None
    if c is None:return None
    other=other if c==b else b
    x,y=xy(c);dx=2 if x==0 else -2;dy=2 if y==0 else -2
    if c%8==other%8:return ((x+dx)+8*y,(x+dx)+8*(other//8),(x+dx)+8*(y+dy))
    return (x+8*(y+dy),(other%8)+8*(y+dy),(x+dx)+8*(y+dy))


def same_side(old,new,b):
    return (old%8>b%8)==(new%8>b%8) and (old//8>b//8)==(new//8>b//8)


def opposition(k,b):
    return corner(b) and ((k%8==b%8 and abs(k//8-b//8)==2) or (k//8==b//8 and abs(k%8-b%8)==2))


def ordinary_phase(k,q,b):
    target=band(k,q,b)
    if target:return 'Mate' if k in target else 'ReachBand'
    if cage(k,q,b) is None:return 'BuildCage'
    return 'ReachFinalCage' if knight(q,b) else 'ReachKnightDistance'


def initial(k,q,b):return 'Quick' if opposition(k,b) else ordinary_phase(k,q,b)


def expected(k,q,b,phase):
    legal=list(board_at(k,q,b).legal_moves)
    def after(m):return (m.to_square,q) if m.from_square==k else (k,m.to_square)
    def is_mate(m):
        replies,check=black_options(*after(m),b)
        return not replies and check
    if phase=='Quick':
        return 'Z1',{m.uci():'Mate' for m in legal if is_mate(m)}
    target=band(k,q,b)
    if phase=='Mate' or target and k in target:
        return 'M1',{m.uci():'Mate' for m in legal if is_mate(m)}
    rect=rectangle(q,b)
    steps=[m for m in legal if m.from_square==k and rect and not inside(m.to_square,rect)]
    if target:
        direct=[m for m in steps if m.to_square in target]
        if direct:return 'T1',{m.uci():'Mate' for m in direct}
        distance=lambda s:min(kingdist(s,t) for t in target)
        closer=[m for m in steps if distance(m.to_square)<distance(k)]
        if closer:return 'T2',{m.uci():'ReachBand' for m in closer}
        return 'T3',{m.uci():'ReachBand' for m in steps if distance(m.to_square)==distance(k)}
    if phase=='BuildCage':phase=ordinary_phase(k,q,b)
    elif phase=='ReachKnightDistance' and knight(q,b):phase='ReachFinalCage'
    def result(label,moves,next_phase=None):
        choices={}
        for m in moves:
            nk,nq=after(m);following=next_phase or phase
            if label=='C1':following='ReachKnightDistance'
            if band(nk,nq,b):following=ordinary_phase(nk,nq,b)
            choices[m.uci()]=following
        return label,choices
    queens=[m for m in legal if m.from_square==q and cage(k,m.to_square,b) is not None
            and (kingdist(m.to_square,b)!=1 or kingdist(m.to_square,k)==1)]
    if phase=='BuildCage':
        if queens:return result('C1',queens)
        def empty(s):return any((s%8==e and k%8!=e and b%8!=e) or (s//8==e and k//8!=e and b//8!=e) for e in (0,7))
        to_corner=corner(q) or empty(q)
        return result('C3' if to_corner else 'C2',[m for m in legal if m.from_square==q
                      and kingdist(m.to_square,b)!=1 and (corner(m.to_square) if to_corner else empty(m.to_square))])
    same=[m for m in queens if same_side(q,m.to_square,b)]
    knight_moves=[m for m in same if knight(m.to_square,b)]
    if phase=='ReachKnightDistance':
        if knight_moves:return result('K1',knight_moves,'ReachFinalCage')
        shrinks=[m for m in same if cage(k,m.to_square,b)<cage(k,q,b)]
        smallest=min((cage(k,m.to_square,b) for m in shrinks),default=None)
        return result('K2',[m for m in shrinks if cage(k,m.to_square,b)==smallest])
    assert phase=='ReachFinalCage',phase
    if corner(b):
        edge_distance=lambda s:min(s%8,7-s%8,s//8,7-s//8)
        final_moves=[m for m in queens if taxidist(q,m.to_square)==1
                     and edge_distance(m.to_square)<edge_distance(q)]
        assert len(final_moves)==1,('Corner finish must exist and be unique',k,q,b,final_moves)
        assert band(k,final_moves[0].to_square,b),('Corner step must establish the final cage',k,q,b)
        return result('F1',final_moves)
    if edge(q) and knight(q,b):
        inward=[m for m in queens if not edge(m.to_square) and knight(m.to_square,b)
                and (q%8==m.to_square%8 or q//8==m.to_square//8)]
        assert len(inward)==1,('Inversion must exist and be unique',k,q,b,inward)
        return result('F2',inward)
    queen_choices=[m for m in same if knight(m.to_square,b)]
    if queen_choices:return result('F3',queen_choices)
    return result('F4',steps)


def movement_type(uci):
    move = chess.Move.from_uci(uci)
    return 'straight' if (move.from_square % 8 == move.to_square % 8
                          or move.from_square // 8 == move.to_square // 8) else 'diagonal'


def adjacent_wall(queen, black):
    return abs(queen % 8 - black % 8) == 1 or abs(queen // 8 - black // 8) == 1


def instruction_model():
    """The model as a mapping, matching the shape the old AST loader returned."""
    return {name: value for name, value in globals().items()
            if getattr(value, '__module__', None) == __name__
            and callable(value) and not name.startswith('_')
            and name not in ('instruction_model', 'proposal_model')}


def proposal_model(model=None):
    """The adopted K1/K2/K3 phase-two reading, as checked against the controller.

    Returns `(model, scope)` where `scope` holds `initial`, `moves_at` and
    `adjacent_wall`, exactly as the previous AST extraction produced them. The
    two inner functions are copied verbatim from the frozen
    `kqk_knight_adjacent_finish_check.py`, where they were nested inside
    `main()`.
    """
    m = model if model is not None else instruction_model()
    expected, board_at, cage, band = (m['expected'], m['board_at'],
                                  m['cage'], m['band'])

    def initial(k, q, b):
        phase = m['initial'](k, q, b)
        return 'PrepareEntry' if phase == 'ReachKnightDistance' else phase

    def moves_at(k, q, b, phase):
        # Retain the current controller's entry behaviour after cage preparation.
        if phase == 'BuildCage':
            ordinary = m['ordinary_phase'](k, q, b)
            if ordinary != 'BuildCage':
                phase = 'PrepareEntry' if ordinary == 'ReachKnightDistance' else ordinary
        if phase in ('PrepareEntry', 'PrepareRepeat') and not band(k, q, b):
            if phase == 'PrepareEntry' and m['knight'](q, b):
                return expected(k, q, b, 'ReachFinalCage')
            legal = [v for v in board_at(k, q, b).legal_moves
                     if v.from_square == q and cage(k, v.to_square, b) is not None]
            same = [v for v in legal if m['same_side'](q, v.to_square, b)]

            def options(moves, following):
                result = {}
                for v in moves:
                    target = band(k, v.to_square, b)
                    result[v.uci()] = ('Mate' if k in target else 'ReachBand') if target else following
                return result

            knight = [v for v in same if m['knight'](v.to_square, b)]
            if knight:
                return 'K1', options(knight, 'ReachFinalCage')
            if not adjacent_wall(q, b):
                return 'K2', options([v for v in same if adjacent_wall(v.to_square, b)], 'PrepareRepeat')
            return 'K3', options([v for v in legal if band(k, v.to_square, b)], 'ReachBand')
        label, choices = expected(k, q, b, phase)
        if label == 'C1':
            choices = {v: 'PrepareEntry' if next_phase == 'ReachKnightDistance' else next_phase
                       for v, next_phase in choices.items()}
        return label, choices

    scope = {'m': m, 'initial': initial, 'moves_at': moves_at,
             'adjacent_wall': adjacent_wall, 'expected': expected,
             'board_at': board_at, 'cage': cage, 'band': band}
    return m, scope
