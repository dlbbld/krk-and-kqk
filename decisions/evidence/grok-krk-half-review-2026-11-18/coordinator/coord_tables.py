"""Coordinator check: walk every permitted game with the reviewer's frozen selector
(krk_half.py, unchanged) and write per-start.tsv and reached.tsv for
tools/high_level_review_compare.py. Written by the coordinator; it uses none of
the reviewer's measuring or comparing programs.

usage: coord_tables.py <folder with krk_half.py> <output folder>"""
import collections, sys
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
sys.setrecursionlimit(100000); sys.dont_write_bytecode = True
import chess
import krk_half as K


def board_of(wk, wr, bk, white=True):
    b = chess.Board(None); b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE)); b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if white else chess.BLACK; return b


starts = []
for wk in range(64):
    for wr in range(64):
        for bk in range(64):
            if len({wk, wr, bk}) == 3 and board_of(wk, wr, bk).is_valid(): starts.append((wk, wr, bk))
start_mem = K.Memory()
todo = [(s, start_mem) for s in starts]
seen = set(todo); problems = []; nodes = {}; optional_gaps = collections.Counter()
while todo:
    node = todo.pop(); (wk, wr, bk), mem = node
    b = board_of(wk, wr, bk); dec = K.select(b, mem)
    for g in dec.optional_gaps: optional_gaps[g.rule] += 1
    if dec.gap is not None or not dec.candidates:
        problems.append(('gap', b.fen(), mem.label(), dec.gap.rule if dec.gap else '', dec.gap.detail if dec.gap else '')); nodes[node] = None; continue
    edges = []
    for c in dec.candidates:
        b2 = b.copy(); b2.push(c.move); uci = c.move.uci()
        if b2.is_checkmate(): edges.append((uci, c.rule, 'mate', [])); continue
        if b2.is_game_over(): problems.append(('terminal', b.fen(), mem.label(), c.rule, uci)); edges.append((uci, c.rule, 'fail', [])); continue
        kids = []
        for r in b2.legal_moves:
            b3 = b2.copy(); b3.push(r)
            if not b3.rooks: problems.append(('rook lost', b.fen(), mem.label(), c.rule, uci + ' ' + r.uci())); kids.append(None); continue
            child = ((b3.king(chess.WHITE), next(iter(b3.pieces(chess.ROOK, chess.WHITE))), b3.king(chess.BLACK)), c.memory_after)
            kids.append(child)
            if child not in seen: seen.add(child); todo.append(child)
        edges.append((uci, c.rule, 'play', kids))
    nodes[node] = edges
L = {}; state = {}


def length(n):
    if n in L: return L[n]
    if state.get(n) == 1: problems.append(('cycle', str(n), '', '', '')); return None
    state[n] = 1; e = nodes.get(n); best = 0; ok = e is not None
    if ok:
        for uci, rule, kind, kids in e:
            if kind == 'mate': best = max(best, 1); continue
            if kind == 'fail' or any(k is None for k in kids): ok = False; break
            vals = [length(k) for k in kids]
            if any(v is None for v in vals): ok = False; break
            best = max(best, 1 + max(vals))
    state[n] = 2; L[n] = best if ok else None; return L[n]


with open(out + '/per-start.tsv', 'w') as f:
    for s in starts:
        n = (s, start_mem); v = length(n); e = nodes[n] or []
        f.write(f"{board_of(*s).fen()}\t{'-' if v is None else v}\t{' '.join(sorted({x[0] for x in e}))}\n")
def label(rule):
    """'2.F5 step 1' is written '2.F5(1)', the form of the author's graph; the file format allows no space."""
    w = rule.split()
    return f'{w[0]}({w[2]})' if len(w) == 3 and w[1] == 'step' else rule


reached = {}
for (s, mem), e in nodes.items():
    reached.setdefault(s, set()).update((x[0], x[1]) for x in (e or []))
with open(out + '/reached.tsv', 'w') as f:
    for s in sorted(reached):
        f.write(board_of(*s).fen() + '\t' + ' '.join(f'{u}:{label(r)}' for u, r in sorted(reached[s])) + '\n')
vals = [L[(s, start_mem)] for s in starts]
good = [v for v in vals if v is not None]
print('starts', len(starts), 'nodes', len(nodes), 'memories', len({m for _, m in nodes}), 'boards', len(reached))
print('all mate', len(good) == len(vals), 'not mating', len(vals) - len(good), 'max', max(good), 'sum', sum(good))
print('problems', len(problems), collections.Counter((p[0], p[3]) for p in problems).most_common(20))
for p in problems[:12]: print('  ', p)
print('optional gaps', optional_gaps.most_common())
print('rules', sorted(collections.Counter(x[1] for e in nodes.values() if e for x in e).items()))
print('memories', collections.Counter(m.label() for _, m in nodes).most_common())
print('edge moves with a mate claim that are not mate, or mates without a claim:',
      'see problems above; the walk treats chess results only')
