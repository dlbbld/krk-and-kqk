#!/usr/bin/env python3
"""Controls for shared_checker.py (pilot 2026-12-01): deliberately faulty toy selectors.

Each toy is a few lines and belongs to no mating method. A control passes when
the checker reports exactly the expected findings. These controls test the
checker; they say nothing about any method.

Usage: checker_controls.py   (exit status 0 when every control passes)
"""
import sys
import types

import chess

from shared_checker import PIECES, Walk, board_history, squares

CORNER = '7k/8/7K/8/8/8/8/R7 w - - 0 1'      # White Kh6 Ra1, Black Kh8: Ra8 is mate, Rg1 is stalemate
SHUTTLE = '7k/8/6K1/8/8/8/8/5R2 w - - 0 1'   # White Kg6 Rf1, Black Kh8: Black can only play h8-g8-h8
LOOSE = '7k/R7/8/8/8/8/8/4K3 w - - 0 1'      # White Ke1 Ra7, Black Kh8: Rg7 loses the rook
QUEEN = '7k/Q7/6K1/8/8/8/8/8 w - - 0 1'      # White Kg6 Qa7, Black Kh8: Qa8 and Qg7 both mate


def option(move, rule='T', expect='reply', token=None, one_move=False, step=None):
    return {'move': move, 'rule': rule, 'step': step, 'one_move': one_move, 'expect': expect, 'token': token}


def toy(decide, start=None, after=None):
    return types.SimpleNamespace(decide=decide, start_memory=lambda board: start,
                                 after_reply=after or (lambda board, token: token))


def shuttle(limit):
    """Wait with the rook on f1/f2 and count; mate on f8 once the count reaches the limit."""
    def decide(board, count):
        if count == 'bad':
            return {'gap': 'T.bad', 'reason': 'the bad continuation has no instruction'}
        wk, wr, bk = squares(board, chess.ROOK)
        if bk == chess.H8 and count >= limit:
            return [option(chess.Move(wr, chess.F8).uci(), 'T.mate', 'mate')]
        to = chess.F2 if wr == chess.F1 else chess.F1
        return [option(chess.Move(wr, to).uci(), 'T.wait', token=count + 1)]
    return toy(decide, start=0)


def two_continuations(board, memory):
    if memory == 'start':
        return [option('f1f2', 'T.wait', token=1), option('f1f2', 'T.wait', token='bad')]
    return shuttle(2).decide(board, memory)


CONTROLS = [
    # name, piece, start, selector, expected failures, expected audit findings, expected length, history check
    ('clean mate in one', 'R', CORNER, toy(lambda b, m: [option('a1a8', expect='mate')]), set(), set(), 1, None),
    ('a winning option beside a drawing option', 'R', CORNER,
     toy(lambda b, m: [option('a1a8', expect='mate'), option('a1g1')]), {'stalemate'}, set(), None, None),
    ('mate where the rule requires a reply', 'R', CORNER,
     toy(lambda b, m: [option('a1a8', expect='reply')]), set(), {'game ends where a reply is required'}, 1, None),
    ('mate allowed either way', 'R', CORNER, toy(lambda b, m: [option('a1a8', expect='either')]), set(), set(), 1, None),
    ('mate stated but not mate', 'R', CORNER,
     toy(lambda b, m: [option('a1a7', expect='mate')]), {'mate stated but not mate'}, set(), None, None),
    ('rook lost', 'R', LOOSE, toy(lambda b, m: [option('a7g7')]), {'piece lost'}, set(), None, None),
    ('illegal move', 'R', CORNER, toy(lambda b, m: [option('a1h8')]), {'illegal move'}, set(), None, None),
    ('instruction gap', 'R', CORNER, toy(lambda b, m: {'gap': 'T.1', 'reason': 'toy'}), {'instruction gap'}, set(), None, None),
    ('no option and no gap', 'R', CORNER, toy(lambda b, m: []), {'no move'}, set(), None, None),
    ('one-move rule with two moves', 'Q', QUEEN,
     toy(lambda b, m: [option('a7a8', expect='mate', one_move=True), option('a7g7', expect='mate', one_move=True)]),
     set(), {'one-move rule with several moves'}, 1, None),
    ('a note from the selector', 'R', CORNER,
     toy(lambda b, m: {'options': [option('a1a8', expect='mate')], 'notes': ['one-move rule T.0 supplied no move']}),
     set(), {'selector note'}, 1, None),
    ('cycle of board and memory', 'R', SHUTTLE,
     toy(lambda b, m: [option('f1f2' if squares(b, chess.ROOK)[1] == chess.F1 else 'f2f1')]),
     {'cycle of board and memory'}, set(), None, None),
    ('second occurrence, different memories, no third', 'R', SHUTTLE, shuttle(2), set(), set(), 3, (2, 1)),
    ('third occurrence across different memories', 'R', SHUTTLE, shuttle(4), set(), set(), 5, (3, 2)),
    ('same move with two continuations, one of them a gap', 'R', SHUTTLE,
     toy(two_continuations, start='start'), {'instruction gap'}, set(), None, None),
    ('longer than fifty moves', 'R', SHUTTLE, shuttle(102), {'longer than fifty moves'}, set(), None, None),
]


def main():
    failed = 0
    for name, piece, fen, selector, failures, audits, expected_length, history in CONTROLS:
        walk = Walk(selector, PIECES[piece])
        walk.run([squares(chess.Board(fen), PIECES[piece])])
        length, mask = walk.lengths()
        root = walk.roots[0]
        found = {n for n, bit in walk.bit.items() if mask[root] & bit}
        found_failures = found & {n for n, bit in walk.bit.items() if bit & walk.fail_mask}
        found_audits = found - found_failures
        ok = found_failures == failures and found_audits == audits and length[root] == expected_length
        detail = f'length {length[root]}, failures {sorted(found_failures)}, audit {sorted(found_audits)}'
        if history is not None:
            report = board_history(walk, bool(walk.witness.get('cycle of board and memory')))
            got = (report['white to move']['most occurrences on one line'], report['black to move']['most occurrences on one line'])
            ok = ok and got == history
            detail += f', most occurrences white/black to move {got}'
        if name.startswith('same move'):
            ok = ok and len(walk.edges[root]) == 2 and len(walk.key) > 2
            detail += f', options kept apart at the start: {len(walk.edges[root])}'
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    print(f'{len(CONTROLS) - failed} of {len(CONTROLS)} controls passed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
