"""Verify Grok's frozen half-board comparison and latent target probe.

Traverse the retained author graph against the frozen selector, retaining each
program's memory and checking every successor board. No production edits and
no new blind review or full draw-history measurement.
"""
import argparse
from collections import Counter, deque
from contextlib import redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import zipfile

import chess

SELECTOR = 'c77129a7e317573827ecea71d06b94ce9dbb817feacaf57030b06cfaf668bc1b'
GRAPH = '24d7f0e3e4b3ef8389c79017ac456f3372666bd47ca03ddb45a42dd52aded59b'
SUMMARY = '6f0e2b05c1d89cb627c46be2c9c6d99d21ff8817ea57616af869ecce4ba5a9fa'
PROBE = 'f06c422d7c11b1ad6137dc765a04d020610b6ee753944ecf119e177c8066384b'
BUILD = 'cb118d80c3a47924'


def pinned(path, digest):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, path
    return raw


def base_rule(label):
    parts = label.split()[0].split('->')
    assert len(parts) <= 2
    if len(parts) == 2:
        assert parts[0] in ('S1', 'S2', 'S3', 'Z5')
    return parts[-1]


def read_graph(raw):
    assert hashlib.sha256(raw).hexdigest() == GRAPH
    nodes = {}
    source = method = None
    for line in raw.decode('utf-8').splitlines():
        fields = line.split('\t')
        if fields[0] == 'source':
            source = fields[1]
        elif fields[0] == 'method':
            method = fields[1]
        elif fields[0] == 'node':
            idx = int(fields[1])
            assert idx not in nodes
            nodes[idx] = {'root': fields[2] == '1', 'failed': fields[3] == '1',
                          'length': None if fields[4] == '-' else int(fields[4]),
                          'fen': fields[5], 'choices': {}}
        elif fields[0] == 'edge':
            idx, choice_id = int(fields[1]), int(fields[2])
            key = (fields[3], base_rule(fields[6]))
            choice = nodes[idx]['choices'].setdefault(choice_id, {'key': key, 'replies': {}})
            assert choice['key'] == key
            reply = None if fields[4] == '-' else fields[4]
            assert reply not in choice['replies']
            choice['replies'][reply] = None if fields[5] == '-' else int(fields[5])
    assert source == BUILD and method == 'KQK half-board'
    return nodes


def target_matches(nodes, idx, fen):
    assert idx is not None and idx in nodes
    assert nodes[idx]['fen'] == fen


def check(folder, exe):
    path = folder / 'kqk_half_board.py'
    pinned(path, SELECTOR)
    spec = importlib.util.spec_from_file_location('kqk_half_board', path)
    selector = importlib.util.module_from_spec(spec)
    sys.modules['kqk_half_board'] = selector
    spec.loader.exec_module(selector)
    expected = json.loads(pinned(folder / 'compare-summary.json', SUMMARY))
    assert subprocess.check_output([str(exe), '--half', 'build-id'], text=True).strip() == BUILD
    with zipfile.ZipFile(folder / 'author-half-graph.zip') as archive:
        nodes = read_graph(archive.read('author-half-graph.tsv'))
    roots = [idx for idx, node in nodes.items() if node['root']]
    assert len(roots) == len({nodes[idx]['fen'] for idx in roots}) == 144508
    assert all(chess.Board(nodes[idx]['fen']).is_valid() for idx in roots)
    for node in nodes.values():
        assert not node['failed'] and isinstance(node['length'], int)
        choices = list(node['choices'].values())
        assert choices and len({c['key'] for c in choices}) == len(choices)
        lengths = []
        for choice in choices:
            for reply, target in choice['replies'].items():
                if target is None:
                    assert reply is None
                    lengths.append(1)
                else:
                    assert reply is not None
                    lengths.append(1 + nodes[target]['length'])
        assert node['length'] == max(lengths)
    queue = deque((idx, selector.Memory()) for idx in roots)
    seen = set(queue)
    independent = set()
    covered = set()
    prefixes = Counter()
    direct_approach = Counter()
    edge_count = representation_states = 0
    while queue:
        idx, memory = queue.popleft()
        node = nodes[idx]
        covered.add(idx)
        independent.add((node['fen'], memory))
        board = chess.Board(node['fen'])
        candidates = selector.select_moves(board, memory)
        mine = {(c.uci, base_rule(c.rule)): c for c in candidates}
        assert len(mine) == len(candidates)
        author = {c['key']: c['replies'] for c in node['choices'].values()}
        assert mine.keys() == author.keys()
        prefix_kinds = {c.rule.split('->')[0] for c in candidates if '->' in c.rule}
        representation_states += bool(prefix_kinds)
        prefixes.update(prefix_kinds)
        if memory.next_rule in ('FR6', 'FF6'):
            assert all(base_rule(c.rule) == memory.next_rule for c in candidates)
            direct_approach[memory.next_rule] += 1
        for key, candidate in mine.items():
            move = chess.Move.from_uci(candidate.uci)
            assert move in board.legal_moves
            after = board.copy(stack=False)
            after.push(move)
            if after.is_checkmate():
                assert author[key] == {None: None}
                edge_count += 1
                continue
            assert not after.is_stalemate()
            replies = list(after.legal_moves)
            assert replies and {m.uci() for m in replies} == set(author[key])
            for reply in replies:
                moved = after.copy(stack=False)
                moved.push(reply)
                assert len(moved.pieces(chess.QUEEN, chess.WHITE)) == 1
                target = author[key][reply.uci()]
                target_matches(nodes, target, moved.board_fen() + ' w - - 0 1')
                child = (target, candidate.state)
                if child not in seen:
                    seen.add(child)
                    queue.append(child)
                edge_count += 1
        if len(seen) - len(queue) in (50000, 100000, 150000, 200000):
            print(f'checked paired states {len(seen) - len(queue)}', flush=True)
    assert covered == set(nodes) and len(covered) == expected['author_nodes_visited'] == 202836
    assert len(seen) == len(independent) == expected['paired_states'] == 249544
    assert dict(prefixes) == expected['representation_kinds']
    assert representation_states == expected['representation_labels'] == 118232
    for name in ('move_mismatches', 'reply_mismatches', 'terminal_mismatches', 'selector_errors'):
        assert expected[name] == 0
    histogram = Counter(nodes[idx]['length'] for idx in roots)
    assert max(histogram) == 47 and sum(k * v for k, v in histogram.items()) == 2782956
    pinned(folder / 'probe_latent.py', PROBE)
    with redirect_stdout(io.StringIO()):
        probe = runpy.run_path(str(folder / 'probe_latent.py'))
    assert (probe['checked'], probe['disagree'], probe['fires_rule_6']) == (79744, 51520, 0)
    invalid_targets = 0
    for target, fen in ((None, nodes[roots[0]]['fen']), (-1, ''), (roots[0], 'wrong')):
        try:
            target_matches(nodes, target, fen)
        except AssertionError:
            invalid_targets += 1
    assert invalid_targets == 3
    return {'author_runtime_source_identity': BUILD, 'graph_sha256_raw': GRAPH,
            'binary_sha256_raw': hashlib.sha256(exe.read_bytes()).hexdigest(),
            'legal_roots': len(roots), 'author_nodes_covered': len(covered),
            'paired_states': len(seen), 'paired_edges_checked': edge_count,
            'moves_base_rules_replies_and_successor_boards_agree': True,
            'duplicate_move_base_rule_keys_absent': True,
            'all_author_lengths_and_terminal_mates_verified': True,
            'maximum_L': 47, 'sum_L': 2782956,
            'root_histogram': dict(sorted(histogram.items())),
            'representation_label_states': representation_states, 'prefix_counts': dict(prefixes),
            'direct_approach_continuation_states': dict(direct_approach),
            'latent_probe': {'cage_axis_scans': probe['checked'],
                             'formula_differences': probe['disagree'],
                             'differences_selecting_rule_6': probe['fires_rule_6']},
            'invalid_target_controls_rejected': invalid_targets,
            'new_blind_review': False, 'new_full_draw_history_measurement': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--author-exe', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.input, args.author_exe)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
