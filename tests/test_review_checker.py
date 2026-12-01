"""Controls for the shared review checker and the paired comparison: deliberately faulty toy selectors.

Each toy is a few lines and belongs to no mating method. The controls test the
tools; they say nothing about any method.
"""
import importlib.util
from pathlib import Path
import sys
import tempfile
import types
import unittest

import chess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import review_checker as checker  # noqa: E402
import review_paired_compare as paired  # noqa: E402

CORNER = '7k/8/7K/8/8/8/8/R7 w - - 0 1'      # White Kh6 Ra1, Black Kh8: Ra8 is mate, Rg1 is stalemate
SHUTTLE = '7k/8/6K1/8/8/8/8/5R2 w - - 0 1'   # White Kg6 Rf1, Black Kh8: Black can only play h8-g8-h8
LOOSE = '7k/R7/8/8/8/8/8/4K3 w - - 0 1'      # White Ke1 Ra7, Black Kh8: Rg7 loses the rook
QUEEN = '7k/Q7/6K1/8/8/8/8/8 w - - 0 1'      # White Kg6 Qa7, Black Kh8: Qa8 and Qg7 both mate


def option(move, rule='T', expect='reply', token=None, one_move=False, step=None):
    return {'move': move, 'rule': rule, 'step': step, 'one_move': one_move, 'expect': expect, 'token': token}


def toy(decide, start=None):
    return types.SimpleNamespace(decide=decide, start_memory=lambda board: start,
                                 after_reply=lambda board, token: token)


def shuttle(limit, rule='T.wait'):
    """Wait with the rook on f1/f2 and count; mate on f8 once the count reaches the limit."""
    def decide(board, count):
        if count == 'bad':
            return {'gap': 'T.bad', 'reason': 'the bad continuation has no instruction'}
        wk, wr, bk = checker.squares(board, chess.ROOK)
        if bk == chess.H8 and count >= limit:
            return [option(chess.Move(wr, chess.F8).uci(), 'T.mate', 'mate')]
        return [option(chess.Move(wr, chess.F2 if wr == chess.F1 else chess.F1).uci(), rule, token=count + 1)]
    return toy(decide, start=0)


def two_continuations(board, memory):
    if memory == 'start':
        return [option('f1f2', 'T.wait', token=1), option('f1f2', 'T.wait', token='bad')]
    return shuttle(2).decide(board, memory)


def walk(selector, fen, piece='R'):
    result = checker.Walk(selector, checker.PIECES[piece])
    result.run([checker.squares(chess.Board(fen), checker.PIECES[piece])])
    length, mask = result.lengths()
    root = result.roots[0]
    found = {name for name, bit in result.bit.items() if mask[root] & bit}
    return result, length[root], found


class Checker(unittest.TestCase):
    def expect(self, selector, fen, length, findings, piece='R'):
        result, found_length, found = walk(selector, fen, piece)
        self.assertEqual(found, set(findings))
        self.assertEqual(found_length, length)
        return result

    def test_a_clean_mate_in_one_passes(self):
        self.expect(toy(lambda b, m: [option('a1a8', expect='mate')]), CORNER, 1, [])

    def test_a_winning_option_does_not_hide_a_drawing_option(self):
        self.expect(toy(lambda b, m: [option('a1a8', expect='mate'), option('a1g1')]), CORNER, None, ['stalemate'])

    def test_mate_where_a_reply_is_required_is_reported_and_still_mates(self):
        self.expect(toy(lambda b, m: [option('a1a8')]), CORNER, 1, ['game ends where a reply is required'])
        self.expect(toy(lambda b, m: [option('a1a8', expect='either')]), CORNER, 1, [])

    def test_a_stated_mate_that_is_not_mate_fails(self):
        self.expect(toy(lambda b, m: [option('a1a7', expect='mate')]), CORNER, None, ['mate stated but not mate'])

    def test_losing_the_piece_fails(self):
        self.expect(toy(lambda b, m: [option('a7g7')]), LOOSE, None, ['piece lost'])

    def test_illegal_move_gap_and_no_move_fail(self):
        self.expect(toy(lambda b, m: [option('a1h8')]), CORNER, None, ['illegal move'])
        self.expect(toy(lambda b, m: {'gap': 'T.1', 'reason': 'toy'}), CORNER, None, ['instruction gap'])
        self.expect(toy(lambda b, m: []), CORNER, None, ['no move'])

    def test_a_one_move_rule_with_two_moves_is_reported(self):
        both = [option('a7a8', expect='mate', one_move=True), option('a7g7', expect='mate', one_move=True)]
        self.expect(toy(lambda b, m: both), QUEEN, 1, ['one-move rule with several moves'], piece='Q')

    def test_a_note_from_the_selector_is_reported(self):
        noted = {'options': [option('a1a8', expect='mate')], 'notes': ['one-move rule T.0 supplied no move']}
        self.expect(toy(lambda b, m: noted), CORNER, 1, ['selector note'])

    def test_a_cycle_of_board_and_memory_fails(self):
        endless = toy(lambda b, m: [option('f1f2' if checker.squares(b, chess.ROOK)[1] == chess.F1 else 'f2f1')])
        self.expect(endless, SHUTTLE, None, ['cycle of board and memory'])

    def test_board_occurrences_are_counted_across_different_memories(self):
        for limit, length, occurrences in ((2, 3, (2, 1)), (4, 5, (3, 2))):
            result = self.expect(shuttle(limit), SHUTTLE, length, [])
            history = checker.board_history(result, False)
            self.assertEqual((history['white to move']['most occurrences on one line'],
                              history['black to move']['most occurrences on one line']), occurrences)

    def test_one_move_with_two_continuations_is_followed_twice(self):
        result = self.expect(toy(two_continuations, start='start'), SHUTTLE, None, ['instruction gap'])
        self.assertEqual(len(result.edges[result.roots[0]]), 2)

    def test_a_line_longer_than_fifty_moves_fails(self):
        self.expect(shuttle(102), SHUTTLE, None, ['longer than fifty moves'])

    def test_a_longest_line_names_every_rule(self):
        result, length, _ = walk(shuttle(2), SHUTTLE)
        lengths, _ = result.lengths()
        self.assertEqual(result.longest_line(result.roots[0], lengths),
                         '1. f1f2 {T.wait} h8g8 2. f2f1 {T.wait} g8h8 3. f1f8# {T.mate}')


def author_graph(selector, fen, folder):
    """Write a toy selector's play in the format of the author's exported graph."""
    result, _, _ = walk(selector, fen)
    lengths, _ = result.lengths()
    lines = ['source\ttoy', 'method\ttoy']
    for number, (wk, wp, bk, memory) in enumerate(result.key):
        board = checker.make_board(wk, wp, bk, chess.ROOK).fen()
        lines.append(f"node\t{number}\t{int(number in result.roots)}\t0\t{lengths[number]}\t{board}\t{memory!r}")
    for number, edges in enumerate(result.edges):
        for choice, (uci, rule, step, kind, children, _) in enumerate(edges):
            if kind == 'mate':
                lines.append(f'edge\t{number}\t{choice}\t{uci}\t-\t-\t{rule} toy')
            for child in children:
                reply = chess.Move(result.key[number][2], result.key[child][2]).uci()
                lines.append(f'edge\t{number}\t{choice}\t{uci}\t{reply}\t{child}\t{rule} toy')
    path = Path(folder) / 'graph.tsv'
    path.write_text('\n'.join(lines) + '\n')
    return path


class PairedComparison(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.graph = author_graph(shuttle(4), SHUTTLE, self.folder.name)

    def compare(self, selector):
        return paired.compare(selector, chess.ROOK, self.graph)

    def test_the_same_play_is_equivalent_on_every_paired_state(self):
        result = self.compare(shuttle(4))
        self.assertTrue(result['complete equivalence on every paired state'])
        self.assertEqual(result['paired states'], 5)
        self.assertEqual(result['author nodes not reached by pairing'], 0)

    def test_another_rule_number_is_a_difference(self):
        result = self.compare(shuttle(4, rule='T.other'))
        self.assertEqual(result['differences']['rule numbers that differ on a shared move'], 4)
        self.assertEqual(result['paired states'], 5)

    def test_another_move_is_a_difference(self):
        result = self.compare(shuttle(0))
        self.assertEqual(result['differences']['White move sets that differ'], 1)

    def test_every_state_and_every_difference_can_be_written_out(self):
        import io
        import json
        states, differences = io.StringIO(), io.StringIO()
        paired.compare(shuttle(4, rule='T.other'), chess.ROOK, self.graph, states, differences)
        self.assertEqual(len(states.getvalue().splitlines()), 5)
        records = [json.loads(line) for line in differences.getvalue().splitlines()]
        self.assertEqual([r['kind'] for r in records], ['rule numbers that differ on a shared move'] * 4)

    def test_another_continuation_shows_at_the_next_state(self):
        result = self.compare(shuttle(2))
        self.assertFalse(result['complete equivalence on every paired state'])
        self.assertEqual(result['differences']['White move sets that differ'], 1)
        self.assertEqual(result['paired states'], 3)


if __name__ == '__main__':
    unittest.main()
