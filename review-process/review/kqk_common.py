"""Shared mechanics, exploration and controller comparison for the KQK
document models. Imports no repository code. Squares are (file, rank), 0-7.

A method model supplies candidates(pos, memory) -> [(move, rule, next)],
where pos = (white king, queen, black king), a move is (piece, from, to),
and `next` is the remembered state after Black's reply (('done',) after a
move the text announces as mate). It may count gaps in GAPS.
"""
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = 'abcdefgh'
KING_STEPS = [(df, dr) for df in (-1, 0, 1) for dr in (-1, 0, 1) if df or dr]
QUEEN_DIRS = KING_STEPS
CORNERS = [(0, 0), (0, 7), (7, 0), (7, 7)]
GAPS = Counter()
NOTES = Counter()


def name(s):
    return FILES[s[0]] + str(s[1] + 1)


def sq(text):
    return (FILES.index(text[0]), int(text[1]) - 1)


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def on_board(f, r):
    return 0 <= f < 8 and 0 <= r < 8


def sign(x):
    return (x > 0) - (x < 0)


def tr(s):
    return (s[1], s[0])


def tpos(pos):
    return tuple(tr(s) for s in pos)


def tmove(m):
    return (m[0], tr(m[1]), tr(m[2]))


def queen_attacks(q, blockers):
    out = set()
    for df, dr in QUEEN_DIRS:
        f, r = q[0] + df, q[1] + dr
        while on_board(f, r):
            out.add((f, r))
            if (f, r) in blockers:
                break
            f, r = f + df, r + dr
    return out


def black_in_check(wk, wq, bk):
    return bk in queen_attacks(wq, {wk, bk})


def black_moves(wk, wq, bk):
    out = []
    attacked = queen_attacks(wq, {wk})
    for df, dr in KING_STEPS:
        t = (bk[0] + df, bk[1] + dr)
        if not on_board(*t) or cheb(t, wk) <= 1:
            continue
        if t == wq or t not in attacked:
            out.append(t)
    return out


def white_moves(wk, wq, bk):
    out = []
    for df, dr in KING_STEPS:
        t = (wk[0] + df, wk[1] + dr)
        if on_board(*t) and t != wq and cheb(t, bk) > 1:
            out.append(('K', wk, t))
    for t in queen_attacks(wq, {wk, bk}):
        if t not in (wk, bk):
            out.append(('Q', wq, t))
    return out


def queen_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'Q']


def king_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'K']


def apply(pos, m):
    return (m[2], pos[1], pos[2]) if m[0] == 'K' else (pos[0], m[2], pos[2])


def uci(m):
    return name(m[1]) + name(m[2])


def fen(pos):
    wk, wq, bk = pos
    rows = []
    for r in range(7, -1, -1):
        row, empty = '', 0
        for f in range(8):
            piece = {wk: 'K', wq: 'Q', bk: 'k'}.get((f, r))
            if piece:
                row += (str(empty) if empty else '') + piece
                empty = 0
            else:
                empty += 1
        rows.append(row + (str(empty) if empty else ''))
    return '/'.join(rows) + ' w - - 0 1'


def from_fen(text):
    import chess
    b = chess.Board(text)
    f = lambda s: (chess.square_file(s), chess.square_rank(s))
    return (f(b.king(chess.WHITE)), f(next(iter(b.pieces(chess.QUEEN, chess.WHITE)))), f(b.king(chess.BLACK)))


def legal_starts():
    squares = [(f, r) for r in range(8) for f in range(8)]
    for wk in squares:
        for wq in squares:
            for bk in squares:
                if len({wk, wq, bk}) == 3 and cheb(wk, bk) > 1 and not black_in_check(wk, wq, bk):
                    yield (wk, wq, bk)


def check_mechanics():
    import chess
    n = 0
    for pos in legal_starts():
        board = chess.Board(fen(pos))
        if {uci(m) for m in white_moves(*pos)} != {m.uci() for m in board.legal_moves}:
            raise SystemExit(f'White move mismatch at {fen(pos)}')
        for m in white_moves(*pos):
            b = board.copy(stack=False)
            b.push(chess.Move.from_uci(uci(m)))
            after = apply(pos, m)
            if {name(t) for t in black_moves(*after)} != {x.uci()[2:] for x in b.legal_moves}:
                raise SystemExit(f'Black reply mismatch at {fen(pos)} after {uci(m)}')
            if black_in_check(*after) != b.is_check():
                raise SystemExit(f'check mismatch at {fen(pos)} after {uci(m)}')
            n += 1
    return n


# ---- Cages shared by the half-board methods --------------------------------

def rank_cage(wk, wq, bk):
    qr = wq[1]
    if not ((bk[1] > qr > wk[1]) or (bk[1] < qr < wk[1])):
        return None
    return 7 - qr if bk[1] > qr else qr


def file_cage(wk, wq, bk):
    return rank_cage(tr(wk), tr(wq), tr(bk))


def any_cage(pos):
    return rank_cage(*pos) is not None or file_cage(*pos) is not None


def empty_edge_lines(wk, bk):
    lines = []
    for r in (0, 7):
        if wk[1] != r and bk[1] != r:
            lines.append(('rank', r))
    for f in (0, 7):
        if wk[0] != f and bk[0] != f:
            lines.append(('file', f))
    return lines


def on_line(s, line):
    return s[1] == line[1] if line[0] == 'rank' else s[0] == line[1]


def knight_distance(a, b):
    return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]


def opposition(a, b):
    return (a[0] == b[0] and abs(a[1] - b[1]) == 2) or (a[1] == b[1] and abs(a[0] - b[0]) == 2)


# ---- Exploration -----------------------------------------------------------

def explore(candidates):
    roots = list(legal_starts())
    graph, failures = {}, defaultdict(set)
    stack = [(p, ('start',)) for p in roots]
    while stack:
        state = stack.pop()
        if state in graph:
            continue
        pos, memory = state
        cands = candidates(pos, memory)
        if not cands:
            failures['no move'].add(state)
            graph[state] = []
            continue
        out = []
        for m, rule, nxt in cands:
            after = apply(pos, m)
            replies = black_moves(*after)
            if not replies:
                if black_in_check(*after):
                    out.append((m, rule, nxt, None))
                else:
                    failures['stalemate'].add(state)
                    out.append((m, rule, nxt, 'fail'))
                continue
            if nxt == ('done',):
                failures['announced mate is not mate'].add(state)
            children = []
            for b in replies:
                if b == after[1]:
                    failures['queen lost'].add(state)
                    children.append('fail')
                    continue
                child = ((after[0], after[1], b), nxt)
                children.append(child)
                stack.append(child)
            out.append((m, rule, nxt, children))
        graph[state] = out
    return roots, graph, failures


def longest(graph):
    value, colour, cyclic = {}, {}, 0
    inf = float('inf')
    for start in graph:
        if start in value:
            continue
        work = [(start, False)]
        while work:
            s, done = work.pop()
            if done:
                best = 0 if graph[s] else inf
                for _, _, _, ch in graph[s]:
                    if ch is None:
                        best = max(best, 1)
                    elif ch == 'fail':
                        best = inf
                    else:
                        for c in ch:
                            best = max(best, (inf if c == 'fail' else value.get(c, inf)) + 1)
                value[s] = best
                colour[s] = 2
                continue
            if colour.get(s):
                continue
            colour[s] = 1
            work.append((s, True))
            for _, _, _, ch in graph[s]:
                if isinstance(ch, list):
                    for c in ch:
                        if c == 'fail':
                            continue
                        if colour.get(c) == 1:
                            cyclic += 1
                        elif not colour.get(c):
                            work.append((c, False))
    return value, cyclic


def real_repetitions(graph):
    """Boards that occur twice on one actual line (either side to move).

    Only boards on a cycle of the board-only projection can repeat, and a
    repeating line stays inside that cycle's strongly connected component,
    so the state search is confined to it. Returns {key: example states}.
    """
    succ = {s: [c for _, _, _, ch in out if isinstance(ch, list) for c in ch if c != 'fail']
            for s, out in graph.items()}
    keys = defaultdict(set)   # board key -> states at it, or states producing it
    starts = {}               # (key, state) -> where the search for a repeat begins
    proj = defaultdict(set)   # projected graph on board keys
    for s, out in graph.items():
        w = ('w', s[0])
        keys[w].add(s)
        starts[(w, s)] = succ[s]
        for m, _, _, ch in out:
            b = ('b', apply(s[0], m))
            keys[b].add(s)
            starts[(b, s)] = [x for x in ch if x != 'fail'] if isinstance(ch, list) else []
            proj[w].add(b)
            if isinstance(ch, list):
                for c in ch:
                    if c != 'fail':
                        proj[b].add(('w', c[0]))
    index, low, comp, stack, on, counter = {}, {}, {}, [], set(), [0]
    for root in list(proj):
        if root in index:
            continue
        work = [(root, iter(proj[root]))]
        index[root] = low[root] = counter[0]; counter[0] += 1
        stack.append(root); on.add(root)
        while work:
            v, it = work[-1]
            advanced = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = counter[0]; counter[0] += 1
                    stack.append(w); on.add(w)
                    work.append((w, iter(proj.get(w, ()))))
                    advanced = True
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                members = []
                while True:
                    w = stack.pop(); on.discard(w); members.append(w)
                    if w == v:
                        break
                for w in members:
                    comp[w] = (v, len(members))
    found = {}
    for key, states in keys.items():
        cid, size = comp.get(key, (None, 1))
        if size < 2 or len(states) < 2:
            continue
        inside = lambda st: comp.get(('w', st[0]), (None,))[0] == cid
        for s in states:
            seen, work = set(), [c for c in starts[(key, s)] if inside(c)]
            while work:
                c = work.pop()
                if c in seen:
                    continue
                seen.add(c)
                if c in states:
                    found[key] = (s, c)
                    break
                work.extend(x for x in succ[c] if inside(x))
            if key in found:
                break
    return found


def summarise(roots, graph, failures, starred=()):
    value, cyclic = longest(graph)
    vals = [value[(p, ('start',))] for p in roots]
    ok = [v for v in vals if v != float('inf')]
    complete = len(ok) == len(roots)
    per_state = Counter()
    for out in graph.values():
        rules = Counter(r for _, r, _, _ in out)
        for r, n in rules.items():
            per_state[(r, n == 1)] += 1
    return value, {
        'legal starts': len(roots),
        'starts mating under every choice and reply': len(ok),
        'max L(s)': max(ok) if complete else None,
        'mean L(s)': sum(ok) / len(ok) if complete else None,
        'model states (White to move)': len(graph),
        'failures': {k: len(v) for k, v in failures.items()},
        'failure examples': {k: [(fen(s[0]), s[1]) for s in sorted(v)[:3]] for k, v in failures.items()},
        'state cycles': cyclic,
        'gaps': dict(GAPS),
        'notes': dict(NOTES),
        'starred rules giving several moves (states)': {r: n for (r, one), n in per_state.items()
                                                       if r in starred and not one},
        'unstarred rules always giving one move': sorted(
            r for r in {r for r, _ in per_state} if r not in starred and per_state.get((r, False), 0) == 0),
        'mating moves by rule': dict(Counter(r for out in graph.values() for _, r, _, ch in out if ch is None)),
    }


def compare(graph, value, roots, args, label_of=lambda text: text.split()[0], extra=None):
    """Two-way comparison with the controller graph, per position.

    Each model state must have a controller node at the same position with
    the identical set of (move, rule[, extra]); every controller node must be
    matched by some model state. `extra(rule, model_next, controller_child_memory)`
    optionally adds a continuation component to both signatures.
    """
    lines = subprocess.run(args, check=True, capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
    nodes, edges, header = {}, defaultdict(set), {}
    for line in lines:
        f = line.split('\t')
        if f[0] in ('source', 'method'):
            header[f[0]] = f[1]
        elif f[0] == 'node':
            nodes[int(f[1])] = (f[2] == '1', f[4], f[5], f[6])
        elif f[0] == 'edge':
            edges[int(f[1])].add((f[3], label_of(f[6]), None if f[5] == '-' else int(f[5])))
    by_fen = defaultdict(list)
    for i, (root, val, fen_, mem) in nodes.items():
        sig = frozenset((mv, rule, extra(rule, None, nodes[c][3]) if extra and c is not None else None)
                        for mv, rule, c in edges[i])
        by_fen[fen_].append((sig, root, val, i))
    unmatched, matched, values_differ = [], set(), []
    for (pos, memory), out in graph.items():
        sig = frozenset((uci(m), rule, extra(rule, nxt, None) if extra and ch is not None else None)
                        for m, rule, nxt, ch in out)
        hits = [h for h in by_fen.get(fen(pos), []) if h[0] == sig]
        if not hits:
            unmatched.append({'fen': fen(pos), 'memory': memory, 'model': sorted(map(str, sig)),
                              'controller': [sorted(map(str, h[0])) for h in by_fen.get(fen(pos), [])]})
        for h in hits:
            matched.add(h[3])
        if memory == ('start',):
            root = [h for h in by_fen.get(fen(pos), []) if h[1]]
            if root and str(value[(pos, memory)]) != root[0][2] and len(values_differ) < 5:
                values_differ.append((fen(pos), value[(pos, memory)], root[0][2]))
    kinds = Counter((u['memory'][0], ' '.join(sorted({x.split("'")[3] for x in u['model']})) if u['model'] else '-')
                    for u in unmatched)
    return {
        'controller': {**header, 'nodes': len(nodes)},
        'model states without an identical controller node': len(unmatched),
        'by model memory and rules': {f'{a} | {b}': n for (a, b), n in kinds.most_common(25)},
        'controller nodes matched': len(matched),
        'controller nodes unmatched': len(nodes) - len(matched),
        'unmatched controller examples': [
            (nodes[i][2], nodes[i][3], sorted(map(str, edges_sig)))
            for i, edges_sig in [(i, {(e[0], e[1]) for e in edges[i]}) for i in nodes if i not in matched][:6]],
        'root value differences (first 5)': values_differ,
        'examples': unmatched[:8],
    }


def report(summary, comparison):
    print(json.dumps({**summary, 'comparison': comparison}, indent=1, default=str))
