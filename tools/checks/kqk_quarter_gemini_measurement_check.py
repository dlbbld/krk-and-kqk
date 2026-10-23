"""Audit Gemini revision-02 measurement without author code or other selectors.

Test the received evaluator's warmed cache on a legal history. Independently
expand the unchanged selector into a finite graph, compute lengths and audit
board repetitions on both turns. No method repairs or cached history verdicts.
"""
import argparse
from collections import Counter, defaultdict, deque
from contextlib import redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import time

import chess
import chess.pgn
from acyclic_board_history import controls, repetition_groups

SOURCE = '0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3'
HARNESS = '28749d78fab9bb63f6ae8db9dbeaf0a94f03f0b63c986b553742b2304719e655'


def load(name, path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def cache_witness(h):
    board = chess.Board('k7/3Q4/2K5/8/8/8/8/8 b - - 0 1')
    history = Counter()
    prefix = ['a8b8', 'd7e6', 'b8a8', 'e6d7', 'a8b8', 'd7d6', 'b8a8']
    for uci in prefix:
        history[h.b_key(board)] += 1
        move = chess.Move.from_uci(uci)
        assert move in board.legal_moves and max(history.values()) < 3
        board.push(move)
    assert history[h.b_key(board)] == 0

    def selector(board, state):
        step = state.get('step', 0)
        return 'TOY', [chess.Move.from_uci('d6d7' if step == 0 else 'd7b7')], {'step': step+1}

    warm = h.Evaluator(selector)
    assert warm.evaluate_start(board.copy(stack=False), {'step': 0}) == (True, None, 2)
    cold = h.Evaluator(selector)
    warm.active_boards = dict(history); cold.active_boards = dict(history)
    cold_result = cold._dfs_white(board.copy(stack=False), {'step': 0}, 3, 7)
    warm_result = warm._dfs_white(board.copy(stack=False), {'step': 0}, 3, 7)
    assert cold_result == (False, 'threefold_repetition', 4)
    assert warm_result == (True, None, 2)
    return {'legal_prefix_start': 'k7/3Q4/2K5/8/8/8/8/8 b - - 0 1',
            'legal_prefix': prefix, 'query_fen': board.fen(),
            'cold_result': cold_result, 'warm_result': warm_result,
            'scope': 'Toy selector exposes evaluator defect, not a method counterexample.'}


def replay(selector, summary):
    game = chess.pgn.read_game(io.StringIO(summary['longest_line']['pgn']))
    assert game and not game.errors
    board = game.board(); state = {'mode': 'start'}; white_moves = 0
    for node in game.mainline():
        move = node.move
        assert move in board.legal_moves
        if board.turn:
            rule, candidates, next_state = selector.select_candidates(board, dict(state))
            assert move in candidates and node.comment == rule
            state = dict(next_state); white_moves += 1
        board.push(move)
        assert not board.is_repetition(3) and not board.can_claim_fifty_moves()
    assert board.is_checkmate() and white_moves == 37
    return {'white_moves': white_moves, 'final_fen': board.fen(),
            'all_moves_rules_and_draw_checks_pass': True}


def pack(board):
    q = board.pieces_mask(chess.QUEEN, chess.WHITE)
    assert q and q.bit_count() == 1
    return board.king(chess.WHITE) | ((q.bit_length()-1) << 6) | (board.king(chess.BLACK) << 12)


def make_board(p):
    board = chess.Board(None)
    for sq, symbol in [(p & 63, 'K'), ((p >> 6) & 63, 'Q'), (p >> 12, 'k')]:
        board.set_piece_at(sq, chess.Piece.from_symbol(symbol))
    board.turn = chess.WHITE
    return board


def graph_audit(selector, starts, saved_lengths):
    keys = []; index = {}; children = []; mates = []
    black_groups = defaultdict(dict)
    root_ids = []
    def intern(p, state):
        key = p, tuple(sorted(state.items()))
        if key not in index:
            index[key] = len(keys); keys.append(key); children.append([]); mates.append(0)
        return index[key]
    for wk, wq, bk in starts:
        root_ids.append(intern(wk | (wq << 6) | (bk << 12), {'mode': 'start'}))
    cursor = candidate_edges = reply_edges = 0
    rules = Counter()
    while cursor < len(keys):
        p, state = keys[cursor]
        board = make_board(p)
        assert board.is_valid()
        rule, candidates, next_state = selector.select_candidates(board, dict(state))
        assert candidates, (board.fen(), state)
        assert len(set(candidates)) == len(candidates)
        linked = set()
        for move in candidates:
            assert move in board.legal_moves
            rules[rule] += 1; candidate_edges += 1
            board.push(move)
            if board.is_checkmate():
                mates[cursor] += 1; board.pop(); continue
            assert not board.is_stalemate()
            black_board = pack(board)
            event_children = set()
            replies = list(board.legal_moves)
            assert replies
            for reply in replies:
                board.push(reply)
                assert board.pieces(chess.QUEEN, chess.WHITE)
                child = intern(pack(board), next_state)
                linked.add(child); event_children.add(child)
                reply_edges += 1
                board.pop()
            assert cursor not in black_groups[black_board]
            black_groups[black_board][cursor] = event_children
            board.pop()
        children[cursor] = list(linked)
        cursor += 1
        if cursor % 50000 == 0:
            print('expanded', cursor, 'discovered', len(keys), flush=True)
    indegree = [0] * len(keys)
    for row in children:
        for child in row:
            indegree[child] += 1
    ready = deque(i for i, degree in enumerate(indegree) if not degree)
    order = []
    while ready:
        node = ready.popleft(); order.append(node)
        for child in children[node]:
            indegree[child] -= 1
            if not indegree[child]: ready.append(child)
    assert len(order) == len(keys), 'Actual method graph has a cycle'
    lengths = [0] * len(keys)
    for node in reversed(order):
        lengths[node] = max([1] if mates[node] else [0])
        for child in children[node]:
            lengths[node] = max(lengths[node], 1 + lengths[child])
        assert lengths[node] > 0
    root_lengths = [lengths[node] for node in root_ids]
    assert root_lengths == saved_lengths
    assert max(root_lengths) == 37 and sum(root_lengths) == 2244404
    white_groups = defaultdict(dict)
    for node, (p, _state) in enumerate(keys):
        white_groups[p][node] = children[node]
    print('Graph acyclic; checking both-turn repetition groups', flush=True)
    white = repetition_groups(children, white_groups, order)
    black = repetition_groups(children, black_groups, order)
    assert not white['groups_with_a_third_visit_on_one_path']
    assert not black['groups_with_a_third_visit_on_one_path']
    return {'states': len(keys), 'white_candidates': candidate_edges, 'black_replies': reply_edges,
            'mating_edges': sum(mates), 'acyclic': True, 'rule_counts': dict(rules),
            'starts': len(root_ids), 'every_saved_per_start_length_reproduced': True,
            'max_L': max(root_lengths), 'sum_L': sum(root_lengths),
            'histogram': dict(sorted(Counter(root_lengths).items())),
            'white_repetition_audit': white, 'black_repetition_audit': black,
            'fifty_move_excluded_by_maximum_37': True,
            'full_graph_saved': False, 'method_source_modified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); began = time.time()
    repo = Path(__file__).resolve().parents[2]
    root = repo / 'decisions/evidence/kqk-quarter-independent-2026-10-21/gemini-stage2'
    selector = load('kqk', root / 'kqk.py', SOURCE)
    harness = load('received_gemini_quarter_measure', root / 'measure.py', HARNESS)
    output = io.StringIO()
    with redirect_stdout(output): harness.run_controls()
    summary = json.loads((root / 'measurement_summary.json').read_text())
    saved = json.loads((root / 'per_start_lengths.json').read_text())
    assert len(saved) == 144508 and sum(saved) == 2244404
    assert {str(n): v for n, v in Counter(saved).items()} == summary['histogram']
    result = {'received_controls_stdout': output.getvalue(),
              'cache_counterexample': cache_witness(harness),
              'history_analyzer_oracle_cases': controls(), 'longest_replay': replay(selector, summary)}
    starts = harness.generate_all_legal_starts()
    assert len(starts) == len(set(starts)) == 144508
    assert all(make_board(wk | (wq << 6) | (bk << 12)).is_valid() for wk, wq, bk in starts)
    result['independent_graph_audit'] = graph_audit(selector, starts, saved)
    paths = [Path(__file__), Path(__file__).with_name('acyclic_board_history.py')]
    result.update({'checker_commit': subprocess.check_output(['git','log','-1','--format=%H','--',
        str(Path(__file__).relative_to(repo))],cwd=repo,text=True).strip(),
        'checker_sources_sha256_raw_utf8_lf': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'selector_sha256_raw': SOURCE, 'received_harness_sha256_raw': HARNESS,
        'new_author_code_comparison': False, 'new_blind_review': False,
        'elapsed_seconds': round(time.time()-began,3)})
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Receiver graph audit passed; original cache defect remains qualified.',flush=True)


if __name__ == '__main__':
    main()
