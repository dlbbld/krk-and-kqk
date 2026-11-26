"""Coordinator check: walk every permitted game with the reviewer's frozen selector
(kqk_knight_follow.py, unchanged) and write per-start.tsv and reached.tsv for
tools/high_level_review_compare.py. Written by the coordinator after the stage-two
freeze; it uses none of the reviewer's measuring or comparing programs.

usage: coord_tables.py <folder with kqk_knight_follow.py> <output folder>
"""
import sys, collections
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
sys.setrecursionlimit(100000); sys.dont_write_bytecode = True
import chess
import kqk_knight_follow as K


def board_of(wk, wq, bk, white=True):
    b = chess.Board(None); b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE)); b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if white else chess.BLACK; return b


starts = []
for wk in range(64):
    for wq in range(64):
        for bk in range(64):
            if len({wk, wq, bk}) == 3 and board_of(wk, wq, bk).is_valid(): starts.append((wk, wq, bk))
start_mem = K.Memory.enter(0)
todo = [(s, start_mem) for s in starts]
seen = set(todo); problems = []; nodes = {}; star = collections.Counter(); deep = []
STARRED = {'0.1', '3.1', '3.2', '3.3', '4.1', '4.2'}
while todo:
    node = todo.pop(); (wk, wq, bk), mem = node
    b = board_of(wk, wq, bk); sel = K.select(b, mem)
    if isinstance(sel, K.InstructionGap) or not sel.candidates:
        problems.append(('gap', b.fen(), mem.label(), getattr(sel, 'label', lambda: '')())); nodes[node] = None; continue
    if sel.rule in STARRED: star[(sel.rule, len(sel.candidates))] += 1
    edges = []
    for c in sel.candidates:
        b2 = b.copy(); b2.push(c.move)
        if b2.is_checkmate():
            if c.continuation.requires_black_reply(): deep.append((b.fen(), mem.label(), c.rule, c.uci()))
            edges.append((c.uci(), c.rule, 'mate', [])); continue
        if b2.is_game_over(): problems.append(('terminal', b.fen(), mem.label(), c.uci())); edges.append((c.uci(), c.rule, 'fail', [])); continue
        if not c.continuation.requires_black_reply(): problems.append(('mate claimed, no mate', b.fen(), mem.label(), c.uci()))
        kids = []
        for r in b2.legal_moves:
            b3 = b2.copy(); b3.push(r)
            if not b3.queens: problems.append(('queen lost', b.fen(), mem.label(), c.uci() + ' ' + r.uci())); kids.append(None); continue
            child = ((b3.king(chess.WHITE), next(iter(b3.pieces(chess.QUEEN, chess.WHITE))), b3.king(chess.BLACK)), c.continuation.resolve_after_black(b3))
            kids.append(child)
            if child not in seen: seen.add(child); todo.append(child)
        edges.append((c.uci(), c.rule, 'play', kids))
    nodes[node] = edges
L = {}; state = {}


def length(n):
    if n in L: return L[n]
    if state.get(n) == 1: problems.append(('cycle', str(n), '', '')); return None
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
reached = {}
for (s, mem), e in nodes.items():
    reached.setdefault(s, set()).update((x[0], x[1]) for x in (e or []))
with open(out + '/reached.tsv', 'w') as f:
    for s in sorted(reached):
        f.write(board_of(*s).fen() + '\t' + ' '.join(f'{u}:{r}' for u, r in sorted(reached[s])) + '\n')
vals = [L[(s, start_mem)] for s in starts]
print('starts', len(starts), 'states', len(nodes), 'memories', len({m for _, m in nodes}), 'boards', len(reached))
print('problems', len(problems), problems[:5])
print('mate under a rule that requires a Black reply', len(deep), deep[:5])
print('all mate', all(v is not None for v in vals), 'max', max(v for v in vals if v is not None), 'sum', sum(v for v in vals if v is not None),
      'starts with the maximum', sum(1 for v in vals if v == max(vals)))
print('rules', sorted({x[1] for e in nodes.values() if e for x in e}))
print('starred rules, (rule, number of moves) -> states', sorted(star.items()))
print('memories', collections.Counter(m.label() for _, m in nodes).most_common())
