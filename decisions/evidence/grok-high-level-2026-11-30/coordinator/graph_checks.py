#!/usr/bin/env python3
"""Coordinator recheck of Grok's Knight Follow findings on the author's exported graph.

usage: graph_checks.py <author-graph.tsv>
Reads the graph only and chooses no move. Reports
  1. for the board Ka1, Qc4 against Ka7: the rules and moves at the fresh start and in every other remembered state;
  2. every board on which 4.3 is played: the White king's square and whether it is a corner;
  3. for the start Kb8, Qd2 against Kc6: the longest defence after each permitted first move;
  4. for the start Ka1, Qb6 against Ke1: the White move after 1.Qb2 Kd1 and after 1.Qb2 Kf1, and the start's longest defence.
"""
import sys, collections
import chess

nodes, edges = {}, collections.defaultdict(list)
for raw in open(sys.argv[1]):
    f = raw.rstrip('\n').split('\t')
    if f[0] == 'node':
        nodes[int(f[1])] = (f[2] == '1', int(f[4]), f[5].split()[0], f[6])
    elif f[0] == 'edge':
        edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5]), f[6].split()[0]))
by_board = collections.defaultdict(list)
for n, (root, value, board, state) in nodes.items():
    by_board[board].append(n)


def moves(n):
    out = collections.defaultdict(dict)
    for w, b, t, rule in edges[n]:
        out[(w, rule)][b] = t
    return out


def after(n, w):
    """Longest defence counted from White's move w in node n."""
    best = 0
    for (mv, rule), replies in moves(n).items():
        if mv == w:
            best = max(best, 1 + max((nodes[t][1] if t is not None else 0) for t in replies.values()))
    return best


print('1. Board 8/k7/8/8/2Q5/8/8/K7 (Ka1, Qc4 against Ka7)')
for n in by_board['8/k7/8/8/2Q5/8/8/K7']:
    root, value, board, state = nodes[n]
    print(f"   {'fresh start' if root else 'reached later'}: {state}; moves {sorted(f'{w}:{r}' for w, r in moves(n))}; longest defence {value}")

print('2. Boards on which 4.3 is played')
seen = collections.Counter()
for n in nodes:
    for (w, rule) in moves(n):
        if rule == '4.3':
            b = chess.Board(nodes[n][2] + ' w - - 0 1')
            k = b.king(chess.WHITE)
            seen[(nodes[n][2], w, chess.square_name(k), k in (chess.A1, chess.H1, chess.A8, chess.H8))] += 1
for (board, w, k, corner), count in sorted(seen.items()):
    print(f'   {board}  {w}  king {k}  corner: {corner}  remembered states: {count}')
print(f'   boards: {len(seen)}; with the king on a corner: {sum(1 for key in seen if key[3])}')

print('3. Start 1K6/8/2k5/8/8/8/3Q4/8 (Kb8, Qd2 against Kc6): longest defence after each first move')
n = next(x for x in by_board['1K6/8/2k5/8/8/8/3Q4/8'] if nodes[x][0])
for (w, rule) in sorted(moves(n)):
    print(f'   {w} {rule}: {after(n, w)}')
print(f'   longest defence of the start: {nodes[n][1]}')

print('4. Start 8/8/1Q6/8/8/8/8/K3k3 (Ka1, Qb6 against Ke1)')
n = next(x for x in by_board['8/8/1Q6/8/8/8/8/K3k3'] if nodes[x][0])
print(f"   first moves {sorted(f'{w}:{r}' for w, r in moves(n))}; longest defence {nodes[n][1]}")
rep = moves(n)[('b6b2', '2.2')]
for reply in ('e1d1', 'e1f1'):
    t = rep[reply]
    print(f"   after 1.Qb2 {reply}: {sorted(f'{w}:{r}' for w, r in moves(t))}")
