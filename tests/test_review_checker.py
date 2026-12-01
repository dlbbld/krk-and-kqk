"""Controls for the shared review checker and the paired comparison: deliberately faulty toy selectors.

Each toy is a few lines and belongs to no mating method. The controls test the
tools; they say nothing about any method.
"""
import importlib.util
import io
import json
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


def walk(selector, fen, piece='R', **limits):
    result = checker.Walk(selector, checker.PIECES[piece], **limits)
    result.run([checker.squares(chess.Board(fen), checker.PIECES[piece])])
    length, mask = result.lengths()
    root = result.roots[0]
    found = {name for name, bit in result.bit.items() if mask[root] & bit}
    return result, length[root], found


THIRD = 'third occurrence of a board'
TOO_LONG = 'longer than fifty moves'
REPLY = 'game ends where a reply is required'
EXPOSED = '8/8/8/4k3/R7/8/8/K7 w - - 0 1'    # White Ka1 Ra4, Black Ke5: after Re4+ Black can take the rook or step away


class Checker(unittest.TestCase):
    def expect(self, selector, fen, length, findings, piece='R', **limits):
        result, found_length, found = walk(selector, fen, piece, **limits)
        self.assertEqual(found, set(findings))
        self.assertEqual(found_length, length)
        return result

    def test_a_clean_mate_in_one_passes(self):
        self.expect(toy(lambda b, m: [option('a1a8', expect='mate')]), CORNER, 1, [])

    def test_a_winning_option_does_not_hide_a_drawing_option(self):
        self.expect(toy(lambda b, m: [option('a1a8', expect='mate'), option('a1g1', expect='either')]),
                    CORNER, None, ['stalemate'])

    def test_mate_where_a_reply_is_required_is_reported_and_still_mates(self):
        self.expect(toy(lambda b, m: [option('a1a8')]), CORNER, 1, [REPLY])
        self.expect(toy(lambda b, m: [option('a1a8', expect='either')]), CORNER, 1, [])

    def test_stalemate_also_reports_the_stated_ending_it_breaks(self):
        self.expect(toy(lambda b, m: [option('a1g1')]), CORNER, None, ['stalemate', REPLY])
        self.expect(toy(lambda b, m: [option('a1g1', expect='mate')]), CORNER, None,
                    ['stalemate', 'mate stated but not mate'])

    def test_a_stated_mate_that_is_not_mate_fails(self):
        self.expect(toy(lambda b, m: [option('a1a7', expect='mate')]), CORNER, None, ['mate stated but not mate'])

    def test_losing_the_piece_fails(self):
        self.expect(toy(lambda b, m: [option('a7g7')]), LOOSE, None, ['piece lost'])

    def test_a_lost_piece_does_not_hide_a_finding_after_another_reply(self):
        selector = types.SimpleNamespace(
            start_memory=lambda board: 0, after_reply=lambda board, token: 1,
            decide=lambda board, memory: [option('a4e4')] if memory == 0 else {'gap': 'G', 'reason': 'no instruction'})
        self.expect(selector, EXPOSED, None, ['piece lost', 'instruction gap'])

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

    def test_a_cycle_of_board_and_memory_fails_and_repeats_without_limit(self):
        endless = toy(lambda b, m: [option('f1f2' if checker.squares(b, chess.ROOK)[1] == chess.F1 else 'f2f1')])
        result = self.expect(endless, SHUTTLE, None, ['cycle of board and memory', THIRD])
        self.assertEqual(result.history()['white to move']['most occurrences on one line'],
                         'unbounded (cycle of board and memory)')

    def test_gap_reachable_through_cycle_in_either_start_order(self):
        def decide(board, memory):
            if memory == 'gap':
                return {'gap': 'G', 'reason': 'no instruction'}
            if board.king(chess.BLACK) == chess.H8:
                return [option('f1f2'), option('f1f3', token='gap')]
            return [option('f2f1')]

        a = chess.Board(SHUTTLE)
        b = a.copy()
        b.push_uci('f1f2')
        b.push_uci('h8g8')
        for boards in ((a, b), (b, a)):
            result = checker.Walk(toy(decide), chess.ROOK)
            result.run([checker.squares(board, chess.ROOK) for board in boards])
            lengths, masks = result.lengths()
            for start in result.roots:
                self.assertIsNone(lengths[start])
                self.assertTrue(masks[start] & result.bit['instruction gap'])

    def test_black_only_threefold_fails_the_start(self):
        # Black must take different replies on earlier visits to reach the third.
        # Off that line use a known mating selector, so no other failure masks the result.
        fallback = checker.load_selector(ROOT /
            'decisions/evidence/shared-review-checker-2026-12-01/adapters/grok_krk_half.py')
        line = [(chess.B8, 'd7h7'), (chess.A8, 'h7e7'), (chess.B8, 'e7h7'),
                (chess.C8, 'h7f7'), (chess.B8, 'f7h7')]

        def decide(board, memory):
            if isinstance(memory, int):
                if memory < len(line) and board.king(chess.BLACK) == line[memory][0]:
                    return [option(line[memory][1], token=memory + 1)]
                memory = ('fallback', fallback.start_memory(board))
            return [dict(entry, token=('fallback', entry['token']))
                    for entry in fallback.decide(board, memory[1])]

        position = '1k6/3R4/1K6/8/8/8/8/8 w - - 0 1'
        result = self.expect(toy(decide, start=0), position, None, [THIRD])
        history = result.history()
        self.assertEqual(history['white to move']['most occurrences on one line'], 2)
        self.assertEqual(history['black to move']['most occurrences on one line'], 3)

    def test_a_second_occurrence_still_wins_and_a_third_fails_the_start(self):
        """Occurrences are counted across different memories. The start with a third one can be drawn."""
        for limit, length, findings, occurrences in ((2, 3, [], (2, 1)), (4, None, [THIRD], (3, 2))):
            result = self.expect(shuttle(limit), SHUTTLE, length, findings)
            history = checker.board_history(result)
            self.assertEqual((history['white to move']['most occurrences on one line'],
                              history['black to move']['most occurrences on one line']), occurrences)

    def test_a_third_occurrence_with_black_to_move_is_counted(self):
        # From Rf3 the board with Black to move, rook f1 and king h8 arises after White's moves 1, 3 and 5.
        result = self.expect(shuttle(5), SHUTTLE.replace('5R2', '8').replace('8/8/8 w', '5R2/8/8 w'), None, [THIRD])
        self.assertEqual(result.history()['black to move']['most occurrences on one line'], 3)

    def test_a_third_occurrence_fails_only_the_starts_that_reach_it(self):
        result = checker.Walk(shuttle(4), chess.ROOK)
        result.run([checker.squares(chess.Board(fen), chess.ROOK) for fen in (SHUTTLE, CORNER)])
        length, mask = result.lengths()
        # From the second start the same selector repeats a board only once and mates in five.
        self.assertEqual([length[root] for root in result.roots], [None, 5])
        self.assertFalse(mask[result.roots[1]] & result.fail_mask)

    def test_one_move_with_two_continuations_is_followed_twice(self):
        result = self.expect(toy(two_continuations, start='start'), SHUTTLE, None, ['instruction gap'])
        self.assertEqual(len(result.edges[result.roots[0]]), 2)

    def test_a_line_longer_than_fifty_moves_fails(self):
        self.expect(shuttle(102), SHUTTLE, None, [TOO_LONG, THIRD])

    def test_memory_that_grows_on_every_move_cannot_run_for_ever(self):
        result = self.expect(shuttle(10 ** 12), SHUTTLE, None, [TOO_LONG, THIRD])
        self.assertEqual(len(result.key), 51)
        self.assertEqual(max(result.depth), 50)

    def test_the_state_limit_stops_the_walk_with_a_failure(self):
        result = self.expect(shuttle(30), SHUTTLE, None, ['exploration stopped at the state limit', THIRD],
                             max_states=10)
        self.assertEqual((len(result.key), result.unexamined), (11, 1))

    def test_every_finding_is_kept_and_the_summary_keeps_five(self):
        result = checker.Walk(toy(lambda b, m: [option(chess.Move(checker.squares(b, chess.ROOK)[1], chess.A8).uci())]),
                              chess.ROOK)
        result.run([(chess.H6, chess.square(0, rank), chess.H8) for rank in range(6)])
        _, mask = result.lengths()
        self.assertEqual(sum(bool(mask[root] & result.bit[REPLY]) for root in result.roots), 6)
        self.assertEqual(len(result.witness[REPLY]), 5)
        self.assertEqual([finding for _, finding, _ in result.findings], [REPLY] * 6)

    def test_a_longest_line_names_every_rule(self):
        result, length, _ = walk(shuttle(2), SHUTTLE)
        lengths, _ = result.lengths()
        self.assertEqual(result.longest_line(result.roots[0], lengths),
                         '1. f1f2 {T.wait} h8g8 2. f2f1 {T.wait} g8h8 3. f1f8# {T.mate}')


DATACLASS_SELECTOR = """
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Memory:
    phase: str = 'start'


def start_memory(board):
    return Memory()


def decide(board, memory):
    return [{'move': 'a1a8', 'rule': 'T', 'step': None, 'one_move': False, 'expect': 'EXPECT', 'token': memory}]


def after_reply(board, token):
    return token
"""
SHUTTLE_SELECTOR = """
from test_review_checker import shuttle
toy = shuttle(4)
start_memory, decide, after_reply = toy.start_memory, toy.decide, toy.after_reply
"""


class CommandLine(unittest.TestCase):
    """The program as the coordinator runs it, on a selector file."""

    def run_checker(self, source, fens):
        import json
        import os
        import subprocess
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        folder = Path(folder.name)
        (folder / 'selector.py').write_text(source)
        (folder / 'starts').write_text('\n'.join(fens) + '\n')
        process = subprocess.run(
            [sys.executable, str(ROOT / 'tools/review_checker.py'), '--selector', str(folder / 'selector.py'),
             '--piece', 'R', '--starts', str(folder / 'starts'), '--output', str(folder / 'out')],
            env=dict(os.environ, PYTHONPATH=str(ROOT / 'tests')), capture_output=True, text=True)
        summary = folder / 'out/summary.json'
        return (process, json.loads(summary.read_text()) if summary.exists() else None,
                (folder / 'out/per-start.tsv').read_text() if summary.exists() else None,
                (folder / 'out/findings.jsonl').read_text().splitlines() if summary.exists() else None)

    def test_callback_exceptions_preserve_other_starts_in_both_programs(self):
        import subprocess

        audit = ROOT / 'decisions/evidence/quarter-review-preflight-audit-2026-12-01'
        base = (audit / 'raising_selector.py').read_text()
        cases = (
            ('start_memory', "def start_memory(board):\n"
             "    if board.king(chess.WHITE) == chess.G6: raise ValueError('initial')\n"
             "    return 0\n", SHUTTLE, '', 'no initial memory', 'ValueError: initial'),
            ('after_reply', "def after_reply(board, token): raise ValueError('reply')\n",
             '6k1/8/6K1/8/8/8/5R2/8 w - - 0 1', '1. f1f2 h8g8', 'token=1', 'ValueError: reply'),
            ('decide', '', SHUTTLE, '1. f1f2 h8g8 2. f2f1 g8h8', 'memory=2', "KeyError: 'no entry for this position'"),
        )
        for name, override, board, line, context, error in cases:
            with self.subTest(name=name):
                process, summary, rows, findings = self.run_checker(base + '\n' + override, [SHUTTLE, CORNER])
                self.assertEqual((process.returncode, process.stderr), (1, ''))
                self.assertEqual(summary['starts affected, by failure']['selector exception'], 1)
                self.assertIsNone(summary['maximum'])
                self.assertEqual([row.split('\t')[1] for row in rows.splitlines()], ['-', '1'])
                finding, = map(json.loads, findings)
                detail = f'{name} ({context}) raised {error}'
                self.assertEqual((finding['finding'], finding['start'], finding['board'], finding['line'],
                                  finding['detail']), ('selector exception', SHUTTLE, board, line, detail))

                folder = Path(process.args[process.args.index('--output') + 1]).parent
                graph = author_graph(shuttle(2), SHUTTLE, folder)
                graph.write_text(f'node\t99\t1\t0\t1\t{CORNER}\t0\nedge\t99\t0\ta1a8\t-\t-\tT.mate\n'
                                 + graph.read_text())
                output = folder / 'paired.json'
                output.write_text('{"stale": true}')
                trace, differences = folder / 'states', folder / 'differences'
                proc = subprocess.run([sys.executable, str(ROOT / 'tools/review_paired_compare.py'),
                                       '--selector', str(folder / 'selector.py'), '--piece', 'R',
                                       '--graph', str(graph), '--starts', str(folder / 'starts'),
                                       '--blind-summary', str(folder / 'out/summary.json'), '--output', str(output),
                                       '--states', str(trace), '--differences', str(differences)], capture_output=True)
                self.assertEqual((proc.returncode, proc.stderr), (1, b''))
                result = json.loads(output.read_text())
                self.assertTrue(result['comparison complete'])
                self.assertFalse(result[EQUAL])
                self.assertEqual(result['compared']['starts paired'], 2)
                diff, = map(json.loads, differences.read_text().splitlines())
                self.assertEqual((diff['kind'], diff['board'], diff['detail']), ('selector exception', board, detail))
                states = list(map(json.loads, trace.read_text().splitlines()))
                self.assertTrue(any(s.get('selector exception') == detail for s in states))
                self.assertTrue(any(s['board'] == CORNER and s['selector moves'] == ['a1a8:T.mate'] for s in states))

    def test_selector_lookahead_cannot_change_legality_board(self):
        source = (ROOT / 'decisions/evidence/quarter-review-preflight-2026-12-01/mutating_selector.py').read_text()
        process, summary, _, _ = self.run_checker(source, [CORNER])
        self.assertEqual(process.returncode, 1)
        self.assertIsNone(summary['maximum'])
        self.assertEqual(summary['starts affected, by failure']['illegal move'], 1)
        process, summary, _, _ = self.run_checker(source.replace("move='a3a8'", "move='a1a8'"), [CORNER])
        self.assertEqual((process.returncode, summary['maximum']), (0, 1))

    def test_mixed_marks_apply_to_the_entire_rule_step(self):
        source = (ROOT / 'decisions/evidence/quarter-review-preflight-2026-12-01/mixed_marker.py').read_text()
        process, summary, _, _ = self.run_checker(source, [SHUTTLE])
        self.assertEqual((process.returncode, summary['maximum']), (1, 3))
        flags = summary['starts affected, by audit finding']
        self.assertEqual(flags['one-move rule with several moves'], 1)
        self.assertEqual(flags['inconsistent one-move declaration'], 1)

    def test_gap_exports_a_reached_board_with_no_moves(self):
        source = "def start_memory(board): return None\ndef decide(board, memory): return {'gap': 'T'}"
        process, summary, _, _ = self.run_checker(source, [CORNER])
        self.assertEqual(process.returncode, 1)
        self.assertEqual(summary['boards reached with White to move'], 1)
        path = Path(process.args[process.args.index('--output') + 1]) / 'reached.tsv'
        self.assertEqual(path.read_text(), CORNER + '\t\n')

    def test_a_selector_with_a_dataclass_memory_and_postponed_annotations_loads(self):
        process, summary, per_start, _ = self.run_checker(DATACLASS_SELECTOR.replace('EXPECT', 'mate'), [CORNER])
        self.assertEqual((process.returncode, process.stderr), (0, ''))
        self.assertEqual((summary['starts that mate under every option and reply'], summary['maximum']), (1, 1))
        self.assertEqual(per_start, CORNER + '\t1\ta1a8\n')

    def test_a_third_occurrence_gives_a_failed_start_no_maximum_and_a_failing_exit(self):
        process, summary, per_start, findings = self.run_checker(SHUTTLE_SELECTOR, [SHUTTLE])
        self.assertEqual(process.returncode, 1)
        self.assertEqual((summary['starts that mate under every option and reply'], summary['maximum'], summary['mean']),
                         (0, None, None))
        self.assertEqual(summary['starts affected, by failure'][THIRD], 1)
        self.assertEqual(per_start.split('\t')[1], '-')
        self.assertTrue(findings)

    def test_empty_start_file_fails_without_certifying_coverage(self):
        process, summary, rows, _ = self.run_checker(SHUTTLE_SELECTOR, [])
        self.assertNotEqual(process.returncode, 0)
        self.assertIn('No starting positions', process.stderr)
        self.assertFalse(summary['exploration complete'])
        self.assertEqual((summary['starts'], summary['maximum'], rows), (0, None, ''))

    def test_the_findings_file_holds_every_finding(self):
        import json
        starts = [checker.make_board(chess.H6, chess.square(0, rank), chess.H8, chess.ROOK).fen() for rank in range(6)]
        source = DATACLASS_SELECTOR.replace("'a1a8'", "'a' + str(board.pieces(4, True).pop() // 8 + 1) + 'a8'")
        process, summary, _, findings = self.run_checker(source.replace('EXPECT', 'reply'), starts)
        self.assertEqual(process.returncode, 1, process.stderr)
        self.assertEqual(summary['starts affected, by audit finding'][REPLY], 6)
        self.assertEqual(len(summary['witnesses'][REPLY]), 5)
        records = [json.loads(line) for line in findings]
        self.assertEqual([(r['finding'], r['failure']) for r in records], [(REPLY, False)] * 6)
        self.assertEqual({r['board'] for r in records}, set(starts))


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
            label = rule if step is None else f'{rule}({step})'
            if kind == 'mate':
                lines.append(f'edge\t{number}\t{choice}\t{uci}\t-\t-\t{label} toy')
            for child in children:
                reply = chess.Move(result.key[number][2], result.key[child][2]).uci()
                lines.append(f'edge\t{number}\t{choice}\t{uci}\t{reply}\t{child}\t{label} toy')
    path = Path(folder) / 'graph.tsv'
    path.write_text('\n'.join(lines) + '\n')
    return path


def branching(*counts):
    """From the start the same move under the same rule, once for each count; then the shuttle that mates at 4."""
    def decide(board, memory):
        if memory == 'start':
            return [option('f1f2', 'T.wait', token=count) for count in counts]
        return shuttle(4).decide(board, memory)
    return toy(decide, start='start')


def wrapped(selector):
    """The same play with another form of memory."""
    return types.SimpleNamespace(
        start_memory=lambda board: ('kept', selector.start_memory(board)),
        decide=lambda board, memory: selector.decide(board, memory[1]),
        after_reply=lambda board, token: ('kept', selector.after_reply(board, token)))


EQUAL = 'complete equivalence on every paired state'
START = checker.squares(chess.Board(SHUTTLE), chess.ROOK)


class PairedComparison(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.graph = author_graph(shuttle(4), SHUTTLE, self.folder.name)

    def compare(self, selector, graph=None, **more):
        return paired.compare(selector, chess.ROOK, graph or self.graph, **more)

    def changed_graph(self, change):
        path = Path(self.folder.name) / 'changed.tsv'
        path.write_text(change(self.graph.read_text()))
        return path

    def test_the_same_play_is_equivalent_on_every_paired_state(self):
        result = self.compare(shuttle(4))
        self.assertTrue(result[EQUAL])
        self.assertEqual(result['paired states'], 5)
        self.assertEqual(result['author nodes not reached by pairing'], 0)
        self.assertEqual(result['established'], {
            'no difference on any paired state': True, 'at least one start paired': True,
            'every node of the author graph paired': True,
            'starts of the graph equal the expected starts': None, 'expected starts': None})

    def test_forward_work_limit_stops_without_a_verdict_of_difference(self):
        result = self.compare(shuttle(4), max_work=4)
        self.assertFalse(result['comparison complete'])
        self.assertFalse(result[EQUAL])
        self.assertTrue(self.compare(shuttle(4), max_work=5)[EQUAL])

    def test_alternative_matching_shares_the_work_limit(self):
        graph = author_graph(branching(1, 3), SHUTTLE, self.folder.name)
        # Reserve one root and four alternative matches. Recursive lookahead
        # must use the same budget before it can decide any continuation.
        result = self.compare(branching(3, 1), graph, max_work=5)
        self.assertFalse(result['comparison complete'])
        self.assertFalse(result[EQUAL])
        self.assertTrue(self.compare(branching(3, 1), graph, max_work=100)[EQUAL])

    def test_incomplete_blind_receipt_skips_pairing_and_clears_stale_trace(self):
        import hashlib
        import json
        import subprocess
        folder = Path(self.folder.name)
        selector = folder / 'selector.py'
        selector.write_text("raise AssertionError('incomplete run must not load selector')")
        summary = folder / 'blind.json'
        summary.write_text(json.dumps({'piece': 'R', 'selector_sha256': hashlib.sha256(selector.read_bytes()).hexdigest(),
                                       'exploration complete': False}))
        trace = folder / 'states'
        trace.write_text('previous run')
        output = folder / 'result.json'
        process = subprocess.run([sys.executable, str(ROOT / 'tools/review_paired_compare.py'),
                                  '--piece', 'R', '--selector', str(selector), '--blind-summary', str(summary),
                                  '--graph', 'unopened', '--output', str(output), '--states', str(trace)],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 2, process.stderr)
        self.assertEqual(json.loads(output.read_text())['reason'], 'blind exploration incomplete')
        self.assertEqual(trace.read_text(), '')

    def test_another_form_of_memory_is_equivalent(self):
        self.assertTrue(self.compare(wrapped(shuttle(4)))[EQUAL])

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

    def test_exception_in_trial_pair_preserves_successful_continuation(self):
        author = branching(1)
        graph = author_graph(author, SHUTTLE, self.folder.name)
        for name in ('decide', 'after_reply'):
            with self.subTest(name=name):
                selector = branching(1, 'bad')
                original = getattr(selector, name)

                def callback(board, value):
                    if value == 'bad':
                        raise ValueError('bad continuation')
                    return original(board, value)

                setattr(selector, name, callback)
                trace = io.StringIO()
                result = self.compare(selector, graph, states=trace)
                self.assertEqual(result['differences']['selector exception'], 1)
                self.assertEqual(result['differences']['continuations of one move under one rule that differ'], 1)
                self.assertEqual(result['author nodes not reached by pairing'], 0)
                example, = result['examples']['selector exception']
                self.assertIn(name, example['detail'])
                self.assertIn('bad continuation', example['detail'])
                self.assertIn('f1f8:T.mate', trace.getvalue())

    def test_another_continuation_shows_at_the_next_state(self):
        result = self.compare(shuttle(2))
        self.assertFalse(result[EQUAL])
        self.assertEqual(result['differences']['White move sets that differ'], 1)
        self.assertEqual(result['paired states'], 3)

    def test_a_graph_without_starts_certifies_nothing(self):
        def no_roots(text):
            rows = [line.split('\t') for line in text.splitlines()]
            return ''.join('\t'.join(row[:2] + ['0'] + row[3:] if row[0] == 'node' else row) + '\n' for row in rows)
        result = self.compare(shuttle(4), self.changed_graph(no_roots))
        self.assertFalse(result[EQUAL])
        self.assertEqual((result['paired states'], result['author nodes not reached by pairing']), (0, 5))
        self.assertFalse(result['established']['at least one start paired'])
        self.assertTrue(result['established']['no difference on any paired state'])

    def test_author_nodes_left_out_certify_nothing(self):
        extra = 'node\t99\t0\t0\t1\t7k/8/7K/8/8/8/8/R7 w - - 0 1\tunreached\n'
        result = self.compare(shuttle(4), self.changed_graph(lambda text: text + extra))
        self.assertFalse(result[EQUAL])
        self.assertFalse(result['established']['every node of the author graph paired'])

    def test_the_starts_of_the_graph_are_checked_against_the_expected_starts(self):
        result = self.compare(shuttle(4), starts=[START])
        self.assertTrue(result[EQUAL])
        self.assertEqual(result['established']['starts of the graph equal the expected starts'], True)
        result = self.compare(shuttle(4), starts=[START, checker.squares(chess.Board(CORNER), chess.ROOK)])
        self.assertFalse(result[EQUAL])
        self.assertEqual(result['differences']['expected starts missing from the graph'], 1)
        result = self.compare(shuttle(4), starts=[])
        self.assertEqual(result['differences']['starts of the graph that are not expected'], 1)

    def test_a_gap_at_a_paired_state_has_a_row_in_the_state_trace(self):
        import io
        import json
        states = io.StringIO()
        result = paired.compare(toy(lambda b, m: {'gap': 'G', 'reason': 'gap'}), chess.ROOK, self.graph, states)
        self.assertEqual(result['differences']['selector reports a gap'], 1)
        rows = [json.loads(line) for line in states.getvalue().splitlines()]
        self.assertEqual(len(rows), 1)
        self.assertIn('selector gap', rows[0])
        self.assertEqual(rows[0]['author moves'], ['f1f2:T.wait'])

    def test_unusable_returns_preserve_the_other_start_and_report_the_failing_callback(self):
        graph = author_graph(shuttle(2), SHUTTLE, self.folder.name)
        graph.write_text(f'node\t99\t1\t0\t1\t{CORNER}\t0\nedge\t99\t0\ta1a8\t-\t-\tT.mate\n'
                         + graph.read_text())
        starts = [checker.squares(chess.Board(fen), chess.ROOK) for fen in (SHUTTLE, CORNER)]
        cases = [
            ('start_memory', lambda: {}, 'start_memory returned unusable memory of type dict'),
            ('after_reply', lambda: [], 'after_reply (token=1) returned unusable memory of type list'),
            ('decide', lambda: 7, 'decide result (int)'),
            ('decide', lambda: {'options': [option('f1f2', 'T.wait', token=1)], 'notes': 7}, 'decide notes'),
            ('decide', lambda: [option('f1f2', step=[1])], 'decide option 1'),
        ]
        for name, bad, detail in cases:
            with self.subTest(detail=detail):
                selector = shuttle(2)
                original = getattr(selector, name)

                def callback(board, *args):
                    if board.king(chess.WHITE) == chess.G6:
                        return bad()
                    return original(board, *args)

                setattr(selector, name, callback)
                inner = selector.decide

                def decide(board, memory):
                    if board.king(chess.WHITE) == chess.H6:
                        return [option('a1a8', 'T.mate', 'mate')]
                    return inner(board, memory)

                selector.decide = decide
                walk = checker.Walk(selector, chess.ROOK)
                walk.run(starts)
                lengths, _ = walk.lengths()
                self.assertEqual([lengths[n] for n in walk.roots], [None, 1])
                self.assertTrue(any(detail in text for _, _, text in walk.findings))
                trace = io.StringIO()
                result = self.compare(selector, graph, states=trace, starts=starts)
                kind = paired.UNREADABLE if name == 'decide' else checker.SELECTOR_EXCEPTION
                self.assertTrue(result['comparison complete'])
                self.assertFalse(result[EQUAL])
                self.assertTrue(any(detail in e['detail'] for e in result['examples'][kind]))
                self.assertIn('a1a8:T.mate', trace.getvalue())

    def test_partly_unreadable_decision_keeps_valid_siblings_in_both_checkers(self):
        def options():
            yield option('f1f2', step=[])
            yield option('f1f2', 'T.wait', token=1)
            raise ValueError('truncated options')

        selector = shuttle(2)
        decide = selector.decide
        selector.decide = lambda board, memory: options() if memory == 0 else decide(board, memory)
        run, length, found = walk(selector, SHUTTLE)
        self.assertIsNone(length)
        self.assertEqual(found, {'bad selector result'})
        self.assertEqual(len(run.key), 3)
        self.assertEqual(len(run.findings), 2)
        graph = author_graph(shuttle(2), SHUTTLE, self.folder.name)
        result = self.compare(selector, graph)
        self.assertEqual(result['differences'][paired.UNREADABLE], 2)
        self.assertEqual(result['author nodes paired'], 3)

    def test_missing_callback_is_a_local_finding(self):
        selector = shuttle(2)
        del selector.after_reply
        _, length, found = walk(selector, SHUTTLE)
        self.assertIsNone(length)
        self.assertEqual(found, {checker.SELECTOR_EXCEPTION})
        result = self.compare(selector)
        detail = result['examples'][checker.SELECTOR_EXCEPTION][0]['detail']
        self.assertIn('after_reply', detail)
        self.assertIn('AttributeError', detail)


    def test_a_result_that_cannot_be_read_is_a_difference(self):
        result = self.compare(toy(lambda b, m: [{'move': 'f1f2'}], start=0))
        self.assertEqual(result['differences']['selector result that cannot be read'], 1)

    def test_a_stated_mate_where_the_game_continues_is_a_difference(self):
        mates = toy(lambda b, m: [dict(o, expect='mate') for o in shuttle(4).decide(b, m)], start=0)
        result = self.compare(mates)
        self.assertFalse(result[EQUAL])
        self.assertEqual(result['differences']['selector states mate where the game continues'], 1)

    def test_terminal_edge_distinguishes_stated_mate_from_stalemate(self):
        graph = Path(self.folder.name) / 'terminal.tsv'
        start = checker.squares(chess.Board(CORNER), chess.ROOK)
        for move, failed, value in [('a1g1', True, '-'), ('a1a8', False, '1')]:
            graph.write_text(f'node\t0\t1\t{int(failed)}\t{value}\t{CORNER}\tinitial\n'
                             f'edge\t0\t0\t{move}\t-\t-\tT toy\n')
            selector = toy(lambda b, m: [option(move, expect='mate')])
            result = self.compare(selector, graph, starts=[start])
            self.assertEqual(result[EQUAL], not failed)
            self.assertEqual(result['differences']['selector states mate at stalemate'], int(failed))

    def test_a_reply_expected_where_the_game_ends_is_a_difference(self):
        replies = toy(lambda b, m: [dict(o, expect='reply') for o in shuttle(4).decide(b, m)], start=0)
        self.assertEqual(self.compare(replies)['differences']['game ends where the selector expects a reply'], 1)

    def test_a_step_that_only_one_side_numbers_is_a_difference(self):
        numbered = self.changed_graph(lambda text: text.replace('T.wait toy', 'T.wait(1) toy'))
        result = self.compare(shuttle(4), numbered)
        self.assertFalse(result[EQUAL])
        self.assertEqual(result['differences']['manoeuvre steps that differ'], 4)
        stepped = toy(lambda b, m: [dict(o, step=1) for o in shuttle(4).decide(b, m)], start=0)
        self.assertEqual(self.compare(stepped)['differences']['manoeuvre steps that differ'], 5)
        self.assertEqual(self.compare(stepped, numbered)['differences']['manoeuvre steps that differ'], 1)

    def test_two_continuations_of_one_move_are_paired_by_what_follows(self):
        graph = author_graph(branching(1, 3), SHUTTLE, self.folder.name)
        for selector in (branching(1, 3), branching(3, 1), wrapped(branching(3, 1)), branching(3, 1, 3)):
            result = self.compare(selector, graph)
            self.assertTrue(result[EQUAL])
            self.assertEqual(result['author nodes not reached by pairing'], 0)
            self.assertEqual(result['compared']['moves with several continuations under one rule'], 1)

    def test_a_continuation_without_an_equal_one_on_the_other_side_is_a_difference(self):
        graph = author_graph(branching(1, 3), SHUTTLE, self.folder.name)
        for selector, alone in ((branching(1, -1), 'of which 1 without an equal selector continuation; '
                                                   'selector has 2, of which 1 without'),
                                (branching(1), 'of which 1 without an equal selector continuation; '
                                               'selector has 1, of which 0 without'),
                                (branching(1, 3, -1), 'of which 0 without an equal selector continuation; '
                                                      'selector has 3, of which 1 without')):
            result = self.compare(selector, graph)
            self.assertFalse(result[EQUAL])
            kind = 'continuations of one move under one rule that differ'
            self.assertEqual(result['differences'][kind], 1)
            self.assertIn(alone, result['examples'][kind][0]['detail'])


if __name__ == '__main__':
    unittest.main()
