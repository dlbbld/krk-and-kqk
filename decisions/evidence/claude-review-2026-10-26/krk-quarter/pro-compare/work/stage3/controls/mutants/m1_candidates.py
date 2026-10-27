"""Literal implementation of 'KRK quarter-board' (instructions.md), first reading.

python-chess supplies legality, attack and terminal detection only.  Every
White move is chosen by a named rule of the method; when a rule's wording
leaves the candidate set undetermined, InstructionGap is raised naming it.

Method memory (State):
  next   -- what the instructions say to do on White's next turn:
              ('enter', k)    "proceed to phase k" (entry conditions checked)
              ('rule', name)  "continue with <rule>" (no entry check)
              ('task', n)     mating task in progress, n White moves left
              ('r2step2',)    R2 manoeuvre, step 2 pending
              ('only', name)  "play MR1" / "play MF1" (only that rule)
              ('b4cond',)     B4's conditional, resolved after Black's reply
  corner -- cage corner remembered across R2 step 1 (king stands in block)
  fin    -- finishing squares fixed on reaching phase four/five
  phase  -- phase of the rule that chose the last move (for labels)
"""
import chess
from dataclasses import dataclass, field, replace
from typing import Optional

WHITE, BLACK = chess.WHITE, chess.BLACK
CORNERS = [chess.A1, chess.H1, chess.A8, chess.H8]


class InstructionGap(Exception):
    def __init__(self, rule, fen, detail):
        self.rule, self.fen, self.detail = rule, fen, detail
        super().__init__(f"INSTRUCTION GAP [{rule}] at {fen}: {detail}")


def F(s):
    return chess.square_file(s)


def R(s):
    return chess.square_rank(s)


def sq(f, r):
    return chess.square(f, r) if 0 <= f < 8 and 0 <= r < 8 else None


def sign(x):
    return (x > 0) - (x < 0)


def kdist(a, b):
    """King distance (Chebyshev)."""
    return max(abs(F(a) - F(b)), abs(R(a) - R(b)))


def guarded_by(king, s):
    """'Square guarded by our king': a square next to our king."""
    return kdist(king, s) == 1


def name(s):
    return chess.square_name(s)


def men(board):
    wk, bk = board.king(WHITE), board.king(BLACK)
    rooks = list(board.pieces(chess.ROOK, WHITE))
    if len(rooks) != 1 or len(board.piece_map()) != 3:
        raise ValueError("not a KRK position: " + board.fen())
    return wk, rooks[0], bk


# ---------------------------------------------------------------- cages
@dataclass(frozen=True)
class Cage:
    corner: int
    rook: int
    files: tuple
    ranks: tuple

    @property
    def squares(self):
        return frozenset(sq(f, r) for f in self.files for r in self.ranks)

    @property
    def size(self):
        return len(self.files) * len(self.ranks)

    @property
    def interior_ranks(self):
        return tuple(r for r in self.ranks if r != R(self.rook))

    @property
    def interior_files(self):
        return tuple(f for f in self.files if f != F(self.rook))

    def kinds(self):
        k = set()
        if len(self.interior_ranks) == 1:
            k.add('rank')
        if len(self.interior_files) == 1:
            k.add('file')
        return k

    def describe(self):
        return (f"cage[{name(self.corner)}-{name(self.rook)} size {self.size}"
                f"{' one-' + '/'.join(sorted(self.kinds())) if self.kinds() else ''}]")


def block(rook, corner):
    fs = tuple(range(min(F(rook), F(corner)), max(F(rook), F(corner)) + 1))
    rs = tuple(range(min(R(rook), R(corner)), max(R(rook), R(corner)) + 1))
    return fs, rs


def cages(board):
    """All rook quarter cages (definition checked for each board corner)."""
    wk, rook, bk = men(board)
    out = []
    for c in CORNERS:
        fs, rs = block(rook, c)
        cg = Cage(c, rook, fs, rs)
        sqs = cg.squares
        if (bk in sqs and F(bk) != F(rook) and R(bk) != R(rook)
                and wk not in sqs):
            out.append(cg)
    return out


def the_cage(board):
    cs = cages(board)
    # Geometry: Black's king off the rook's lines lies in exactly one block.
    assert len(cs) <= 1, board.fen()
    return cs[0] if cs else None


def after(board, move):
    b = board.copy(stack=False)
    b.push(move)
    return b


def connected(board):
    wk, rook, _ = men(board)
    return kdist(wk, rook) == 1


def rook_moves(board):
    _, rook, _ = men(board)
    return [m for m in board.legal_moves if m.from_square == rook]


def king_moves(board):
    wk, _, _ = men(board)
    return [m for m in board.legal_moves if m.from_square == wk]


def opposition(a, b):
    """Kings share a rank or file with one square between them."""
    return ((F(a) == F(b) and abs(R(a) - R(b)) == 2) or
            (R(a) == R(b) and abs(F(a) - F(b)) == 2))


def shrink_targets(rook, bk):
    """Rook shrink targets: (file target, rank target)."""
    t_file = sq(F(rook), R(rook) + sign(R(bk) - R(rook)))
    t_rank = sq(F(rook) + sign(F(bk) - F(rook)), R(rook))
    return t_file, t_rank


# ------------------------------------------------------- finishing squares
@dataclass(frozen=True)
class Fin:
    family: str        # 'rank' (FR/MR) or 'file' (FF/MF)
    corner: int        # target corner
    frt: int           # final rook target
    fkt: int           # final king target
    other: int         # the target-cage edge square next to the corner


def knight_inward(corner):
    df = 1 if F(corner) == 0 else -1
    dr = 1 if R(corner) == 0 else -1
    # (two along file direction, one along rank) and (one file, two rank)
    return sq(F(corner) + 2 * df, R(corner) + dr), sq(F(corner) + df, R(corner) + 2 * dr)


def determine_fin(board, rule):
    """'Once king and rook are connected and the rook quarter cage is one
    line, determine the target corner and the final rook and king targets.'"""
    wk, rook, bk = men(board)
    cg = the_cage(board)
    if cg is None or not cg.kinds() or not connected(board):
        raise InstructionGap(rule, board.fen(),
                             "finishing squares requested but king/rook not connected "
                             "or no one-line cage")
    kinds = cg.kinds()
    if len(kinds) == 2:
        raise InstructionGap(rule, board.fen(),
                             f"{cg.describe()} is both a one-rank and a one-file cage; "
                             "'For a one-rank cage, follow FR1-FR5' and 'For a one-file "
                             "cage, follow FF1-FF5' both apply and give different final "
                             "rook targets")
    family = kinds.pop()
    # Target corner: corner on Black's side of the rook along the confined line.
    if family == 'rank':
        edge_r = cg.interior_ranks[0]
        corner_f = 0 if F(bk) < F(rook) else 7
        tc = sq(corner_f, edge_r)
    else:
        edge_f = cg.interior_files[0]
        corner_r = 0 if R(bk) < R(rook) else 7
        tc = sq(edge_f, corner_r)
    if tc not in CORNERS:
        raise InstructionGap(rule, board.fen(),
                             f"'target corner' {name(tc)} is not a board corner")
    a, b = knight_inward(tc)
    if family == 'rank':
        frt = a if R(a) == R(rook) else (b if R(b) == R(rook) else None)
    else:
        frt = a if F(a) == F(rook) else (b if F(b) == F(rook) else None)
    if frt is None:
        raise InstructionGap(rule, board.fen(),
                             "no knight-move square from the target corner lies on the "
                             "rook's " + family)
    fkt = b if frt == a else a
    if fkt in cg.squares:
        raise InstructionGap(rule, board.fen(),
                             f"final king target {name(fkt)} is not outside the cage")
    if family == 'rank':
        other = sq(F(tc) + (1 if F(tc) == 0 else -1), R(tc))
    else:
        other = sq(F(tc), R(tc) + (1 if R(tc) == 0 else -1))
    return Fin(family, tc, frt, fkt, other)


def is_target_cage(board, fin):
    """Rook and king on final targets; Black's king on one of the two
    neighbouring edge squares (target corner and its edge neighbour).
    'Confined to' is read as: standing on one of them (see reading.md)."""
    wk, rook, bk = men(board)
    return rook == fin.frt and wk == fin.fkt and bk in (fin.corner, fin.other)


# ------------------------------------------------------------- mating task
_mate_cache = {}


def _key(board):
    return board.board_fen() + (' w' if board.turn == WHITE else ' b')


def forced_mate_within(board, n):
    """White to move: True if White can force mate in <= n White moves."""
    if n <= 0:
        return False
    k = (_key(board), n)
    if k in _mate_cache:
        return _mate_cache[k]
    res = False
    for m in board.legal_moves:
        if n == 1 and not board.gives_check(m):
            continue
        b = after(board, m)
        if b.is_checkmate():
            res = True
            break
        if n == 1 or b.is_stalemate() or len(b.piece_map()) < 3:
            continue
        if all(forced_mate_within(after(b, r), n - 1) for r in b.legal_moves):
            res = True
            break
    _mate_cache[k] = res
    return res


def mating_task_moves(board, n):
    """All White moves that keep a forced mate within the remaining n moves."""
    out = []
    for m in board.legal_moves:
        b = after(board, m)
        if b.is_checkmate():
            out.append(m)
            continue
        if n == 1 or b.is_stalemate() or len(b.piece_map()) < 3:
            continue
        if all(forced_mate_within(after(b, r), n - 1) for r in b.legal_moves):
            out.append(m)
    return out


# ------------------------------------------------------------------ state
@dataclass(frozen=True)
class State:
    next: tuple = ('enter', 0)
    corner: Optional[int] = None
    fin: Optional[Fin] = None
    phase: Optional[int] = None

    def describe(self):
        parts = [f"next={self.next}"]
        if self.corner is not None:
            parts.append(f"R2corner={name(self.corner)}")
        if self.fin is not None:
            f = self.fin
            parts.append(f"fin=({f.family}; corner {name(f.corner)}; rook {name(f.frt)}; "
                         f"king {name(f.fkt)})")
        return ', '.join(parts)


@dataclass
class Cand:
    move: chess.Move
    rule: str
    cont: tuple                # continuation applied after Black's reply
    state: State               # memory after White's move
    note: str = ''


PHASE_RULES = {
    0: ['Z1'],
    1: ['C1', 'C2', 'C3', 'C4'],
    2: ['B1', 'B2', 'B3', 'B4'],
    3: ['R1', 'R2', 'R3', 'R4'],
}
FAMILY_RULES = {
    (4, 'rank'): ['FR1', 'FR2', 'FR3', 'FR4', 'FR5'],
    (4, 'file'): ['FF1', 'FF2', 'FF3', 'FF4', 'FF5'],
    (5, 'rank'): ['MR1', 'MR2'],
    (5, 'file'): ['MF1', 'MF2'],
}


def rule_phase(rule):
    return {'Z': 0, 'C': 1, 'B': 2, 'R': 3, 'F': 4, 'M': 5}[rule[0]]


# ------------------------------------------------------- entry conditions
def entry(board, k, st):
    wk, rook, bk = men(board)
    if k == 0:
        if bk in CORNERS and kdist(wk, bk) == 2:
            return True
        for c in CORNERS:
            on_edge_next = kdist(bk, c) == 1 and (F(bk) == F(c) or R(bk) == R(c))
            if not on_edge_next:
                continue
            # edge = the line through bk and c
            if R(bk) == R(c):       # edge is a rank
                inward = 1 if R(c) == 0 else -1
                opp = sq(F(bk), R(bk) + 2 * inward)
            else:                   # edge is a file
                inward = 1 if F(c) == 0 else -1
                opp = sq(F(bk) + 2 * inward, R(bk))
            diag = sq(F(c) + 2 * (1 if F(c) == 0 else -1), R(c) + 2 * (1 if R(c) == 0 else -1))
            if wk in (opp, diag):
                return True
        return False
    if k == 1:
        return not connected(board)
    if k == 2:
        return the_cage(board) is None
    if k == 3:
        cg = the_cage(board)
        return cg is None or not cg.kinds()
    if k in (4, 5):
        fin = st.fin
        if fin is None:
            # finishing squares exist only once connected with a one-line cage
            cg = the_cage(board)
            if cg is not None and cg.kinds() and connected(board):
                fin = determine_fin(board, f'phase {k} entry')
        tc = fin is not None and is_target_cage(board, fin)
        return (not tc) if k == 4 else tc
    raise ValueError(k)


# ------------------------------------------------------------------ rules
def _rook_to_guarded(board):
    wk, _, _ = men(board)
    return [m for m in rook_moves(board) if guarded_by(wk, m.to_square)]


def _corner_opposition(board):
    wk, _, bk = men(board)
    if bk not in CORNERS:
        return False
    # opposition along a bordering edge: same edge line, one square between
    return ((F(wk) == F(bk) and abs(R(wk) - R(bk)) == 2) or
            (R(wk) == R(bk) and abs(F(wk) - F(bk)) == 2))


def rule_cands(board, rule, st):
    """Candidates the named rule supplies (empty list: rule supplies none)."""
    wk, rook, bk = men(board)
    fen = board.fen()
    C = []

    def add(m, cont, note='', **upd):
        label = 'R2 step 2' if rule == 'R2b' else rule
        C.append(Cand(m, label, cont, replace(st, phase=rule_phase(rule), **upd), note))

    # ---- mating task (Z1, C1, B1)
    if rule == 'Z1' or (rule in ('C1', 'B1') and _corner_opposition(board)):
        ms = mating_task_moves(board, 3)
        if not ms:
            raise InstructionGap(rule, fen, "mating task: no forced mate in at most "
                                 "three White moves exists")
        for m in ms:
            add(m, ('task', 2), 'mating task, 3 moves allowed')
        return C
    if rule in ('C1', 'B1'):
        return C

    # ---- phase one
    if rule in ('C2', 'B2'):
        for m in _rook_to_guarded(board):
            cg = the_cage(after(board, m))
            if cg is not None:
                add(m, ('enter', 3), cg.describe())
        return C
    if rule == 'C3':
        for m in _rook_to_guarded(board):
            add(m, ('enter', 2))
        return C
    if rule == 'C4':
        for m in rook_moves(board):
            t = m.to_square
            on_line = abs(F(t) - F(wk)) <= 1 or abs(R(t) - R(wk)) <= 1
            if on_line and kdist(t, bk) > 1 and not after(board, m).is_check():
                add(m, ('rule', 'C1'))
        return C

    # ---- phase two
    if rule == 'B3':
        for m in king_moves(board):
            if guarded_by(m.to_square, rook):
                cg = the_cage(after(board, m))
                if cg is not None:
                    add(m, ('enter', 3), cg.describe())
        return C
    if rule == 'B4':
        if R(wk) == R(rook):
            targets = [sq(F(rook), R(rook) + 1), sq(F(rook), R(rook) - 1)]
        elif F(wk) == F(rook):
            targets = [sq(F(rook) + 1, R(rook)), sq(F(rook) - 1, R(rook))]
        else:
            raise InstructionGap('B4', fen, "rook shares no rank or file with our king "
                                 f"(K {name(wk)}, R {name(rook)}); 'the rank or file it "
                                 "shares with our king' does not exist")
        for m in rook_moves(board):
            if m.to_square in targets:
                add(m, ('b4cond',))
        return C

    # ---- phase three
    if rule[0] == 'R':
        cg = the_cage(board)
        if rule != 'R2b' and cg is None:
            raise InstructionGap(rule, fen, "phase three rule needs 'the rook quarter cage' "
                                 "but there is none")
    if rule == 'R1':
        opts = []
        for m in _rook_to_guarded(board):
            ncg = the_cage(after(board, m))
            if ncg is not None and ncg.corner == cg.corner and ncg.size < cg.size:
                opts.append((ncg.size, m, ncg))
        if opts:
            smallest = min(s for s, _, _ in opts)
            for s, m, ncg in opts:
                if s == smallest:
                    cont = ('enter', 4) if ncg.kinds() else ('rule', 'R1')
                    add(m, cont, ncg.describe())
        return C
    if rule == 'R2':
        for t in shrink_targets(rook, bk):
            for m in king_moves(board):
                if m.to_square == t:
                    add(m, ('r2step2',), f"step 1 to shrink target {name(t)}",
                        corner=cg.corner)
        return C
    if rule == 'R2b':
        corner = st.corner
        for m in _rook_to_guarded(board):
            ncg = the_cage(after(board, m))
            if ncg is not None and ncg.corner == corner:
                cont = ('enter', 4) if ncg.kinds() else ('rule', 'R1')
                add(m, cont, 'step 2 ' + ncg.describe(), corner=None)
        if not C:
            raise InstructionGap('R2 step 2', fen,
                                 f"no rook move to a square guarded by our king "
                                 f"re-establishes a cage with corner {name(corner)}")
        return C
    if rule == 'R3':
        seen = set()
        legal_k = {m.to_square for m in king_moves(board)}
        for t in shrink_targets(rook, bk):
            if kdist(wk, t) == 1 and t not in legal_k and kdist(bk, t) == 1:
                for m in king_moves(board):
                    if (guarded_by(m.to_square, rook) and kdist(m.to_square, t) == 1
                            and m not in seen):
                        seen.add(m)
                        add(m, ('rule', 'R1'), f"aside of {name(t)}")
        return C
    if rule == 'R4':
        for m in king_moves(board):
            t = m.to_square
            if (F(t) == F(wk) or R(t) == R(wk)) and guarded_by(t, rook):
                add(m, ('rule', 'R1'))
        return C

    # ---- phases four and five
    fin = st.fin
    if fin is None:
        raise InstructionGap(rule, fen, "finishing squares not determined")
    fam = fin.family
    first = 'FR1' if fam == 'rank' else 'FF1'
    along = (lambda s: R(s) == R(rook)) if fam == 'rank' else (lambda s: F(s) == F(rook))
    coord = F if fam == 'rank' else R      # coordinate that varies along the line

    def retains(m):
        ncg = the_cage(after(board, m))
        return ncg is not None and ncg.corner == fin.corner and bool(ncg.kinds())

    if rule in ('FR1', 'FF1'):
        for m in rook_moves(board):
            if (m.to_square == fin.frt and along(m.to_square)
                    and guarded_by(wk, m.to_square) and retains(m)):
                add(m, ('rule', first))
        return C
    if rule in ('FR2', 'FF2'):
        if rook == fin.frt:
            return C
        d = sign(coord(bk) - coord(rook))
        opts = []
        for m in rook_moves(board):
            t = m.to_square
            if not along(t) or sign(coord(t) - coord(rook)) != d:
                continue
            before = (coord(fin.frt) - coord(t)) * d > 0
            if before and guarded_by(wk, t) and retains(m):
                opts.append((abs(coord(fin.frt) - coord(t)), m))
        if opts:
            best = min(o for o, _ in opts)
            for o, m in opts:
                if o == best:
                    add(m, ('rule', first))
        return C
    if rule in ('FR3', 'FF3'):
        if rook == fin.frt:
            for m in king_moves(board):
                if m.to_square == fin.fkt:
                    add(m, ('rule', 'MR1' if fam == 'rank' else 'MF1'))
        return C
    if rule in ('FR4', 'FF4'):
        share = (F(wk) == F(bk) and abs(R(wk) - R(bk)) == 2) if fam == 'rank' else \
                (R(wk) == R(bk) and abs(F(wk) - F(bk)) == 2)
        if share:
            on_line = (lambda s: F(s) == F(rook)) if fam == 'rank' else (lambda s: R(s) == R(rook))
            for m in king_moves(board):
                if on_line(m.to_square) and guarded_by(m.to_square, rook):
                    add(m, ('rule', first))
        return C
    if rule in ('FR5', 'FF5'):
        cg = the_cage(board)
        if cg is None:
            raise InstructionGap(rule, fen, "'outside the rook quarter cage' but there is "
                                 "no rook quarter cage")
        opts = [(kdist(m.to_square, fin.fkt), m) for m in king_moves(board)
                if guarded_by(m.to_square, rook) and m.to_square not in cg.squares]
        if opts:
            best = min(o for o, _ in opts)
            for o, m in opts:
                if o == best:
                    add(m, ('rule', first), f"king distance {o} to {name(fin.fkt)}")
        return C
    if rule in ('MR1', 'MF1'):
        if bk == fin.corner:
            t = sq(F(rook), R(bk)) if fam == 'rank' else sq(F(bk), R(rook))
            for m in rook_moves(board):
                if m.to_square == t:
                    add(m, ('end',), 'instruction states: that is mate')
        return C
    if rule in ('MR2', 'MF2'):
        if bk == fin.other:
            if fam == 'rank':
                away = 1 if R(fin.corner) == 0 else -1
                t = sq(F(rook), R(rook) + away)
            else:
                away = 1 if F(fin.corner) == 0 else -1
                t = sq(F(rook) + away, R(rook))
            for m in rook_moves(board):
                if m.to_square == t:
                    add(m, ('only', 'MR1' if fam == 'rank' else 'MF1'))
        return C
    raise ValueError(rule)


# ----------------------------------------------------------- dispatching
def _run_from(board, rule, st):
    """'continue at that rule ... check the rules in order and use the first
    one that supplies a candidate.'"""
    k = rule_phase(rule)
    rules = PHASE_RULES.get(k) or FAMILY_RULES[(k, st.fin.family)]
    for r in rules[rules.index(rule):]:
        c = rule_cands(board, r, st)
        if c:
            return c
    raise InstructionGap(rule, board.fen(),
                         f"no rule from {rule} to {rules[-1]} supplies a candidate")


def _enter_from(board, k, st):
    """'proceed to phase k': enter the first phase >= k whose entry holds."""
    while k <= 5:
        if entry(board, k, st):
            if k in (4, 5) and st.fin is None:
                st = replace(st, fin=determine_fin(board, f'phase {k} entry'))
            first = PHASE_RULES[k][0] if k <= 3 else FAMILY_RULES[(k, st.fin.family)][0]
            return _run_from(board, first, st)
        k += 1
    raise InstructionGap('phase order', board.fen(),
                         "told to proceed but no remaining phase's entry condition holds")


def candidates(board, st):
    """All White moves the instructions allow now, given remembered state."""
    assert board.turn == WHITE
    kind = st.next[0]
    if kind == 'enter':
        return _enter_from(board, st.next[1], st)
    if kind == 'rule':
        return _run_from(board, st.next[1], st)
    if kind == 'only':
        c = rule_cands(board, st.next[1], st)
        if not c:
            raise InstructionGap(st.next[1], board.fen(),
                                 f"'play {st.next[1]}' but {st.next[1]} supplies no move")
        return c
    if kind == 'r2step2':
        return rule_cands(board, 'R2b', st)
    if kind == 'task':
        n = st.next[1]
        ms = mating_task_moves(board, n)
        if not ms:
            raise InstructionGap('mating task', board.fen(),
                                 f"no forced mate within remaining {n} White moves")
        return [Cand(m, 'mating task', ('task', n - 1),
                     replace(st, next=('task', n - 1)), f'{n} moves left') for m in ms]
    raise ValueError(st.next)


def after_black(board, cand):
    """Memory for White's next turn, after Black's reply has been played."""
    st = cand.state
    cont = cand.cont
    if cont == ('b4cond',):
        cont = ('enter', 3) if the_cage(board) is not None else ('rule', 'B1')
    if cont[0] == 'enter' and cont[1] in (4, 5) and st.fin is None:
        cg = the_cage(board)
        if cg is not None and cg.kinds() and connected(board):
            st = replace(st, fin=determine_fin(board, cand.rule + ' -> phase four'))
    return replace(st, next=cont)
