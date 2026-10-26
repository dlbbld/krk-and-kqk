"""HISTORICAL: compare the controller with the band-era K1/K2/K3 proposal.

Superseded on 2026-10-26 by kqk_knight_document_model.py, the current
knight-approach check. The model in `kqk_model` still describes the retired
band finish and the startup before ZB1, so this checker stops on current
builds; its measurements describe that earlier method. It exports the
complete graph from the built controller and compares every White choice,
Black reply and phase continuation against `kqk_model`, then recomputes all
bounds against the retained band-era results.

It is an alignment check between the controller and an independent Python model
of the same instructions, not a blinded independent AI publication review, and
not a check that the written wording is clear.

Fresh results go to ignored target/kqk-knight-adjacent-finish-adoption/results.json
unless --output names another destination. Historical evidence is not overwritten.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity, executable
from graph_tools import solve
from kqk_model import instruction_model, proposal_model




def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Destination for fresh verification results.')
    args = parser.parse_args()
    source, executable_hash = artifact_identity('queen')
    scratch = ROOT / 'target/kqk-knight-adjacent-finish-adoption'
    scratch.mkdir(parents=True, exist_ok=True)
    graph = scratch / 'graph.tsv'
    with graph.open('w', encoding='utf-8') as out:
        subprocess.run([executable('queen'), 'graph'], stdout=out, check=True)
    model, proposal = proposal_model()
    aliases = {'ReachKnightDistance': 'PrepareEntry', 'ContinuePreparation': 'PrepareRepeat'}
    nodes, edges, labels, reported, roots = [], [], [], [], []
    for row in graph.open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == source
        elif f[0] == 'node':
            assert int(f[1]) == len(nodes) and f[3] == '0' and f[4] != '-'
            b = chess.Board(f[5])
            phase = re.search(r'phase: (\w+)', f[6]).group(1)
            nodes.append((b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False), aliases.get(phase, phase)))
            edges.append([])
            labels.append(None)
            reported.append(int(f[4]))
            if f[2] == '1':
                roots.append(len(nodes)-1)
                assert nodes[-1][3] == proposal['initial'](*nodes[-1][:3])
        elif f[0] == 'edge':
            i = int(f[1])
            label = f[6].split()[0]
            assert labels[i] in (None, label)
            labels[i] = label
            edges[i].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(roots) == 144508
    assert len({nodes[i][:3] for i in roots}) == len(roots)
    index = {state: i for i, state in enumerate(nodes)}
    assert len(index) == len(nodes)
    choices, k2_knight, k3_counts = 0, 0, Counter()
    after_k2_knight_example = None
    for i, (k, q, b, phase) in enumerate(nodes):
        label, options = proposal['moves_at'](k, q, b, phase)
        assert label == labels[i], (i, nodes[i], label, labels[i])
        groups = {}
        for white, reply, child in edges[i]:
            groups.setdefault(white, []).append((reply, child))
        assert groups.keys() == options.keys(), (i, nodes[i], groups.keys(), options.keys())
        for white, following in options.items():
            v = chess.Move.from_uci(white)
            assert v in model['board_at'](k, q, b).legal_moves
            nk, nq = (v.to_square, q) if v.from_square == k else (k, v.to_square)
            replies, check = model['black_options'](nk, nq, b)
            if replies:
                assert not any(capture for _, capture in replies)
                wanted = {(chess.square_name(b)+chess.square_name(nb), index[(nk, nq, nb, following)]) for nb, _ in replies}
                assert len(groups[white]) == len(wanted) and set(groups[white]) == wanted
            else:
                assert check and groups[white] == [('-', None)]
            if label == 'K2':
                k2_knight += model['knight'](nq, b)
                for nb, _ in replies:
                    if model['knight'](nq, nb) and following == 'PrepareRepeat' and after_k2_knight_example is None:
                        after_k2_knight_example = {'before_fen': model['board_at'](k, q, b).fen(),
                            'white': white, 'reply': chess.square_name(b)+chess.square_name(nb),
                            'after_fen': model['board_at'](nk, nq, nb).fen(),
                            'next_rule': labels[index[(nk, nq, nb, following)]]}
            choices += 1
        if label == 'K3':
            assert model['corner'](b)
            k3_counts[len(options)] += 1
        if i % 40000 == 0:
            print(f'Adoption alignment: {i}/{len(nodes)} states', flush=True)
    values = solve(edges, [False]*len(nodes))
    assert values == reported and all(v is not None for v in values)
    prep = solve(edges, [False]*len(nodes), active=[label in ('K1', 'K2', 'K3') for label in labels])
    final = solve(edges, [False]*len(nodes), active=[label in ('F1', 'F2', 'F3', 'F4') for label in labels])
    old = json.loads((ROOT / 'decisions/evidence/kqk-knight-adjacent-finish-results.json').read_text(encoding='utf-8'))
    assert len(nodes) == old['states'] and choices == old['white_choices']
    assert sum(map(len, edges)) == old['reply_edges']
    assert max(values[i] for i in roots) == old['longest_among_successful_starts']
    mean = sum(values[i] for i in roots)/len(roots)
    assert mean == old['mean_longest'] and max(prep) == 3 and max(final) == 23
    assert k2_knight == 0 and k3_counts == {1: 2848}
    result = {'source': source, 'executable_sha256': executable_hash,
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'instructions_sha256': hashlib.sha256((ROOT/'docs/methods/kqk-knight-approach-method.md').read_bytes()).hexdigest(),
        'states': len(nodes), 'white_choices': choices, 'reply_edges': sum(map(len, edges)),
        'mating_starts': len(roots), 'longest': max(values[i] for i in roots),
        'mean_longest': mean, 'phase_two_longest': max(prep), 'phase_three_longest': max(final),
        'k2_choices_reaching_knight_distance': k2_knight, 'k3_choice_count_distribution': dict(k3_counts),
        'after_k2_reply_already_knight_example': after_k2_knight_example}
    path = args.output if args.output is not None else scratch / 'results.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
