"""Scoped checks of Gemini's frozen half-board measurement; no all-start rerun.

Replay its witness, reproduce the actual evaluator's controls, test warmed
caches against an independent small-game history oracle and check enumeration.
Received sources are pinned and never edited.
"""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import sys

import chess
import chess.pgn

SELECTOR = '7b4d04fdc03234f966f24008172e30eff6f98a8b73b0bb88aaa853a7fe29d2ad'
HARNESS = 'd1913d7ab15da9708e764c3870cc1f94723a9e43cedb6ff2dfdfae710ed1b795'
SUMMARY = 'f774ea10e746c1115ae3ced3cb3b641f808a5d029c3c59fa5613f80f681871c0'


def pinned(path, digest):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, path
    return raw


def load(path, name, digest):
    pinned(path, digest)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def replay(selector, example):
    board = chess.Board(example['start_fen'])
    state = selector.MethodState()
    history = Counter({(board.board_fen(), board.turn): 1})
    moves = []
    for step in example['steps']:
        move = chess.Move.from_uci(step['white_uci'])
        chosen = [c for c in selector.select_candidates(board, state)
                  if c.move == move and c.rule == step['rule']
                  and ' -> '.join(c.trace) == step['trace']]
        assert len(chosen) == 1, step
        assert move in board.legal_moves and board.san(move) == step['white_san']
        state = chosen[0].next_state
        board.push(move)
        moves.append(move)
        history[(board.board_fen(), board.turn)] += 1
        if step['black_uci']:
            reply = chess.Move.from_uci(step['black_uci'])
            assert reply in board.legal_moves and board.san(reply) == step['black_san']
            board.push(reply)
            moves.append(reply)
            history[(board.board_fen(), board.turn)] += 1
    pgn = ('[SetUp "1"]\n[FEN "' + example['start_fen'] + '"]\n\n' + example['pgn'])
    game = chess.pgn.read_game(io.StringIO(pgn))
    assert not game.errors and list(game.mainline_moves()) == moves
    assert len(example['steps']) == example['L_white_moves'] == 47
    assert board.is_checkmate() and board.halfmove_clock == 93
    assert max(history.values()) == 1
    return {'white_moves': 47, 'plies': len(moves), 'checkmate': True,
            'maximum_board_occurrences': 1, 'halfmove_clock': board.halfmove_clock,
            'all_moves_rules_traces_and_pgn_match': True}


def history_oracle(board, state, selector, limit, done=0, counts=None):
    """Independent complete-path evaluator for finite toy selectors, no memoization."""
    counts = Counter() if counts is None else counts.copy()
    key = (board.board_fen(), board.turn)
    counts[key] += 1
    if counts[key] >= 3:
        return False, None
    if done >= limit:
        return False, None
    candidates = selector(board, state)
    if not candidates:
        return False, None
    maximum = 0
    for candidate in candidates:
        if candidate.move not in board.legal_moves:
            return False, None
        moved = board.copy(stack=False)
        moved.push(candidate.move)
        if moved.is_checkmate():
            maximum = max(maximum, 1)
            continue
        if moved.is_stalemate():
            return False, None
        bcounts = counts.copy()
        bkey = (moved.board_fen(), moved.turn)
        bcounts[bkey] += 1
        if bcounts[bkey] >= 3:
            return False, None
        for reply in list(moved.legal_moves):
            if moved.is_capture(reply):
                return False, None
            child = moved.copy(stack=False)
            child.push(reply)
            ok, length = history_oracle(child, candidate.next_state, selector,
                                        limit, done + 1, bcounts)
            if not ok:
                return False, None
            maximum = max(maximum, 1 + length)
    return True, maximum


def cache_controls(selector, harness):
    rng = random.Random(20261020)
    comparisons = 0
    for case in range(64):
        end = rng.randrange(1, 7)
        limit = rng.randrange(1, 8)
        may_mate = {i for i in range(end + 1) if rng.randrange(2)} | {end}

        def toy(board, state):
            i = int(state.continuation[1:])
            queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
            found = []
            if i in may_mate:
                found.append(selector.Candidate(chess.Move(queen, chess.B7), 'Mate', (),
                                                 selector.MethodState('DONE')))
            if i < end:
                target = chess.E7 if queen == chess.D7 else chess.D7
                found.append(selector.Candidate(chess.Move(queen, target), 'Wait', (),
                                                 selector.MethodState('C' + str(i + 1))))
            return found

        evaluator = harness.HarnessEvaluator(toy, max_white_moves=limit)
        # Solve suffix roots first so subsequent queries can encounter warmed caches.
        for i in range(end, -1, -1):
            queen, black = (chess.E7, chess.B8) if i % 2 else (chess.D7, chess.A8)
            state = selector.MethodState('C' + str(i))
            board = harness.make_board(chess.B6, queen, black)
            expected = history_oracle(board, state, toy, limit)
            got = evaluator.evaluate_start(chess.B6, queen, black, state)
            assert (got.ok, got.longest_white_moves) == expected, (case, i, got, expected)
            comparisons += 1

    def mate(board, state):
        queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
        return [selector.Candidate(chess.Move(queen, chess.B7), 'Mate', (),
                                   selector.MethodState('DONE'))]

    state = selector.MethodState('FORCE')
    evaluator = harness.HarnessEvaluator(mate)
    assert evaluator.evaluate_start(chess.B6, chess.D7, chess.A8, state).ok
    wkey = ('W', chess.B6, chess.D7, chess.A8)
    third = evaluator._eval_white(chess.B6, chess.D7, chess.A8, state, 0,
                                  {wkey: 2}, set(), True)
    assert not third.ok and 'threefold_repetition' in third.failures
    second = evaluator._eval_white(chess.B6, chess.D7, chess.A8, state, 0,
                                   {wkey: 1}, set(), True)
    assert second.ok and second.max_white_moves == 1
    fiftieth = evaluator._eval_white(chess.B6, chess.D7, chess.A8, state, 49,
                                     {}, set(), True)
    fifty_first = evaluator._eval_white(chess.B6, chess.D7, chess.A8, state, 50,
                                       {}, set(), True)
    assert fiftieth.ok and not fifty_first.ok
    assert 'fifty_move_limit' in fifty_first.failures

    def wait_then_mate(board, state):
        if state.continuation == 'FORCE':
            return [selector.Candidate(chess.Move(chess.D7, chess.E7), 'Wait', (),
                                       selector.MethodState('MATE'))]
        return [selector.Candidate(chess.Move(chess.E7, chess.B7), 'Mate', (),
                                   selector.MethodState('DONE'))]

    evaluator = harness.HarnessEvaluator(wait_then_mate)
    assert evaluator.evaluate_start(chess.B6, chess.D7, chess.A8, state).longest_white_moves == 2
    bkey = ('B', chess.B6, chess.E7, chess.A8)
    third_black = evaluator._eval_white(chess.B6, chess.D7, chess.A8, state, 0,
                                        {bkey: 2}, set(), True)
    assert not third_black.ok and 'threefold_repetition' in third_black.failures
    too_late = evaluator._eval_white(chess.B6, chess.D7, chess.A8, state, 49,
                                     {}, set(), True)
    assert not too_late.ok and 'fifty_move_limit' in too_late.failures
    return {'toy_selector_cases': 64, 'warmed_cache_vs_history_oracle_comparisons': comparisons,
            'second_vs_third_white_occurrence': True,
            'prefix_third_black_occurrence_not_hidden_by_cache': True,
            'mate_on_fiftieth_allowed_and_fifty_first_rejected': True,
            'cached_two_move_finish_rejected_when_only_one_move_remains': True}


def enumerate_crosscheck(harness):
    total = adjacent = checked = legal = 0
    for wk in range(64):
        for queen in range(64):
            if queen == wk:
                continue
            for bk in range(64):
                if bk in (wk, queen):
                    continue
                total += 1
                kings_adjacent = chess.square_distance(wk, bk) <= 1
                attacked = harness.is_queen_attacking_bk(wk, queen, bk)
                expected = not kings_adjacent and not attacked
                board = harness.make_board(wk, queen, bk)
                assert board.is_valid() == expected
                adjacent += kings_adjacent
                checked += not kings_adjacent and attacked
                legal += expected
    assert (total, adjacent, checked, legal) == (249984, 26040, 79436, 144508)
    return {'total_distinct_triples': total, 'adjacent_kings': adjacent,
            'queen_check_with_nonadjacent_kings': checked, 'legal': legal,
            'all_accepted_and_rejected_distinct_placements_crosschecked': True}


def check(folder):
    selector = load(folder / 'kqk_half_board.py', 'kqk_half_board', SELECTOR)
    harness = load(folder / 'measure_kqk.py', 'frozen_half_measurement', HARNESS)
    summary = json.loads(pinned(folder / 'measurement_summary.json', SUMMARY))
    result = summary['results']
    histogram = result['universal_success_cohort']['L_histogram']
    assert sum(histogram.values()) == 144508
    assert sum(int(k) * v for k, v in histogram.items()) == 2782956
    assert max(map(int, histogram)) == result['max_L_all_starts'] == 47
    assert result['all_starts_succeeded'] and result['failed_starts_count'] == 0
    assert result['starts_that_mate_under_every_choice_and_reply'] == 144508
    assert not any(result['failure_types_and_affected_starts'].values())
    assert Fraction(result['mean_L_all_starts_exact']) == Fraction(695739, 36127)
    # JSON represents the evaluator's tuple-valued failure details as lists.
    assert json.loads(json.dumps(harness.run_harness_controls())) == summary['controls']
    return {'selector_sha256_raw': SELECTOR, 'harness_sha256_raw': HARNESS,
            'summary_sha256_raw': SUMMARY, 'full_domain_rerun': False,
            'original_controls_reproduced': 6, 'histogram_and_exact_mean_consistent': True,
            'replay': replay(selector, result['longest_line_example']),
            'cache_controls': cache_controls(selector, harness),
            'enumeration': enumerate_crosscheck(harness)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.input)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
