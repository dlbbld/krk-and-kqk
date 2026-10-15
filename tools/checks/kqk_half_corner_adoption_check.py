"""Verify the adopted local half-board corner finish from committed sources.

Compare every exported choice and continuation with the Python document model,
independently replay all choices/replies and universal bounds, and require the
three other production graphs to remain exactly equal to the retained baseline.
Results default to ignored target/. This is not a blind publication review.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess

import chess

from kqk_half_implementation_check import DEPENDENCIES, ROOT, SOURCE_FILES, graph, run, source_digest, verify
from kqk_half_corner_model import choices, initial, memory

SELF = 'tools/checks/kqk_half_corner_adoption_check.py'
MODEL = 'tools/checks/kqk_half_corner_model.py'
BASELINE_RECORD = 'decisions/evidence/kqk-half-corner-condition-results.json'
BASELINE_COMMIT = 'd31b6ae40b31439137260413d141a382397d4783'


def alignment(path):
    nodes, edges, actual = {}, [], defaultdict(set)
    for row in path.open():
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            board = chess.Board(f[5])
            p = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
            nodes[f[1]] = p, memory(f[6]), f[2] == '1', int(f[4]) if f[4] != '-' else None
        elif f[0] == 'edge':
            edges.append((f[1], f[3], f[4], f[5], f[6].split()[0]))
    for node, white, black, child, rule in edges:
        if child != '-':
            actual[node].add((white, rule, nodes[child][1]))
        else:
            actual[node].add((white, rule, None))
    counts, startup, maxima = Counter(), Counter(), defaultdict(int)
    root_values = {}
    for index, (p, held, root, value) in nodes.items():
        assert value is not None, (index, p)
        if root:
            assert held == initial(*p), ('wrong startup memory', p, held)
            root_values[chess.Board(fen_at(*p)).board_fen()] = value
        expected = choices(*p, held)
        # Mating actions have no child memory in the graph; compare their move
        # and label, while the full replay independently requires actual mate.
        observed = actual[index]
        projected = {(uci, rule, next_memory if any(a == uci and c is not None for a, _, c in observed) else None)
                     for uci, rule, next_memory in expected}
        assert projected == observed, (index, p, held, projected, observed)
        for rule in {r for _, r, _ in expected}:
            counts[rule] += 1
            if root and rule.startswith('Z'):
                startup[rule] += 1
                maxima[rule] = max(maxima[rule], value)
    assert set(counts) == {'Z1','Z2','Z3','Z4','Z5','Z6','B1','B2','B3',
                           'FR1','FR2','FR4','FR5','FR6','FF1','FF2','FF4','FF5','FF6'}
    incoming = Counter()
    example = None
    for node, white, black, child, rule in edges:
        if child != '-' and any(r.startswith('Z') for _, r, _ in actual[child]) and rule == 'B1':
            incoming[rule] += 1
            example = example or dict(fen=fen_at(*nodes[node][0]), white=white, black=black,
                                     next_rules=sorted({r for _, r, _ in actual[child]}))
    assert incoming['B1'] > 0
    blocked = chess.Board('k7/2QK4/8/8/8/8/8/8 w - - 0 1')
    direct = root_values[blocked.board_fen()]
    assert direct == 4
    blocked.push_uci('c7c1')
    fallback = []
    for reply in list(blocked.legal_moves):
        blocked.push(reply)
        fallback.append(root_values[blocked.board_fen()])
        blocked.pop()
    return dict(states=len(nodes), roots=sum(n[2] for n in nodes.values()),
                move_rule_and_continuation_mismatches=0,
                rule_state_counts=dict(sorted(counts.items())),
                startup_rule_counts=dict(startup), startup_maximum_white_moves=dict(maxima),
                b1_corner_finish_reply_edges=incoming['B1'], b1_corner_finish_example=example,
                blocked_example=dict(fen='k7/2QK4/8/8/8/8/8/8 w - - 0 1',
                                     direct_finish_white_moves=direct,
                                     qc1_then_phase_two_maximum_white_moves=1+max(fallback)))


def fen_at(k, q, b):
    board = chess.Board(None)
    for s, piece in ((k, 'K'), (q, 'Q'), (b, 'k')):
        board.set_piece_at(s, chess.Piece.from_symbol(piece))
    return board.fen()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT/'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT/'target/kqk-half-corner-adoption.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for p in dict.fromkeys((*SOURCE_FILES, *DEPENDENCIES, SELF, MODEL,
                            'tools/checks/explicit_continuations_check.py', BASELINE_RECORD)):
        data = (ROOT/p).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{p}'], cwd=ROOT).replace(b'\r\n', b'\n'), p
        if p not in SOURCE_FILES:
            hashes[p] = hashlib.sha256(data).hexdigest()
    for p in set(SOURCE_FILES) - {'src/board.rs','src/kqk/position.rs','src/kqk/cage_knight.rs','src/kqk/half.rs'}:
        assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n') == subprocess.check_output(
            ['git','show',f'{BASELINE_COMMIT}:{p}'],cwd=ROOT).replace(b'\r\n',b'\n'), p
    identity = source_digest()
    baseline = json.loads((ROOT/BASELINE_RECORD).read_text())['methods']
    folder = ROOT/'target/kqk-half-local-corner'
    folder.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, binary, flags in (
        ('KRK quarter-board','krk_daniel',['--quarter']),
        ('KRK half-board','krk_daniel',['--half']),
        ('KQK cage-knight','kqk_daniel',['--cage-knight']),
        ('KQK half-board','kqk_daniel',['--half']),
    ):
        assert run(args.binary_dir, binary, flags, 'build-id').strip() == identity
        destination = folder/'half.tsv' if name == 'KQK half-board' else None
        payload = graph(args.binary_dir, binary, flags, identity, destination)
        audit = run(args.binary_dir, binary, flags, 'audit').strip().splitlines()
        results[name] = dict(graph_payload_sha256=payload, audit=audit)
        if name != 'KQK half-board':
            assert payload == baseline[name]['graph_payload_sha256'] and audit == baseline[name]['audit'], name
            results[name]['graph_and_audit_unchanged'] = True
        print(name + ': checked.', flush=True)
    aligned = alignment(folder/'half.tsv')
    print('All half-board choices, roots and continuations match the document model.', flush=True)
    with (folder/'half.tsv').open() as stream:
        roots, mating, maximum = verify(stream, 'queen-half')
    assert (roots, mating, maximum) == (144508,144508,47)
    result = dict(code_and_checker_commit=commit, runtime_source_identity=identity,
                  baseline_source_commit=BASELINE_COMMIT, baseline_record=BASELINE_RECORD,
                  checker_and_dependency_sha256_lf=hashes,
                  execution='Windows Python; Ubuntu/WSL Rust binaries' if os.name == 'nt' else 'Linux',
                  python_chess_version=chess.__version__, methods=results, model_alignment=aligned,
                  independent_graph_replay=dict(roots=roots,mating_roots=mating,maximum_white_moves=maximum),
                  isolated_publication_review=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
