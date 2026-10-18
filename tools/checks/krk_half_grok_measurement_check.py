"""Reproduce the frozen Grok measurement without calling its file-writing main.

Import the retained selector and harness unchanged, then independently check
the resulting graph's lengths, board-history repetition and the supplied PGN.
All generated output stays in the caller's output directory.
"""
import argparse
from collections import Counter, defaultdict, deque
from contextlib import redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import sys

import chess
import chess.pgn
import networkx as nx


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def acyclic(graph):
    degree = Counter()
    for src, targets in graph.items():
        degree.setdefault(src, 0)
        degree.update(targets)
    queue = deque(node for node, n in degree.items() if not n)
    seen = 0
    while queue:
        node = queue.popleft()
        seen += 1
        for child in graph.get(node, ()):
            degree[child] -= 1
            if degree[child] == 0:
                queue.append(child)
    return seen == len(degree)


def cross_check(explorer, results):
    count = len(explorer.keys)
    degree = [0] * count
    kinds = Counter()
    projection = nx.DiGraph()
    black_in = defaultdict(set)
    black_out = defaultdict(set)
    for node, edges in enumerate(explorer.adj):
        for edge in edges:
            kinds[edge[0]] += 1
            if edge[4] is not None:
                black_out[node].add(edge[4])
            if edge[0] == 'go':
                degree[edge[5]] += 1
                projection.add_edge(explorer.keys[node][0], explorer.keys[edge[5]][0])
                black_in[edge[5]].add(edge[4])
    queue = deque(i for i, d in enumerate(degree) if not d)
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for edge in explorer.adj[node]:
            if edge[0] == 'go':
                degree[edge[5]] -= 1
                if degree[edge[5]] == 0:
                    queue.append(edge[5])
    assert len(order) == count, 'The complete state graph is cyclic.'
    assert set(kinds) <= {'go', 'mate'}, kinds
    lengths = [0] * count
    for node in reversed(order):
        assert explorer.adj[node]
        lengths[node] = max(1 if e[0] == 'mate' else 1 + lengths[e[5]]
                            for e in explorer.adj[node])
    assert lengths == results['maxlen']
    roots = results['start_nodes']
    root_lengths = [lengths[node] for node in roots]

    # An independent SCC implementation identifies every white board that could
    # repeat. Count occurrences on real state-graph paths, with all starts seeded.
    cyclic = set()
    for component in nx.strongly_connected_components(projection):
        if len(component) > 1 or any(projection.has_edge(n, n) for n in component):
            cyclic.update(component)
    assert cyclic == results['white_cyclic']
    del projection
    occurrence_counts = {}
    for placement in sorted(cyclic):
        visits = [-1] * count
        for root in roots:
            visits[root] = 0
        most = 0
        for node in order:
            if visits[node] < 0:
                continue
            value = visits[node] + (explorer.keys[node][0] == placement)
            most = max(most, value)
            for edge in explorer.adj[node]:
                if edge[0] == 'go':
                    visits[edge[5]] = max(visits[edge[5]], value)
        occurrence_counts[str(placement)] = most
    assert max(occurrence_counts.values(), default=0) < 3

    black_graph = defaultdict(set)
    for node, incoming in black_in.items():
        for previous in incoming:
            black_graph[previous].update(black_out[node])
    black_acyclic = acyclic(black_graph)
    assert black_acyclic
    dormant = []
    phase_one_count = 0
    for node, (placement, sid) in enumerate(explorer.keys):
        if explorer.state_dicts[sid]['phase'] != 'one':
            continue
        phase_one_count += 1
        wk, bk, rook = ((placement >> 12) & 63, (placement >> 6) & 63, placement & 63)
        if any((min(wk >> 3, bk >> 3) < rook >> 3 < max(wk >> 3, bk >> 3),
                min(wk & 7, bk & 7) < rook & 7 < max(wk & 7, bk & 7))):
            dormant.append(node)
    assert not dormant
    return {
        'nodes': count, 'edges': sum(kinds.values()), 'edge_kinds': dict(kinds),
        'all_state_lengths_match': True, 'legal_starts': len(roots),
        'universally_mating_starts': len(roots), 'maximum_white_moves': max(root_lengths),
        'sum_per_start_longest': sum(root_lengths),
        'mean_per_start_longest': sum(root_lengths) / len(roots),
        'white_cyclic_placement_count': len(cyclic),
        'white_max_occurrences_by_packed_placement': occurrence_counts,
        'black_projection_acyclic': black_acyclic,
        'no_threefold_on_any_line': True,
        'no_fifty_move_failure': max(root_lengths) <= 50,
        'phase_one_resume_nodes': phase_one_count,
        'phase_one_resume_nodes_with_cage': len(dormant),
    }


def replay(report, selector):
    text = report.read_text(encoding='utf-8')
    pgn = re.search(r'```\s*(\[Event.*?)(?:```)', text, re.S).group(1)
    game = chess.pgn.read_game(io.StringIO(pgn))
    assert not game.errors, game.errors
    board = game.board()
    state = None
    labels = []
    for node in game.mainline():
        assert node.move in board.legal_moves
        if board.turn == chess.WHITE:
            selected = selector.select(board, state, explain=False)
            matching = [c for c in selected['candidates'] if c['uci'] == node.move.uci()
                        and (c['rule'] + (f" via {c['phase2_rule']}" if c['phase2_rule'] else ''))
                        == node.comment]
            assert matching, (board.fen(), node.move, node.comment)
            state = matching[0]['next_state']
            labels.append(node.comment)
        board.push(node.move)
        assert not board.is_repetition(3)
        assert board.halfmove_clock < 100 or board.is_checkmate()
    assert board.is_checkmate()
    assert len(labels) == 47
    return {'white_moves': len(labels), 'all_moves_legal': True,
            'all_white_moves_and_labels_match_frozen_selector': True,
            'checkmate': True, 'final_fen': board.fen()}


def inspect(base, output):
    source = base / 'stage-one/krk_half.py'
    harness = base / 'measurement-submission/measure.py'
    report = base / 'measurement-submission/measurement.md'
    inputs = {name: base / 'stage-one' / name for name in
              ('instructions.md', 'prompt.md', 'reading.md', 'krk_half.py')}
    hashes_before = {name: sha(path) for name, path in inputs.items()}
    selector = import_file('krk_half', source)
    measure = import_file('frozen_grok_measure', harness)
    assert hashes_before == {name: digest.lower() for name, digest in measure.FROZEN_HASHES.items()}
    log = io.StringIO()
    with redirect_stdout(log):
        measure.self_test()
        measure.sanity_line()
        board = measure.empty_board()
        counted = measure.count_starts(board)
        assert not counted['mismatches']
        assert counted['geometric'] == counted['python_chess'] == counted['formula'] == 175168
        starts = sorted(counted['white_moves'])
        explorer = measure.Explorer(board, counted['white_moves'], counted['black_moves'])
        explorer.use_move_cache = True
        measure.install_speedups()
        try:
            explorer.expand_all(starts)
            results = measure.analyze(explorer, starts)
            repetition = measure.apply_repetition(explorer, results)
        finally:
            measure.restore_board_api()
    output.mkdir(parents=True, exist_ok=True)
    (output / 'rerun-console.txt').write_bytes(log.getvalue().encode('utf-8'))
    assert results['topo_ok'] and repetition['complete'] and not repetition['marked']
    assert not any(results['reaches_cycle']) and not any(results['fail_bits'])
    independently_checked = cross_check(explorer, results)
    replayed = replay(report, selector)
    assert hashes_before == {name: sha(path) for name, path in inputs.items()}
    result = {
        'scope': 'Coordinator reproduction of frozen independent selector/harness, plus separate graph and PGN checks.',
        'selector_sha256_raw': sha(source), 'harness_sha256_raw': sha(harness),
        'submitted_report_sha256_raw': sha(report), 'input_hashes': hashes_before,
        'inputs_unchanged': True, 'python': sys.version,
        'python_chess_version': chess.__version__, 'networkx_version': nx.__version__,
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'start_count_checks': {k: v for k, v in counted.items() if k not in ('white_moves', 'black_moves')},
        'method_states': len(explorer.state_dicts),
        'harness_repetition': {k: v for k, v in repetition.items() if k not in ('marked', 'example')},
        'cross_checks': independently_checked, 'submitted_longest_pgn_replay': replayed,
        'claimed_failures_detected': {name: 0 for _, name in measure.FAIL_NAME},
        'unmeasured_alternative_readings_remain_unmeasured': True,
    }
    (output / 'coordinator-check.json').write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(independently_checked, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inspect(args.base.resolve(), args.output.resolve())


if __name__ == '__main__':
    main()
