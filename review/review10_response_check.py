"""Check the shared K1/F3 move test and K2's scope on the current full graph.

Uses review10's independent predicates without executing its audit driver.
Run after building the native release KQK executable:
    python review/review10_response_check.py
"""
import ast
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import chess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity, executable


def main():
    source, _ = artifact_identity('queen')
    reviewer = ROOT / 'review/review10_check.py'
    tree = ast.parse(reviewer.read_text(encoding='utf-8'))
    functions = [item for item in tree.body if isinstance(item, ast.FunctionDef)]
    model = {'chess': chess, 'lru_cache': lru_cache}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(reviewer), 'exec'), model)
    nodes, choices, rules, children, values, roots = {}, {}, {}, {}, {}, []
    with tempfile.TemporaryDirectory(prefix='review10-response-') as scratch:
        graph = Path(scratch) / 'graph.tsv'
        with graph.open('w', encoding='utf-8') as stream:
            subprocess.run([executable('queen'), 'graph'], stdout=stream, check=True)
        for row in graph.read_text(encoding='utf-8').splitlines():
            fields = row.split('\t')
            if fields[0] == 'source':
                assert fields[1] == source
            elif fields[0] == 'node':
                i = int(fields[1])
                assert fields[3] == '0' and fields[4] != '-'
                board = chess.Board(fields[5])
                nodes[i] = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                            board.king(False), re.search(r'phase: (.+?) \}', fields[6]).group(1))
                choices[i], children[i] = set(), set()
                values[i] = int(fields[4])
                if fields[2] == '1':
                    roots.append(i)
            elif fields[0] == 'edge':
                i = int(fields[1])
                label = fields[6].split()[0]
                assert rules.setdefault(i, label) == label
                choices[i].add(fields[3])
                if fields[5] != '-':
                    children[i].add(int(fields[5]))
    assert len(roots) == 144508
    starts = Counter()
    compared = Counter()
    k2_ties = 0
    repeated_k2 = []
    for i, (k, q, b, phase) in nodes.items():
        if rules[i] in ('K1', 'F3'):
            shared = {chess.Move(q, d).uci() for d in model['queen_destinations'](k, q, b)
                      if model['knight'](d, b) and not model['crosses'](q, d, b)
                      and model['valid'](k, d, b)}
            assert shared == choices[i], (nodes[i], shared, choices[i])
            compared[rules[i]] += 1
            if rules[i] == 'F3':
                starts['at_knight_distance' if model['knight'](q, b)
                       else 'off_knight_distance'] += 1
        if rules[i] == 'K2':
            k2_ties += len(choices[i]) > 1
            repeated_k2.extend((i, c) for c in sorted(children[i]) if rules[c] == 'K2')
    # All-successor mate values strictly decrease. Count every K2 on a full line,
    # including the remembered-phase transitions and any number of F3 iterations.
    k2_count = {}
    for i in sorted(nodes, key=values.__getitem__):
        assert all(values[c] < values[i] for c in children[i])
        k2_count[i] = int(rules[i] == 'K2') + max((k2_count[c] for c in children[i]), default=0)
    assert max(k2_count.values()) <= 2
    witness = None
    if repeated_k2:
        i, c = repeated_k2[0]
        k, q, b, phase = nodes[i]
        nk, nq, nb, _ = nodes[c]
        board = model['position'](k, q, b)
        fen = board.fen()
        white = chess.Move(q, nq)
        first = board.san(white)
        board.push(white)
        reply = chess.Move(b, nb)
        black_move = board.san(reply)
        board.push(reply)
        second = board.san(chess.Move.from_uci(sorted(choices[c])[0]))
        witness = {'fen': fen, 'remembered_phase': phase,
                   'line': f'1. {first} {black_move} 2. {second}'}
    result = {
        'runtime_source': source,
        'reviewer_checker_sha256': hashlib.sha256(reviewer.read_bytes()).hexdigest(),
        'response_checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'states': len(nodes), 'white_choices': sum(map(len, choices.values())),
        'shared_move_test_states': dict(compared), 'shared_move_test_mismatches': 0,
        'f3_starting_geometry': dict(starts), 'k2_tied_choice_states': k2_ties,
        'k2_to_k2_reply_edges': len(repeated_k2), 'consecutive_k2_example': witness,
        'maximum_k2_moves_on_any_complete_line': max(k2_count[i] for i in roots),
        'mating_roots': len(roots), 'overall_longest': max(values[i] for i in roots),
    }
    output = ROOT / 'review/review10-response-results.json'
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
