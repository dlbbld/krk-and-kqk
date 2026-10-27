"""Generic exhaustive AND-OR harness for a move-selecting method (stage two).

The method is reached only through an *adapter* object (see `Adapter` below).
The harness never chooses White moves: at every White node it expands every
candidate the selector returns, and at every Black node every legal reply.

Graph
  W-node  key ('W', board_fen, state)                 White to move
  B-node  key ('B', board_fen, state, cont, rule)     Black to move, after the
          White candidate (state/cont/rule are the candidate's memory fields)
  The selector is a function of (board, state) only, so a node's future does
  not depend on how it was reached.  Path-dependent rules (repetition, the
  fifty-move limit) are evaluated on the graph afterwards:

  * cycles        -- non-trivial strongly connected components (Tarjan)
  * repetition    -- position identity = board_fen + side to move (no castling,
                     no en passant in this domain).  Nodes sharing a position
                     but holding different memory are distinct graph nodes; a
                     path visits a position k times iff it passes k such nodes
                     (or loops).  For every position held by >=2 nodes we test
                     reachability between them.  rep2(v): some path from v
                     contains a position twice; rep3(v): three times (claimable
                     threefold).  Both turns are covered because W- and B-nodes
                     are both checked.
  * fifty moves   -- the half-move clock starts at 0 and nothing resets it
                     except a capture (which already ends the KRK domain), so
                     the clock is the ply count from the start.  The longest
                     line from a start, in White moves, is hW(start); a claim is
                     available iff some line needs a 51st White move, i.e.
                     hW(start) > 50 (or infinite).

Per-node flags (bits below) are propagated to every ancestor, so a start's
flag set is the union over everything reachable from it: a failure on one
branch cannot be hidden by success elsewhere.
"""
import sys
from collections import deque

import chess

# ---------------------------------------------------------------- flag bits
FAIL_GAP = 1 << 0          # labelled instruction gap from the selector
FAIL_ERROR = 1 << 1        # selector raised something else (crash, no instruction)
FAIL_EMPTY = 1 << 2        # selector returned no candidate without raising
FAIL_ILLEGAL = 1 << 3      # selector returned an illegal move
FAIL_STALEMATE = 1 << 4
FAIL_MATERIAL = 1 << 5     # material lost (KRK: rook captured)
FAIL_CYCLE = 1 << 6        # node lies on / reaches a cycle of the method graph
REP2 = 1 << 7              # a position can occur twice (not a draw by itself)
REP3 = 1 << 8              # claimable threefold repetition reachable
DEEP_RED = 1 << 9          # White move ended the game, rule required a reply
TERM_CLAIM = 1 << 10       # rule states the move is mate/terminal, it is not
ONE_MULTI = 1 << 11        # starred rule supplied several moves
ONE_NONE = 1 << 12         # starred rule applied/was required but supplied none
EXIT_MISMATCH = 1 << 13    # stated phase exit state does not hold
TASK_LIMIT = 1 << 14       # adapter-specific budget audit (KRK: mating task)
MATE = 1 << 15             # a checkmate is reachable (informational)
REP2_W = 1 << 16           # twofold on a White-to-move position
REP2_B = 1 << 17           # twofold on a Black-to-move position
REP3_W = 1 << 18
REP3_B = 1 << 19
AUDIT_OTHER = 1 << 20      # any other adapter audit finding

FLAG_NAMES = {
    FAIL_GAP: 'instruction_gap', FAIL_ERROR: 'selector_error',
    FAIL_EMPTY: 'no_candidate', FAIL_ILLEGAL: 'illegal_candidate',
    FAIL_STALEMATE: 'stalemate', FAIL_MATERIAL: 'material_lost',
    FAIL_CYCLE: 'method_graph_cycle', REP2: 'twofold_reachable',
    REP3: 'threefold_claimable', DEEP_RED: 'DEEP_RED_continuation_mismatch',
    TERM_CLAIM: 'terminal_claim_not_fulfilled', ONE_MULTI: 'one_move_claim_several',
    ONE_NONE: 'one_move_claim_none', EXIT_MISMATCH: 'phase_exit_state_mismatch',
    TASK_LIMIT: 'task_budget_exceeded', MATE: 'mate_reachable',
    REP2_W: 'twofold_white_to_move', REP2_B: 'twofold_black_to_move',
    REP3_W: 'threefold_white_to_move', REP3_B: 'threefold_black_to_move',
    AUDIT_OTHER: 'other_audit_finding',
}
CHESS_FAILURES = (FAIL_GAP | FAIL_ERROR | FAIL_EMPTY | FAIL_ILLEGAL | FAIL_STALEMATE
                  | FAIL_MATERIAL | FAIL_CYCLE | REP3)
INF = 10 ** 9
FIFTY_WHITE_MOVES = 50


def flag_list(bits):
    return [n for b, n in sorted(FLAG_NAMES.items()) if bits & b]


class Adapter:
    """Interface the harness uses.  Subclasses wrap one method."""
    gap_exceptions = ()

    def initial_state(self):
        raise NotImplementedError

    def candidates(self, board, state):
        """List of objects with .move .rule .cont .state (selector output)."""
        raise NotImplementedError

    def after_black(self, board, cand):
        raise NotImplementedError

    def gap_rule(self, exc):
        return getattr(exc, 'rule', '?')

    def material_lost(self, board):
        return False

    def terminal_authorized(self, cand):
        """True if the instructions authorise the game to end with this move."""
        return False

    def claims_terminal(self, cand):
        """True if the instructions state that this move ends the game (mate)."""
        return False

    def starred(self, rule):
        return False

    def phase_of_state(self, state):
        return None

    def phase_of_cand(self, cand):
        return None

    def exit_state_ok(self, phase, board, state, mate):
        return True

    def white_audit(self, board, state, cands, gap):
        """Extra findings at a White node: list of (flag_bit, rule, detail)."""
        return []

    def describe_state(self, state):
        return repr(state)


def pos_key(fen_board, turn_white):
    return fen_board + (' w' if turn_white else ' b')


class Graph:
    """Explored method graph for a set of starts (one shard / chunk)."""

    def __init__(self, adapter):
        self.ad = adapter
        self.ids = {}           # key -> id
        self.keys = []          # id -> key
        self.children = []      # id -> list of child ids
        self.elabel = []        # id -> list of edge labels (parallel to children)
        self.own = []           # id -> own flag bits
        self.term = []          # id -> terminal code or None
        self.notes = []         # id -> list of (flag, rule, detail) findings
        self.istate = {}        # interning of state objects
        self.own_d = []         # id -> detail bits: one bit per (finding, rule) label
        self.dreg = {}          # label -> bit index

    # -- nodes ---------------------------------------------------------------
    def _node(self, key):
        i = self.ids.get(key)
        if i is None:
            i = len(self.keys)
            self.ids[key] = i
            self.keys.append(key)
            self.children.append(None)
            self.elabel.append(None)
            self.own.append(0)
            self.term.append(None)
            self.notes.append(None)
            self.own_d.append(0)
        return i

    def _intern(self, s):
        try:
            return self.istate.setdefault(s, s)
        except TypeError:
            return s

    def w_key(self, board, state):
        return ('W', board.board_fen(), self._intern(state))

    def root(self, fen):
        b = chess.Board(fen)
        return self._node(self.w_key(b, self.ad.initial_state()))

    def dlabel(self, flag, rule):
        return f'{FLAG_NAMES[flag]}|{rule}'

    def _note(self, i, flag, rule, detail):
        self.own[i] |= flag
        lab = self.dlabel(flag, rule)
        b = self.dreg.setdefault(lab, len(self.dreg))
        self.own_d[i] |= 1 << b
        if self.notes[i] is None:
            self.notes[i] = []
        self.notes[i].append((flag, rule, detail))

    # -- expansion -----------------------------------------------------------
    def explore(self, root_ids):
        stack = [r for r in root_ids if self.children[r] is None]
        while stack:
            i = stack.pop()
            if self.children[i] is not None:
                continue
            kids = self._expand(i)
            for c in kids:
                if self.children[c] is None:
                    stack.append(c)

    def _expand(self, i):
        key = self.keys[i]
        ad = self.ad
        kids, labels = [], []
        if key[0] == 'W':
            _, bf, state = key
            board = chess.Board(bf + ' w - - 0 1')
            if ad.material_lost(board):
                self.term[i] = 'material_lost'
                self._note(i, FAIL_MATERIAL, None, 'material lost')
            elif isinstance(state, GapMarker):
                self.term[i] = 'gap'
                self._note(i, FAIL_GAP, state.rule, state.detail)
            else:
                gap = None
                cands = []
                try:
                    cands = list(ad.candidates(board, state))
                except ad.gap_exceptions as g:
                    gap = g
                    self.term[i] = 'gap'
                    self._note(i, FAIL_GAP, ad.gap_rule(g), str(g))
                except Exception as e:  # selector crash / no instruction: a finding
                    self.term[i] = 'error'
                    self._note(i, FAIL_ERROR, None, f'{type(e).__name__}: {e}')
                for flag, rule, detail in ad.white_audit(board, state, cands, gap):
                    self._note(i, flag, rule, detail)
                if gap is None and self.term[i] is None:
                    if not cands:
                        self.term[i] = 'empty'
                        self._note(i, FAIL_EMPTY, None, 'selector returned no candidate')
                    rules = sorted({c.rule for c in cands})
                    if len(rules) > 1:
                        self._note(i, AUDIT_OTHER, '/'.join(rules), 'candidates from several rules')
                    if len(cands) > 1 and any(ad.starred(r) for r in rules):
                        self._note(i, ONE_MULTI, rules[0],
                                   f'{len(cands)} moves: ' + ','.join(sorted(c.move.uci() for c in cands)))
                    p_old = ad.phase_of_state(state)
                    for c in cands:
                        p_new = ad.phase_of_cand(c)
                        if p_old is not None and p_new != p_old and not ad.exit_state_ok(p_old, board, state, False):
                            self._note(i, EXIT_MISMATCH, f'phase {p_old}',
                                       f'phase {p_old} left (next move {c.rule}) but stated exit state does not hold')
                            break
                    for c in cands:
                        if c.move not in board.legal_moves:
                            self._note(i, FAIL_ILLEGAL, c.rule, 'illegal move ' + c.move.uci())
                            continue
                        b2 = board.copy(stack=False)
                        b2.push(c.move)
                        k = ('B', b2.board_fen(), self._intern(c.state), c.cont, c.rule)
                        kids.append(self._node(k))
                        labels.append((c.move.uci(), c.rule))
        else:
            _, bf, cstate, cont, rule = key
            board = chess.Board(bf + ' b - - 0 1')
            cand = CandView(None, rule, cont, cstate)
            phase = ad.phase_of_cand(cand)
            if board.is_checkmate():
                self.term[i] = 'mate'
                self.own[i] |= MATE
                if not ad.terminal_authorized(cand):
                    self._note(i, DEEP_RED, rule, 'checkmate by a rule that requires a Black reply and continuation')
                if not ad.exit_state_ok(phase, board, cstate, True):
                    self._note(i, EXIT_MISMATCH, f'phase {phase}', f'mate by {rule}: stated exit state does not hold')
            elif board.is_stalemate():
                self.term[i] = 'stalemate'
                self._note(i, FAIL_STALEMATE, rule, 'stalemate')
                if not ad.terminal_authorized(cand):
                    self._note(i, DEEP_RED, rule, 'stalemate by a rule that requires a Black reply and continuation')
                if ad.claims_terminal(cand):
                    self._note(i, TERM_CLAIM, rule, 'rule states mate; position is stalemate')
            else:
                if ad.claims_terminal(cand):
                    self._note(i, TERM_CLAIM, rule, 'rule states mate; Black still has a move')
                for m in board.legal_moves:
                    b2 = board.copy(stack=False)
                    b2.push(m)
                    if ad.material_lost(b2):
                        st2 = None
                    else:
                        try:
                            st2 = ad.after_black(b2, cand)
                        except ad.gap_exceptions as g:
                            st2 = GapMarker(ad.gap_rule(g), str(g))
                        except Exception as e:
                            st2 = GapMarker('after_black error', f'{type(e).__name__}: {e}')
                    k = ('W', b2.board_fen(), self._intern(st2))
                    kids.append(self._node(k))
                    labels.append((m.uci(), None))
        self.children[i] = kids
        self.elabel[i] = labels
        return kids

    # -- analysis ------------------------------------------------------------
    def analyse(self):
        n = len(self.keys)
        comp, comps = tarjan(n, self.children)
        self.comp = comp
        cyc = [False] * len(comps)
        for ci, members in enumerate(comps):
            if len(members) > 1 or members[0] in self.children[members[0]]:
                cyc[ci] = True
        self.cyclic_comp = cyc
        # repetition: groups of nodes sharing a position
        groups = {}
        for i, k in enumerate(self.keys):
            groups.setdefault(pos_key(k[1], k[0] == 'W'), []).append(i)
        rep_own = [0] * n
        self.rep_pairs = 0
        multi = [g for g in groups.values() if len(g) > 1]
        self.multi_groups = len(multi)
        for g in multi:
            gset = set(g)
            reach = {}
            for u in g:
                reach[u] = self._reach_members(u, gset)
            for u in g:
                if reach[u]:
                    self.rep_pairs += 1
            for u in g:
                if reach[u]:
                    rep_own[u] |= REP2 | (REP2_W if self.keys[u][0] == 'W' else REP2_B)
                    if any(reach[w] for w in reach[u]):
                        rep_own[u] |= REP3 | (REP3_W if self.keys[u][0] == 'W' else REP3_B)
        for ci, members in enumerate(comps):    # a loop repeats its positions forever
            if cyc[ci]:
                for u in members:
                    w = self.keys[u][0] == 'W'
                    rep_own[u] |= REP2 | REP3 | ((REP2_W | REP3_W) if w else (REP2_B | REP3_B))
                    self.own[u] |= FAIL_CYCLE
        self.rep_own = rep_own
        for u in range(n):
            self.own[u] |= rep_own[u]
        # propagation in reverse topological order (Tarjan emits sinks first)
        flags = [0] * n
        dflags = [0] * n
        h = [0] * n
        for ci, members in enumerate(comps):
            f = 0
            d = 0
            hh = 0
            for u in members:
                f |= self.own[u]
                d |= self.own_d[u]
                for c in self.children[u]:
                    if comp[c] != ci:
                        f |= flags[c]
                        d |= dflags[c]
            if cyc[ci]:
                hh = INF
            else:
                u = members[0]
                best = 0
                for c in self.children[u]:
                    best = max(best, h[c])
                hh = best + (1 if self.keys[u][0] == 'W' and self.children[u] else 0)
                hh = min(hh, INF)
            for u in members:
                flags[u] = f
                dflags[u] = d
                h[u] = hh
        self.flags = flags
        self.dflags = dflags
        self.h = h

    def _reach_members(self, u, gset):
        """Members of gset reachable from u by a path of length >= 1."""
        found = set()
        seen = set()
        dq = deque(self.children[u])
        while dq:
            v = dq.popleft()
            if v in seen:
                continue
            seen.add(v)
            if v in gset:
                found.add(v)
            dq.extend(self.children[v])
        return found

    # -- witnesses -----------------------------------------------------------
    def path_to_own(self, root, bit):
        """Shortest path root -> a node whose own flags contain bit."""
        return self._bfs(root, lambda v: self.own[v] & bit)

    def path_to_label(self, root, label):
        b = 1 << self.dreg[label]
        return self._bfs(root, lambda v: self.own_d[v] & b)

    def labels_of(self, dbits):
        return [lab for lab, b in self.dreg.items() if dbits >> b & 1]

    def _bfs(self, src, goal, start_inclusive=True):
        par = {src: None}
        dq = deque([src])
        if start_inclusive and goal(src):
            return [src]
        while dq:
            v = dq.popleft()
            for c in self.children[v]:
                if c not in par:
                    par[c] = v
                    if goal(c):
                        p = [c]
                        while par[p[-1]] is not None:
                            p.append(par[p[-1]])
                        return p[::-1]
                    dq.append(c)
        return None

    def repetition_witness(self, root, times):
        """Path from root visiting one position `times` times (2 or 3)."""
        bit = REP3 if times == 3 else REP2
        p = self.path_to_own(root, bit)
        if p is None:
            return None
        u = p[-1]
        pk = pos_key(self.keys[u][1], self.keys[u][0] == 'W')
        same = lambda v: pos_key(self.keys[v][1], self.keys[v][0] == 'W') == pk
        cur = u
        for step in range(times - 1):
            if times == 3 and step == 0:
                # second visit must still allow a third
                nxt = self._bfs(cur, lambda v: same(v) and (self.rep_own[v] & REP2), False)
            else:
                nxt = self._bfs(cur, same, False)
            if nxt is None:
                return None
            p += nxt[1:]
            cur = p[-1]
        return p

    def cycle_witness(self, root):
        """Path root -> node on a cycle, then once around the cycle."""
        p = self.path_to_own(root, FAIL_CYCLE)
        if p is None:
            return None
        u = p[-1]
        par = {}
        dq = deque()
        for c in self.children[u]:
            if c not in par:
                par[c] = u
                dq.append(c)
        while dq and u not in par:
            v = dq.popleft()
            for c in self.children[v]:
                if c not in par:
                    par[c] = v
                    dq.append(c)
        if u not in par:
            return None
        loop = [u]
        v = par[u]
        while v != u:
            loop.append(v)
            v = par[v]
        loop.append(u)
        return p + loop[::-1][1:]

    def longest_path(self, root):
        """A line attaining h(root) (only meaningful without cycles)."""
        p = [root]
        v = root
        while self.children[v]:
            if self.h[v] >= INF:
                return None
            v = max(self.children[v], key=lambda c: self.h[c])
            p.append(v)
        return p

    def edge(self, a, b):
        j = self.children[a].index(b)
        return self.elabel[a][j]


class GapMarker:
    __slots__ = ('rule', 'detail')

    def __init__(self, rule, detail):
        self.rule, self.detail = rule, detail

    def __eq__(self, o):
        return isinstance(o, GapMarker) and (self.rule, self.detail) == (o.rule, o.detail)

    def __hash__(self):
        return hash(('gap', self.rule, self.detail))

    def __repr__(self):
        return f'GapMarker({self.rule!r})'


class CandView:
    __slots__ = ('move', 'rule', 'cont', 'state')

    def __init__(self, move, rule, cont, state):
        self.move, self.rule, self.cont, self.state = move, rule, cont, state


def tarjan(n, children):
    """Iterative Tarjan SCC.  Returns (comp id per node, components in reverse
    topological order: every edge leaving a component points to an earlier one)."""
    index = [-1] * n
    low = [0] * n
    onst = [False] * n
    comp = [-1] * n
    st = []
    comps = []
    idx = 0
    for s in range(n):
        if index[s] != -1:
            continue
        work = [(s, 0)]
        index[s] = low[s] = idx
        idx += 1
        st.append(s)
        onst[s] = True
        while work:
            v, pi = work[-1]
            ch = children[v]
            if pi < len(ch):
                work[-1] = (v, pi + 1)
                w = ch[pi]
                if index[w] == -1:
                    index[w] = low[w] = idx
                    idx += 1
                    st.append(w)
                    onst[w] = True
                    work.append((w, 0))
                elif onst[w]:
                    if index[w] < low[v]:
                        low[v] = index[w]
            else:
                work.pop()
                if work:
                    u = work[-1][0]
                    if low[v] < low[u]:
                        low[u] = low[v]
                if low[v] == index[v]:
                    members = []
                    while True:
                        w = st.pop()
                        onst[w] = False
                        comp[w] = len(comps)
                        members.append(w)
                        if w == v:
                            break
                    comps.append(members)
    return comp, comps


def line_to_text(g, path, root_fen):
    """Render a node path as SAN/PGN movetext with rule comments and the FEN and
    method memory before every White move."""
    board = chess.Board(root_fen)
    rows = []
    sans = []
    for a, b in zip(path, path[1:]):
        uci, rule = g.edge(a, b)
        m = chess.Move.from_uci(uci)
        if g.keys[a][0] == 'W':
            rows.append(dict(fen=board.fen(), move=board.san(m), uci=uci, rule=rule,
                             memory=g.ad.describe_state(g.keys[a][2])))
            sans.append((board.fullmove_number, 'W', board.san(m), rule))
        else:
            if rows:
                rows[-1]['black'] = board.san(m)
            sans.append((board.fullmove_number, 'B', board.san(m), None))
        board.push(m)
    pgn = []
    for num, side, san, rule in sans:
        if side == 'W':
            pgn.append(f'{num}. {san} {{{rule}}}')
        else:
            if not pgn:
                pgn.append(f'{num}...')
            pgn.append(san)
    end = dict(fen=board.fen(), checkmate=board.is_checkmate(), stalemate=board.is_stalemate())
    return rows, ' '.join(pgn), end
