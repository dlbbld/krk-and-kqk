#!/usr/bin/env python3
"""Walk the book-only reading of KRK quarter-board beside the program, from every start.

The reading is krk_quarter_book_procedure.py, written from the book's
HTML at d4305108 before the formal instructions or the program were opened.
This walk starts at every legal start of the program's graph and carries the
pair (program node, what the reader remembers) forward through every move both permit
and every Black reply. At each pair it compares the two sets of White moves.
No mapping between the program's states and the reader's stages is used.

Run from the repository root:
    target/release/krk_daniel --quarter graph > /tmp/q-graph.tsv
    python3 review-process/review/krk_quarter_book_walk.py /tmp/q-graph.tsv
"""
import collections, os, sys
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from krk_quarter_book_procedure import book

nodes, edges, labels, source = {}, collections.defaultdict(lambda: collections.defaultdict(dict)), {}, '?'
for line in open(sys.argv[1]):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node':
        nodes[p[1]] = (p[2] == '1', int(p[4]), p[5], p[6].split('(')[1].split(' ')[0] if '(' in p[6] else p[6])
    elif p[0] == 'edge':
        edges[p[1]][p[3]][p[4]] = p[5]
        labels[(p[1], p[3])] = p[6]
    elif p[0] == 'source':
        source = p[1]

guess = collections.Counter()
seen, queue = set(), collections.deque()
for n, (root, value, fen, phase) in nodes.items():
    if root:
        pair = (n, None)
        seen.add(pair)
        queue.append(pair)
starts = len(queue)
kinds, examples, stages = collections.Counter(), {}, collections.Counter()
while queue:
    n, stage = queue.popleft()
    root, value, fen, phase = nodes[n]
    b = chess.Board(fen)
    mine, nxt = book(b, stage, guess)
    prog = set(edges[n])
    stages[(stage[0] if stage else 'board', phase)] += 1
    if mine != prog:
        lab = sorted({labels[(n, m)] for m in prog})
        kind = '%s | program %s | %s' % (stage[0] if stage else 'board', '/'.join(lab),
                                         'reader allows more' if mine > prog else 'reader allows fewer' if mine < prog else 'different moves')
        kinds[kind] += 1
        examples.setdefault(kind, (fen, sorted(mine), sorted(prog)))
    for m in mine & prog:
        for reply, to in edges[n][m].items():
            if to == '-':
                continue
            pair = (to, nxt(chess.Board(nodes[to][2])))
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)

print('source', source, ' starts', starts, ' pairs of position and stage visited', len(seen))
print('reader stage beside program phase:')
for k, v in sorted(stages.items()):
    print('   %-8s %-16s %d' % (k[0], k[1], v))
print('places the book left open that were met:', dict(guess) or 'none')
print('differences:', sum(kinds.values()))
for kind, count in kinds.most_common():
    fen, mine, prog = examples[kind]
    print('   %6d  %s\n           e.g. %s  reader %s  program %s' % (count, kind, fen, mine, prog))
