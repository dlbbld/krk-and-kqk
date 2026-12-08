#!/usr/bin/env python3
"""Coordinator recheck: replay lines a reviewer proposed on the author's exported graph.

usage: replay_lines.py <author-graph.tsv> <lines file>
Lines file: one line per item, "label | FEN | move:rule reply move:rule ..." in UCI, as the reviewer wrote them.
Reads the graph only and chooses no move. Reports for each line whether every White move is permitted
with that rule in the state reached, every Black reply is in the graph, and whether the line ends in mate.
"""
import sys, collections
import chess

nodes, edges, roots = {}, collections.defaultdict(list), {}
for raw in open(sys.argv[1]):
    f = raw.rstrip('\n').split('\t')
    if f[0] == 'node':
        nodes[int(f[1])] = f[5]
        if f[2] == '1': roots[f[5].split()[0]] = int(f[1])
    elif f[0] == 'edge':
        edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5]), f[6].split()[0].split('(')[0]))


def choices(n):
    out = collections.defaultdict(dict)
    for white, black, target, rule in edges[n]:
        out[(white, rule)][black] = target
    return out


for raw in open(sys.argv[2]):
    if not raw.strip() or raw.startswith('#'): continue
    label, fen, line = [part.strip() for part in raw.split('|')]
    n, board, toks, verdict = roots[fen.split()[0]], chess.Board(fen), line.split(), 'agrees'
    start = sorted(f'{w}:{r}' for w, r in choices(n))
    k = 0
    while k < len(toks):
        move, _, rule = toks[k].partition(':')
        ch = choices(n)
        if (move, rule) not in ch:
            verdict = f'NOT PERMITTED at {toks[k]}; permitted: {sorted(ch)}'; break
        board.push_uci(move); k += 1
        if k == len(toks):
            verdict += '; ends in mate' if board.is_checkmate() else '; line stops before mate'
            break
        if toks[k] not in ch[(move, rule)]:
            verdict = f'REPLY NOT IN GRAPH {toks[k]}'; break
        board.push_uci(toks[k]); n = ch[(move, rule)][toks[k]]; k += 1
    print(f'{label}\n  {fen}\n  permitted at the start: {" ".join(start)}\n  {verdict}')
