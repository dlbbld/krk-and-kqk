"""Starts from which some permitted line ends in stalemate.
Added on 2026-11-26: worst.py counts a move without a reply as mate, so the
eight starts of readings M and N need this check. Needs python-chess.
Usage: python3 stalemate_lines.py <graph.tsv> ..."""
import sys, collections, chess
for path in sys.argv[1:]:
    nodes = {}; edges = collections.defaultdict(list)
    for line in open(path):
        f = line.rstrip('\n').split('\t')
        if f[0] == 'node': nodes[f[1]] = (f[2] == '1', f[5])
        elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5]))
    bad = set()
    for n, (root, fen) in nodes.items():
        for mv, reply, to in edges[n]:
            if reply == '-':
                b = chess.Board(fen); b.push_uci(mv)
                if not b.is_checkmate(): bad.add(n)
    changed = True
    while changed:
        changed = False
        for n in nodes:
            if n not in bad and any(to in bad for mv, r, to in edges[n] if r != '-'):
                bad.add(n); changed = True
    roots = [n for n in nodes if nodes[n][0]]
    lost = [nodes[n][1] for n in roots if n in bad]
    print(path.split('/')[-1], 'starts', len(roots), 'with a stalemate line', len(lost), lost)
