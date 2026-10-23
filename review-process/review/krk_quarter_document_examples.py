#!/usr/bin/env python3
"""Check the KRK quarter-board explanations and examples against the
document-only model (krk_quarter_document_model.py), not the controller.

  python3 -X utf8 review-process/review/krk_quarter_document_examples.py
"""
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import chess

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import krk_quarter_document_model as q  # noqa: E402

PHASE = {'C': 1, 'B': 2, 'R': 3, 'F': 4, 'M': 5}
results = []


def check(label, ok, detail=''):
    results.append((label, bool(ok), detail))


def pos_of(board):
    sq = lambda s: (chess.square_file(s), chess.square_rank(s))
    return (sq(board.king(chess.WHITE)), sq(next(iter(board.pieces(chess.ROOK, chess.WHITE)))),
            sq(board.king(chess.BLACK)))


def sans(board, cands):
    return {board.san(chess.Move.from_uci(q.uci(m))): (rule, nxt) for m, rule, nxt in cands}


def play(fen, memory, line):
    """Follow `line` (alternating White SAN and Black SAN); return labels."""
    board = chess.Board(fen)
    labels = []
    for i, san in enumerate(line):
        if i % 2 == 0:
            cands = sans(board, q.candidates(pos_of(board), memory))
            if san not in cands:
                return labels + [f'{san} not permitted; permitted {sorted(cands)}']
            rule, memory = cands[san]
            labels.append(rule)
        board.push_san(san)
    return labels


roots, graph, failures = q.explore()

# Phase lengths stated in the explanations.
phase_of = lambda rule: PHASE.get(rule[0]) if rule not in ('Quick',) and not rule.startswith('Q') else 0


@lru_cache(maxsize=None)
def run(state, phase):
    best = 0
    for _, rule, _, ch in graph[state]:
        if (rule.startswith('C1') or rule.startswith('B1')) and phase in (1, 2):
            continue  # C1/B1 start the separate mating task
        if phase_of(rule) != phase:
            continue
        if isinstance(ch, list):
            best = max(best, 1 + max(run(c, phase) for c in ch))
        else:
            best = max(best, 1)
    return best


sys.setrecursionlimit(100000)
longest = {p: max(run(s, p) for s in graph) for p in (1, 2, 3, 4, 5)}
for phase, claim in ((1, 2), (2, 2), (3, 30), (4, 12), (5, 2)):
    check(f'phase {phase} takes at most {claim} White moves', longest[phase] <= claim,
          f'measured {longest[phase]}')

per_turn = Counter()
for (pos, memory), out in graph.items():
    rules = {rule for _, rule, _, _ in out}
    if rules and all(phase_of(r) in (3, 4, 5) for r in rules):
        per_turn[(tuple(sorted(rules)), len(out))] += 1
bad = {k: v for k, v in per_turn.items() if not (len(k[0]) == 1 and (k[1] == 1 or (k[0] == ('R5',) and k[1] == 2)))}
check('phases three to five: one move per turn, R5 two', not bad, str(bad))

# Q1 during cage building.
check('Kc1/Rd1 v Ka2 matches no phase-zero position', not q.zero_entry(pos_of(chess.Board('8/8/8/8/8/8/k7/2KR4 w - - 0 1'))))
labels = play('8/8/8/8/8/8/k7/2KR4 w - - 0 1', ('start',), ['Rd2+', 'Ka1'])
board = chess.Board('8/8/8/8/8/8/k7/2KR4 w - - 0 1'); board.push_san('Rd2+'); board.push_san('Ka1')
after = q.candidates(pos_of(board), ('B4 after',) if labels == ['B4'] else ('start',))
check('B4 permits Rd2, then B1 applies after Ka1', labels == ['B4'] and after and after[0][1] == 'B1', f'{labels} {after[:1]}')

# Q1 after preparing the connection.
labels = play('8/8/8/8/8/4R3/k7/2K5 w - - 0 1', ('start',), ['Re2+', 'Ka1'])
board = chess.Board('8/8/8/8/8/4R3/k7/2K5 w - - 0 1'); board.push_san('Re2+'); board.push_san('Ka1')
c1 = q.candidates(pos_of(board), ('C1',))
check('Re2+ is C4, then C1 applies after Ka1', labels == ['C4'] and c1 and c1[0][1] == 'C1', f'{labels}')
b = board.copy(); b.push_san('Rb2')
check('skipping C1: Rb2 stalemates', b.is_stalemate())

# The a1 table.
table = [
    ('Q1', 'a1', 'a3', 'h8', ['Rh1#']), ('Q1', 'a1', 'c1', 'h8', ['Ra8#']),
    ('Q2', 'a1', 'c3', 'h8', ['Kb3', 'Kb1', 'Rh1#']), ('Q2', 'a1', 'c3', 'b2', ['Rc2', 'Kb1', 'Kb3', 'Ka1', 'Rc1#']),
    ('Q2', 'a1', 'b3', 'h8', ['Rh1#']), ('Q2', 'a1', 'c2', 'h8', ['Ra8#']),
    ('Q3', 'b1', 'b3', 'h8', ['Rh1#']), ('Q3', 'b1', 'c3', 'h8', ['Ra8', 'Kc1', 'Ra1#']),
    ('Q3', 'a2', 'c2', 'h8', ['Ra8#']), ('Q3', 'a2', 'c3', 'h8', ['Rh1', 'Ka3', 'Ra1#']),
]
for rule, bk, wk, wr, line in table:
    board = chess.Board(None)
    board.set_piece_at(chess.parse_square(bk), chess.Piece(chess.KING, chess.BLACK))
    board.set_piece_at(chess.parse_square(wk), chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(chess.parse_square(wr), chess.Piece(chess.ROOK, chess.WHITE))
    board.turn = chess.WHITE
    fen = board.fen()
    labels = play(fen, ('start',), line)
    forced = True
    b = chess.Board(fen)
    for i, san in enumerate(line):
        if i % 2 == 1 and b.legal_moves.count() != 1:
            forced = False
        b.push_san(san)
    shortest = min(n for n in (1, 2, 3) if q.mates_within(pos_of(chess.Board(fen)), n))
    check(f'table {rule} K{wk} R{wr} v K{bk}: {" ".join(line)}',
          q.q_rule(pos_of(chess.Board(fen))) == rule and labels[0] == rule and all(l == 'Quick' for l in labels[1:])
          and b.is_checkmate() and forced and shortest == (len(line) + 1) // 2,
          f'labels {labels}, forced {forced}, fastest {shortest}')

# R4 when Black guards the shrink target.
fen = '8/8/8/4K3/3R4/4k3/8/8 w - - 0 1'
check('R4: Kd5', play(fen, ('start',), ['Kd5']) == ['R4'], str(play(fen, ('start',), ['Kd5'])))
check('R4 line 1...Ke2 2.Ke4 Kf2 3.Rd3', play(fen, ('start',), ['Kd5', 'Ke2', 'Ke4', 'Kf2', 'Rd3']) == ['R4', 'R3', 'R3.2'],
      str(play(fen, ('start',), ['Kd5', 'Ke2', 'Ke4', 'Kf2', 'Rd3'])))
check('R4 line 1...Kf3 2.Re4', play(fen, ('start',), ['Kd5', 'Kf3', 'Re4']) == ['R4', 'R1'],
      str(play(fen, ('start',), ['Kd5', 'Kf3', 'Re4'])))
shrink = q.shrink_targets(pos_of(chess.Board(fen)))
wk = pos_of(chess.Board(fen))[0]
nearer = min(shrink, key=lambda t: q.cheb(wk, t))
check('R4 example: "The nearer shrink target, e4"', nearer == (4, 3) and len({q.cheb(wk, t) for t in shrink}) == 2,
      f'shrink targets {[chess.square_name(chess.square(*s)) for s in shrink]}')

# Phase four examples (rank cage).
for fen, corner, san, rule in (
        ('8/8/8/8/8/2K5/3R4/2k5 w - - 0 1', (0, 0), 'Kd3', 'FR3'),
        ('8/8/8/8/8/2K5/1R6/2k5 w - - 0 1', (7, 0), 'Kb3', 'FR3'),
        ('8/8/8/8/8/8/1R6/K1k5 w - - 0 1', (7, 0), 'Ka2', 'FR4')):
    got = play(fen, ('F', 'R', corner), [san])
    check(f'phase four {fen.split()[0]}: {rule} {san}', got == [rule], str(got))
    board = chess.Board(fen)
    targets = q.determine_targets(pos_of(board))
    check(f'phase four {fen.split()[0]}: target corner', targets == ('R', corner), str(targets))

# B4 can be completed by Black's reply.
fen = '8/8/8/8/8/8/3k4/RK6 w - - 0 1'
labels = play(fen, ('start',), ['Ra2+'])
b = chess.Board(fen); b.push_san('Ra2+'); b.push_san('Kc3')
check('B4 Ra2, Kc3 completes a cage', labels == ['B4'] and q.cage(pos_of(b)) is not None, str(labels))

# Finishing examples.
for fen, axis, line, want in (
        ('8/8/8/8/8/1K6/2R5/k7 w - - 0 1', 'R', ['Rc1#'], ['MR1']),
        ('8/8/8/8/8/1K6/2R5/1k6 w - - 0 1', 'R', ['Rc3', 'Ka1', 'Rc1#'], ['MR2', 'MR1']),
        ('8/8/8/8/8/1R6/2K5/k7 w - - 0 1', 'F', ['Ra3#'], ['MF1']),
        ('8/8/8/8/8/1R6/2K5/8 w - - 0 1'.replace('8 w', 'k7 w'), 'F', [], [])):
    if not line:
        continue
    got = play(fen, ('proceed', 5, axis, (0, 0)), line)
    check(f'finish {fen.split()[0]}: {" ".join(line)}', got == want, str(got))
fen = '8/8/8/8/8/1R6/k1K5/8 w - - 0 1'
got = play(fen, ('proceed', 5, 'F', (0, 0)), ['Rc3', 'Ka1', 'Ra3#'])
check('finish file cage, Black a2: Rc3 Ka1 Ra3#', got == ['MF2', 'MF1'], str(got))

bad = [r for r in results if not r[1]]
for label, ok, detail in results:
    print('ok  ' if ok else 'FAIL', label, detail)
print(f'{len(results)} checks; {len(bad)} failed')
