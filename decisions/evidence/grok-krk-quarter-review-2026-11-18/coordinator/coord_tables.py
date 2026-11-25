"""Coordinator check: walk every permitted game with the reviewer's frozen selector
(krk_quarter.py, unchanged) and write per-start.tsv and reached.tsv for
tools/high_level_review_compare.py. Written by the coordinator; it uses none of
the reviewer's measuring or comparing programs."""
import dataclasses, sys
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
sys.setrecursionlimit(100000)
import chess
import krk_quarter as K

def key(m): return dataclasses.astuple(m)
def board_of(wk, wr, bk, white=True):
    b = chess.Board(None); b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE)); b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if white else chess.BLACK; return b
starts = []
for wk in range(64):
    for wr in range(64):
        for bk in range(64):
            if len({wk, wr, bk}) == 3:
                b = board_of(wk, wr, bk)
                if b.is_valid(): starts.append((wk, wr, bk))
mems = {}; nodes = {}; order = []
def intern(m):
    k = key(m); mems.setdefault(k, m); return k
todo = [(s, intern(K.Memory())) for s in starts]
seen = set(todo); problems = []
while todo:
    node = todo.pop(); (wk, wr, bk), mk = node
    b = board_of(wk, wr, bk); dec = K.select_white(b, mems[mk].copy())
    if dec.gap is not None or not dec.candidates:
        problems.append(('gap', b.fen(), str(dec.gap))); nodes[node] = None; continue
    edges = []
    for c in dec.candidates:
        b2 = b.copy(); b2.push(c.move)
        if b2.is_checkmate(): edges.append((c.uci(), c.rule, 'mate', [])); continue
        if b2.is_game_over(): problems.append(('terminal', b.fen(), c.uci())); edges.append((c.uci(), c.rule, 'fail', [])); continue
        kids = []
        for r in b2.legal_moves:
            b3 = b2.copy(); b3.push(r)
            if not b3.rooks: problems.append(('rook lost', b.fen(), c.uci() + ' ' + r.uci())); kids.append(None); continue
            child = ((b3.king(chess.WHITE), next(iter(b3.pieces(chess.ROOK, chess.WHITE))), b3.king(chess.BLACK)),
                     intern(K.resolve_memory(b3, c.continuation)))
            kids.append(child)
            if child not in seen: seen.add(child); todo.append(child)
        edges.append((c.uci(), c.rule, 'play', kids))
    nodes[node] = edges
L = {}; state = {}
def length(n):
    if n in L: return L[n]
    if state.get(n) == 1: problems.append(('cycle', str(n), '')); return None
    state[n] = 1; e = nodes.get(n); best = 0; ok = e is not None
    if ok:
        for uci, rule, kind, kids in e:
            if kind == 'mate': best = max(best, 1); continue
            if kind == 'fail' or any(k is None for k in kids): ok = False; break
            vals = [length(k) for k in kids]
            if any(v is None for v in vals): ok = False; break
            best = max(best, 1 + max(vals))
    state[n] = 2; L[n] = best if ok else None; return L[n]
start_mem = intern(K.Memory())
with open(out + '/per-start.tsv', 'w') as f:
    for s in starts:
        n = (s, start_mem); v = length(n); e = nodes[n] or []
        f.write(f"{board_of(*s).fen()}\t{'-' if v is None else v}\t{' '.join(sorted({x[0] for x in e}))}\n")
reached = {}
for (s, mk), e in nodes.items():
    reached.setdefault(s, set()).update((x[0], x[1].split('/')[0]) for x in (e or []))
with open(out + '/reached.tsv', 'w') as f:
    for s in sorted(reached):
        f.write(board_of(*s).fen() + '\t' + ' '.join(f'{u}:{r}' for u, r in sorted(reached[s])) + '\n')
vals = [L[(s, start_mem)] for s in starts]
print('starts', len(starts), 'nodes', len(nodes), 'memories', len(mems), 'boards', len(reached), 'problems', len(problems), problems[:5])
print('all mate', all(v is not None for v in vals), 'max', max(v for v in vals if v is not None), 'sum', sum(v for v in vals if v is not None))
print('rules', sorted({x[1] for e in nodes.values() if e for x in e}))
