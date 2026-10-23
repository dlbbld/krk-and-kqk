#!/usr/bin/env python3
"""Check KQK half-board explanation claims and examples against the
document-only model (kqk_half_document_model.py).

  python3 -X utf8 review-process/review/kqk_half_document_examples.py
"""
import sys
from functools import lru_cache
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kqk_common as c  # noqa: E402
import kqk_half_document_model as h  # noqa: E402

results = []


def check(label, ok, detail=''):
    results.append((label, bool(ok), detail))


def board_fen(white_king, queen, black_king):
    b = chess.Board(None)
    b.set_piece_at(chess.parse_square(white_king), chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(chess.parse_square(queen), chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(chess.parse_square(black_king), chess.Piece(chess.KING, chess.BLACK))
    return b.fen()


def options(fen, memory):
    b = chess.Board(fen)
    return {b.san(chess.Move.from_uci(c.uci(m))): (r, n) for m, r, n in h.candidates(c.from_fen(fen), memory)}


def line(fen, memory, sans):
    b = chess.Board(fen)
    labels = []
    for i, san in enumerate(sans):
        if i % 2 == 0:
            opts = {b.san(chess.Move.from_uci(c.uci(m))): (r, n) for m, r, n in h.candidates(c.from_fen(b.fen()), memory)}
            if san not in opts:
                return labels + [f'{san}? permitted {sorted(opts)}'], b
            labels.append(opts[san][0])
            memory = opts[san][1]
        b.push_san(san)
    return labels, b


roots, graph, failures = c.explore(h.candidates)
sys.setrecursionlimit(100000)


@lru_cache(maxsize=None)
def run(state, prefix):
    best = 0
    for _, rule, _, ch in graph[state]:
        if not rule.startswith(prefix):
            continue
        best = max(best, 1 if not isinstance(ch, list) else 1 + max(run(x, prefix) for x in ch))
    return best


check('phase one: at most three White moves', max(run(s, 'B') for s in graph) <= 3,
      f'measured {max(run(s, "B") for s in graph)}')
zero = {'opposition': 0, 'shift': 0, 'blocked': 0}
for p in roots:
    s = (p, ('start',))
    rules = {r for _, r, _, _ in graph[s]}
    kind = 'opposition' if 'Z1' in rules else 'shift' if 'Z2' in rules else 'blocked' if 'Z3' in rules else None
    if kind:
        zero[kind] = max(zero[kind], run(s, 'Z'))
check('phase zero: opposition 1, shifts at most 9, blocked 4',
      zero['opposition'] == 1 and zero['shift'] <= 9 and zero['blocked'] == 4, str(zero))

labels, b = line(board_fen('d7', 'c7', 'a8'), ('start',), ['Qc6+', 'Ka7', 'Qb5', 'Ka8', 'Kc7', 'Ka7', 'Qb7#'])
check('blocked Kd7/Qc7 v Ka8: Qc6+ Qb5 Kc7 Qb7#', labels == ['Z3', 'Z4', 'Z5', 'Z6'] and b.is_checkmate(), str(labels))
b0 = chess.Board(board_fen('c8', 'c7', 'a8')); b0.push_san('Qd7')
check('Kc8/Qc7 v Ka8: Qd7 stalemates; Z1 applies first', b0.is_stalemate()
      and {r for r, _ in options(board_fen('c8', 'c7', 'a8'), ('start',)).values()} == {'Z1'})
check('Ka1/Qc7 v Ka8: Z2 Qd7', options(board_fen('a1', 'c7', 'a8'), ('start',)).keys() == {'Qd7'})
o = options(board_fen('b1', 'd7', 'c3'), ('start',))
check('Kb1/Qd7 v Kc3: B2 permits Qh3+', o.get('Qh3+', ('',))[0] == 'B2', str(sorted(o)))
b1 = chess.Board(board_fen('b1', 'd7', 'c3')); b1.push_san('Qh3+' if 'Qh3+' in o else 'Qh3'); b1.push_san('Kb4')
check('... after Kb4 there is a cage', c.any_cage(c.from_fen(b1.fen())))
check('Kd8/Qc6 v Kb8, file play: FF4 Qb5+', options(board_fen('d8', 'c6', 'b8'), ('ax', 'F', 1)) .keys() == {'Qb5+'}
      and options(board_fen('d8', 'c6', 'b8'), ('ax', 'F', 1))['Qb5+'][0] == 'FF4')
o = options(board_fen('e4', 'g5', 'e6'), ('ax', 'R', 1))
check('Ke4/Qg5 v Ke6: FR5 Qg6+', o.keys() == {'Qg6+'} and o['Qg6+'][0] == 'FR5', str(o))
o = options(board_fen('c4', 'g4', 'a4'), ('start',))
check('Kc4/Qg4 v Ka4: Qh4 is B2', o.get('Qh4', ('',))[0] == 'B2', str(sorted(o)))
for reply in ('Ka3', 'Ka5'):
    b2 = chess.Board(board_fen('c4', 'g4', 'a4')); b2.push_san('Qh4'); b2.push_san(reply)
    o = options(b2.fen(), ('B2 after',))
    check(f'... after {reply}: no B1, B3 permits Qh1 or Qh8', {r for r, _ in o.values()} == {'B3'}
          and {k.rstrip('+') for k in o} == {'Qh1', 'Qh8'}, str(o))
p = c.from_fen(board_fen('a1', 'c3', 'e4'))
check('Ka1/Qc3 v Ke4: both cages exist', c.rank_cage(*p) is not None and c.file_cage(*p) is not None)
o = options(board_fen('a1', 'c5', 'a8'), ('ax', 'R', 1))
check('Ka1/Qc5 v Ka8: FR1 supplies Qe7, not Qc7', 'Qe7' in o and 'Qc7' not in o and o['Qe7'][0] == 'FR1', str(o))
labels, b3 = line(board_fen('a1', 'a5', 'b8'), ('ax', 'R', 1), ['Qb6+', 'Ka8', 'Qh6'])
check('Ka1/Qa5 v Kb8: FR1 Qb6+, then after Ka8 FR2 Qh6', labels == ['FR1', 'FR2'], str(labels))
o = options(board_fen('a1', 'c7', 'e8'), ('ax', 'R', 1))
check('Ka1/Qc7 v Ke8 in rank play: FR6 Kb2', o.keys() == {'Kb2'} and o['Kb2'][0] == 'FR6', str(o))
o = options(board_fen('a3', 'c2', 'a1'), ('start',))
check('Ka3/Qc2 v Ka1: Z1, including Qc1#', 'Qc1#' in o and {r for r, _ in o.values()} == {'Z1'}, str(o))

for label, ok, detail in results:
    print('ok  ' if ok else 'FAIL', label, detail)
print(f'{len(results)} checks; {sum(not r[1] for r in results)} failed')
