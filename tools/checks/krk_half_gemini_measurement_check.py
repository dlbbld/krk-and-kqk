"""Rerun frozen Gemini variants, adding separate graph-history verification.

The original harness and selector are imported unchanged. At each summary
emission a wrapper observes the completed graph and independently checks it.
The supplied repetition stub is retained; it is not used as verification.
"""
import argparse
from collections import defaultdict
from contextlib import redirect_stdout
import hashlib
import inspect
import io
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import chess
import networkx as nx

from krk_half_grok_measurement_check import cross_check, import_file, sha


def convert_graph(local):
    white = local['white_cache']
    black = local['black_cache']
    nodes = list(white)
    ids = {node: i for i, node in enumerate(nodes)}
    state_ids = {}
    states = []
    keys = []
    adj = []
    projection = nx.DiGraph()

    def pack(pos):
        wk, wr, bk = pos
        return (wk << 12) | (bk << 6) | wr

    for pos, state in nodes:
        if state not in state_ids:
            state_ids[state] = len(states)
            phase = 'zero' if state is None else {
                0: 'sequence', 1: 'one', 2: 'two', 3: 'three'
            }[state.phase]
            states.append({'phase': phase, 'next_rule': None if state is None else state.next_rule,
                           'mode': None if state is None else state.mode})
        keys.append((pack(pos), state_ids[state]))

    for node in nodes:
        pos, state = node
        wk, wr, bk = pos
        edges = []
        for new_pos, label, next_state in white[node]:
            origin = wk if new_pos[0] != wk else wr
            destination = new_pos[0] if new_pos[0] != wk else new_pos[1]
            move = chess.Move(origin, destination).uci()
            status, replies = black[new_pos]
            bpos = pack(new_pos)
            if status == 'CHECKMATE':
                edges.append(('mate', move, label, None, bpos, None))
            elif status == 'STALEMATE':
                edges.append(('stalemate', move, label, None, bpos, None))
            else:
                for destination, captured in replies:
                    if captured:
                        edges.append(('rook', move, label, None, bpos, None))
                        continue
                    child = ((new_pos[0], new_pos[1], destination), next_state)
                    child_id = ids[child]
                    edges.append(('go', move, label, None, bpos, child_id))
                    projection.add_edge(pack(pos), pack(child[0]))
        adj.append(edges)
    cyclic = set()
    for component in nx.strongly_connected_components(projection):
        if len(component) > 1 or any(projection.has_edge(n, n) for n in component):
            cyclic.update(component)
    expected = {
        'maxlen': [local['node_L'][node] for node in nodes],
        'start_nodes': [ids[(pos, None)] for pos in local['starts']],
        'white_cyclic': cyclic,
    }
    return SimpleNamespace(keys=keys, adj=adj, state_dicts=states), expected


def replay_json(selector, result, cage, b1):
    board = chess.Board(result['longest_start_fen'])
    state = None
    labels = []
    for row in result['longest_line']:
        move = chess.Move.from_uci(row['white_uci'])
        assert move in board.legal_moves
        candidates = selector.select_candidates(board, state, cage_reading=cage, b1_reading=b1)
        matches = [c for c in candidates if c.move == move and c.full_label == row['rule']
                   and repr(c.next_state) == row['next_state']]
        assert matches, (board.fen(), row)
        assert board.san(move) == row['white_san']
        state = matches[0].next_state
        board.push(move)
        labels.append(row['rule'])
        if row['black_uci']:
            reply = chess.Move.from_uci(row['black_uci'])
            assert reply in board.legal_moves
            assert board.san(reply) == row['black_san']
            board.push(reply)
        assert not board.is_repetition(3)
        assert board.halfmove_clock < 100 or board.is_checkmate()
    assert board.is_checkmate() and len(labels) == 47
    return {'white_moves': len(labels), 'all_moves_legal': True,
            'all_rule_labels_states_and_SAN_match': True, 'checkmate': True,
            'final_fen': board.fen()}


def run(base, output):
    output.mkdir(parents=True, exist_ok=True)
    source = base / 'stage-one/krk_half.py'
    harness_path = base / 'measurement-submission/measure_harness.py'
    report = base / 'measurement-submission/measurement.md'
    raw_results = base / 'measurement-submission/measurement_results.json'
    submitted = json.loads(raw_results.read_text(encoding='utf-8'))
    frozen_files = [source, base / 'stage-one/reading.md', base / 'stage-one/access.md',
                    base / 'stage-one/instructions.md', base / 'stage-one/prompt.md',
                    harness_path, report, raw_results]
    before = {str(path.relative_to(base)): sha(path) for path in frozen_files}
    selector = import_file('krk_half', source)
    harness = import_file('frozen_gemini_measure', harness_path)
    original_dumps = json.dumps
    console = sys.stdout
    checks = {}
    summaries = {}
    log = io.StringIO()

    def observe_summary(obj, *args, **kwargs):
        frame = inspect.currentframe().f_back
        if (isinstance(obj, dict) and 'total_starts' in obj
                and frame.f_code is harness.run_all.__code__):
            local = frame.f_locals
            config = local['cfg_name']
            assert all(not flags for flags in local['node_fail'].values())
            explorer, expected = convert_graph(local)
            verified = cross_check(explorer, expected)
            reported = submitted[config]
            assert verified['legal_starts'] == reported['total_starts'] == 175168
            assert verified['universally_mating_starts'] == reported['successful_starts']
            assert verified['maximum_white_moves'] == reported['max_L_successful']
            assert verified['mean_per_start_longest'] == reported['mean_L_successful']
            cage, b1 = local['cage_reading'], local['b1_reading']
            verified['submitted_longest_line_replay'] = replay_json(selector, reported, cage, b1)
            checks[config] = verified
            summaries[config] = obj
            print(f"Checked {config}: {verified['legal_starts']} starts, "
                  f"maximum {verified['maximum_white_moves']}, "
                  f"sum {verified['sum_per_start_longest']}; board-history checks pass.",
                  file=console, flush=True)
        return original_dumps(obj, *args, **kwargs)

    previous = Path.cwd()
    try:
        os.chdir(output)
        json.dumps = observe_summary
        with redirect_stdout(log):
            harness.run_all()
    finally:
        json.dumps = original_dumps
        os.chdir(previous)
        (output / 'rerun-console.txt').write_bytes(log.getvalue().encode())
    assert len(checks) == 4
    assert before == {str(path.relative_to(base)): sha(path) for path in frozen_files}
    probes = {}
    position = chess.Board('4k3/8/4K3/8/3R4/8/8/8 w - - 0 1')
    for cage in ('unattacked', 'legal_capture'):
        probes[cage] = [c.move.uci() for c in selector.select_candidates(position, cage_reading=cage)]
    result = {
        'scope': 'Unchanged supplied harness rerun; separate coordinator graph-history checks for all four readings.',
        'input_hashes_raw': before, 'inputs_unchanged': True,
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'shared_checker_sha256_lf': hashlib.sha256(Path(inspect.getfile(cross_check)).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'python': sys.version, 'python_chess_version': chess.__version__,
        'networkx_version': nx.__version__,
        'original_harness_board_history_check_implemented': False,
        'separate_coordinator_board_history_checks_complete': True,
        'rerun_summaries': summaries, 'cross_checks': checks,
        'capture_reading_probe_fen': position.fen(), 'capture_reading_probe_moves': probes,
    }
    (output / 'coordinator-check.json').write_bytes((original_dumps(result, indent=2) + '\n').encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.base.resolve(), args.output.resolve())


if __name__ == '__main__':
    main()
