#!/usr/bin/env python3
"""Find actual lines on which a board repeats under a document model, and
replay one witness per method in python-chess (no repository code).

  python3 -X utf8 review-process/review/repetition_witness.py
"""
import sys
from collections import Counter, deque
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kqk_common as c  # noqa: E402
import krk_quarter_document_model as kq  # noqa: E402
import kqk_half_document_model as qh  # noqa: E402


def witness(graph, roots):
    """Shortest root-to-repeat line: root .. s, then s's move to board B,
    then any line to t whose move again produces B (Black-to-move repeat),
    or t standing on the same White-to-move board as s."""
    parent, edge = {}, {}
    work = deque()
    for p in roots:
        parent[(p, ('start',))] = None
        work.append((p, ('start',)))
    while work:
        s = work.popleft()
        for m, rule, _, ch in graph[s]:
            if isinstance(ch, list):
                for x in ch:
                    if x != 'fail' and x not in parent:
                        parent[x], edge[x] = s, (m, rule, x[0][2])
                        work.append(x)

    def to_root(x):
        out = []
        while parent[x] is not None:
            out.append(edge[x])
            x = parent[x]
        return x, out[::-1]

    producers = {}
    for s, out in graph.items():
        for m, rule, _, ch in out:
            producers.setdefault(c.apply(s[0], m), []).append((s, m, rule, ch))
    best = None
    for board, plist in producers.items():
        if len(plist) < 2:
            continue
        targets = {(t, m) for t, m, _, _ in plist}
        for s, m, rule, ch in plist:
            if not isinstance(ch, list):
                continue
            prev, q = {}, deque()
            for x in ch:
                if x != 'fail' and x not in prev:
                    prev[x] = None
                    q.append(x)
            hit = None
            while q and hit is None:
                x = q.popleft()
                for m2, r2, _, ch2 in graph[x]:
                    if c.apply(x[0], m2) == board:
                        hit = (x, m2, r2)
                        break
                    if isinstance(ch2, list):
                        for y in ch2:
                            if y != 'fail' and y not in prev:
                                prev[y] = (x, m2, r2)
                                q.append(y)
            if hit is None:
                continue
            middle, x = [], hit[0]
            while prev[x] is not None:
                px, pm, pr = prev[x]
                middle.append((pm, pr, x[0][2]))
                x = px
            middle = middle[::-1]
            first_reply = x[0][2]
            root, head = to_root(s)
            line = head + [(m, rule, first_reply)] + middle + [(hit[1], hit[2], None)]
            if best is None or len(line) < len(best[1]):
                best = (root, line)
            break
    return best


def replay(root, line, piece):
    b = chess.Board(c.fen(root[0]).replace('Q', piece))
    san, seen = [], Counter()
    seen[b.board_fen() + str(b.turn)] += 1
    for m, rule, reply in line:
        mv = chess.Move.from_uci(c.uci(m))
        san.append(f'{b.san(mv)} {{{rule}}}')
        b.push(mv)
        seen[b.board_fen() + str(b.turn)] += 1
        if reply is None:
            break
        bm = chess.Move(b.king(chess.BLACK), chess.parse_square(c.name(reply)))
        san.append(b.san(bm))
        b.push(bm)
        seen[b.board_fen() + str(b.turn)] += 1
    return c.fen(root[0]).replace('Q', piece), ' '.join(san), max(seen.values())


for name, mod, piece in (('KRK quarter', kq, 'R'), ('KQK half', qh, 'Q')):
    if mod is kq:
        roots, graph, _ = kq.explore()
    else:
        roots, graph, _ = c.explore(qh.candidates)
    root, line = witness(graph, roots)
    start, moves, most = replay(root, line, piece)
    print(f'{name}: shortest Black-to-move repetition witness ({len(line)} White moves):')
    print(f'  [FEN "{start}"]  {moves}')
    print(f'  most occurrences of one position on this line: {most}')
