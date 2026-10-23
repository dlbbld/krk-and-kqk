#!/usr/bin/env python3
"""Check the knight approach explanations and examples against the
document-only model (kqk_knight_document_model.py).

  python3 -X utf8 review-process/review/kqk_knight_document_examples.py
"""
import sys
from functools import lru_cache
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kqk_common as c  # noqa: E402
import kqk_knight_document_model as k  # noqa: E402
from kqk_quarter_document_model import cage  # noqa: E402

results = []


def check(label, ok, detail=''):
    results.append((label, bool(ok), detail))


def fen(wk, wq, bk):
    b = chess.Board(None)
    for s, p in ((wk, chess.Piece(chess.KING, chess.WHITE)), (wq, chess.Piece(chess.QUEEN, chess.WHITE)),
                 (bk, chess.Piece(chess.KING, chess.BLACK))):
        b.set_piece_at(chess.parse_square(s), p)
    return b.fen()


def opts(f, memory=('start',)):
    b = chess.Board(f)
    return {b.san(chess.Move.from_uci(c.uci(m))): (r, n) for m, r, n in k.candidates(c.from_fen(f), memory)}


def plain(sans):
    return {s.rstrip('+#') for s in sans}


def walk(f, sans, memory=('start',)):
    b = chess.Board(f)
    labels = []
    for i, san in enumerate(sans):
        if i % 2 == 0:
            o = opts(b.fen(), memory)
            hit = [s for s in o if s.rstrip('+#') == san.rstrip('+#')]
            if not hit:
                return labels + [f'{san}? permitted {sorted(o)}'], b
            labels.append(o[hit[0]][0])
            memory = o[hit[0]][1]
        b.push_san(san)
    return labels, b


roots, graph, failures = c.explore(k.candidates)
sys.setrecursionlimit(100000)


@lru_cache(maxsize=None)
def run(state, prefix):
    best = 0
    for _, rule, _, ch in graph[state]:
        if rule.startswith(prefix):
            best = max(best, 1 if not isinstance(ch, list) else 1 + max(run(x, prefix) for x in ch))
    return best


for phase, prefix, claim in ((1, 'C', 3), (2, 'K', 3)):
    got = max(run(s, prefix) for s in graph)
    check(f'phase {phase} takes at most {claim} White moves', got <= claim, f'measured {got}')
k3 = [s for s, out in graph.items() if any(r == 'K3' for _, r, _, _ in out)]
check('whenever K3 is reached, Black is in a corner', all(s[0][2] in c.CORNERS for s in k3), f'{len(k3)} states')
after_c2 = [x for s, out in graph.items() for _, r, _, ch in out if r == 'C2' and isinstance(ch, list) for x in ch]
from kqk_quarter_document_model import forbidden  # noqa: E402
check('any cage formed after C2 is not forbidden', not any(forbidden(cage(x[0])) for x in after_c2 if cage(x[0])))

o = opts(fen('c1', 'h8', 'a1'))
check('Ka1, our king c1: mates on b2 or the a-file', {r for r, _ in o.values()} == {'Z1'}
      and plain(o) == {'Qb2', 'Qa8'}, str(sorted(o)))
for wq, wk in (('c7', 'b6'), ('c7', 'c6'), ('b6', 'c6'), ('b6', 'c7')):
    o = opts(fen(wk, wq, 'a8'))
    check(f'Z2 a8 with Q{wq}, K{wk}: Qb7#', set(o) == {'Qb7#'} and o['Qb7#'][0] == 'Z2', str(o))
o = opts(fen('b1', 'd7', 'c3'))
check('Kb1/Qd7 v Kc3: C2 permits Qh3+', o.get('Qh3+', ('',))[0] == 'C2', str(sorted(o)))
labels, b = walk(fen('e6', 'e2', 'f8'), ['Qe1', 'Ke8', 'Qa1', 'Kd8', 'Qa7'])
check('Ke6/Qe2 v Kf8: Qe1 (C2), Qa1 (C3), Qa7 (C1)', labels == ['C2', 'C3', 'C1'], str(labels))
o = opts(fen('a1', 'b1', 'd4'))
check('Ka1/Qb1 v Kd4: K1 permits Qb3 or Qc2', plain(o) == {'Qb3', 'Qc2'} and {r for r, _ in o.values()} == {'K1'}, str(o))
o = opts(fen('a1', 'b1', 'g4'))
check('Ka1/Qb1 v Kg4: K2 permits Qf1, Qb3 or Qd3', plain(o) == {'Qf1', 'Qb3', 'Qd3'}, str(o))
o = opts(fen('a1', 'c1', 'f6'))
check('Ka1/Qc1 v Kf6: K2 permits Qe1, Qe3 or Qc5', plain(o) == {'Qe1', 'Qe3', 'Qc5'}, str(o))
labels, b = walk(fen('a1', 'b1', 'g8'), ['Qf5', 'Kh8', 'Qd7', 'Kg8', 'Qe7'])
check('Ka1/Qb1 v Kg8: Qf5, Qd7 (K2), Qe7 (K1)', labels == ['K2', 'K2', 'K1'], str(labels))
labels, b = walk(fen('d6', 'h2', 'b8'), ['Qh7', 'Ka8', 'Qd7', 'Kb8', 'Kc6', 'Ka8', 'Kb6', 'Kb8', 'Qb7#'])
check('Kd6/Qh2 v Kb8: Qh7, Qd7 (K3), Kc6, Kb6 (M1), Qb7# (M2)',
      labels[1:] == ['K3', 'M1', 'M1', 'M2'] and b.is_checkmate(), str(labels))
b2 = chess.Board(fen('d6', 'h2', 'b8')); b2.push_san('Qh7'); b2.push_san('Ka8')
o = opts(b2.fen(), ('proceed', 3) if labels[0] == 'K1' else ('K1',) if labels[0] == 'K2' else ('start',))
b3 = b2.copy(); b3.push_san('Qc7')
check('... after Qh7 Ka8, Qc7 is stalemate and not offered', b3.is_stalemate() and 'Qc7' not in o, f'first {labels[0]}, {sorted(o)}')
o = opts(fen('f1', 'a2', 'c3'))
check('Kf1/Qa2 v Kc3: F2 requires Qe2', set(o) == {'Qe2+'} or set(o) == {'Qe2'}, str(o))
labels, b = walk(fen('a1', 'b1', 'e2'), ['Qc1', 'Kf2', 'Qd1'])
check('Ka1/Qb1 v Ke2: Qc1 then F3 Qd1', labels[1:] == ['F3'], str(labels))
labels, b = walk(fen('e5', 'd3', 'b2'), ['Qc4', 'Ka1', 'Qb4'])
check('Ke5/Qd3 v Kb2: Qc4 Ka1 then F1 Qb4', labels[1:] == ['F1'], str(labels))
o = opts(fen('a1', 'c4', 'a7'), ('F1',))
check('Ka1/Qc4 v Ka7 in phase three: F3 permits Qb5 or Qc6', plain(o) == {'Qb5', 'Qc6'}, str(o))
o = opts(fen('a1', 'b2', 'd1'), ('F1',))
p = c.from_fen(fen('a1', 'b2', 'd1'))
grown = cage(c.apply(p, ('Q', p[1], c.sq('c3'))))
check('Ka1/Qb2 v Kd1: F3 requires Qc3, cage 14 -> 18', set(o) == {'Qc3'} and cage(p)[1] == 14 and grown[1] == 18,
      f'{o} {cage(p)[1]} {grown[1]}')
o = opts(fen('d1', 'f2', 'd3'), ('F1',))
check('Kd1/Qf2 v Kd3: F4 Kc1 or Ke1', set(o) == {'Kc1', 'Ke1'}, str(o))
o = opts(fen('c3', 'g4', 'e5'), ('F1',))
check('Kc3/Qg4 v Ke5: F4 Kb2, Kc2, Kd2, Kb3 or Kd3', set(o) == {'Kb2', 'Kc2', 'Kd2', 'Kb3', 'Kd3'}, str(o))
o = opts(fen('e8', 'd7', 'a8'), ('proceed', 4))
check('Ke8/Qd7 v Ka8: M1 Ke7', set(o) == {'Ke7'}, str(o))
o = opts(fen('d6', 'd7', 'a8'), ('proceed', 4))
check('Kd6/Qd7 v Ka8: M1 Kc5 or Kc6', set(o) == {'Kc5', 'Kc6'}, str(o))
o = opts(fen('c2', 'b4', 'a2'), ('proceed', 4))
check('Kc2/Qb4 v Ka2: M2 Qb2#', set(o) == {'Qb2#'}, str(o))
game = '1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qb1 Ka4 5. Qb2 Ka5 6. Qb3 Ka6 7. Qb4 Ka7 8. Qb5 Ka8 ' \
       '9. Ke3 Ka7 10. Kd4 Ka8 11. Kc5 Ka7 12. Kc6 Ka8 13. Kc7 Ka7 14. Qb7#'
sans = [t for t in game.split() if not t.endswith('.')]
labels, b = walk('8/8/8/8/2k5/8/5KQ1/8 w - - 0 1', sans)
check('complete game is permitted and mates', b.is_checkmate() and not any('?' in l for l in labels), ' '.join(labels))

for label, ok, detail in results:
    print('ok  ' if ok else 'FAIL', label, detail)
print(f'{len(results)} checks; {sum(not r[1] for r in results)} failed')
